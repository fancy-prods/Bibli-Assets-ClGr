"""Motor do estilo "causo" (historinha contada, vetor chapado com textura de papel). Regras em ../STYLE.md.

Só depende de pycairo, Pillow, numpy e ffmpeg. Não altere o motor para um vídeo específico: cada vídeo é um
script com `plano(t)` (câmera, legenda, efeitos) e `camadas(t, st)` (lista de camadas com desfoque próprio).

Camadas = profundidade de campo de câmera: cada camada é desenhada numa surface própria, com a câmera
aplicada (paralaxe `k`), desfocada pelo seu `blur` em px e empilhada de trás para a frente. O personagem em foco
fica nítido; parede/jardim atrás e planta na frente ficam borrados (o "jeito de foto" da referência).
"""
import os, re, math, shutil, subprocess
import numpy as np, cairo
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
W, H, FPS = 1080, 1920, 30
FONTE = r"C:\Windows\Fonts\bahnschrift.ttf"                 # Bold Condensed (variável: peso 700, largura 75)
FONTE_RESERVA = os.path.join(REPO, "styles", "pop-explica", "engine", "fonts", "Rubik-VF.ttf")


def ffmpeg():
    exe = shutil.which("ffmpeg")
    if exe: return exe
    local = os.path.join(REPO, "..", "ferramentas", "bin", "ffmpeg.exe")
    if os.path.exists(local): return os.path.abspath(local)
    raise SystemExit("ffmpeg não encontrado")


# ================================================================================================ util
def ease(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)

def ease_out(x):
    x = min(1.0, max(0.0, x)); return 1 - (1 - x) ** 3

def lerp(a, b, x): return a + (b - a) * x

def hex2(c, a=1.0):
    c = c.lstrip("#"); return (int(c[0:2], 16) / 255, int(c[2:4], 16) / 255, int(c[4:6], 16) / 255, a)

def escurece(c, f=0.82): return (c[0] * f, c[1] * f, c[2] * f, c[3])

def src(c, x):
    if isinstance(x, str): x = hex2(x)
    if isinstance(x, tuple): c.set_source_rgba(*x)
    else: c.set_source(x)

def elipse(c, x, y, rx, ry):
    c.save(); c.translate(x, y); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()

def rrect(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2); c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.close_path()

def linear(x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for o, col in stops: g.add_color_stop_rgba(o, *(hex2(col) if isinstance(col, str) else col))
    return g

def radial(x, y, r, stops):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    for o, col in stops: g.add_color_stop_rgba(o, *(hex2(col) if isinstance(col, str) else col))
    return g

def preenche(c, cor, sombra=None):
    """Preenche o caminho atual com cor chapada; `sombra` = (dx, cor) faz a faixa de sombra do lado direito."""
    if sombra:
        c.save(); c.clip_preserve(); src(c, cor); c.paint()
        x0, y0, x1, y1 = c.clip_extents(); c.rectangle(x1 - sombra[0], y0, sombra[0], y1 - y0); src(c, sombra[1]); c.fill()
        c.restore(); c.new_path()
    else:
        src(c, cor); c.fill()

def texto(c, s, x, y, tam, cor, peso=cairo.FONT_WEIGHT_BOLD, centro=False):
    c.select_font_face("Arial", cairo.FONT_SLANT_NORMAL, peso); c.set_font_size(tam)
    if centro: x -= c.text_extents(s).x_advance / 2
    c.move_to(x, y); src(c, cor); c.show_text(s)


# ================================================================================================ paleta
P = dict(
    parede="#ecdcbc", parede2="#dcc79f", rodape="#b98f62", porta="#8a4b2a", porta2="#6f3a20",
    piso="#c99a6b", grama="#6c9a45", grama2="#557d36", ceu="#a9d3e8", ceu2="#d9eef5", nuvem="#f6fbfd",
    telhado="#a34f32", madeira="#7a4a2c", folha="#4f8a3c", folha2="#3d6f2f", vaso="#c0613d",
    branco="#fbfaf5", cinza="#9aa1a8", metal="#b9c0c6", metal2="#7d868e", tinta="#2b2b2b",
    pele="#f2c39b", pele2="#dba47c", jeans="#34518c", jeans2="#283f6e",
    azul="#2f6db5", vermelho="#d9302c", laranja="#f2b233",
)


# ================================================================================================ textura de papel
def grao(seed=0):
    """Mancha de papel (baixa frequência) + grão fino; aplicado em todo quadro, com deslocamento aleatório."""
    r = np.random.default_rng(seed)
    fino = r.normal(0, 1, (H + 64, W + 64)).astype(np.float32)
    m = Image.fromarray((r.random((24, 14)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
    mancha = (np.asarray(m, np.float32) / 255 - 0.5)
    return fino, mancha

def aplica_papel(a, fino, mancha, i, forca=0.045):
    dx, dy = (i * 17) % 64, (i * 29) % 64
    g = fino[dy:dy + H, dx:dx + W] * forca * 0.5 + mancha * forca
    return a * (1 + g[..., None])


# ================================================================================================ efeitos
def rgb_split(a, desloc):
    if abs(desloc) < 0.5: return a
    d = int(round(desloc)); out = a.copy()
    out[..., 0] = np.roll(a[..., 0], d, axis=1); out[..., 2] = np.roll(a[..., 2], -d, axis=1)
    return out

def vhs(a, t, forca=1.0):
    """'Volta um pouco': dessatura, linhas de varredura, faixa clara rolando, ícone ◀◀ no canto."""
    if forca <= 0: return a
    cinza = a.mean(2, keepdims=True)
    a = a * (1 - 0.55 * forca) + cinza * 0.55 * forca
    a = a * (1 - 0.10 * forca) + 0.06 * forca
    linhas = (np.arange(H) % 4 < 2).astype(np.float32)[:, None, None]
    a = a * (1 - 0.07 * forca * linhas)
    y = int((t * 900) % (H + 200)) - 100
    ya, yb = max(0, y), min(H, y + 26)
    if yb > ya: a[ya:yb] = a[ya:yb] * (1 - 0.25 * forca) + 0.25 * forca
    a = rgb_split(a, 7 * forca)
    for k in range(2):                                                    # ◀◀
        x0 = 150 + k * 52; pts = np.array([[x0, 300], [x0 + 52, 270], [x0 + 52, 330]])
        im = Image.new("L", (W, H), 0); ImageDraw.Draw(im).polygon([tuple(p) for p in pts], fill=255)
        m = np.asarray(im, np.float32)[..., None] / 255 * 0.9 * forca
        a = a * (1 - m) + m
    return a


# ================================================================================================ legenda
def chunks(words, max_pal=3, max_car=18):
    """Grupos de 1–3 palavras; quebra depois de pontuação."""
    out, cur = [], []
    for w in words:
        cur.append(w)
        txt = " ".join(x["w"] for x in cur)
        if len(cur) >= max_pal or len(txt) >= max_car or w["w"][-1] in ".,?!…":
            out.append(cur); cur = []
    if cur: out.append(cur)
    return out

class Legenda:
    """2–3 palavras, caixa alta, Bahnschrift Bold Condensed, branca com sombra escura; palavra falada em laranja.
    A posição vem do plano (`cap_y`): fica longe do rosto em foco."""
    def __init__(self, linhas, tam=100):
        self.grupos = [g for l in linhas for g in chunks(l["words"])]   # grupo nunca cruza duas falas
        try:
            self.f = ImageFont.truetype(FONTE, tam); self.f.set_variation_by_axes([700, 75])
        except Exception:
            self.f = ImageFont.truetype(FONTE_RESERVA, tam); self.f.set_variation_by_axes([800])
        self.cache = {}

    def _img(self, gi, ativa):
        k = (gi, ativa)
        if k in self.cache: return self.cache[k]
        g = self.grupos[gi]; palavras = [x["w"].upper() for x in g]
        esp = self.f.getlength(" "); larg = [self.f.getlength(p) for p in palavras]
        tw = int(sum(larg) + esp * (len(palavras) - 1)) + 60; asc, desc = self.f.getmetrics(); th = asc + desc + 50
        cor = Image.new("RGBA", (tw, th), (0, 0, 0, 0)); d = ImageDraw.Draw(cor); x = 30
        mask = Image.new("L", (tw, th), 0); dm = ImageDraw.Draw(mask)
        for i, p in enumerate(palavras):
            fill = (242, 178, 51, 255) if i == ativa else (255, 255, 255, 255)
            d.text((x, 22), p, font=self.f, fill=fill); dm.text((x, 22), p, font=self.f, fill=255)
            x += larg[i] + esp
        sombra = Image.new("RGBA", (tw, th), (20, 16, 12, 0))
        a = mask.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(4))
        sombra.putalpha(a.point(lambda v: int(v * 0.85)))
        sh = Image.new("RGBA", (tw, th), (0, 0, 0, 0)); sh.alpha_composite(sombra, (3, 5))
        sh.alpha_composite(cor)
        arr = np.asarray(sh, np.float32) / 255
        self.cache[k] = arr
        return arr

    def desenhar(self, a, t, y, alpha=1.0):
        if alpha <= 0: return
        for gi, g in enumerate(self.grupos):
            ini = g[0]["s"] - 0.05; fim = self.grupos[gi + 1][0]["s"] - 0.05 if gi + 1 < len(self.grupos) else g[-1]["e"] + 0.6
            if gi == 0: ini = 0.0
            if ini <= t < fim:
                ativa = max([i for i, w in enumerate(g) if w["s"] - 0.03 <= t] or [0])
                img = self._img(gi, ativa); h, w = img.shape[:2]
                x0, y0 = W // 2 - w // 2, int(y) - h // 2
                sub = img[max(0, -y0):h - max(0, y0 + h - H), :]
                y0c = max(0, y0); al = sub[..., 3:4] * alpha
                a[y0c:y0c + sub.shape[0], x0:x0 + w] = a[y0c:y0c + sub.shape[0], x0:x0 + w] * (1 - al) + sub[..., :3] * al
                return


# ================================================================================================ tempos
def _palavras(texto): return [w for w in re.sub(r"\[[^\]]*\]", "", texto).split() if w.strip()]

def falas_simuladas(falas, inicio=0.1, gap=0.3, pps=3.0):
    """Protótipo sem voz (narrador conta rápido, ~3 palavras/s). Devolve (linhas, duração)."""
    linhas, t = [], inicio
    for n, txt in enumerate(falas, 1):
        ws, cur = [], 0.0
        for w in _palavras(txt):
            d = (0.14 + 0.05 * len(w.strip(".,?!…"))) * 3.0 / pps
            ws.append(dict(w=w, s=t + cur, e=t + cur + d)); cur += d
            if w[-1] in ".?!…": cur += 0.25
            elif w[-1] == ",": cur += 0.12
        linhas.append(dict(n=n, start=t, words=ws, audio=None))
        t = ws[-1]["e"] + gap
    return linhas, t - gap + 0.8


# ================================================================================================ personagem
PESSOA = dict(pele=P["pele"], pele2=P["pele2"], cabelo="#2f2a28", camisa="#7fa9d6", camisa2="#6690c0",
              calca=P["jeans"], calcado="#e9e2d0", penteado="curto")

def pessoa(c, x, y, esc=1.0, expr="neutro", olhar=(0, 0), bracos="baixo", cores=None, t=0.0, fala=0.0):
    """Personagem do causo, de frente. (x, y) = pés; ~980 px de altura com esc=1.
    expr: neutro | susto | relaxado | preocupado | desconfiado.  bracos: baixo | segura | mao_cabeca | aponta.
    penteado: curto | coque | franja.  fala 0..1 abre a boca (narração em primeira pessoa / falas)."""
    k = dict(PESSOA); k.update(cores or {})
    PE, PE2 = hex2(k["pele"]), hex2(k["pele2"]); CAM, CAM2 = hex2(k["camisa"]), hex2(k["camisa2"])
    resp = math.sin(t * 2.4) * 3
    c.save(); c.translate(x, y); c.scale(esc, esc)
    # pernas e calçado
    for s in (-1, 1):
        rrect(c, s * 40 - 30, -360, 60, 345, 10); preenche(c, k["calca"], (14, escurece(hex2(k["calca"]), 0.85)))
        elipse(c, s * 48, -8, 52, 14); src(c, k["calcado"]); c.fill()
    c.translate(0, resp)
    # braços (atrás do tronco quando "segura")
    ombro = [(-112, -640), (112, -640)]
    def braco(sx, mao):
        ox, oy = ombro[0] if sx < 0 else ombro[1]
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        mx, my = (ox + mao[0]) / 2, (oy + mao[1]) / 2
        c.move_to(ox, oy); c.line_to(lerp(ox, mao[0], 0.28), lerp(oy, mao[1], 0.28))
        src(c, CAM); c.set_line_width(64); c.stroke()
        c.move_to(lerp(ox, mao[0], 0.22), lerp(oy, mao[1], 0.22)); c.line_to(*mao)
        src(c, PE); c.set_line_width(40); c.stroke()
        c.arc(mao[0], mao[1], 30, 0, 6.283); src(c, PE); c.fill()
    maos = {"baixo": [(-165, -380), (165, -380)], "segura": [(-75, -470), (75, -470)],
            "mao_cabeca": [(-165, -380), (95, -830)], "aponta": [(-165, -380), (330, -560)]}[bracos]
    if bracos != "segura":
        for s, m in zip((-1, 1), maos): braco(s, m)
    # tronco (camiseta)
    c.move_to(-112, -655); c.line_to(112, -655); c.line_to(104, -345); c.line_to(-104, -345); c.close_path()
    preenche(c, CAM, (36, CAM2))
    c.move_to(-36, -655); c.curve_to(-20, -628, 20, -628, 36, -655); src(c, PE2); c.set_line_width(6); c.stroke()
    if bracos == "segura":
        for s, m in zip((-1, 1), maos): braco(s, m)
    # pescoço e cabeça
    rrect(c, -30, -700, 60, 60, 12); src(c, PE2); c.fill()
    hy = -830
    for s in (-1, 1):
        elipse(c, s * 128, hy + 18, 22, 30); src(c, PE2); c.fill()
    c.arc(0, hy, 130, 0, 6.283); src(c, PE); c.fill()
    c.save(); c.arc(0, hy, 130, 0, 6.283); c.clip(); elipse(c, 70, hy + 40, 90, 120); src(c, (*PE2[:3], 0.35)); c.fill(); c.restore()
    cab = hex2(k["cabelo"])
    if expr == "susto":                                                    # cabelo espetado do susto
        for i in range(13):
            a = math.pi * (1.02 + i * 0.96 / 12); r0, r1 = 110, 200 + 30 * ((i * 7) % 3)
            c.move_to(math.cos(a - 0.11) * r0, hy + math.sin(a - 0.11) * r0)
            c.line_to(math.cos(a) * r1, hy + math.sin(a) * r1)
            c.line_to(math.cos(a + 0.11) * r0, hy + math.sin(a + 0.11) * r0); c.close_path()
        src(c, cab); c.fill()
    c.move_to(-134, hy + 10); c.curve_to(-150, hy - 150, 150, hy - 150, 134, hy + 10)
    c.curve_to(110, hy - 60, 40, hy - 78, 0, hy - 75); c.curve_to(-40, hy - 78, -110, hy - 60, -134, hy + 10)
    src(c, cab); c.fill()
    if k["penteado"] == "coque":
        c.arc(0, hy - 150, 52, 0, 6.283); src(c, cab); c.fill()
        rrect(c, -40, hy - 118, 80, 18, 8); src(c, hex2("#c0413b")); c.fill()
    elif k["penteado"] == "franja":
        c.move_to(-120, hy - 40); c.curve_to(-60, hy - 20, -20, hy - 60, 10, hy - 30); c.line_to(20, hy - 90); c.close_path()
        src(c, cab); c.fill()
    # rosto
    ox, oy = olhar[0] * 8, olhar[1] * 8
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    if expr == "susto":
        for s in (-1, 1):
            elipse(c, s * 58, hy + 5, 50, 60); src(c, "#ffffff"); c.fill_preserve(); src(c, P["tinta"]); c.set_line_width(7); c.stroke()
            c.arc(s * 50 + ox, hy + 8 + oy, 9, 0, 6.283); src(c, P["tinta"]); c.fill()
            c.move_to(s * 30, hy - 78); c.curve_to(s * 45, hy - 96, s * 75, hy - 96, s * 92, hy - 80); src(c, cab); c.set_line_width(12); c.stroke()
        elipse(c, 0, hy + 108, 38, 52); src(c, "#3a0f14"); c.fill()
        elipse(c, 0, hy + 140, 24, 15); src(c, "#e66b7d"); c.fill()
        rrect(c, -26, hy + 60, 52, 12, 5); src(c, "#ffffff"); c.fill()
    else:
        for s in (-1, 1):
            if expr == "relaxado":
                c.move_to(s * 50 - 16, hy + 8); c.curve_to(s * 50 - 8, hy - 2, s * 50 + 8, hy - 2, s * 50 + 16, hy + 8)
                src(c, P["tinta"]); c.set_line_width(6); c.stroke()
            else:
                elipse(c, s * 50, hy + 4, 18, 21); src(c, "#ffffff"); c.fill_preserve(); src(c, P["tinta"]); c.set_line_width(4); c.stroke()
                c.arc(s * 50 + ox * 0.8, hy + 6 + oy * 0.8, 8, 0, 6.283); src(c, P["tinta"]); c.fill()
            inc = {"preocupado": -0.35 * s, "desconfiado": 0.3 * s, "relaxado": 0.0}.get(expr, 0.0)
            c.move_to(s * 28, hy - 42 + 20 * inc); c.line_to(s * 74, hy - 42 - 20 * inc)
            src(c, cab); c.set_line_width(11); c.stroke()
        if fala > 0.05:
            elipse(c, 0, hy + 72, 20, 10 + 16 * fala); src(c, "#4a1a1c"); c.fill()
        elif expr == "preocupado":
            c.move_to(-26, hy + 78); c.curve_to(-10, hy + 66, 10, hy + 66, 26, hy + 78)
            src(c, P["tinta"]); c.set_line_width(5); c.stroke()
        else:
            sorri = {"relaxado": 14, "neutro": 6, "desconfiado": -2}.get(expr, 4)
            c.move_to(-24, hy + 70); c.curve_to(-8, hy + 70 + sorri, 8, hy + 70 + sorri, 24, hy + 68)
            src(c, P["tinta"]); c.set_line_width(5); c.stroke()
    c.restore()


def maos_pov(c, x, y, larg, alt, ang=0.0, cores=None):
    """Duas mãos em primeira pessoa (vindas de baixo) segurando um retângulo larg×alt centrado em (x, y).
    Chame `por_baixo` antes de desenhar o objeto e `por_cima` depois (polegares por cima da borda)."""
    k = dict(PESSOA); k.update(cores or {})
    PE, PE2 = hex2(k["pele"]), hex2(k["pele2"])
    def por_baixo():
        c.save(); c.translate(x, y); c.rotate(ang)
        for s in (-1, 1):
            c.save(); c.translate(s * larg / 2, alt * 0.28); c.rotate(s * 0.25)
            rrect(c, -95, -40, 190, 230, 80); src(c, PE); c.fill()
            rrect(c, -62, 120, 124, 760, 50); src(c, PE); c.fill()                         # antebraço
            c.rectangle(18, 150, 44, 700); src(c, (*PE2[:3], 0.6)); c.fill()
            rrect(c, -80, 560, 160, 400, 40); src(c, k["camisa"]); c.fill()             # manga
            c.restore()
        c.restore()
    def por_cima():
        c.save(); c.translate(x, y); c.rotate(ang)
        for s in (-1, 1):
            c.save(); c.translate(s * larg / 2, alt * 0.28); c.rotate(s * 0.25)
            rrect(c, -s * 40 - 26, -58, 52, 110, 26); src(c, PE); c.fill()
            elipse(c, -s * 40, -50, 18, 14); src(c, (1, 0.93, 0.88, 0.8)); c.fill()        # unha
            c.move_to(-s * 70, 40); c.line_to(-s * 10, 30); src(c, PE2); c.set_line_width(5); c.stroke()
            c.restore()
        c.restore()
    return por_baixo, por_cima


# ================================================================================================ objetos e cenários
def conta(c, x, y, esc=1.0, ang=0.0, titulo="Conta de Luz", cor=P["azul"], barra_alta=True):
    """Fatura genérica: ícone, título, linhas, gráfico de consumo (última barra vermelha), código de barras.
    Sem valor em R$ (o roteiro decide se mostra número). Local: 640×880 centrado."""
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(esc, esc)
    rrect(c, -312, -432, 640, 880, 8); src(c, (0, 0, 0, 0.18)); c.fill()
    rrect(c, -320, -440, 640, 880, 8); src(c, P["branco"]); c.fill()
    c.arc(-250, -370, 34, 0, 6.283); src(c, cor); c.fill()
    c.move_to(-246, -398); c.line_to(-266, -366); c.line_to(-250, -366); c.line_to(-256, -340); c.line_to(-232, -376); c.line_to(-248, -376); c.close_path()
    src(c, "#ffd54a"); c.fill()
    texto(c, titulo, -200, -356, 44, cor)
    for i in range(4):
        rrect(c, -270, -290 + i * 34, [420, 340, 460, 260][i], 14, 6); src(c, "#d5d7da"); c.fill()
    rrect(c, -275, -140, 550, 260, 10); src(c, "#f0f3f7"); c.fill()
    alturas = [70, 80, 66, 84, 76, 210 if barra_alta else 90]
    for i, h in enumerate(alturas):
        rrect(c, -240 + i * 85, 100 - h, 52, h, 6); src(c, P["vermelho"] if (i == 5 and barra_alta) else "#4f86c6"); c.fill()
    for i in range(3):
        rrect(c, -270 + i * 185, 150, 170, 60, 6); src(c, "#e4e7eb"); c.fill()
    rrect(c, -120, 240, 240, 40, 8); src(c, "#e9b9b7"); c.fill()                       # campo do valor (sem número)
    r = np.random.default_rng(3); xx = -270
    while xx < 270:
        w = int(r.integers(3, 10)); c.rectangle(xx, 320, w, 90); src(c, P["tinta"]); c.fill(); xx += w + int(r.integers(3, 8))
    c.restore()


def interior(c, t, porta_x=230, janela=True, planta=True):
    """Sala genérica (fundo): parede, rodapé, piso, porta, janela clara, vaso de planta. Use com blur alto."""
    c.rectangle(-400, -400, W + 800, H + 800); src(c, P["parede"]); c.fill()
    c.rectangle(-400, 1500, W + 800, 1200); src(c, P["piso"]); c.fill()
    c.rectangle(-400, 1470, W + 800, 34); src(c, P["rodape"]); c.fill()
    rrect(c, porta_x - 170, 520, 340, 990, 6); src(c, P["porta2"]); c.fill()
    rrect(c, porta_x - 150, 540, 300, 960, 4); src(c, P["porta"]); c.fill()
    c.arc(porta_x + 110, 1050, 14, 0, 6.283); src(c, "#e0b23c"); c.fill()
    if janela:
        rrect(c, 640, 360, 400, 460, 6); src(c, "#ffffff"); c.fill()
        rrect(c, 660, 380, 360, 420, 4); src(c, linear(0, 380, 0, 800, [(0, P["ceu"]), (1, P["ceu2"])])); c.fill()
        elipse(c, 840, 760, 260, 90); src(c, P["grama"]); c.fill()
    if planta:
        rrect(c, 820, 1260, 170, 220, 20); src(c, P["vaso"]); c.fill()
        for i in range(7):
            a = -math.pi / 2 + (i - 3) * 0.33 + 0.04 * math.sin(t * 1.3 + i)
            c.save(); c.translate(905, 1270); c.rotate(a); elipse(c, 0, -150, 48, 150); src(c, P["folha"] if i % 2 else P["folha2"]); c.fill(); c.restore()


def ceu_jardim(c, t):
    """Fundo externo: céu, nuvens que andam, árvores, cerca. Use com blur médio."""
    c.rectangle(-400, -400, W + 800, 1500); src(c, linear(0, -400, 0, 1100, [(0, P["ceu"]), (1, P["ceu2"])])); c.fill()
    for i, (nx, ny, s) in enumerate([(150, 150, 1.0), (700, 260, 1.3), (1100, 90, 0.8)]):
        x = (nx + t * 12 * (i + 1)) % (W + 600) - 300
        for dx, dy, r in ((0, 0, 70), (70, -25, 85), (150, 0, 65)):
            c.arc(x + dx * s, ny + dy * s, r * s, 0, 6.283); src(c, P["nuvem"]); c.fill()
    for i, (tx, r) in enumerate([(-60, 230), (230, 180), (980, 260), (1250, 200)]):
        rrect(c, tx - 22, 900, 44, 300, 10); src(c, P["madeira"]); c.fill()
        c.arc(tx, 860, r, 0, 6.283); src(c, P["folha2"] if i % 2 else P["folha"]); c.fill()
    c.rectangle(-400, 1100, W + 800, 1200); src(c, P["grama2"]); c.fill()


def fachada(c, t, porta_x=180, janela_x=700):
    """Frente de casa térrea: parede com ripas, beiral, porta, janela com venezianas abertas, grama.
    Plano médio (nítido)."""
    c.rectangle(-400, 700, W + 800, 780); src(c, P["parede"]); c.fill()
    for i in range(24):
        c.rectangle(-400, 700 + i * 33, W + 800, 2); src(c, (0, 0, 0, 0.05)); c.fill()
    c.rectangle(-400, 660, W + 800, 50); src(c, P["telhado"]); c.fill()
    c.rectangle(-400, 710, W + 800, 18); src(c, (0, 0, 0, 0.12)); c.fill()
    rrect(c, porta_x - 120, 980, 240, 500, 4); src(c, P["porta"]); c.fill()
    c.arc(porta_x + 80, 1240, 11, 0, 6.283); src(c, "#e0b23c"); c.fill()
    rrect(c, janela_x - 130, 880, 260, 280, 4); src(c, "#5b6670"); c.fill()
    for s in (-1, 1):
        rrect(c, janela_x + s * 205 - 70, 880, 140, 280, 4); src(c, P["madeira"]); c.fill()
        for i in range(9):
            c.rectangle(janela_x + s * 205 - 62, 895 + i * 29, 124, 6); src(c, (0, 0, 0, 0.18)); c.fill()
    c.rectangle(-400, 1475, W + 800, 900); src(c, linear(0, 1475, 0, 2300, [(0, P["grama"]), (1, P["grama2"])])); c.fill()
    r = np.random.default_rng(5)
    for _ in range(220):
        gx, gy = r.uniform(-300, W + 300), r.uniform(1490, 2300)
        c.move_to(gx, gy); c.line_to(gx + r.uniform(-8, 8), gy - r.uniform(14, 30)); src(c, (0.2, 0.35, 0.15, 0.35)); c.set_line_width(3); c.stroke()


def tomada(c, x, y, esc=1.0, plugue=0.0, mao=True, cores=None):
    """Tomada de parede (padrão de 3 pinos) com plugue sendo puxado: plugue 0 = encaixado, 1 = fora."""
    k = dict(PESSOA); k.update(cores or {})
    c.save(); c.translate(x, y); c.scale(esc, esc)
    rrect(c, -150, -210, 300, 420, 30); src(c, (0, 0, 0, 0.12)); c.fill()
    rrect(c, -160, -220, 300, 420, 30); src(c, "#f7f6f1"); c.fill()
    c.arc(-10, -10, 105, 0, 6.283); src(c, "#e6e4dc"); c.fill()
    for hx, hy in ((-40, 10), (20, 10), (-10, -45)):
        c.arc(hx, hy, 13, 0, 6.283); src(c, "#3b3b3b"); c.fill()
    dx = plugue * 230
    c.move_to(-10 + dx + 60, -10); c.curve_to(400 + dx, -10, 500 + dx, 300, 900, 380)
    src(c, "#e9e9e4"); c.set_line_width(34); c.stroke()
    rrect(c, -95 + dx, -95, 170, 170, 40); src(c, linear(-95 + dx, 0, 75 + dx, 0, [(0, "#ffffff"), (1, "#d9d8d2")])); c.fill()
    if mao:
        PE, PE2 = hex2(k["pele"]), hex2(k["pele2"])
        rrect(c, 30 + dx, -120, 200, 230, 90); src(c, PE); c.fill()
        for i in range(4):
            rrect(c, -40 + dx, -118 + i * 52, 120, 46, 23); src(c, PE); c.fill()
            c.move_to(-30 + dx, -95 + i * 52 + 23); c.line_to(40 + dx, -95 + i * 52 + 23); src(c, PE2); c.set_line_width(3); c.stroke()
        rrect(c, 180 + dx, -80, 360, 190, 60); src(c, k["camisa"]); c.fill()
    c.restore()


def caixa_medidor(c, x, y, esc=1.0):
    """Caixa de metal do padrão de entrada (porta aberta à direita + eletroduto saindo por cima).
    Desenhe antes do `medidor` no mesmo (x, y)."""
    c.save(); c.translate(x, y); c.scale(esc, esc)
    rrect(c, -60, -1400, 120, 1000, 20); src(c, "#8e969c"); c.fill()                     # eletroduto
    c.rectangle(20, -1400, 22, 1000); src(c, (0, 0, 0, 0.15)); c.fill()
    rrect(c, -470, -540, 940, 1080, 24); src(c, (0, 0, 0, 0.25)); c.fill()
    rrect(c, -490, -560, 940, 1080, 24); src(c, "#9ea7ad"); c.fill()
    rrect(c, -450, -520, 860, 1000, 14); src(c, "#4a5258"); c.fill()
    c.move_to(450, -560); c.line_to(700, -500); c.line_to(700, 470); c.line_to(450, 520); c.close_path()
    src(c, linear(450, 0, 700, 0, [(0, "#b4bcc2"), (1, "#8a9399")])); c.fill()
    rrect(c, 640, -40, 26, 90, 10); src(c, "#5c646b"); c.fill()
    c.restore()


def medidor(c, x, y, esc=1.0, t=0.0, giro=1.0, leitura=4127):
    """Relógio de luz (medidor de disco): carcaça, visor, contador e disco girando com a marca vermelha.
    giro = voltas por segundo do disco (0 = parado)."""
    c.save(); c.translate(x, y); c.scale(esc, esc)
    elipse(c, 10, 18, 380, 380); src(c, (0, 0, 0, 0.3)); c.fill()
    c.arc(0, 0, 380, 0, 6.283); src(c, linear(0, -380, 0, 380, [(0, "#d9dee2"), (1, "#7d868e")])); c.fill()
    c.arc(0, 0, 330, 0, 6.283); src(c, "#f4f2ea"); c.fill()
    texto(c, "kWh", 0, -170, 46, P["tinta"], centro=True)
    rrect(c, -230, -140, 460, 110, 10); src(c, "#1f2226"); c.fill()
    v = t * giro * 0.25; dig = f"{leitura + int(v):05d}"; frac = v % 1.0
    for i, ch in enumerate(dig):
        cx = -184 + i * 92
        rrect(c, cx - 38, -128, 76, 86, 6); src(c, "#ffffff" if i < 4 else "#fbe3e1"); c.fill()
        c.save(); rrect(c, cx - 38, -128, 76, 86, 6); c.clip()
        off = frac * 86 if i == 4 else 0
        for j, d in enumerate((int(ch), (int(ch) + 1) % 10)):
            texto(c, str(d), cx, -60 - off + j * 86, 70, P["vermelho"] if i == 4 else P["tinta"], centro=True)
        c.restore()
    rrect(c, -250, 30, 500, 120, 14); src(c, "#2a2d31"); c.fill()
    elipse(c, 0, 90, 230, 26); src(c, linear(-230, 0, 230, 0, [(0, "#8d959c"), (0.5, "#e3e7ea"), (1, "#8d959c")])); c.fill()
    fase = (t * giro) % 1.0
    mx = math.sin(fase * 6.283) * 210
    if math.cos(fase * 6.283) > -0.2:
        rrect(c, mx - 14, 74, 28, 32, 4); src(c, P["vermelho"]); c.fill()
    for i in range(5):
        rrect(c, -200, 190 + i * 22, [300, 220, 340, 180, 260][i], 10, 4); src(c, "#c9c9c2"); c.fill()
    for a in (0.8, 2.35, 3.9, 5.5):
        c.arc(math.cos(a) * 355, math.sin(a) * 355, 12, 0, 6.283); src(c, "#5c646b"); c.fill()
    c.restore()


def parede_reboco(c, cor="#b9b2a5"):
    """Fundo do quadro de luz: reboco cinza-bege."""
    c.rectangle(-400, -400, W + 800, H + 800); src(c, cor); c.fill()
    r = np.random.default_rng(9)
    for _ in range(160):
        c.arc(r.uniform(-200, W + 200), r.uniform(-200, H + 200), r.uniform(2, 9), 0, 6.283); src(c, (0, 0, 0, 0.06)); c.fill()


def folhagem_frente(c, x, y, esc=1.0, t=0.0):
    """Planta desfocada em primeiro plano (borda do quadro): use numa camada com blur alto."""
    c.save(); c.translate(x, y); c.scale(esc, esc)
    for i in range(9):
        a = -math.pi / 2 + (i - 4) * 0.3 + 0.05 * math.sin(t * 1.1 + i)
        c.save(); c.rotate(a); elipse(c, 0, -170, 60, 170); src(c, P["folha"] if i % 2 else P["folha2"]); c.fill(); c.restore()
    c.restore()


# ================================================================================================ render
class Render:
    """plano(t) -> dict(cam=(cx, cy, escala), cap_y, legenda 0..1, glitch px, vhs 0..1, tremor px).
    camadas(t, st) -> [(blur_px, paralaxe_k, desenhar(ctx)), ...] de trás para a frente."""
    def __init__(self, plano, camadas, linhas, dur):
        self.plano, self.camadas, self.dur = plano, camadas, dur
        self.legenda = Legenda(linhas)
        self.fino, self.mancha = grao()

    def quadro(self, t, i=0):
        st = self.plano(t)
        cx, cy, s = st["cam"]
        tr = st.get("tremor", 0.0); cx += tr * math.sin(t * 83); cy += tr * math.cos(t * 71)
        a = np.zeros((H, W, 3), np.float32)
        for blur, k, fn in self.camadas(t, st):
            surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
            sk = 1 + (s - 1) * k
            c.translate(W / 2, H / 2); c.scale(sk, sk); c.translate(-(W / 2 + (cx - W / 2) * k), -(H / 2 + (cy - H / 2) * k))
            fn(c); surf.flush()
            arr = np.ndarray((H, W, 4), np.uint8, surf.get_data())
            if blur > 0.5:
                f = 4 if blur > 12 else 2
                ch = []                                                  # canal a canal: mantém o pré-multiplicado
                for j in (2, 1, 0, 3):
                    im = Image.fromarray(np.ascontiguousarray(arr[..., j])).resize((W // f, H // f), Image.BILINEAR)
                    ch.append(np.asarray(im.filter(ImageFilter.GaussianBlur(blur / f)).resize((W, H), Image.BILINEAR), np.float32) / 255)
                rgb, al = np.stack(ch[:3], -1), ch[3][..., None]
            else:
                rgb = arr[..., [2, 1, 0]].astype(np.float32) / 255; al = arr[..., 3:4].astype(np.float32) / 255
            a = a * (1 - al) + rgb                                       # cairo é pré-multiplicado
        a = aplica_papel(a, self.fino, self.mancha, i)
        a = rgb_split(a, st.get("glitch", 0.0))
        a = vhs(a, t, st.get("vhs", 0.0))
        self.legenda.desenhar(a, t, st.get("cap_y", 1250), st.get("legenda", 1.0))
        return np.clip(a * 255, 0, 255).astype(np.uint8)

    def folha(self, saida, passo=0.5):
        thumbs = []
        for t in np.arange(0, self.dur, passo):
            im = Image.fromarray(self.quadro(float(t), int(t * FPS))).resize((270, 480)); d = ImageDraw.Draw(im)
            d.rectangle([0, 0, 50, 16], fill=(0, 0, 0)); d.text((3, 2), f"{t:4.1f}", fill=(255, 255, 0)); thumbs.append(im)
        cols = 8; S = Image.new("RGB", (cols * 270, ((len(thumbs) + cols - 1) // cols) * 480))
        for i, im in enumerate(thumbs): S.paste(im, ((i % cols) * 270, (i // cols) * 480))
        S.save(saida, quality=85); print("folha:", saida)

    def video(self, saida, wav=None):
        try:
            import psutil; psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
        except Exception: pass
        cmd = [ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
        if wav: cmd += ["-i", wav, "-c:a", "aac", "-b:a", "192k", "-shortest"]
        cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-threads", "4", saida]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE); nf = int(self.dur * FPS)
        for i in range(nf):
            p.stdin.write(self.quadro(i / FPS, i).tobytes())
            if i % 60 == 0: print(f"{i}/{nf}", flush=True)
        p.stdin.close(); p.wait(); print("ok:", saida)

"""Motor do estilo "cosmico" (diálogo cósmico, uma palavra por vez). Regras em ../STYLE.md.

Só depende de pycairo, Pillow, numpy, PyAV (áudio) e ffmpeg. Não altere o motor para um vídeo específico:
cada vídeo é um script que define `desenhar(ctx, gl, t, st)` e `plano(t)` e chama `Render`.

Coordenadas: o "mundo" tem 1080 de largura e a altura que o vídeo quiser; a câmera de cada quadro é
(cx, cy, escala) = ponto do mundo no centro da tela e zoom. Brilho = camada `gl` em 1/4 da resolução, com a
mesma transformação, desfocada e somada em "screen" (luz vai atrás do que a cobre: ver memória do Arthur).
"""
import os, re, sys, json, math, shutil, subprocess, wave
import numpy as np, cairo
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))                 # Bibli-Assets-ClGr
FONT = os.path.join(REPO, "styles", "pop-explica", "engine", "fonts", "Rubik-VF.ttf")
W, H, FPS = 1080, 1920, 30


def ffmpeg():
    exe = shutil.which("ffmpeg")
    if exe: return exe
    local = os.path.join(REPO, "..", "ferramentas", "bin", "ffmpeg.exe")
    if os.path.exists(local): return os.path.abspath(local)
    raise SystemExit("ffmpeg não encontrado")


# ================================================================================================ util
def ease(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)

def lerp(a, b, x): return a + (b - a) * x

def hex2(c, a=1.0):
    c = c.lstrip("#"); return (int(c[0:2], 16) / 255, int(c[2:4], 16) / 255, int(c[4:6], 16) / 255, a)

def src(c, x):
    """Aceita cor (tupla rgba) ou gradiente."""
    if isinstance(x, tuple): c.set_source_rgba(*x)
    else: c.set_source(x)

def elipse(c, x, y, rx, ry):
    c.save(); c.translate(x, y); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()

def rrect(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.close_path()

def radial(c, x, y, r, stops):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    for o, col in stops: g.add_color_stop_rgba(o, *col)
    return g

def linear(x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for o, col in stops: g.add_color_stop_rgba(o, *col)
    return g


# ================================================================================================ texturas
def ruido(h, w, oitavas=5, seed=0):
    r = np.random.default_rng(seed); acc = np.zeros((h, w), np.float32); amp = 1.0; tot = 0
    for o in range(oitavas):
        s = 2 ** (o + 2)
        small = r.random((max(2, int(s * h / w)), s)).astype(np.float32)
        im = Image.fromarray((small * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        acc += amp * np.asarray(im, np.float32) / 255; tot += amp; amp *= 0.55
    acc /= tot
    return (acc - acc.min()) / (acc.max() - acc.min() + 1e-6)

def _screen(img, lay): img[:] = 1 - (1 - img) * (1 - lay)

def estrelas(img, n, rmin, rmax, seed, cor=(1, 1, 1)):
    r = np.random.default_rng(seed); h, w, _ = img.shape
    yy, xx = np.mgrid[-6:7, -6:7]
    for _ in range(n):
        x, y = r.integers(6, w - 7), r.integers(6, h - 7); rad = r.uniform(rmin, rmax); b = r.uniform(0.4, 1.0)
        k = np.exp(-(xx ** 2 + yy ** 2) / (2 * rad ** 2))[..., None] * b
        img[y - 6:y + 7, x - 6:x + 7] = 1 - (1 - img[y - 6:y + 7, x - 6:x + 7]) * (1 - k * np.array(cor))

def galaxia_espiral(img, cx, cy, raio, ang, seed, cor=(1.0, 0.85, 0.7)):
    r = np.random.default_rng(seed); h, w, _ = img.shape
    lay = np.zeros((h, w), np.float32)
    for braco in range(2):
        th = r.uniform(0, 0.6, 1500) ** 0.8 * 4.0
        rr = raio * th / 4.0
        a = th + braco * math.pi + ang + r.normal(0, 0.25, th.size)
        x = (cx + rr * np.cos(a)).astype(int); y = (cy + rr * np.sin(a) * 0.45).astype(int)
        ok = (x >= 0) & (x < w) & (y >= 0) & (y < h); np.add.at(lay, (y[ok], x[ok]), 0.5)
    im = Image.fromarray(np.clip(lay * 255, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.2))
    lay = np.asarray(im, np.float32) / 255
    yy, xx = np.mgrid[0:h, 0:w]
    core = np.exp(-((xx - cx) ** 2 + ((yy - cy) / 0.45) ** 2) / (2 * (raio * 0.08) ** 2))
    _screen(img, np.clip(lay * 1.6 + core, 0, 1)[..., None] * np.array(cor))

PALETAS = {
    # céu: topo, base, nebulosa 1, nebulosa 2
    "roxo":  ([0.05, 0.03, 0.15], [0.20, 0.09, 0.36], [0.55, 0.18, 0.62], [0.15, 0.25, 0.75]),
    "azul":  ([0.02, 0.04, 0.14], [0.06, 0.14, 0.34], [0.15, 0.30, 0.70], [0.45, 0.20, 0.65]),
    "verde": ([0.02, 0.08, 0.10], [0.05, 0.22, 0.26], [0.10, 0.45, 0.45], [0.35, 0.25, 0.65]),
}

def ceu(paleta="roxo", w=1500, h=2700, seed=0):
    """Fundo: gradiente + nebulosa + estrelas + galáxias. Maior que a tela para a paralaxe."""
    top, bot, n1c, n2c = (np.array(v) for v in PALETAS[paleta])
    y = np.linspace(0, 1, h)[:, None, None]
    img = (top * (1 - y) + bot * y) * np.ones((h, w, 3))
    n1, n2 = ruido(h, w, 6, seed + 1), ruido(h, w, 6, seed + 2)
    img += (np.clip(n1 - 0.5, 0, 1) ** 1.5)[..., None] * n1c * 0.8
    img += (np.clip(n2 - 0.55, 0, 1) ** 1.5)[..., None] * n2c * 0.8
    img = np.clip(img, 0, 1)
    estrelas(img, 900, 0.5, 1.1, seed + 3); estrelas(img, 90, 1.2, 2.0, seed + 4, (1, 0.95, 0.85))
    galaxia_espiral(img, 260, 520, 170, 0.4, seed + 5); galaxia_espiral(img, 1250, 1900, 130, 2.0, seed + 6, (0.8, 0.85, 1.0))
    galaxia_espiral(img, 1180, 300, 90, 1.1, seed + 8, (1.0, 0.8, 0.95))
    return img

def textura_galaxia(w=1000, h=1700, seed=10):
    """Recheio dos seres cósmicos (vidro com galáxia dentro)."""
    n1, n2, n3 = ruido(h, w, 6, seed + 1), ruido(h, w, 6, seed + 2), ruido(h, w, 5, seed + 3)
    img = np.ones((h, w, 3)) * np.array([0.16, 0.10, 0.42])
    img += (n1 ** 2)[..., None] * np.array([0.45, 0.20, 0.65])
    img += (np.clip(n2 - 0.45, 0, 1) * 1.6)[..., None] * np.array([0.10, 0.30, 0.75])
    img += (np.clip(n3 - 0.6, 0, 1) * 2.0)[..., None] * np.array([0.70, 0.25, 0.55])
    img = np.clip(img, 0, 1)
    estrelas(img, 1400, 0.5, 1.2, seed + 4); estrelas(img, 120, 1.3, 2.2, seed + 5, (1, 0.95, 0.8))
    galaxia_espiral(img, 300, 1150, 160, 0.7, seed + 6); galaxia_espiral(img, 720, 450, 120, 2.5, seed + 7, (0.85, 0.9, 1.0))
    return img

def para_surface(rgb):
    """numpy RGB 0..1 -> (cairo.ImageSurface, buffer). Guarde o buffer junto (a surface não copia)."""
    h, w, _ = rgb.shape
    a = np.empty((h, w, 4), np.uint8)
    a[..., 0] = rgb[..., 2] * 255; a[..., 1] = rgb[..., 1] * 255; a[..., 2] = rgb[..., 0] * 255; a[..., 3] = 255
    return cairo.ImageSurface.create_for_data(memoryview(a), cairo.FORMAT_ARGB32, w, h), a


# ================================================================================================ ser cósmico
def vidro_galaxia(c, caminho, tex, t, alpha, luz=(-120, -420, 520), borda=(0.85, 0.78, 1.0)):
    """Preenche a forma `caminho(c)` (coordenadas locais) com galáxia que deriva devagar + volume + contorno.
    Chame uma vez com o ctx da cena; para o brilho do contorno use `contorno_brilho` na camada gl."""
    if alpha <= 0.01: return
    c.save(); caminho(c); c.clip()
    th, tw = tex[1].shape[:2]
    p = cairo.SurfacePattern(tex[0]); m = cairo.Matrix()
    m.translate(tw / 2 + 20 * math.sin(t * 0.3), th / 2 + 15 * t); p.set_matrix(m); p.set_extend(cairo.EXTEND_REFLECT)
    c.set_source(p); c.paint_with_alpha(0.92 * alpha)
    x0, y0, x1, y1 = c.clip_extents()
    src(c, radial(c, luz[0], luz[1], luz[2], [(0, (1, 1, 1, 0.10 * alpha)), (1, (0, 0, 0, 0))])); c.paint()
    src(c, linear(x0, 0, x1, 0, [(0, (0.05, 0.0, 0.15, 0.55 * alpha)), (0.3, (0, 0, 0, 0)),
                                 (0.7, (0, 0, 0, 0)), (1, (0.05, 0.0, 0.15, 0.55 * alpha))])); c.paint()
    c.restore()
    caminho(c); c.set_source_rgba(*borda, 0.75 * alpha); c.set_line_width(4); c.stroke()

def contorno_brilho(gl, caminho, alpha, borda=(0.85, 0.78, 1.0)):
    caminho(gl); gl.set_source_rgba(*borda, 0.9 * alpha); gl.set_line_width(10); gl.stroke()

def rosto_cosmico(c, x, y, esc=1.0, alpha=1.0, olhar=(0, 0), piscar=0.0, sorriso=1.0, boca_aberta=0.0, bochechas=True):
    """Rosto simples do ser cósmico: olhos grandes brancos com íris índigo, sobrancelhas e sorriso de luz.
    (x, y) = ponto entre os olhos. olhar = (-1..1, -1..1). sorriso -1..1 (negativo = triste)."""
    c.save(); c.translate(x, y); c.scale(esc, esc)
    ex = 135
    for s in (-1, 1):
        if bochechas:
            src(c, radial(c, s * 230, 140, 70, [(0, (1, 0.45, 0.75, 0.35 * alpha)), (1, (1, 0.45, 0.75, 0))]))
            c.arc(s * 230, 140, 70, 0, 6.283); c.fill()
        abre = max(0.06, 1 - piscar)
        c.save(); c.translate(s * ex, 0); c.scale(1, abre)
        elipse(c, 0, 0, 78, 92)
        src(c, radial(c, -15, -25, 110, [(0, (1, 1, 1, alpha)), (1, (0.82, 0.8, 0.95, alpha))])); c.fill_preserve()
        c.set_source_rgba(0.2, 0.12, 0.4, 0.5 * alpha); c.set_line_width(3); c.stroke()
        ix, iy = olhar[0] * 26, olhar[1] * 30
        c.arc(ix, iy, 46, 0, 6.283)
        src(c, radial(c, ix, iy, 46, [(0, hex2("#1b1450", alpha)), (0.7, hex2("#2c2380", alpha)), (1, hex2("#6c5ad6", alpha))])); c.fill()
        c.arc(ix + 14, iy - 16, 13, 0, 6.283); c.set_source_rgba(1, 1, 1, 0.95 * alpha); c.fill()
        c.arc(ix - 14, iy + 14, 6, 0, 6.283); c.set_source_rgba(1, 1, 1, 0.7 * alpha); c.fill()
        c.restore()
        c.move_to(s * (ex - 60), -130); c.curve_to(s * (ex - 20), -155, s * (ex + 30), -155, s * (ex + 60), -128)
        c.set_source_rgba(0.88, 0.85, 1, 0.85 * alpha); c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    if boca_aberta > 0.05:
        elipse(c, 0, 130, 50, 40 * boca_aberta); c.set_source_rgba(0.08, 0.03, 0.2, 0.9 * alpha); c.fill()
    else:
        c.move_to(-85, 125); c.curve_to(-40, 125 + 55 * sorriso, 40, 125 + 55 * sorriso, 85, 125)
        c.set_source_rgba(0.95, 0.92, 1, 0.9 * alpha); c.set_line_width(13); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    c.restore()


# ================================================================================================ protagonista
PROTAGONISTA = dict(pele="#ffd7b8", pele2="#eea47e", cabelo="#3a2216", cabelo2="#5a3622",
                    roupa="#3fd0b6", roupa2="#1d8a86", calca="#2b3570", calca2="#1b2150", emblema="relogio")

def protagonista(ctx, gl, t, x, y, esc, pose=None, cores=None):
    """Personagem chibi com volume (gradientes, luz de borda lavanda) e um emblema que brilha no peito.
    (x, y) = pés. Altura ~640 px com esc=1. pose: olhar (dx,dy -1..1), susto 0..1, curioso 0..1,
    luz 0..1 (emblema), bracos -1..1 (abre os braços). cores: sobrescreve PROTAGONISTA
    (emblema: "relogio" ou "orbe")."""
    p = dict(olhar=(0, -1), susto=0.0, curioso=0.0, luz=0.6, bracos=0.0); p.update(pose or {})
    k = dict(PROTAGONISTA); k.update(cores or {})
    PELE, PELE2, CAB, CAB2 = hex2(k["pele"]), hex2(k["pele2"]), hex2(k["cabelo"]), hex2(k["cabelo2"])
    R1, R2 = hex2(k["roupa"]), hex2(k["roupa2"])
    olh, susto, cur, luz = p["olhar"], p["susto"], p["curioso"], p["luz"]
    resp = math.sin(t * 2.2) * 4
    # brilho do emblema (camada gl)
    gl.save(); gl.translate(x, y); gl.scale(esc, esc)
    pul = 0.75 + 0.25 * math.sin(t * 5)
    cor_luz = (1, 0.85, 0.45) if k["emblema"] == "relogio" else (0.7, 0.85, 1)
    src(gl, radial(gl, 0, -250 + resp * 0.5, 150, [(0, (*cor_luz, luz * pul)), (1, (*cor_luz, 0))]))
    gl.arc(0, -250, 150, 0, 6.283); gl.fill(); gl.restore()

    c = ctx; c.save(); c.translate(x, y); c.scale(esc, esc)
    for s in (-1, 1):
        rrect(c, s * 48 - 30, -165, 60, 150, 26); src(c, linear(0, -165, 0, 0, [(0, hex2(k["calca"])), (1, hex2(k["calca2"]))])); c.fill()
        rrect(c, s * 52 - 42, -36, 84, 38, 18); c.set_source_rgb(0.97, 0.97, 1); c.fill()
        rrect(c, s * 52 - 42, -10, 84, 12, 6); c.set_source_rgb(0.75, 0.72, 0.9); c.fill()
    for s in (-1, 1):
        c.save(); c.translate(s * 118, -330 + resp); c.rotate(s * (0.12 + 0.25 * susto + 0.9 * p["bracos"]))
        rrect(c, -30, 0, 60, 175, 30); src(c, linear(-30, 0, 30, 0, [(0, R2), (1, R1)] if s > 0 else [(0, R1), (1, R2)])); c.fill()
        c.arc(0, 182, 30, 0, 6.283); src(c, radial(c, -8, 172, 40, [(0, PELE), (1, PELE2)])); c.fill()
        c.restore()
    c.save(); c.translate(0, resp)
    c.move_to(-112, -345); c.curve_to(-140, -250, -140, -180, -128, -140)
    c.line_to(128, -140); c.curve_to(140, -180, 140, -250, 112, -345); c.curve_to(60, -372, -60, -372, -112, -345); c.close_path()
    src(c, radial(c, -40, -320, 260, [(0, R1), (1, R2)])); c.fill()
    rrect(c, -128, -158, 256, 26, 12); src(c, R2); c.fill()
    c.move_to(-70, -150); c.line_to(-55, -215); c.line_to(55, -215); c.line_to(70, -150); c.close_path()
    c.set_source_rgba(0, 0, 0, 0.12); c.fill()
    elipse(c, 0, -352, 92, 30); src(c, R2); c.fill()
    if k["emblema"] == "relogio":
        c.move_to(0, -352); c.line_to(0, -282); src(c, hex2("#f2c14e")); c.set_line_width(4); c.stroke()
        c.arc(0, -250, 34, 0, 6.283); src(c, linear(0, -284, 0, -216, [(0, hex2("#ffe9a0")), (1, hex2("#c98a1e"))])); c.fill()
        c.arc(0, -250, 25, 0, 6.283); c.set_source_rgb(1, 0.98, 0.9); c.fill()
        ang = t * 2.0
        c.move_to(0, -250); c.line_to(16 * math.sin(ang), -250 - 16 * math.cos(ang)); c.set_source_rgb(0.3, 0.2, 0.1); c.set_line_width(3); c.stroke()
        c.move_to(0, -250); c.line_to(0, -265); c.stroke()
    else:
        c.arc(0, -250, 30, 0, 6.283); src(c, radial(c, -8, -258, 34, [(0, (1, 1, 1, 1)), (1, (0.55, 0.75, 1, 1))])); c.fill()
    c.restore()
    hy = -500 + resp * 1.2
    c.save(); c.translate(0, hy)
    for s in (-1, 1):
        elipse(c, s * 138, 15, 26, 34); src(c, PELE2); c.fill()
    c.arc(0, 0, 140, 0, 6.283); src(c, radial(c, -45, -50, 210, [(0, PELE), (1, PELE2)])); c.fill()
    c.arc(0, 0, 136, -2.4, -0.7); c.set_source_rgba(0.85, 0.78, 1, 0.55); c.set_line_width(7); c.stroke()
    c.move_to(-148, 10); c.curve_to(-170, -120, -90, -175, 0, -172)
    c.curve_to(110, -175, 175, -110, 148, 0)
    c.curve_to(130, -45, 110, -60, 95, -70); c.line_to(80, -45); c.line_to(55, -78); c.line_to(25, -52)
    c.line_to(-5, -85); c.line_to(-40, -55); c.line_to(-70, -82); c.line_to(-95, -50); c.curve_to(-120, -40, -135, -20, -148, 10)
    c.close_path(); src(c, radial(c, -40, -150, 220, [(0, CAB2), (1, CAB)])); c.fill()
    c.move_to(-10, -170); c.curve_to(-30, -230, 40, -240, 30, -200); c.curve_to(25, -185, 10, -185, 12, -200)
    src(c, CAB); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    for s in (-1, 1):
        src(c, radial(c, s * 82, 55, 34, [(0, (1, 0.45, 0.45, 0.35)), (1, (1, 0.45, 0.45, 0))]))
        c.arc(s * 82, 55, 34, 0, 6.283); c.fill()
    er = 1 + 0.18 * susto
    for s in (-1, 1):
        c.save(); c.translate(s * 52, 0); c.scale(er, er)
        elipse(c, 0, 0, 38, 46); c.set_source_rgb(1, 1, 1); c.fill_preserve()
        c.set_source_rgba(0.25, 0.12, 0.08, 0.6); c.set_line_width(2.5); c.stroke()
        ir = 25 * (1 - 0.3 * susto)
        ix, iy = olh[0] * 10, olh[1] * 16
        c.arc(ix, iy, ir, 0, 6.283); src(c, radial(c, ix, iy, ir, [(0, hex2("#1d0f08")), (0.55, hex2("#3d2010")), (1, hex2("#8a5426"))])); c.fill()
        c.arc(ix + 8, iy - 9, 8, 0, 6.283); c.set_source_rgb(1, 1, 1); c.fill()
        c.arc(ix - 7, iy + 8, 3.5, 0, 6.283); c.fill()
        c.restore()
        lev = 18 * susto + 10 * cur * (1 if s > 0 else 0)
        c.move_to(s * 28, -62 - lev); c.curve_to(s * 45, -72 - lev, s * 65, -72 - lev, s * 80, -60 - lev)
        src(c, CAB); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    if susto > 0.3:
        elipse(c, 0, 82, 16 * susto + 6, 22 * susto + 6); src(c, hex2("#7a2430")); c.fill()
    else:
        c.move_to(-14, 80); c.curve_to(-5, 86 - 8 * cur, 5, 86 - 8 * cur, 14, 78 + 4 * cur)
        src(c, hex2("#7a3a30")); c.set_line_width(5); c.stroke()
    c.restore(); c.restore()


def cone_de_luz(ctx, gl, x, y, forca, topo=-600, larg_chao=300):
    """Holofote do alto até o chão em (x, y) + disco de luz no chão."""
    if forca <= 0.01: return
    ctx.move_to(x - 70, topo); ctx.line_to(x + 70, topo); ctx.line_to(x + larg_chao, y); ctx.line_to(x - larg_chao, y); ctx.close_path()
    src(ctx, linear(0, topo, 0, y, [(0, (0.85, 0.8, 1, 0.0)), (0.6, (0.85, 0.8, 1, 0.10 * forca)), (1, (0.9, 0.85, 1, 0.22 * forca))])); ctx.fill()
    elipse(ctx, x, y, larg_chao, 60); src(ctx, radial(ctx, x, y, larg_chao, [(0, (0.95, 0.9, 1, 0.45 * forca)), (1, (0.7, 0.6, 1, 0))])); ctx.fill()
    elipse(gl, x, y, larg_chao - 40, 50); gl.set_source_rgba(0.8, 0.7, 1, 0.6 * forca); gl.fill()


# ================================================================================================ tempos de palavra
def _palavras(texto): return [w for w in re.sub(r"\[[^\]]*\]", "", texto).split() if w.strip()]

def falas_simuladas(falas, inicio=0.12, gap=0.38, pps=2.7):
    """Protótipo sem voz: tempos inventados (pps palavras/s, palavra longa dura mais, pausa em . , ? !).
    falas = [texto, ...]. Devolve (linhas, duração) no mesmo formato de falas_de_align."""
    linhas, t = [], inicio
    for n, txt in enumerate(falas, 1):
        ws, cur = [], 0.0
        for w in _palavras(txt):
            d = (0.16 + 0.055 * len(w.strip(".,?!…"))) * 2.7 / pps
            ws.append(dict(w=w, s=t + cur, e=t + cur + d)); cur += d
            if w[-1] in ".?!…": cur += 0.35
            elif w[-1] == ",": cur += 0.15
        linhas.append(dict(n=n, start=t, words=ws, audio=None))
        t = ws[-1]["e"] + gap
    return linhas, t - gap + 1.1

def falas_de_align(pasta, n_falas, inicio=0.12, gap=0.38):
    """Vídeo com voz: uma NN.mp3 + NN.json (tools/align.py do pop-explica) por fala."""
    linhas, t = [], inicio
    for n in range(1, n_falas + 1):
        ws = json.load(open(os.path.join(pasta, f"{n:02d}.json"), encoding="utf-8"))
        linhas.append(dict(n=n, start=t, words=[dict(w=w["w"], s=t + w["s"], e=t + w["e"]) for w in ws],
                           audio=os.path.join(pasta, f"{n:02d}.mp3")))
        t = t + ws[-1]["e"] + gap
    return linhas, t - gap + 1.1


# ================================================================================================ legenda
FUNCIONAIS = {"é", "a", "o", "as", "os", "que", "pra", "por", "eu", "e", "de", "do", "da", "um", "uma",
              "você", "seu", "sua", "meu", "minha", "no", "na", "em"}

class Legenda:
    """Uma palavra por vez: caixa alta, Rubik 900, creme com brilho amarelo, aberração vermelho/ciano,
    sombra escura; palavras funcionais a 72%. Fica na tela até a próxima palavra (sempre há uma)."""
    def __init__(self, words, dur, y=660, larg_max=900, tam=190):
        self.words, self.dur, self.y, self.larg, self.tam, self.cache = words, dur, y, larg_max, tam, {}

    def img(self, w):
        if w in self.cache: return self.cache[w]
        txt = w.strip(".,?!…").upper(); size = self.tam
        while True:
            f = ImageFont.truetype(FONT, size); f.set_variation_by_axes([900])
            bb = f.getbbox(txt)
            if bb[2] - bb[0] <= self.larg or size < 80: break
            size -= 8
        pad = 60; tw, th = bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad
        m = Image.new("L", (tw, th), 0); ImageDraw.Draw(m).text((pad - bb[0], pad - bb[1]), txt, font=f, fill=255)
        out = np.zeros((th, tw, 4), np.float32)
        def over(rgb, a):
            out[..., :3] = out[..., :3] * (1 - a[..., None]) + np.asarray(rgb) * a[..., None]
            out[..., 3] = out[..., 3] + a * (1 - out[..., 3])
        base = np.asarray(m, np.float32) / 255
        over((0.05, 0.02, 0.12), np.asarray(m.filter(ImageFilter.GaussianBlur(10)), np.float32) / 255 * 0.55)
        over((1.0, 0.92, 0.55), np.asarray(m.filter(ImageFilter.GaussianBlur(18)), np.float32) / 255 * 0.45)
        over((1.0, 0.35, 0.45), np.roll(base, -4, axis=1) * 0.55)
        over((0.35, 0.95, 1.0), np.roll(base, 4, axis=1) * 0.55)
        g = np.linspace(0, 1, th)[:, None]
        cor = np.concatenate([np.full_like(g, 0.99), 0.97 - 0.05 * g, 0.82 - 0.12 * g], 1)[:, None, :]
        out[..., :3] = out[..., :3] * (1 - base[..., None]) + cor * base[..., None]
        out[..., 3] = out[..., 3] + base * (1 - out[..., 3])
        self.cache[w] = out
        return out

    def atual(self, t):
        for i, w in enumerate(self.words):
            nxt = self.words[i + 1]["s"] if i + 1 < len(self.words) else self.dur
            s0 = 0.0 if i == 0 else w["s"] - 0.03                      # primeira palavra já no quadro 0
            if s0 <= t < nxt - 0.03: return w, t - s0 + (0.2 if i == 0 else 0)
        return None, 0

    def desenhar(self, frame, t, alpha=1.0):
        w, dt = self.atual(t)
        if not w or alpha <= 0: return
        img = self.img(w["w"])
        pop = 1.0 + 0.14 * max(0, 1 - dt / 0.09)
        al = min(1.0, dt / 0.05) * alpha * (0.72 if w["w"].strip(".,?!…").lower() in FUNCIONAIS else 1.0)
        h, wd = img.shape[:2]
        if abs(pop - 1) > 1e-3:
            pim = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), "RGBA").resize((int(wd * pop), int(h * pop)), Image.BILINEAR)
            img = np.asarray(pim, np.float32) / 255; h, wd = img.shape[:2]
        x0, y0 = W // 2 - wd // 2, self.y - h // 2
        xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + wd), min(H, y0 + h)
        sub = img[ya - y0:yb - y0, xa - x0:xb - x0]
        a = sub[..., 3:4] * al
        frame[ya:yb, xa:xb] = frame[ya:yb, xa:xb] * (1 - a) + sub[..., :3] * a


# ================================================================================================ render
def zoom_blur(a, t, cortes, janela=0.14, forca_max=0.16):
    """Passagem entre planos: borrão de zoom radial + flash leve em volta de cada corte."""
    if not cortes: return a
    d = min(abs(t - c) for c in cortes)
    if d > janela: return a
    forca = (1 - d / janela) * forca_max
    im = Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8)); acc = np.zeros_like(a); n = 7
    for i in range(n):
        z = 1 + forca * i / (n - 1); w2, h2 = int(W * z), int(H * z)
        r = im.resize((w2, h2), Image.BILINEAR).crop(((w2 - W) // 2, (h2 - H) // 2, (w2 - W) // 2 + W, (h2 - H) // 2 + H))
        acc += np.asarray(r, np.float32) / 255
    out = acc / n
    return out + (1 - out) * max(0, 1 - d / 0.06) * 0.25

_yy, _xx = np.mgrid[0:H, 0:W]
VINHETA = (1 - 0.35 * np.clip((((_xx - W / 2) / (W * 0.75)) ** 2 + ((_yy - H / 2) / (H * 0.7)) ** 2), 0, 1))[..., None].astype(np.float32)
del _yy, _xx


class Render:
    """plano(t) -> dict com pelo menos cam=(cx, cy, escala); opcionais: escuro (0..1, multiplica o quadro),
    legenda (0..1, alpha da palavra), paleta (nome em PALETAS; troca de céu).
    desenhar(ctx, gl, t, st, rec): desenha o mundo nas duas camadas (já com a câmera aplicada);
    rec = recursos (ceu, tex...)."""
    def __init__(self, plano, desenhar, linhas, dur, cortes, paletas=("roxo",), tex_seed=10):
        self.plano, self.desenhar, self.linhas, self.dur, self.cortes = plano, desenhar, linhas, dur, cortes
        self.legenda = Legenda([w for l in linhas for w in l["words"]], dur)
        print("gerando céu e galáxia…", flush=True)
        self.ceus = {p: para_surface(ceu(p)) for p in paletas}
        self.rec = dict(tex=para_surface(textura_galaxia(seed=tex_seed)))
        r = np.random.default_rng(7)
        self.poeira = [(r.uniform(0, W), r.uniform(0, H), r.uniform(6, 22), r.uniform(0, 6.28), r.uniform(10, 30)) for _ in range(22)]

    def quadro(self, t):
        st = self.plano(t)
        cx, cy, s = st["cam"]
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
        gsurf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 4, H // 4); gl = cairo.Context(gsurf)
        ceu_s = self.ceus[st.get("paleta", next(iter(self.ceus)))][0]
        ctx.save(); sb = 1 + (s - 1) * 0.12                                   # céu: paralaxe 0,25 e deriva lenta
        ctx.translate(W / 2, H / 2); ctx.scale(sb, sb)
        ctx.translate(-(750 + (cx - 540) * 0.25), -(1350 + (cy - 960) * 0.25 + t * 6))
        ctx.set_source_surface(ceu_s, 0, 0); ctx.paint(); ctx.restore()
        for c, f in ((ctx, 1.0), (gl, 0.25)):
            c.save(); c.scale(f, f); c.translate(W / 2, H / 2); c.scale(s, s); c.translate(-cx, -cy)
        self.desenhar(ctx, gl, t, st, self.rec)
        ctx.restore(); gl.restore()
        for x, y, r, ph, v in self.poeira:                                   # poeira/bokeh em primeiro plano
            yy = (y - t * v) % H; xx = x + 12 * math.sin(t * 0.7 + ph)
            gl.arc(xx / 4, yy / 4, r / 4, 0, 6.283); gl.set_source_rgba(0.8, 0.75, 1, 0.25 + 0.15 * math.sin(t * 2 + ph)); gl.fill()
        surf.flush(); gsurf.flush()
        a = np.ndarray((H, W, 4), np.uint8, surf.get_data())[..., [2, 1, 0]].astype(np.float32) / 255
        g = np.ndarray((H // 4, W // 4, 4), np.uint8, gsurf.get_data())[..., [2, 1, 0]]
        gi = Image.fromarray(np.ascontiguousarray(g)).filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR)
        a = 1 - (1 - a) * (1 - np.clip(np.asarray(gi, np.float32) / 255 * 1.1, 0, 1))
        a *= 1 - st.get("escuro", 0.0)
        a *= VINHETA
        self.legenda.desenhar(a, t, st.get("legenda", 1.0))
        a = zoom_blur(a, t, self.cortes)
        return np.clip(a * 255, 0, 255).astype(np.uint8)

    def folha(self, saida, passo=0.5):
        thumbs = []
        for t in np.arange(0, self.dur, passo):
            im = Image.fromarray(self.quadro(float(t))).resize((270, 480)); d = ImageDraw.Draw(im)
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
            p.stdin.write(self.quadro(i / FPS).tobytes())
            if i % 60 == 0: print(f"{i}/{nf}", flush=True)
        p.stdin.close(); p.wait(); print("ok:", saida)


# ================================================================================================ áudio
SR = 48000
def carrega(path):
    import av
    c = av.open(path); rs = av.AudioResampler(format="flt", layout="stereo", rate=SR); out = []
    for fr in c.decode(audio=0):
        for r in rs.resample(fr): out.append(r.to_ndarray().reshape(-1, 2))
    c.close(); return np.concatenate(out).astype(np.float32)

def mix(saida, dur, linhas, leito=None, ganho_leito=0.22, sfx=()):
    """Leito musical constante (nunca silêncio) + falas + sfx [(arquivo, t, ganho, fade_s)]. Ganho final 0,95."""
    n = int(dur * SR); m = np.zeros((n, 2), np.float32)
    def put(x, t, g=1.0, fade=0.0):
        i = int(t * SR); x = x[: max(0, n - i)] * g
        if fade and len(x): k = min(int(fade * SR), len(x)); x[-k:] *= np.linspace(1, 0, k)[:, None]
        m[i:i + len(x)] += x
    if leito:
        b = carrega(leito)
        while len(b) < n: b = np.concatenate([b, b])
        b = b[:n] * ganho_leito; k1, k2 = int(0.4 * SR), int(0.8 * SR)
        b[:k1] *= np.linspace(0, 1, k1)[:, None]; b[-k2:] *= np.linspace(1, 0, k2)[:, None]; m += b
    for l in linhas:
        if l.get("audio"): put(carrega(l["audio"]), l["start"])
    for f, t, g, fade in sfx: put(carrega(f), max(0.0, t), g, fade)
    pk = float(np.abs(m).max()); m *= 0.95 / pk if pk > 0.95 else 1.0
    with wave.open(saida, "wb") as f:
        f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((m * 32767).astype(np.int16).tobytes())
    return pk

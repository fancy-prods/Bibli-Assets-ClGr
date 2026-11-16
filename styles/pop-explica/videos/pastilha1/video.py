# -*- coding: utf-8 -*-
"""Pastilha efervescente limpa máquina (genérica azul e branca, Polo Shop) — Pop Explica, raios em todas as cenas.

Narração: audio/copy-pastilha-1.mp3 (46,9 s), tempos do faster-whisper em transcricao_bruta.json.
Alegações na tela só do produto.md (a fala de oxigênio ativo/tubulação fica só no áudio; a tela diz o que a página diz).

    python video.py stills [t ...]   -> storyboard.jpg
    python video.py audio            -> mix.wav
    python video.py render [--com-musica]  -> out/pastilha1_sem_musica.mp4 (+ _cel, crf 23, para o celular)
    python video.py remux            -> troca só o áudio do MP4 já renderizado
Depende de ferramentas/video/popads_lote1/ (estilos.py, ilusao.py), fora do Git da biblioteca. Germes feios: germes.py.
"""
import sys, os, json, subprocess, wave
VDIR = os.path.dirname(os.path.abspath(__file__))
LOTE = os.path.abspath(os.path.join(VDIR, *[".."] * 5, "ferramentas", "video", "popads_lote1"))
sys.path.insert(0, LOTE)
from estilos import *                   # noqa: E402,F401  (popx + desenhos: washer, shirt, germ, lens, micro_slime...)
import ilusao as IL                     # noqa: E402  (load, SR, SFX, FFMPEG)
sys.path.insert(0, VDIR)
from germes import ugly, micro_slime_ugly   # noqa: E402  (germes feios, os 4 tipos misturados)

_BIN = os.path.join(ROOT, "ferramentas", "bin")
if _BIN not in os.environ.get("PATH", ""): os.environ["PATH"] = _BIN + os.pathsep + os.environ.get("PATH", "")
AST = os.path.join(VDIR, "assets"); CL = os.path.join(AST, "clips")
NARR = os.path.join(VDIR, "audio", "copy-pastilha-1.mp3")
MUSICA = "--com-musica" in sys.argv          # padrão sem música (o Arthur põe a trilha na edição)
if MUSICA: sys.argv.remove("--com-musica")

# ---------------------------------------------------------------- palavras
FIX = {"festas": "frestas", "mal": "mau", "reseca": "resseca"}
WORDS = []
for d in json.load(open(os.path.join(VDIR, "transcricao_bruta.json"), encoding="utf-8")):
    w = d["w"]; k = w.lower().strip(".,!?")
    if k in FIX: w = FIX[k] + w[len(w.rstrip(".,!?")):]
    WORDS.append({"w": w, "s": d["s"], "e": d["e"]})
HIGHLIGHT = {"máquina": "blue", "sujeira": "red", "amaciante": "pink", "sabão": "pink", "umidade": "blue",
             "tambor": "yellow", "enxerga": "yellow", "mau": "green", "cheiro": "green", "manchinhas": "orange",
             "escuras": "orange", "sanitária": "red", "resseca": "red", "pastilha": "blue", "espuma": "blue",
             "gordura": "orange", "sozinha": "green", "limpa": "green", "frontal": "blue", "tampa": "blue",
             "meses": "green", "link": "yellow", "canto": "yellow"}
for w in WORDS:
    c = HIGHLIGHT.get(w["w"].strip(".,!?;:").lower())
    if c: w["c"] = c
WORDS[0]["s"] = -0.3                       # "ISSO" já inteiro no quadro 0 (hook)
cap = Captions(WORDS, y=300)


def T(word, n=1):
    hits = [w["s"] for w in WORDS if w["w"].strip(".,!?;:").lower() == word.lower()]
    if len(hits) < n: raise KeyError(f"'{word}' ({n}) não está na narração")
    return hits[n - 1]


DUR = WORDS[-1]["e"] + 0.9

# ---------------------------------------------------------------- vídeo real (só trechos com a pastilha azul e branca ou máquina sem marca)
C_IN = Clip(os.path.join(CL, "03_ml_kit12_caixa_e_pastilha_no_tambor.mp4"), w=560, h=760, start=4.6)   # tira a pastilha azul do plástico sobre o cesto
C_FOAM = Clip(os.path.join(CL, "06_ml_pastilha_tambor_topload.mp4"), w=360, h=480, start=4.0)          # água com espuma no cesto
C_FRONT = Clip(os.path.join(CL, "05_ml_pastilha_tambor_frontal.mp4"), w=390, h=520, start=9.0)         # tambor frontal girando
C_TOP = Clip(os.path.join(CL, "06_ml_pastilha_tambor_topload.mp4"), w=390, h=520, start=8.3)           # cesto top-load limpo
C_HAND = Clip(os.path.join(CL, "07_ml_pastilhas_closeup_maos.mp4"), w=360, h=480, start=8.8)           # a pastilha azul e branca na mão

# ---------------------------------------------------------------- foto do anúncio em cartão (não recorta: fundo claro come a lateral branca)
_ph = {}


def photo(name):
    if name not in _ph:
        im = Image.open(os.path.join(AST, name)).convert("RGBA"); _ph[name] = (pil_to_surface(im), im.width, im.height)
    return _ph[name]


def photo_card(ctx, t, t0, name, cx, cy, w, tilt=-3.0, border=14, radius=30, label=None):
    s = pop(t, t0, 0.32)
    if s <= 0.01: return
    surf, iw, ih = photo(name); k = w / iw; h = ih * k
    fy = 10 * math.sin((t - t0) * 2.1); rot = tilt + 1.2 * math.sin((t - t0) * 1.5)
    glow(ctx, cx, cy, w * 0.75, 0.35 * s)
    ctx.save(); ctx.translate(cx, cy + fy); ctx.rotate(math.radians(rot)); ctx.scale(s, s)
    W2, H2 = w + 2 * border, h + 2 * border
    soft_shadow(ctx, -W2 / 2, -H2 / 2, W2, H2, radius + border, a=0.3)
    rrect(ctx, -W2 / 2, -H2 / 2, W2, H2, radius + border); fill(ctx, "#ffffff"); ctx.fill()
    ctx.save(); rrect(ctx, -w / 2, -h / 2, w, h, radius); ctx.clip()
    ctx.translate(-w / 2, -h / 2); ctx.scale(k, k); ctx.set_source_surface(surf, 0, 0); ctx.paint(); ctx.restore()
    ctx.restore()
    if label: pill(ctx, t, t0 + 0.25, cx + w / 2 - 110, cy - h / 2 - 8, label, bg="#ffd23f", fg=INK)


# ---------------------------------------------------------------- desenhos novos
SLIME = "#b9dc3c"


def corte(ctx, t, cx, cy, s, slime_k=0.0, clean_k=0.0, bub_k=0.0, seed=0):
    """Corte lateral da lavadora: gabinete, tanque (cinza) e tambor furado girando; a gosma fica no vão entre os dois."""
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    rrect(ctx, -330, -410, 660, 820, 44); fs(ctx, "#f7f4ef", 10)
    ctx.save(); rrect(ctx, -325, -405, 650, 810, 40); ctx.clip()
    ctx.rectangle(-330, -410, 660, 96); fill(ctx, "#d5dde6"); ctx.fill(); ctx.restore()
    pen(ctx, 8); ctx.move_to(-330, -314); ctx.line_to(330, -314); ctx.stroke()
    circ(ctx, 240, -362, 26); fs(ctx, "#ffffff", 7)
    rrect(ctx, -270, -290, 540, 650, 70); fs(ctx, "#8d98a6", 10)          # tanque
    k = slime_k * (1 - clean_k)
    rrect(ctx, -250, -270, 500, 610, 58); fill(ctx, mix(hex2rgb("#6f7a88"), hex2rgb(SLIME), min(1, k * 1.2))); ctx.fill()
    if k > 0.02:                                                              # gosma escorrendo no vão
        ctx.save(); rrect(ctx, -250, -270, 500, 610, 58); ctx.clip()
        for i in range(9):
            x = -235 + i * 59; L = (40 + 30 * math.sin(i * 2.1)) * k + 8 * math.sin(t * 2 + i)
            ctx.move_to(x - 16, -270); ctx.line_to(x + 16, -270); ctx.line_to(x + 8, -270 + L)
            ctx.arc(x, -270 + L, 8, 0, math.pi); ctx.close_path(); fill(ctx, "#8fb52a"); ctx.fill()
        ctx.restore()
    for i, (gx, gy, r, kind) in enumerate(((-222, -150, 34, "mofo"), (222, -40, 30, "bastao"),
                                          (-222, 120, 32, "gosma"), (222, 220, 30, "espinho"))):
        rr = r * min(1, k * 1.6) if clean_k == 0 else r * (1 - 0.3 * clean_k)
        ugly(ctx, t, gx, gy - 260 * clean_k ** 2, rr, kind, seed + i, (0.5 if gx < 0 else -0.5, -0.6 * clean_k))
    rrect(ctx, -195, -230, 390, 540, 46); fs(ctx, "#e4ebf2", 10)            # tambor
    ctx.save(); rrect(ctx, -190, -225, 380, 530, 42); ctx.clip()
    off = (t * 70) % 64
    for gy in range(-260, 340, 64):
        for gx in range(-200, 220, 64):
            circ(ctx, gx + (32 if (gy // 64) % 2 else 0), gy + off, 10); fill(ctx, "#b4c2d0"); ctx.fill()
    g = cairo.LinearGradient(-190, 0, 190, 0); g.add_color_stop_rgba(0, 1, 1, 1, .35); g.add_color_stop_rgba(.5, 1, 1, 1, 0)
    g.add_color_stop_rgba(1, 0, .1, .2, .12); ctx.set_source(g); ctx.paint()
    if bub_k > 0:                                                             # espuma subindo
        for i in range(14):
            x = -170 + (i * 97) % 340 + 14 * math.sin(t * 1.6 + i); y = 300 - ((t * 140 + i * 83) % 560)
            circ(ctx, x, y, (16 + 9 * (i % 3)) * bub_k); fill(ctx, "#ffffff", 0.75); ctx.fill_preserve(); pen(ctx, 4, "#9fd4ee"); ctx.stroke()
    ctx.restore()
    rrect(ctx, -195, -230, 390, 540, 46); pen(ctx, 10); ctx.stroke()
    if bub_k > 0:                                                             # bolhas também no vão
        ctx.save(); rrect(ctx, -250, -270, 500, 610, 58); ctx.clip()
        for i in range(10):
            x = (-222 if i % 2 else 222) + 10 * math.sin(t * 3 + i); y = 330 - ((t * 190 + i * 61) % 620)
            circ(ctx, x, y, 13 * bub_k); fill(ctx, "#ffffff", 0.9); ctx.fill()
        ctx.restore()
    ctx.restore()


def bottle(ctx, t, cx, cy, s, col="#b77bff"):
    """Frasco de amaciante (sem marca)."""
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    rrect(ctx, -30, -150, 60, 40, 10); fs(ctx, "#ffffff", 8)
    ctx.move_to(-70, -110); ctx.curve_to(-90, -60, -90, 140, -70, 150); ctx.line_to(70, 150); ctx.curve_to(90, 140, 90, -60, 70, -110)
    ctx.close_path(); fs(ctx, col, 9)
    rrect(ctx, -52, -30, 104, 90, 16); fs(ctx, "#ffffff", 6)
    pen(ctx, 6, col)
    for yy in (0, 22, 40): ctx.move_to(-30, yy); ctx.line_to(30, yy)
    ctx.stroke(); ctx.restore()


def soap(ctx, t, cx, cy, s):
    """Barra de sabão com bolhas."""
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    rrect(ctx, -100, -55, 200, 110, 40); fs(ctx, "#ff9ac4", 9)
    rrect(ctx, -70, -32, 140, 30, 15); fill(ctx, "#ffffff", 0.45); ctx.fill()
    for i, (x, y, r) in enumerate(((-60, -80, 22), (10, -100, 30), (70, -75, 18))):
        circ(ctx, x, y + 6 * math.sin(t * 3 + i), r); fill(ctx, "#ffffff", 0.8); ctx.fill_preserve(); pen(ctx, 5, "#9fd4ee"); ctx.stroke()
    ctx.restore()


def droplet(ctx, t, cx, cy, s):
    ctx.save(); ctx.translate(cx, cy); ctx.scale(s, s)
    ctx.move_to(0, -120); ctx.curve_to(30, -60, 90, -10, 90, 40); ctx.arc(0, 40, 90, 0, math.pi); ctx.curve_to(-90, -10, -30, -60, 0, -120)
    ctx.close_path(); fs(ctx, "#6cc7f5", 9, "#1f5f8a")
    ctx.save(); ctx.translate(-40, 10); ctx.rotate(-0.5); ctx.scale(1, 2.2); circ(ctx, 0, 0, 10); fill(ctx, "#ffffff", 0.85); ctx.fill(); ctx.restore()
    ctx.restore()


def bleach(ctx, t, cx, cy, s, rot=0.0):
    """Galão genérico de água sanitária."""
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(math.radians(rot)); ctx.scale(s, s)
    rrect(ctx, -40, -230, 80, 50, 12); fs(ctx, "#2f6fe0", 8)
    ctx.move_to(-130, -150); ctx.line_to(-40, -190); ctx.line_to(40, -190); ctx.line_to(130, -150)
    ctx.line_to(140, 200); ctx.curve_to(140, 230, 120, 240, 100, 240); ctx.line_to(-100, 240); ctx.curve_to(-120, 240, -140, 230, -140, 200)
    ctx.close_path(); fs(ctx, "#ffffff", 10)
    ctx.move_to(70, -165); ctx.curve_to(150, -170, 150, -60, 120, -50); pen(ctx, 22); ctx.stroke()
    rrect(ctx, -105, -40, 210, 170, 18); fs(ctx, "#bfe3ff", 7)
    blit(ctx, text_sprite("ÁGUA", 36, "#1f5f8a", 900, stroke=0, shadow=False), 0, 10)
    blit(ctx, text_sprite("SANITÁRIA", 30, "#1f5f8a", 900, stroke=0, shadow=False), 0, 60)
    ctx.restore()


def gasket(ctx, t, cx, cy, r, crack_k):
    """Borracha da porta vista de frente; rachaduras crescem com crack_k."""
    circ(ctx, cx + 10, cy + 16, r + 40); ctx.set_source_rgba(0, 0, 0, .25); ctx.fill()
    circ(ctx, cx, cy, r + 40); fs(ctx, "#e9eef3", 10)
    circ(ctx, cx, cy, r); pen(ctx, 70, mix(hex2rgb("#5b636d"), hex2rgb("#a08c6a"), crack_k)); ctx.stroke()
    circ(ctx, cx, cy, r - 35); fs(ctx, "#bfeaf8", 8)
    circ(ctx, cx, cy, r + 35); pen(ctx, 8); ctx.stroke()
    if crack_k > 0:
        rnd = random.Random(4)
        for i in range(7):
            a = rnd.uniform(0, TAU); n = 4; L = crack_k
            x, y = cx + (r - 30) * math.cos(a), cy + (r - 30) * math.sin(a)
            ctx.move_to(x, y)
            for j in range(1, n + 1):
                rr = r - 30 + 60 * j / n * L; aa = a + rnd.uniform(-0.12, 0.12)
                ctx.line_to(cx + rr * math.cos(aa), cy + rr * math.sin(aa))
            pen(ctx, 6, "#2a2228"); ctx.stroke()


def spots(ctx, t, cx, cy, s, t0, n=6):
    """Manchinhas escuras na camiseta (mesma bob do shirt)."""
    ctx.save(); ctx.translate(cx, cy + 6 * math.sin(t * 3) * s); ctx.scale(s, s)
    for i, (x, y, r) in enumerate(((-80, 120, 20), (60, 160, 15), (-20, 190, 12), (100, 90, 11), (-110, 30, 10), (20, 110, 9))[:n]):
        k = pop(t, t0 + i * 0.12, 0.2)
        if k > 0.01: circ(ctx, x, y, r * k); fill(ctx, "#4a3b2a", 0.85); ctx.fill()
    ctx.restore()


def red_x(ctx, cx, cy, r, k):
    if k <= 0.01: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(k, k)
    for wd, col in ((46, INK), (30, "#ff3b3b")):
        pen(ctx, wd, col); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(-r, -r); ctx.line_to(r, r); ctx.move_to(r, -r); ctx.line_to(-r, r); ctx.stroke()
    ctx.restore()


# ---------------------------------------------------------------- cenas
def s_hook(ctx, t):
    z = 1.0 + 0.10 * ease_in_out(prog(t, 0.15, 3.4))                    # push-in contínuo
    ctx.save(); ctx.translate(540, 1100); ctx.scale(z, z); ctx.translate(-540, -1100)
    washer(ctx, t, 540, 1080, 1.3, face="shifty", look=(0.5 * math.sin(t * 2), 0.2))
    r = 270 * (1.25 - 0.25 * ease_out(prog(t, 0.0, 0.3)))                # lupa já na tela no quadro 0
    lens(ctx, t, 560, 1060, r, micro_slime_ugly)
    ctx.restore()
    tn = T("não")
    if t >= tn:
        sc = 0.5 * pop(t, tn, 0.3)
        shirt(ctx, t, 220, 1420, max(0.01, sc), "happy")
        red_x(ctx, 220, 1420, 110, pop(t, T("sujeira"), 0.25) * 0.9)


def s_corte(ctx, t):
    t_a, t_s, t_u, t_g = T("amaciante"), T("sabão"), T("umidade"), T("gruda")
    n = sum(t >= x for x in (t_a, t_s, t_u))
    sk = 0.12 * n + (1 - 0.36) * ease_in_out(prog(t, t_g, 0.8))
    e = back_out(prog(t, T("é", 2) if t > 0 else 0, 0.35), 1.2)
    corte(ctx, t, 540, 1150, 0.95 * max(0.01, e), sk)
    dst = ((540 - 210, 1050), (540 + 210, 1150), (540 - 210, 1300))
    for i, (t0, f, x) in enumerate(((t_a, bottle, 250), (t_s, soap, 540), (t_u, droplet, 830))):
        if t < t0: continue
        m = ease_in_out(prog(t, t_g + i * 0.08, 0.5))
        if m >= 1: continue
        px, py = x + (dst[i][0] - x) * m, 620 + (dst[i][1] - 620) * m - 120 * math.sin(m * math.pi)
        f(ctx, t, px, py, 0.9 * pop(t, t0, 0.3) * (1 - 0.8 * m))
    ta = T("atrás")
    if t >= ta:
        a = pop(t, ta, 0.25)
        ctx.save(); ctx.translate(820, 980); ctx.scale(a, a); ctx.translate(-820, -980)
        arrow(ctx, 860, 900, 900, 980, 755, 1060, 12, "#ffffff")
        ctx.restore()
        pill(ctx, t, ta, 800, 840, "ATRÁS DO TAMBOR", bg="#ffd23f", fg=INK, size=40)
    if t >= T("enxerga"): pill(ctx, t, T("enxerga"), 540, 1150, "VOCÊ NÃO VÊ", bg="#ffffff", fg=INK, size=40)


def s_volta(ctx, t):
    t_q, t_v, t_m, t_ma = T("quando"), T("volta"), T("mau"), T("manchinhas")
    disg = t >= t_m
    sx, sy = shake(t, t_m, 12, 0.6)
    shirt(ctx, t, 540 + sx, 1010 + sy, 1.3, "nojo" if disg else "happy")
    if t < t_v + 0.8:                                                      # onda que bate na camada e volta
        p = prog(t, t_q + 0.2, 1.4); y0 = 1620 - 140 * ease_out(p)
        ctx.move_to(-20, 1930)
        for x in range(-20, 1101, 30): ctx.line_to(x, y0 + 26 * math.sin(x * 0.012 + t * 5))
        ctx.line_to(1100, 1930); ctx.close_path(); fill(ctx, mix(hex2rgb("#63b8ea"), hex2rgb(SLIME), ease_in_out(prog(t, T("bate"), 0.6)))); ctx.fill()
    rnd = random.Random(8)
    for i in range(7):                                                     # respingos de gosma na camiseta
        tx, ty = 540 + rnd.uniform(-170, 170) * 1.3, 1010 + rnd.uniform(-60, 260) * 1.3
        p = prog(t, t_v + i * 0.05, 0.45)
        if p <= 0: continue
        e = ease_out(p); x = tx + (1 - e) * rnd.uniform(-200, 200); y = ty + (1 - e) * 520 - 200 * math.sin(e * math.pi)
        circ(ctx, x, y, 18 + 6 * (i % 3)); fill(ctx, SLIME, 0.9); ctx.fill_preserve(); pen(ctx, 5, "#5f8f14"); ctx.stroke()
    if disg:
        stink(ctx, t, 540, 760, 4, 420, 260, pop(t, t_m, 0.3))
        for i in range(3): fly(ctx, t, 540 + (i - 1) * 260, 700 + 40 * i, 80, i)
    if t >= T("roupas"): pill(ctx, t, T("roupas"), 540, 1460, "ROUPA LAVADA", bg="#ffffff", fg=INK, size=40)
    spots(ctx, t, 540 + sx, 1010 + sy, 1.3, t_ma)


def s_sanit(ctx, t):
    t0 = T("mas"); tj, tr = T("jogar"), T("resseca")
    e = back_out(prog(t, t0 + 0.05, 0.3), 1.2)
    tilt = -38 * ease_in_out(prog(t, tj + 0.2, 0.4))
    bleach(ctx, t, 300 - 300 * (1 - e), 950, 0.95, tilt)
    if t >= tj + 0.5:                                                      # gotas caindo na borracha
        for i in range(6):
            p = ((t - tj - 0.5) * 1.6 + i / 6) % 1
            x = 470 + 160 * p; y = 830 + 260 * p ** 2
            circ(ctx, x, y, 10); fill(ctx, "#e8f6ff"); ctx.fill_preserve(); pen(ctx, 4, "#1f5f8a"); ctx.stroke()
    g = back_out(prog(t, t0 + 0.2, 0.3), 1.2)
    if g > 0.01:
        ctx.save(); ctx.translate(760, 1120); ctx.scale(g, g); ctx.translate(-760, -1120)
        gasket(ctx, t, 760, 1120, 190, ease_out(prog(t, tr, 0.9))); ctx.restore()
    if t >= tr: pill(ctx, t, tr, 540, 1440, "RESSECA AS PEÇAS", bg="#ffffff", fg="#c22", size=44)


def s_pastilha(ctx, t):
    t0 = T("em", 2); tp = T("pastilha")
    clip_card(ctx, t, t0 + 0.05, C_IN, 430, 930, border=14, radius=34, tilt=-3)
    photo_card(ctx, t, tp, "foto_pilha.jpg", 720, 1330, 470, 5)
    if t >= tp: sparkles(ctx, t, tp + 0.1, 720, 1330, (260, 180), 6, 4)
    if t >= T("cesto"): pill(ctx, t, T("cesto"), 300, 1500, "NO CESTO VAZIO", bg="#ffd23f", fg=INK, size=40)


def s_mecanismo(ctx, t):
    t0 = T("oxigênio") - 0.4
    te, tq, tl = T("espuma"), T("quebra"), T("limpa")
    ck = ease_in_out(prog(t, tq, (T("sozinha", 1) + 0.5) - tq))
    corte(ctx, t, 430, 1100, 0.78, 1.0, ck, ease_out(prog(t, t0 + 0.2, 0.8)), seed=3)
    photo_card(ctx, t, t0 + 0.1, "foto_pilha.jpg", 800, 620, 300, 4, border=10, radius=20)
    clip_card(ctx, t, te - 0.1, C_FOAM, 820, 1230, border=12, radius=28, tilt=4)
    if t >= tq: pill(ctx, t, tq, 430, 1500, "REMOVE RESÍDUOS", bg="#ffffff", fg=INK, size=40)
    if t >= tl + 0.3:
        sparkles(ctx, t, tl + 0.3, 430, 1100, (180, 260), 6, 7)


def s_limpa(ctx, t):
    t0 = T("pra", 2)
    e = back_out(prog(t, t0 + 0.05, 0.35), 1.2)
    glow(ctx, 540, 960, 420, 0.5 * e)
    shirt(ctx, t, 540, 960, 1.25 * max(0.01, e), "happy")
    if t >= T("cheiro", 2): sparkles(ctx, t, T("cheiro", 2), 540, 960, (300, 330), 9, 2)
    if t >= T("cheiro", 2): pill(ctx, t, T("cheiro", 2), 540, 600, "ELIMINA MAUS ODORES", bg="#ffffff", fg=INK, size=42, icon="check")
    photo_card(ctx, t, t0 + 0.2, "foto_mesa.jpg", 760, 1430, 420, 5, border=10, radius=22)


def s_tipos(ctx, t):
    t0 = T("serve"); tt = T("tampa"); tk = T("kit")
    clip_card(ctx, t, T("frontal") - 0.1, C_FRONT, 300, 860, border=12, radius=28, tilt=-4, label="FRONTAL")
    clip_card(ctx, t, tt - 0.1, C_TOP, 780, 900, border=12, radius=28, tilt=4, label="TAMPA EM CIMA")
    if t >= tk: pill(ctx, t, tk, 540, 1300, "1 PASTILHA POR MÊS", bg="#ffffff", fg=INK, size=44)
    if t >= T("meses"): pill(ctx, t, T("meses"), 540, 1420, "KIT COM 12 = 12 MESES", bg="#ffd23f", fg=INK, size=44, icon="check")


def s_cta(ctx, t):
    t0 = T("preço") - 0.1; tl = T("link")
    photo_card(ctx, t, t0, "foto_pilha.jpg", 540, 880, 680, -3)
    sparkles(ctx, t, t0 + 0.15, 540, 880, (360, 300), 7, 9)
    clip_card(ctx, t, T("esgotado") - 0.1, C_HAND, 860, 1180, border=10, radius=24, tilt=6)
    cta(ctx, t, tl - 0.1, 540, 1440, "LINK AQUI NO CANTO")


SCENES = [(0.0, "teal", s_hook), (T("é", 2) - 0.08, "blue", s_corte), (T("quando") - 0.08, "orange", s_volta),
          (T("mas") - 0.08, "red", s_sanit), (T("em", 2) - 0.08, "blue", s_pastilha),
          (T("oxigênio") - 0.25, "teal", s_mecanismo), (T("voltar") - 0.45, "green", s_limpa),
          (T("serve") - 0.08, "purple", s_tipos), (T("preço") - 0.2, "blue", s_cta)]
TL = [{"t": s, "theme": th, "draw": f} for s, th, f in SCENES]


def frame(ctx, t):
    i = max(j for j, (s, _, _) in enumerate(SCENES) if s <= t); s0 = SCENES[i][0]
    z = 1 + 0.06 * (1 - ease_out(prog(t, s0, 0.22))) if i > 0 else 1
    ctx.save(); ctx.translate(540, 960); ctx.scale(z, z); ctx.translate(-540, -960)
    timeline(ctx, t, TL); ctx.restore()
    cap.draw(ctx, t)


# ---------------------------------------------------------------- som
SR, SFX = IL.SR, IL.SFX


def norm(a, peak=0.9): return a * (peak / max(1e-6, np.abs(a).max()))


def mix_audio():
    buf = np.zeros(int((DUR + 1) * SR), np.float32)

    def put(a, t, peak=0.0, g=1.0):
        i = int((t - peak) * SR)
        if i < 0: a, i = a[-i:], 0
        n = min(len(a), len(buf) - i); buf[i:i + n] += a[:n] * g

    def sfx(rel, t, peak=0.0, g=1.0): put(IL.load(os.path.join(SFX, rel)), t, peak, g)
    put(norm(IL.load(NARR)), 0.0)
    mus = IL.load(os.path.join(ROOT, "binarios", "audio", "trilhas", "capcut_marimba_documentary_travel.mp3"))
    mus = mus[int(3.17 * SR):int(3.17 * SR) + int(DUR * SR)]
    f = int(1.2 * SR); mus[-f:] *= np.linspace(1, 0, f)
    if MUSICA: put(mus, 0.0, 0, 0.16)
    sfx("01_impacts/Quick_Impact_01.wav", 0.02, 0.35, 0.8); sfx("Fast Woosh.mp3", 0.0, 0.0, 0.5)
    # "Pop Sound Effects.wav" tem 10 pops em sequência (um por segundo): usar um de cada vez, nunca o arquivo inteiro
    cart = IL.load(os.path.join(SFX, "08_cartoon_comedia", "CARTOON POP.mp3"))
    seq = IL.load(os.path.join(SFX, "08_cartoon_comedia", "Pop Sound Effects.wav"))
    pops = [(cart, 0.35)]
    for on in (0.183, 1.025, 1.972, 2.995, 3.943, 4.910, 5.751, 6.699, 7.722, 8.670):
        a = seq[int((on - 0.01) * SR):int((on + 0.35) * SR)].copy(); f = int(0.12 * SR); a[-f:] *= np.linspace(1, 0, f)
        pops.append((a * (0.9 / max(1e-6, np.abs(a).max())), 0.01))
    wh = ["Fast Woosh.mp3", "Whoosh 2.wav"]
    for j, (s0, _, _) in enumerate(SCENES[1:]): sfx(wh[j % 2], s0 - 0.05, 0, 0.3)
    for k, tt in enumerate([T("não"), T("amaciante"), T("sabão"), T("umidade"), T("atrás"), T("enxerga"), T("volta"),
                            T("roupas"), T("resseca"), T("cesto"), T("quebra"), T("frontal"), T("tampa"), T("kit"),
                            T("meses"), T("link")]):
        a, pk = pops[k % len(pops)]; put(a, tt, pk, 0.4)      # rodízio: um pop diferente por elemento
    sfx("01_impacts/Quick_Impact_01.wav", T("sujeira"), 0.35, 0.55)
    sfx("01_impacts/Quick_Impact_01.wav", T("pastilha"), 0.35, 0.7)
    sfx("01_impacts/Quick_Impact_01.wav", T("mau"), 0.35, 0.45)
    sfx("11_magia_energia/Time_Freeze_01.wav", T("cheiro", 2), 0, 0.3)
    buf = buf[:int(DUR * SR)]; buf *= 0.95 / max(1e-6, np.abs(buf).max())
    path = os.path.join(VDIR, "mix.wav")
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((buf * 32767).astype("<i2").tobytes())
    return path


def render():
    os.makedirs(os.path.join(VDIR, "out"), exist_ok=True)
    wav = mix_audio(); out = os.path.join(VDIR, "out", "pastilha1" + ("" if MUSICA else "_sem_musica") + ".mp4")
    low = getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0)
    p = subprocess.Popen([IL.FFMPEG, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-i", wav, "-threads", "4", "-c:v", "libx264", "-preset", "medium",
                          "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest",
                          "-movflags", "+faststart", out], stdin=subprocess.PIPE, creationflags=low)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    for i in range(int(DUR * FPS)):
        ctx = cairo.Context(surf); frame(ctx, i / FPS); surf.flush(); p.stdin.write(bytes(surf.get_data()))
    p.stdin.close(); p.wait()
    cel = out.replace(".mp4", "_cel.mp4")
    subprocess.run([IL.FFMPEG, "-y", "-loglevel", "error", "-i", out, "-c:v", "libx264", "-preset", "medium", "-crf", "23",
                    "-threads", "4", "-c:a", "copy", "-movflags", "+faststart", cel], check=True)
    return out


if __name__ == "__main__":
    try:
        import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    except Exception:
        pass
    mode = sys.argv[1] if len(sys.argv) > 1 else "stills"
    if mode == "stills":
        times = [float(x) for x in sys.argv[2:]] or sorted([0, 1.0, 2.6] + [s + 1.0 for s, _, _ in SCENES[1:]] +
                                                           [T("enxerga") + 0.3, T("mau") + 0.4, T("escuras") + 0.6, T("resseca") + 0.6,
                                                            T("cesto") + 0.3, T("limpa") + 0.6, T("meses") + 0.4, DUR - 0.3])
        print(storyboard(frame, DUR, os.path.join(VDIR, "storyboard.jpg"), times=times, cols=6, scale=0.25))
    elif mode == "audio": print(mix_audio())
    elif mode == "remux":       # troca só o áudio do MP4 já renderizado
        src = os.path.join(VDIR, "out", "_video.mp4")          # cópia dos quadros (o remux não pode ler e gravar o mesmo arquivo)
        import shutil; shutil.copy(os.path.join(VDIR, "out", "pastilha1_sem_musica.mp4"), src)
        wav = mix_audio(); suf = "" if MUSICA else "_sem_musica"
        for crf, tag in ((None, ""), (23, "_cel")):
            out = os.path.join(VDIR, "out", f"pastilha1{suf}{tag}.mp4")
            v = ["-c:v", "copy"] if crf is None else ["-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-threads", "4"]
            subprocess.run([IL.FFMPEG, "-y", "-loglevel", "error", "-i", src, "-i", wav, "-map", "0:v", "-map", "1:a", *v,
                            "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
            print(out)
    else: print(render())

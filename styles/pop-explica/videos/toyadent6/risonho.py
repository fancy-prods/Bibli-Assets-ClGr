"""Risonho (toyadent6): magrelo, cabeça comprida, boné virado, dentões amarelos. Personagem do vídeo, fora do motor.

    risonho(ctx, t, cx, cy, s, **E)      # (cx, cy) = centro da cabeça

Controles (0..1, misturáveis com `blend`):
  grin    sorrisão aberto com os dentões (1) -> boca fechada num sorrisinho (0)
  gasp    boca de susto (O alto), sobrepõe o grin
  pop     olhos arregalam (susto);  lid: pálpebra caída (cara de besta)
  laugh   olhos em "^" (rindo);  giggle: ombros e cabeça sacudindo
  look    (dx, dy) para onde olha;  brow / worry: sobrancelhas
  sweat, blush
  tilt    inclina a cabeça (rad);  lean: corpo inteiro inclina para trás (susto)
  teeth   cor dos dentes ("amarelo" | "roxo" | "#hex");  stain: manchas;  carie: buraquinho no dentão
  bottle  0 sem garrafa, 1 garrafa na mão ao lado do rosto;  bx, by, brot: ajuste da garrafa
  cap     pulo do boné (susto)
"""
import math, random
from popx import *
from fantoche import recipiente, BEBIDAS

SKIN, SKIN_DK, SKIN_SH = "#f2c6a0", "#d9a07a", "#e3a888"
HAIR, HAIR_DK = "#4a2c1a", "#2e1a0e"
CAP, CAP_DK = "#2f5fd0", "#1f3f94"
SHIRT, SHIRT_DK = "#9be15d", "#6db33a"
CORES = {"amarelo": "#f0d98c", "roxo": "#9b6fd6", "branco": "#fbf8ef"}
UVA = BEBIDAS["suco_uva"][1]

NEUTRAL = dict(grin=1.0, gasp=0, pop=0, lid=.55, laugh=0, giggle=0, look=(0, 0), brow=0, worry=0, sweat=0, blush=0,
               tilt=0, lean=0, teeth="amarelo", stain=.5, carie=0, bottle=0, bx=0, by=0, brot=0, cap=0, blink=0)


def lerp(a, b, k): return a + (b - a) * k


def blend(a, b, k):
    a = {**NEUTRAL, **a}; b = {**NEUTRAL, **b}; out = {}
    for key in NEUTRAL:
        va, vb = a[key], b[key]
        if isinstance(va, str) or isinstance(vb, str): out[key] = vb if k >= .5 else va
        elif isinstance(va, tuple): out[key] = tuple(lerp(x, y, k) for x, y in zip(va, vb))
        else: out[key] = lerp(va, vb, k)
    return out


def ink(ctx, w=11):
    ctx.set_line_width(w); fill(ctx, INK); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()


def head_path(ctx):
    """Cabeça comprida em ovo, queixo comprido."""
    ctx.move_to(0, -360)
    ctx.curve_to(150, -360, 215, -250, 212, -90); ctx.curve_to(210, 90, 175, 300, 0, 370)
    ctx.curve_to(-175, 300, -210, 90, -212, -90); ctx.curve_to(-215, -250, -150, -360, 0, -360); ctx.close_path()


# ---------------------------------------------------------------- corpo
def body(ctx, E, t):
    g = E["giggle"] * 9 * abs(math.sin(t * 22))           # ombros sacudindo
    ctx.save(); ctx.translate(0, -g)
    ctx.move_to(-340, 1500); ctx.line_to(-335, 900); ctx.curve_to(-330, 600, -210, 470, 0, 470); ctx.curve_to(210, 470, 330, 600, 335, 900)
    ctx.line_to(340, 1500)
    ctx.close_path(); fill(ctx, SHIRT); ctx.fill_preserve(); ink(ctx)
    ctx.move_to(-70, 478); ctx.curve_to(-40, 540, 40, 540, 70, 478); fill(ctx, SHIRT_DK); ctx.fill_preserve(); ink(ctx, 8)
    ctx.move_to(-150, 690); ctx.line_to(-150, 780); ink(ctx, 6)                 # dobra da camiseta
    ctx.restore()
    rrect(ctx, -60, 300, 120, 200, 40); fill(ctx, SKIN_DK); ctx.fill_preserve(); ink(ctx)    # pescoço fino e comprido
    ctx.move_to(-10, 380); ctx.curve_to(0, 400, 12, 400, 18, 384); ink(ctx, 6)                   # gogó


# ---------------------------------------------------------------- cabeça
def ears(ctx, E):
    for sgn in (-1, 1):
        ctx.save(); ctx.translate(sgn * 205, -20); ctx.rotate(sgn * (.15 + .12 * E["pop"])); ctx.scale(.55, 1)
        ctx.arc(sgn * 30, 0, 80, 0, 6.28); ctx.restore(); fill(ctx, SKIN); ctx.fill_preserve(); ink(ctx)
        ctx.save(); ctx.translate(sgn * 225, -20); ctx.scale(.35, .6); ctx.arc(0, 0, 60, 0, 6.28); ctx.restore()
        fill(ctx, SKIN_SH); ctx.fill()


def cap_back(ctx, E):
    """Aba do boné virado: aparece atrás, saindo por cima à esquerda."""
    ctx.save(); ctx.translate(0, -60 * E["cap"]); ctx.rotate(-.1 * E["cap"])
    ctx.move_to(-110, -330); ctx.curve_to(-200, -360, -330, -360, -380, -320); ctx.curve_to(-360, -290, -240, -280, -60, -290)
    ctx.close_path(); fill(ctx, CAP_DK); ctx.fill_preserve(); ink(ctx)
    ctx.restore()


def cap_front(ctx, E):
    ctx.save(); ctx.translate(0, -60 * E["cap"]); ctx.rotate(-.1 * E["cap"])
    def dome():
        ctx.move_to(-222, -170); ctx.curve_to(-235, -330, -130, -425, 0, -425)
        ctx.curve_to(130, -425, 235, -330, 222, -170); ctx.curve_to(120, -205, -120, -205, -222, -170); ctx.close_path()
    dome(); fill(ctx, CAP); ctx.fill_preserve(); ink(ctx)
    ctx.save(); dome(); ctx.clip()
    for x in (-95, 95):                                     # costuras
        ctx.move_to(x * .2, -425); ctx.curve_to(x * .8, -380, x * 1.2, -280, x * 1.25, -190); ctx.set_line_width(5); fill(ctx, CAP_DK); ctx.stroke()
    ctx.move_to(-70, -192); ctx.curve_to(-70, -260, 70, -260, 70, -192); fill(ctx, HAIR); ctx.fill()   # abertura do ajuste
    ctx.restore()
    ctx.move_to(-70, -192); ctx.curve_to(-70, -260, 70, -260, 70, -192); ink(ctx, 8)
    rrect(ctx, -46, -232, 92, 20, 8); fill(ctx, CAP_DK); ctx.fill_preserve(); ink(ctx, 5)          # fivela
    ctx.arc(0, -425, 16, 0, 6.28); fill(ctx, CAP_DK); ctx.fill_preserve(); ink(ctx, 6)              # botão
    ctx.restore()


def hair_tufts(ctx, E, t):
    for sgn in (-1, 1):                                     # tufos saindo do boné, do lado da orelha
        for i in range(3):
            y = -175 + i * 34; L = 40 + 14 * i + 30 * E["pop"]
            ctx.move_to(sgn * 200, y - 16); ctx.line_to(sgn * (214 + L), y + 6 + 4 * math.sin(t * 9 + i)); ctx.line_to(sgn * 200, y + 18)
            ctx.close_path(); fill(ctx, HAIR); ctx.fill_preserve(); ink(ctx, 6)


def face_shading(ctx, E):
    ctx.save(); head_path(ctx); ctx.clip()
    ctx.set_line_width(4); ctx.set_source_rgba(.5, .25, .12, .3)
    for i in range(-10, 12):                                # hachura do lado direito
        ctx.move_to(140 + i * 8, -230 + i * 42); ctx.line_to(230 + i * 8, -180 + i * 42); ctx.stroke()
    ctx.restore()
    for sgn in (-1, 1):
        if E["blush"] > .01:
            ctx.save(); ctx.translate(sgn * 135, 70); ctx.scale(1, .55); ctx.arc(0, 0, 58, 0, 6.28)
            ctx.set_source_rgba(.95, .25, .3, .45 * E["blush"]); ctx.fill(); ctx.restore()
        else:
            ctx.save(); ctx.translate(sgn * 140, 75); ctx.scale(1, .55); ctx.arc(0, 0, 44, 0, 6.28)
            ctx.set_source_rgba(.95, .45, .4, .22); ctx.fill(); ctx.restore()


def eyes(ctx, E, t):
    p = E["pop"]; lid = E["lid"] * (1 - p)
    for sgn in (-1, 1):
        ex, ey = sgn * lerp(74, 90, p), lerp(-95, -135, p)
        rx, ry = lerp(50, 82, p), lerp(56, 96, p)
        def eye():
            ctx.save(); ctx.translate(ex, ey); ctx.scale(rx / 100, ry / 100); ctx.arc(0, 0, 100, 0, 6.28); ctx.restore()
        if p > .5:
            k = (p - .5) / .5
            for a in (-1.0, -.45, .1):
                a = a if sgn > 0 else math.pi - a; r0 = max(rx, ry) + 18
                ctx.move_to(ex + r0 * math.cos(a), ey + r0 * math.sin(a))
                ctx.line_to(ex + (r0 + 40 * k) * math.cos(a), ey + (r0 + 40 * k) * math.sin(a)); ink(ctx, 8)
        closed = max(E["laugh"], E["blink"])
        if closed > .5:
            bend = -.6 if E["laugh"] >= E["blink"] else .45
            ctx.move_to(ex - rx, ey + ry * .15); ctx.curve_to(ex - rx * .4, ey + ry * bend, ex + rx * .4, ey + ry * bend, ex + rx, ey + ry * .15)
            ink(ctx, 10)
        else:
            eye(); fill(ctx, "#ffffff"); ctx.fill()
            ctx.save(); eye(); ctx.clip()
            lx, ly = E["look"]; pr = lerp(19, 13, p)
            px, py = ex + lx * rx * .5 + sgn * 6 * (1 - p), ey + 10 * (1 - p) + ly * ry * .45
            ctx.arc(px, py, pr, 0, 6.28); fill(ctx, "#2b1a12"); ctx.fill()
            ctx.arc(px + pr * .35, py - pr * .35, pr * .32, 0, 6.28); ctx.set_source_rgb(1, 1, 1); ctx.fill()
            if lid > .01:                                       # pálpebra caída: cara de besta
                yl = ey - ry + 2 * ry * lid * .55
                ctx.rectangle(ex - rx - 5, ey - ry - 5, 2 * rx + 10, yl - (ey - ry) + 5); fill(ctx, SKIN); ctx.fill()
                ctx.move_to(ex - rx, yl); ctx.curve_to(ex - rx * .3, yl + 7, ex + rx * .3, yl + 7, ex + rx, yl); ink(ctx, 8)
            ctx.restore()
            eye(); ink(ctx, 9)
        by = lerp(-170, -235, max(E["brow"], p)) - (6 if sgn > 0 else 0)
        inner = -24 * E["worry"]
        xo, xi = ex + sgn * 48, ex - sgn * 44
        ctx.move_to(xi, by + 8 + inner); ctx.curve_to(ex - sgn * 15, by - 14 + inner * .6, ex + sgn * 15, by - 14, xo, by + 4)
        ctx.set_line_width(13); fill(ctx, HAIR_DK); ctx.stroke()


def nose(ctx):
    ctx.move_to(-6, -60); ctx.curve_to(10, -10, 52, 40, 40, 62); ctx.curve_to(30, 80, -10, 78, -24, 64)
    fill(ctx, SKIN_SH); ctx.fill_preserve(); ink(ctx, 9)
    ctx.arc(12, 30, 9, 0, 6.28); ctx.set_source_rgba(1, 1, 1, .5); ctx.fill()


# ---------------------------------------------------------------- boca e dentões
# (meia-largura, y dos cantos, y do lábio de cima, y do fundo)
GRIN = (175, 115, 128, 300)
SMALL = (105, 150, 165, 185)
GASP = (78, 205, 128, 340)


def mouth_geom(E):
    m = tuple(lerp(a, b, E["grin"]) for a, b in zip(SMALL, GRIN))
    return tuple(lerp(a, b, E["gasp"]) for a, b in zip(m, GASP))


def dente(ctx, x, y, w, h, E, stain, carie=0.0):
    base = CORES.get(E["teeth"], E["teeth"])
    rrect(ctx, x - w / 2, y - 14, w, h + 14, min(14, w / 3)); fill(ctx, base); ctx.fill_preserve()
    ctx.set_line_width(5); fill(ctx, "#8a6a20"); ctx.stroke()
    a = stain * E["stain"]
    if a > .01:
        ctx.save(); ctx.translate(x, y + h * .65); ctx.scale(1, .45); ctx.arc(0, 0, w * .33, 0, 6.28); ctx.restore()
        ctx.set_source_rgba(.55, .36, .04, a); ctx.fill()
        ctx.move_to(x - w * .22, y + h * .2); ctx.line_to(x - w * .08, y + h * .5); ctx.set_line_width(3); ctx.set_source_rgba(.4, .25, 0, .7 * a); ctx.stroke()
    if carie > .01:
        ctx.save(); ctx.translate(x + w * .1, y + h * .45); ctx.scale(carie, carie * .85); ctx.arc(0, 0, w * .2, 0, 6.28); ctx.restore()
        fill(ctx, "#3a1d0c"); ctx.fill()
    rrect(ctx, x - w * .32, y + h * .1, w * .13, h * .4, 4); ctx.set_source_rgba(1, 1, 1, .55); ctx.fill()


def mouth(ctx, E):
    w, yc, yt, yb = mouth_geom(E)
    if E["grin"] < .15 and E["gasp"] < .15:                 # sorrisinho fechado, só os dentões aparecendo
        ctx.move_to(-w, yc - 10); ctx.curve_to(-w * .4, yc + 30, w * .4, yc + 30, w, yc - 10); ink(ctx, 11)
        for sgn in (-1, 1):
            dente(ctx, sgn * 27, yc + 24, 52, 58, E, .7, E["carie"] if sgn < 0 else 0)
        return
    def m():
        ctx.move_to(-w, yc); ctx.curve_to(-w * .45, yt, w * .45, yt, w, yc)
        ctx.curve_to(w * .9, yb, -w * .9, yb, -w, yc); ctx.close_path()
    m(); fill(ctx, "#5a1420"); ctx.fill()
    ctx.save(); m(); ctx.clip()
    ctx.save(); ctx.translate(0, yb - 45); ctx.scale(w / 110, .7); ctx.arc(0, 0, 70, 0, 6.28); ctx.restore()
    fill(ctx, "#e8606f"); ctx.fill()                        # língua
    top = lambda x: yc + .75 * (yt - yc) * (1 - (x / w) ** 2)
    for x in (-1, 1):                                       # dentes do lado, pequenos
        for j, xx in enumerate((80, 128)):
            px = x * xx * w / 175
            if abs(px) < w - 12: dente(ctx, px, top(px) + 4, (50 - 8 * j) * w / 175, 52 - 10 * j, E, .8)
    ctx.restore()
    m(); ink(ctx, 11)
    k = lerp(1, .85, E["gasp"])                             # os dois dentões passam do lábio (por cima da linha)
    for sgn in (-1, 1):
        dente(ctx, sgn * 33 * k, top(0) + 2, 64 * k, 96 * k, E, .9, E["carie"] if sgn < 0 else 0)


def sweat_drops(ctx, E, t):
    if E["sweat"] < .02: return
    for i, (sx, sy, r) in enumerate(((-270, -250, 1), (270, -220, .8), (250, -320, .6))):
        if i / 3 > E["sweat"]: continue
        fall = (t * .9 + i * .37) % 1.0
        ctx.save(); ctx.translate(sx, sy + 120 * fall); ctx.scale(r, r)
        ctx.move_to(0, -40); ctx.curve_to(18, -10, 26, 6, 0, 22); ctx.curve_to(-26, 6, -18, -10, 0, -40)
        fill(ctx, "#7fd0ff"); ctx.fill_preserve(); ink(ctx, 5); ctx.restore()


def garrafa(ctx, t, E):
    """Mão direita dele (à esquerda da tela) segurando a garrafa de uva em pé, ao lado do rosto."""
    k = E["bottle"]
    if k < .01: return
    gx, gy = -330 + E["bx"], 260 + E["by"]
    hx, hy = gx, gy + 60                                    # braço: ombro -> cotovelo -> mão
    sx_, sy_ = -235, 600; elx, ely = (sx_ + hx) / 2 - 70, max(sy_, hy) + 90
    for lw, col in ((96, INK), (78, SHIRT)):
        ctx.move_to(sx_, sy_); ctx.line_to(sx_ - 40, sy_ + 90); ctx.set_line_width(lw); fill(ctx, col)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    for lw, col in ((70, INK), (52, SKIN)):
        ctx.move_to(sx_ - 40, sy_ + 90); ctx.curve_to(elx, ely, hx - 20, hy + 80, hx, hy); ctx.set_line_width(lw); fill(ctx, col)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    for lw, col in ((96, INK), (78, SHIRT)):                # manga por cima do começo do braço
        ctx.move_to(sx_, sy_); ctx.line_to(sx_ - 40, sy_ + 90); ctx.set_line_width(lw); fill(ctx, col); ctx.stroke()
    ctx.save(); ctx.translate(gx, gy); ctx.rotate(E["brot"]); ctx.scale(1.25 * k, 1.25 * k)
    ctx.translate(0, -136); recipiente(ctx, "garrafa", UVA, None, t, level=.9); ctx.restore()
    ctx.save(); ctx.translate(gx, gy + 60); ctx.rotate(E["brot"])
    rrect(ctx, -62, -48, 124, 96, 40); fill(ctx, SKIN); ctx.fill_preserve(); ink(ctx, 9)     # mão
    for i in range(3):
        ctx.move_to(-40 + i * 32, -40); ctx.line_to(-40 + i * 32, -6); ink(ctx, 5)
    ctx.restore()


def risonho(ctx, t, cx, cy, s=1.0, **E):
    E = {**NEUTRAL, **E}
    g = E["giggle"] * 9 * abs(math.sin(t * 22)); bob = 5 * math.sin(t * 2.6)
    ctx.save(); ctx.translate(cx, cy + (bob - g) * s); ctx.scale(s, s)
    ctx.translate(0, 900); ctx.rotate(-E["lean"] * .18); ctx.translate(0, -900)      # inclina para trás pelo pé
    body(ctx, E, t)
    ctx.save(); ctx.translate(0, 330); ctx.rotate(E["tilt"]); ctx.translate(0, -330)
    cap_back(ctx, E); ears(ctx, E); head_path(ctx); fill(ctx, SKIN); ctx.fill_preserve(); ink(ctx)
    face_shading(ctx, E); hair_tufts(ctx, E, t); cap_front(ctx, E)
    mouth(ctx, E); eyes(ctx, E, t); nose(ctx); sweat_drops(ctx, E, t)
    ctx.restore()
    garrafa(ctx, t, E)
    ctx.restore()


if __name__ == "__main__":                                  # folha de expressões
    import os
    poses = [("rindo", dict(laugh=1, giggle=1, bottle=1)), ("olha a garrafa", dict(look=(-.8, .1), bottle=1, lid=.5)),
             ("sorrisão", dict(look=(0, 0), bottle=1, brow=.4)), ("SUSTO", dict(pop=1, gasp=1, cap=1, lean=1, bottle=1, brot=-.5, grin=1)),
             ("suando", dict(worry=1, sweat=1, grin=.6, look=(.6, -.3), bottle=1, brot=-.2)),
             ("sem graça", dict(grin=0, worry=.8, blush=1, look=(-.6, .4), sweat=.4)),
             ("manchado", dict(stain=1.6, worry=.6)), ("cárie", dict(stain=1.6, carie=1, worry=1, sweat=.6, grin=.4))]
    W, H = 1080, 1920; sc = .5
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, int(W * sc * 4), int(H * sc * 2)); ctx = cairo.Context(surf)
    for i, (nome, E) in enumerate(poses):
        ctx.save(); ctx.translate((i % 4) * W * sc, (i // 4) * H * sc); ctx.scale(sc, sc)
        ctx.rectangle(0, 0, W, H); fill(ctx, "#7b3fe4" if i % 2 == 0 else "#2f8fd0"); ctx.fill()
        risonho(ctx, 1.3, 560, 860, 1.0, **E)
        blit(ctx, text_sprite(nome, 70, "#ffffff"), 540, 120)
        ctx.restore()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "folha_risonho.png"); surf.write_to_png(out); print(out)

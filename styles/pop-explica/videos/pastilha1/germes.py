# -*- coding: utf-8 -*-
"""Germes "feios" para o fedor da máquina (substituem os germes fofinhos do estilos.germ).

ugly(ctx, t, x, y, r, kind, seed, look)   kind: mofo | bastao | gosma | espinho
    python germes.py   -> folha_germes.jpg (as 4 opções + todas juntas dentro da lupa)
"""
import os, sys
VDIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(VDIR, *[".."] * 5, "ferramentas", "video", "popads_lote1")))
from estilos import *          # noqa: E402,F401

PAL = {"mofo": ("#6b7d2a", "#33400c"), "bastao": ("#a6862a", "#4f3c0a"),
       "gosma": ("#8fae2e", "#3d5410"), "espinho": ("#6d3f5c", "#2c1424")}


def _blob(ctx, t, r, k, ph, wob=1.0, n=48):
    for i in range(n + 1):
        a = i / n * TAU
        rr = r * (1 + wob * (0.08 * math.sin(k * a + t * 2.2 + ph) + 0.05 * math.sin((k + 3) * a - t * 1.5)))
        (ctx.move_to if i == 0 else ctx.line_to)(rr * math.cos(a), rr * math.sin(a))
    ctx.close_path()


def _eye(ctx, x, y, e, look, lid=0.5, sclera="#f1e7a8", pupil=0.35, red=True, line="#1b1015"):
    circ(ctx, x, y, e); fill(ctx, sclera); ctx.fill_preserve(); pen(ctx, max(3, e * 0.16), line); ctx.stroke()
    if red:                                                     # olho injetado
        ctx.save(); circ(ctx, x, y, e * 0.95); ctx.clip()
        pen(ctx, max(1.5, e * 0.06), "#d2362e")
        for a in (0.3, 1.2, 2.4, 3.6, 5.0):
            ctx.move_to(x + e * math.cos(a), y + e * math.sin(a))
            ctx.line_to(x + e * 0.55 * math.cos(a + 0.3), y + e * 0.55 * math.sin(a + 0.2))
        ctx.stroke(); ctx.restore()
    circ(ctx, x + look[0] * e * 0.4, y + look[1] * e * 0.4, e * pupil); fill(ctx, "#140a0a"); ctx.fill()
    if lid > 0:                                                 # pálpebra pesada
        ctx.save(); circ(ctx, x, y, e * 1.02); ctx.clip()
        ctx.rectangle(x - e * 1.2, y - e * 1.2, e * 2.4, e * 2.4 * lid); ctx.restore()
        ctx.save(); circ(ctx, x, y, e * 1.02); ctx.clip(); ctx.rectangle(x - e * 1.2, y - e * 1.2, e * 2.4, e * 2.4 * lid)
        ctx.restore()


def _lid(ctx, x, y, e, lid, col, line, ang=0.0):
    """Pálpebra caída com a cor do corpo (lid 0..1 = quanto cobre de cima)."""
    if lid <= 0: return
    ctx.save(); circ(ctx, x, y, e * 1.04); ctx.clip()
    ctx.translate(x, y); ctx.rotate(ang)
    ctx.rectangle(-e * 1.3, -e * 1.3, e * 2.6, e * 2.6 * lid * 0.95); fill(ctx, col); ctx.fill()
    ctx.restore()
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    yy = -e + 2 * e * lid * 0.95 - 0.04 * e; dx = math.sqrt(max(0, e * e - yy * yy))
    ctx.move_to(-dx, yy); ctx.line_to(dx, yy); pen(ctx, max(3, e * 0.18), line); ctx.stroke(); ctx.restore()


def mofo(ctx, t, r, ph, look):
    col, ln = PAL["mofo"]
    _blob(ctx, t, r, 5, ph, 0.9)
    fill(ctx, col); ctx.fill_preserve(); pen(ctx, max(4, r * 0.08), ln); ctx.stroke()
    rnd = random.Random(int(ph * 100))
    pen(ctx, max(2.5, r * 0.035), ln)                            # pelos
    for i in range(46):
        a = i / 46 * TAU + rnd.uniform(-0.05, 0.05); L = r * rnd.uniform(0.1, 0.22)
        w = 0.08 * math.sin(t * 6 + i)
        ctx.move_to(r * 0.98 * math.cos(a), r * 0.98 * math.sin(a))
        ctx.line_to((r + L) * math.cos(a + w), (r + L) * math.sin(a + w))
    ctx.stroke()
    for x, y, rr in ((-0.5, 0.35, 0.12), (0.45, 0.5, 0.09), (0.55, -0.45, 0.07), (-0.2, 0.62, 0.06)):   # verrugas
        circ(ctx, x * r, y * r, rr * r); fill(ctx, "#4e5c1c"); ctx.fill()
        circ(ctx, x * r - rr * r * 0.3, y * r - rr * r * 0.3, rr * r * 0.3); fill(ctx, "#8c9c46"); ctx.fill()
    for dx in (-0.32, 0.32):
        _eye(ctx, dx * r, -0.15 * r, r * 0.22, look, 0, pupil=0.28)
        _lid(ctx, dx * r, -0.15 * r, r * 0.22, 0.45, col, ln, -0.25 if dx < 0 else 0.25)
    ctx.move_to(-0.42 * r, 0.32 * r)                             # boca torta com dentes tortos
    ctx.curve_to(-0.15 * r, 0.44 * r, 0.15 * r, 0.24 * r, 0.42 * r, 0.36 * r)
    ctx.line_to(0.36 * r, 0.42 * r); ctx.curve_to(0.1 * r, 0.5 * r, -0.2 * r, 0.56 * r, -0.4 * r, 0.4 * r); ctx.close_path()
    fill(ctx, "#2a1010"); ctx.fill_preserve(); pen(ctx, max(3, r * 0.05), ln); ctx.stroke()
    for x, w, h in ((-0.25, 0.1, 0.12), (0.02, 0.09, 0.09), (0.22, 0.08, 0.13)):
        rrect(ctx, x * r, 0.33 * r, w * r, h * r, r * 0.02); fill(ctx, "#e8d36a"); ctx.fill_preserve(); pen(ctx, 2, ln); ctx.stroke()
    d = (t * 0.7 + ph) % 1                                       # baba escorrendo
    ctx.move_to(-0.3 * r, 0.47 * r); ctx.line_to(-0.27 * r, (0.47 + 0.25 * d) * r)
    pen(ctx, max(3, r * 0.05), "#c9e27a"); ctx.stroke(); circ(ctx, -0.27 * r, (0.5 + 0.25 * d) * r, r * 0.04); fill(ctx, "#c9e27a"); ctx.fill()


def bastao(ctx, t, r, ph, look):
    col, ln = PAL["bastao"]
    w, h = r * 1.5, r * 0.85
    pen(ctx, max(3, r * 0.04), ln)                               # cílios ondulando
    for i in range(18):
        u = i / 18; x = -w + 2 * w * u; s = 1 if i % 2 else -1
        y0 = s * h * 0.95
        ctx.move_to(x, y0)
        for j in range(1, 6): ctx.line_to(x + 8 * math.sin(t * 8 + i + j), y0 + s * j * r * 0.06)
    ctx.stroke()
    rrect(ctx, -w, -h, 2 * w, 2 * h, h); fill(ctx, col); ctx.fill_preserve(); pen(ctx, max(4, r * 0.08), ln); ctx.stroke()
    for x, y in ((-0.9, -0.3), (-1.1, 0.3), (0.95, 0.35), (1.15, -0.2)):
        circ(ctx, x * r, y * r, r * 0.08); fill(ctx, "#7a6018"); ctx.fill()
    for dx in (-0.35, 0.35):                                     # olhos amarelos de fenda
        e = r * 0.2; x, y = dx * r, -0.18 * r
        circ(ctx, x, y, e); fill(ctx, "#ffe14a"); ctx.fill_preserve(); pen(ctx, max(3, e * 0.18), ln); ctx.stroke()
        ctx.save(); ctx.translate(x + look[0] * e * 0.35, y); ctx.scale(0.28, 1); circ(ctx, 0, 0, e * 0.85); ctx.restore()
        fill(ctx, "#140a0a"); ctx.fill()
    pen(ctx, max(6, r * 0.11), ln)                               # sobrancelhas em V (bravo)
    ctx.move_to(-0.62 * r, -0.5 * r); ctx.line_to(-0.12 * r, -0.33 * r); ctx.move_to(0.62 * r, -0.5 * r); ctx.line_to(0.12 * r, -0.33 * r)
    ctx.stroke()
    ctx.move_to(-0.5 * r, 0.2 * r); ctx.curve_to(-0.2 * r, 0.6 * r, 0.2 * r, 0.6 * r, 0.5 * r, 0.2 * r); ctx.close_path()   # sorriso maldoso
    fill(ctx, "#2a1010"); ctx.fill_preserve(); pen(ctx, max(3, r * 0.05), ln); ctx.stroke()
    ctx.move_to(-0.46 * r, 0.24 * r)
    for i in range(1, 9): ctx.line_to(-0.46 * r + i * 0.115 * r, (0.24 + (0.12 if i % 2 else 0)) * r + (0.04 * r if 2 < i < 7 else 0))
    ctx.line_to(0.46 * r, 0.24 * r); ctx.close_path(); fill(ctx, "#f4ead0"); ctx.fill()


def gosma(ctx, t, r, ph, look):
    col, ln = PAL["gosma"]
    ctx.move_to(-r, 0)                                           # corpo com gotas escorrendo embaixo
    ctx.curve_to(-r, -r * 1.1, r, -r * 1.1, r, 0)
    drips = ((0.7, 0.35), (0.3, 0.6), (-0.15, 0.45), (-0.6, 0.7))
    x_prev = r
    for i, (x, L) in enumerate(drips):
        L = L * (0.85 + 0.15 * math.sin(t * 2.5 + i + ph))
        ctx.curve_to(x_prev, r * 0.5, (x + 0.12) * r, r * 0.4, (x + 0.1) * r, r * (0.5 + L))
        ctx.arc(x * r, r * (0.5 + L), 0.1 * r, 0, math.pi)
        x_prev = (x - 0.1) * r
    ctx.curve_to(x_prev, r * 0.5, -r, r * 0.6, -r, 0); ctx.close_path()
    fill(ctx, col); ctx.fill_preserve(); pen(ctx, max(4, r * 0.08), ln); ctx.stroke()
    ctx.save(); ctx.translate(-0.45 * r, -0.55 * r); ctx.rotate(-0.6); ctx.scale(1, 0.45)
    circ(ctx, 0, 0, r * 0.2); ctx.set_source_rgba(1, 1, 1, 0.45); ctx.fill(); ctx.restore()
    for x, y, rr in ((0.6, -0.35, 0.1), (-0.65, 0.15, 0.08), (0.7, 0.2, 0.07)):   # pústulas
        circ(ctx, x * r, y * r, rr * r); fill(ctx, "#d6e05a"); ctx.fill_preserve(); pen(ctx, max(2, r * 0.03), "#5f7a14"); ctx.stroke()
    _eye(ctx, -0.3 * r, -0.3 * r, r * 0.27, (look[0] - 0.4, look[1]), 0, pupil=0.3)   # olhos desencontrados
    _eye(ctx, 0.32 * r, -0.22 * r, r * 0.14, (look[0] + 0.6, look[1] + 0.3), 0, pupil=0.4)
    ctx.save(); ctx.translate(0, 0.25 * r); ctx.scale(1, 0.75 + 0.15 * math.sin(t * 7 + ph))
    circ(ctx, 0, 0, r * 0.24); fill(ctx, "#2a1010"); ctx.fill_preserve(); pen(ctx, max(3, r * 0.05), ln); ctx.stroke(); ctx.restore()
    ctx.move_to(-0.1 * r, 0.32 * r); ctx.curve_to(-0.12 * r, 0.7 * r, 0.16 * r, 0.7 * r, 0.12 * r, 0.32 * r)   # língua pra fora
    fill(ctx, "#9b4a7a"); ctx.fill_preserve(); pen(ctx, max(3, r * 0.04), ln); ctx.stroke()


def espinho(ctx, t, r, ph, look):
    col, ln = PAL["espinho"]
    n = 12
    for i in range(n):                                           # espinhos com ponta
        a = i / n * TAU + 0.15 * math.sin(t * 1.5 + ph); L = r * (1.32 + 0.05 * math.sin(t * 4 + i))
        ctx.move_to(r * 0.85 * math.cos(a - 0.17), r * 0.85 * math.sin(a - 0.17))
        ctx.line_to(L * math.cos(a), L * math.sin(a)); ctx.line_to(r * 0.85 * math.cos(a + 0.17), r * 0.85 * math.sin(a + 0.17))
    ctx.close_path(); fill(ctx, "#4a2340"); ctx.fill_preserve(); pen(ctx, max(3, r * 0.05), ln); ctx.stroke()
    for i in range(n):
        a = i / n * TAU + 0.15 * math.sin(t * 1.5 + ph); L = r * (1.32 + 0.05 * math.sin(t * 4 + i))
        circ(ctx, L * math.cos(a), L * math.sin(a), r * 0.07); fill(ctx, "#c2405a"); ctx.fill()
    _blob(ctx, t, r, 4, ph, 0.5)
    fill(ctx, col); ctx.fill_preserve(); pen(ctx, max(4, r * 0.08), ln); ctx.stroke()
    for dx in (-0.3, 0.3):                                       # olhos vermelhos
        e = r * 0.18; x, y = dx * r, -0.12 * r
        circ(ctx, x, y, e); fill(ctx, "#ff4a3d"); ctx.fill_preserve(); pen(ctx, max(3, e * 0.2), ln); ctx.stroke()
        circ(ctx, x + look[0] * e * 0.4, y + look[1] * e * 0.4, e * 0.32); fill(ctx, "#140a0a"); ctx.fill()
    ctx.move_to(-0.55 * r, -0.38 * r); ctx.curve_to(-0.2 * r, -0.22 * r, 0.2 * r, -0.22 * r, 0.55 * r, -0.38 * r)  # monocelha
    pen(ctx, max(7, r * 0.13), ln); ctx.stroke()
    ctx.move_to(-0.48 * r, 0.22 * r); ctx.curve_to(-0.2 * r, 0.62 * r, 0.2 * r, 0.62 * r, 0.48 * r, 0.22 * r)
    ctx.curve_to(0.2 * r, 0.34 * r, -0.2 * r, 0.34 * r, -0.48 * r, 0.22 * r); ctx.close_path()
    fill(ctx, "#2a1010"); ctx.fill_preserve(); pen(ctx, max(3, r * 0.05), ln); ctx.stroke()
    for i in range(6):                                           # dentes pontudos
        x = -0.36 * r + i * 0.144 * r
        ctx.move_to(x - 0.06 * r, 0.29 * r); ctx.line_to(x + 0.06 * r, 0.29 * r); ctx.line_to(x, 0.42 * r); ctx.close_path()
    fill(ctx, "#f4ead0"); ctx.fill()


KINDS = {"mofo": mofo, "bastao": bastao, "gosma": gosma, "espinho": espinho}


def ugly(ctx, t, x, y, r, kind="mofo", seed=0, look=(0, 0), rot=0.0):
    if r <= 1: return
    ph = random.Random(seed).uniform(0, TAU)
    ctx.save(); ctx.translate(x, y + r * 0.06 * math.sin(t * 3 + ph)); ctx.rotate(rot + 0.06 * math.sin(t * 1.7 + ph))
    KINDS[kind](ctx, t, r, ph, look); ctx.restore()


def micro_slime_ugly(ctx, r, t, kinds=("mofo", "bastao", "gosma", "espinho")):
    """Igual ao micro_slime do estilos.py, com os germes feios."""
    ctx.scale(r / 400, r / 400)
    fill(ctx, "#a9e4f2"); ctx.paint()
    for gy in range(-420, 260, 105):
        for gx in range(-470, 471, 105):
            circ(ctx, gx + (52 if (gy // 105) % 2 else 0), gy, 21); fill(ctx, "#74b9cf"); ctx.fill()
    ctx.move_to(-460, 460)
    for x in range(-460, 461, 30): ctx.line_to(x, 30 + 38 * math.sin(x * 0.012 + t * 1.2) + 16 * math.sin(x * 0.031 - t * 2))
    ctx.line_to(460, 460); ctx.close_path(); fs(ctx, "#9fb83a", 11, "#4f6f10")
    for x, y, rr in ((-300, 230, 30), (-60, 300, 44), (230, 250, 26), (330, 330, 36), (-200, 350, 22)):
        circ(ctx, x, y, rr); fill(ctx, "#7f9a22"); ctx.fill()
    spots = ((-175, 60, 112, (0.4, 0.1)), (165, 110, 122, (-0.3, 0.0)), (-15, -175, 74, (0, 0.4)), (262, -135, 58, (-0.6, 0)),
             (-290, -150, 50, (0.5, 0.2)))
    for i, (x, y, rr, lk) in enumerate(spots):
        ugly(ctx, t, x, y, rr, kinds[i % len(kinds)], i + 1, lk)


if __name__ == "__main__":
    import numpy as np
    from PIL import Image, ImageDraw
    tiles = []
    names = [("mofo", "A · MOFO CABELUDO"), ("bastao", "B · BACTÉRIA BRAVA"), ("gosma", "C · GOSMA DERRETIDA"),
             ("espinho", "D · ESPINHENTO")]
    for t in (0.0, 0.6):
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
        background(ctx, "teal", t)
        for i, (k, lab) in enumerate(names):
            cx, cy = 280 + 520 * (i % 2), 300 + 500 * (i // 2)
            ugly(ctx, t, cx, cy, 170, k, i, (0.3, 0.2))
            blit(ctx, text_sprite(lab, 44), cx, cy + 245)
        lens(ctx, t, 520, 1600, 250, micro_slime_ugly)
        blit(ctx, text_sprite("TODOS JUNTOS NA LUPA", 40), 540, 1250)
        surf.flush(); a = np.ndarray((H, W, 4), np.uint8, surf.get_data())
        tiles.append(Image.fromarray(a[..., [2, 1, 0]].copy()).resize((540, 960)))
    out = Image.new("RGB", (1080, 960)); out.paste(tiles[0], (0, 0)); out.paste(tiles[1], (540, 0))
    out.save(os.path.join(VDIR, "folha_germes.jpg"), quality=90)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    background(ctx, "teal", 0.3)
    for i, (k, lab) in enumerate(names):
        cx, cy = 280 + 520 * (i % 2), 300 + 500 * (i // 2)
        ugly(ctx, 0.3, cx, cy, 170, k, i, (0.3, 0.2)); blit(ctx, text_sprite(lab, 44), cx, cy + 245)
    lens(ctx, 0.3, 520, 1600, 250, micro_slime_ugly); blit(ctx, text_sprite("TODOS JUNTOS NA LUPA", 40), 540, 1250)
    surf.flush(); a = np.ndarray((H, W, 4), np.uint8, surf.get_data())
    Image.fromarray(a[..., [2, 1, 0]].copy()).save(os.path.join(VDIR, "germes_opcoes.png"))
    print("ok")

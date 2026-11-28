"""Motor do estilo "cidade" (v0, aprovado 2026-11-27 com o nestacidade1): personagem, balão, céu, casario e acabamento.

Vetor chapado pastel com CONTORNO escuro em tudo (personagem e cenário), personagens de cabeça grande (chibi),
olhos grandes com íris colorida e brilho, uma sombra interna; vinheta, névoa clara e grão por cima.
Profundidade: as camadas do motor causo (blur + paralaxe por camada) continuam valendo.
Objetos e cenários prontos: cidade_objetos.py. Guia: ../STYLE.md.
"""
import os, sys, math
VDIR = os.path.dirname(os.path.abspath(__file__))
BIBLI = os.path.abspath(os.path.join(VDIR, "..", "..", ".."))          # raiz do Bibli-Assets-ClGr
sys.path.insert(0, os.path.join(BIBLI, "styles", "causo", "engine"))
from causo import (W, H, FPS, ease, ease_out, lerp, hex2, escurece, src, elipse, rrect, linear, radial,  # noqa: F401
                   aplica_papel, grao, rgb_split, Render)
import numpy as np, cairo
from PIL import Image, ImageDraw, ImageFont

INK = "#2b2238"
FONTE_LEG = os.path.join(BIBLI, "styles", "pop-explica", "engine", "fonts", "Rubik-VF.ttf")


def tinta(c, cor, w=9.0, ink=INK):
    """Preenche o caminho atual e contorna com a tinta escura (o traço do estilo)."""
    src(c, cor); c.fill_preserve(); src(c, ink); c.set_line_width(w); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()


def traco(c, w=9.0, cor=INK):
    src(c, cor); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()


# ================================================================================================ personagem
BASE = dict(pele="#f6c9a0", pele2="#e3a982", cabelo="#5a3a28", camisa="#e2574c", calca="#3f5f9e", sapato="#f2ede2",
            iris="#6b4a2f", cabelo_tipo="tufo", adulto=False, oculos=False, bigode=False, sardas=False)


def piscar(t, fase=0.0):
    """0 = aberto, 1 = fechado; pisca rápido a cada ~3,2 s."""
    x = (t + fase) % 3.2
    return max(0.0, 1 - abs(x - 3.05) / 0.07) if x > 2.98 else 0.0


def personagem(c, x, y, esc=1.0, t=0.0, cores=None, expr="neutro", olhar=(0, 0), bracos="baixo", fase=0.0):
    """Pés em (x, y). Criança ~880 px de altura com esc=1 (cabeça ~45%); adulto ~1050 px.
    expr: neutro | feliz | susto | preocupado | fala.  bracos: baixo | alto (mão direita levantada) | segura.
    Devolve a posição da mão direita (onde amarrar o barbante)."""
    k = dict(BASE); k.update(cores or {})
    ad = k["adulto"]; R = 165 if ad else 200; corpo = 1.45 if ad else 1.0
    bob = 5 * math.sin(t * 2.6 + fase)
    c.save(); c.translate(x, y); c.scale(esc, esc)
    # pernas
    perna = 190 * corpo
    for s in (-1, 1):
        rrect(c, s * 44 - 22, -perna - 10, 44, perna, 18); tinta(c, k["calca"], 8)
        elipse(c, s * 50, -8, 44, 22); tinta(c, k["sapato"], 8)
    c.translate(0, bob)
    top = -perna - 10 - 230 * corpo
    # braços (atrás do tronco)
    mao = {"baixo": [(-150, -perna + 10), (150, -perna + 10)], "alto": [(-150, -perna + 10), (175, top - 60)],
           "segura": [(-70, top + 140 * corpo), (70, top + 140 * corpo)]}[bracos]
    for s, m in zip((-1, 1), mao):
        ox, oy = s * 105, top + 50
        c.move_to(ox, oy); c.line_to(*m); src(c, INK); c.set_line_width(66); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        c.move_to(ox, oy); c.line_to(*m); src(c, k["pele"]); c.set_line_width(50); c.stroke()
        c.arc(m[0], m[1], 36, 0, 6.283); tinta(c, k["pele"], 8)
    # tronco (camisa arredondada) + mangas bufantes
    c.move_to(-112, top + 20); c.curve_to(-120, top - 10, 120, top - 10, 112, top + 20)
    c.line_to(118, -perna - 5); c.curve_to(60, -perna + 12, -60, -perna + 12, -118, -perna - 5); c.close_path()
    tinta(c, k["camisa"], 9)
    c.save(); c.move_to(-112, top + 20); c.curve_to(-120, top - 10, 120, top - 10, 112, top + 20)
    c.line_to(118, -perna - 5); c.curve_to(60, -perna + 12, -60, -perna + 12, -118, -perna - 5); c.close_path(); c.clip()
    c.rectangle(50, top - 20, 90, 400 * corpo); src(c, escurece(hex2(k["camisa"]), 0.88)); c.fill(); c.restore()
    for s in (-1, 1):
        elipse(c, s * 112, top + 45, 50, 58); tinta(c, k["camisa"], 8)
        elipse(c, s * 112 - 14, top + 30, 16, 26); src(c, (1, 1, 1, 0.35)); c.fill()
    # cabeça
    hy = top - R + 40
    for s in (-1, 1):
        elipse(c, s * R * 0.98, hy + 10, 34, 44); tinta(c, k["pele"], 8)
    c.arc(0, hy, R, 0, 6.283); tinta(c, k["pele"], 10)
    c.save(); c.arc(0, hy, R - 5, 0, 6.283); c.clip(); elipse(c, R * 0.55, hy + R * 0.35, R * 0.75, R * 0.9); src(c, (*hex2(k["pele2"])[:3], 0.35)); c.fill(); c.restore()
    _cabelo(c, k, hy, R, t)
    # rosto
    ox, oy = olhar[0] * 14, olhar[1] * 12
    fecha = 1.0 if expr == "feliz" else piscar(t, fase)
    ex, ey, erx, ery = R * 0.4, hy + R * 0.02, R * 0.3, R * 0.36
    if expr == "susto": erx, ery = erx * 1.12, ery * 1.12
    for s in (-1, 1):
        if fecha > 0.6:
            c.move_to(s * ex - erx * 0.7, ey + 6); c.curve_to(s * ex - erx * 0.3, ey - 22, s * ex + erx * 0.3, ey - 22, s * ex + erx * 0.7, ey + 6)
            traco(c, 9)
        else:
            elipse(c, s * ex, ey, erx, ery * (1 - fecha)); tinta(c, "#ffffff", 8)
            ir = erx * (0.42 if expr == "susto" else 0.55)
            c.save(); elipse(c, s * ex, ey, erx, ery * (1 - fecha)); c.clip()
            c.arc(s * ex + ox, ey + oy + 4, ir, 0, 6.283); src(c, k["iris"]); c.fill()
            c.arc(s * ex + ox, ey + oy + 4, ir * 0.5, 0, 6.283); src(c, INK); c.fill()
            c.arc(s * ex + ox - ir * 0.35, ey + oy - ir * 0.3, ir * 0.28, 0, 6.283); src(c, "#ffffff"); c.fill()
            c.restore()
        # sobrancelha
        inc = {"preocupado": -0.35, "susto": -0.15}.get(expr, 0.0) * s
        by = ey - ery - 26 - (12 if expr == "susto" else 0)
        c.move_to(s * ex - 40, by + 18 * inc + 4); c.curve_to(s * ex - 10, by - 10, s * ex + 10, by - 10, s * ex + 42, by - 18 * inc + 4)
        traco(c, 12, k["cabelo"] if k["cabelo_tipo"] != "careca" else INK)
        if k["oculos"]:
            c.arc(s * ex, ey, erx + 16, 0, 6.283); traco(c, 8)
    if k["oculos"]:
        c.move_to(-ex + erx + 16, ey); c.line_to(ex - erx - 16, ey); traco(c, 8)
    # nariz, sardas, boca
    c.move_to(-8, hy + R * 0.33); c.curve_to(0, hy + R * 0.4, 10, hy + R * 0.38, 12, hy + R * 0.3); traco(c, 6)
    if k["sardas"]:
        for s in (-1, 1):
            for j, (dx, dy) in enumerate([(0, 0), (22, 10), (-18, 14)]):
                c.arc(s * (ex + dx), hy + R * 0.38 + dy, 5, 0, 6.283); src(c, (*hex2(k["pele2"])[:3], 0.9)); c.fill()
    for s in (-1, 1):
        elipse(c, s * R * 0.6, hy + R * 0.42, 30, 18); src(c, (0.95, 0.45, 0.45, 0.28)); c.fill()
    my = hy + R * 0.58
    if k["bigode"]:
        c.move_to(-50, my - 20); c.curve_to(-30, my - 44, -5, my - 38, 0, my - 26); c.curve_to(5, my - 38, 30, my - 44, 50, my - 20)
        c.curve_to(25, my - 14, 5, my - 18, 0, my - 22); c.curve_to(-5, my - 18, -25, my - 14, -50, my - 20); tinta(c, k["cabelo"], 6)
    if expr == "susto":
        elipse(c, 0, my + 6, 20, 26); tinta(c, "#7a2a33", 7)
    elif expr == "fala":
        a = 0.4 + 0.6 * abs(math.sin(t * 14))
        elipse(c, 0, my + 2, 26, 8 + 16 * a); tinta(c, "#7a2a33", 7)
    elif expr == "feliz":
        c.move_to(-36, my - 6); c.curve_to(-20, my + 26, 20, my + 26, 36, my - 6); c.close_path(); tinta(c, "#7a2a33", 7)
    elif expr == "preocupado":
        c.move_to(-24, my + 8); c.curve_to(-10, my - 4, 10, my + 10, 24, my); traco(c, 7)
        elipse(c, R * 0.82, hy - R * 0.45, 14, 22); tinta(c, "#bfe6ff", 5)                        # gota de suor
    else:
        c.move_to(-22, my); c.curve_to(-8, my + 12, 8, my + 12, 22, my); traco(c, 7)
    c.restore()
    return x + mao[1][0] * esc, y + (mao[1][1] + bob) * esc


def _cabelo(c, k, hy, R, t):
    tp, cor = k["cabelo_tipo"], k["cabelo"]
    if tp == "careca":
        for s in (-1, 1):
            elipse(c, s * R * 0.9, hy - R * 0.1, R * 0.22, R * 0.3); tinta(c, cor, 8)
        c.move_to(-10, hy - R + 4); c.curve_to(-20, hy - R - 40, 30, hy - R - 50, 20, hy - R - 10); traco(c, 7)
        return
    # touca do cabelo (topo da cabeça)
    c.move_to(-R * 1.0, hy - R * 0.05)
    c.curve_to(-R * 1.05, hy - R * 1.25, R * 1.05, hy - R * 1.25, R * 1.0, hy - R * 0.05)
    c.curve_to(R * 0.8, hy - R * 0.55, R * 0.3, hy - R * 0.62, 0, hy - R * 0.5)
    c.curve_to(-R * 0.3, hy - R * 0.68, -R * 0.75, hy - R * 0.55, -R * 1.0, hy - R * 0.05); c.close_path()
    tinta(c, cor, 9)
    c.move_to(-R * 0.4, hy - R * 0.86); c.curve_to(-R * 0.1, hy - R * 0.98, R * 0.2, hy - R * 0.98, R * 0.45, hy - R * 0.85)
    src(c, (1, 1, 1, 0.22)); c.set_line_width(14); c.stroke()
    if tp == "tufo":       # três mechas espetadas no topo + franja caída de lado, balançando
        sw = 8 * math.sin(t * 3.0)
        for j, (bx, alt, inc) in enumerate([(-70, 1.32, -0.5), (-5, 1.45, 0.1), (60, 1.3, 0.6)]):
            tip = (bx + inc * 70 + sw * (1 + j * 0.3), hy - R * alt)
            c.move_to(bx - 42, hy - R * 0.9); c.curve_to(bx - 30, hy - R * 1.1, tip[0] - 20, tip[1] + 30, *tip)
            c.curve_to(tip[0] + 10, tip[1] + 40, bx + 40, hy - R * 1.08, bx + 44, hy - R * 0.9); c.close_path(); tinta(c, cor, 8)
        c.arc(0, hy, R * 0.97, math.pi * 1.1, math.pi * 1.9); c.close_path(); src(c, cor); c.fill()
        c.move_to(-R * 0.75, hy - R * 0.5); c.curve_to(-R * 0.4, hy - R * 0.25, R * 0.05, hy - R * 0.55, R * 0.2, hy - R * 0.75)
        c.line_to(-R * 0.5, hy - R * 0.8); c.close_path(); tinta(c, cor, 8)
    elif tp == "coque":
        c.arc(0, hy - R * 1.12, R * 0.34, 0, 6.283); tinta(c, cor, 9)
        rrect(c, -R * 0.28, hy - R * 0.95, R * 0.56, 22, 10); tinta(c, "#e2574c", 6)
    elif tp == "trancas":
        for s in (-1, 1):
            for j in range(3):
                elipse(c, s * R * 1.02, hy + j * 62 + 10, 30, 36); tinta(c, cor, 7)


# ================================================================================================ objetos e cenário
def balao(c, x, y, r, cor, t, fase=0.0, corda=None, brilho=0.0):
    bx = x + r * 0.05 * math.sin(t * 1.7 + fase); by = y + r * 0.04 * math.sin(t * 2.3 + fase * 1.3)
    ny = by + r * 1.17
    if corda:
        mx = (bx + corda[0]) / 2 + 30 * math.sin(t * 2.1 + fase); my = (ny + corda[1]) / 2
        c.move_to(bx, ny + r * 0.12); c.curve_to(bx - 25, ny + 80, mx + 40, my, corda[0], corda[1]); traco(c, max(3.0, r * 0.028))
    if brilho > 0:
        c.arc(bx, by, r * 1.9, 0, 6.283); src(c, radial(bx, by, r * 1.9, [(0, (1, 0.97, 0.8, 0.6 * brilho)), (1, (1, 0.97, 0.8, 0))])); c.fill()
    lw = max(4.0, r * 0.05)
    c.move_to(bx - r * 0.14, ny + r * 0.15); c.line_to(bx + r * 0.14, ny + r * 0.15); c.line_to(bx, ny - r * 0.02); c.close_path(); tinta(c, cor, lw * 0.8)
    elipse(c, bx, by, r, r * 1.17); tinta(c, cor, lw)
    c.save(); elipse(c, bx, by, r - lw / 2, r * 1.17 - lw / 2); c.clip()
    elipse(c, bx + r * 0.5, by + r * 0.35, r * 0.85, r * 1.05); src(c, escurece(hex2(cor), 0.87)); c.fill(); c.restore()
    elipse(c, bx - r * 0.4, by - r * 0.45, r * 0.15, r * 0.26); src(c, (1, 1, 1, 0.85)); c.fill()
    elipse(c, bx - r * 0.52, by - r * 0.06, r * 0.055, r * 0.085); src(c, (1, 1, 1, 0.6)); c.fill()
    return bx, by


def ceu(c, t, y0=-2400, y1=2600):
    c.rectangle(-900, y0, W + 1800, y1 - y0); src(c, linear(0, y0, 0, y1, [(0, "#8cc9ea"), (0.6, "#b4def2"), (1, "#e3f3f8")])); c.fill()


def nuvens(c, t, y0=150, vel=1.0):
    for i, (nx, ny, s) in enumerate([(100, 0, 1.0), (650, 170, 1.4), (1050, -60, 0.9), (300, 440, 1.1)]):
        x = (nx + t * 26 * vel * (i + 1)) % (W + 1000) - 500
        c.new_path()
        for dx, dy, rr in ((0, 0, 70), (75, -32, 88), (160, 0, 66)):
            c.new_sub_path(); c.arc(x + dx * s, y0 + ny + dy * s, rr * s, 0, 6.283)
        c.rectangle(x - 70 * s, y0 + ny, 296 * s, 66 * s)
        src(c, (1, 1, 1, 0.92)); c.fill()


CASAS = [("#f2b48a", "#c95a3d"), ("#f6d98a", "#9b6a45"), ("#a9d6d2", "#c95a3d"), ("#f3c6d6", "#8a4b5a"), ("#cfe0a4", "#c95a3d"),
         ("#f7ead0", "#9b6a45"), ("#bccdf0", "#7a5a8a")]


def casario(c, base, t, esc=1.0, seed=3, lw=8):
    """Sobrados coloridos com contorno, telhado, janelas com moldura (algumas acesas), portas."""
    r = np.random.default_rng(seed); x = -800
    while x < W + 800:
        w = r.uniform(230, 340) * esc; h = r.uniform(280, 540) * esc; cor, tel = CASAS[int(r.integers(len(CASAS)))]
        c.rectangle(x, base - h, w, h); tinta(c, cor, lw)
        c.rectangle(x + w * 0.78, base - h + lw, w * 0.22 - lw / 2, h - lw); src(c, escurece(hex2(cor), 0.9)); c.fill()
        c.move_to(x - 22 * esc, base - h); c.line_to(x + w / 2, base - h - 115 * esc); c.line_to(x + w + 22 * esc, base - h); c.close_path()
        tinta(c, tel, lw)
        for jy in range(int((h - 150 * esc) // (125 * esc)) + 1):
            for jx in range(2):
                wx, wy = x + w * (0.18 + 0.44 * jx), base - h + 45 * esc + jy * 125 * esc
                if wy > base - 170 * esc and jx == 0: continue
                rrect(c, wx, wy, w * 0.22, 72 * esc, 5); tinta(c, "#fff3c8" if (jx + jy + seed) % 3 else "#7d8fa8", lw * 0.7)
                c.move_to(wx + w * 0.11, wy); c.line_to(wx + w * 0.11, wy + 72 * esc); traco(c, lw * 0.5)
        rrect(c, x + w * 0.16, base - 150 * esc, w * 0.24, 150 * esc, 6); tinta(c, escurece(hex2(tel), 0.85), lw * 0.8)
        x += w + r.uniform(0, 24) * esc


def calcada(c, y):
    c.rectangle(-900, y, W + 1800, 1800); tinta(c, "#ddd3c2", 8)
    for j in range(-6, 16):
        c.move_to(j * 190, y + 10); c.line_to(j * 190 - 140, y + 900); traco(c, 4, (0.17, 0.13, 0.22, 0.25))
    c.rectangle(-900, y, W + 1800, 20); src(c, "#c4b8a3"); c.fill()


def estrela(c, x, y, r, cor, contorno=False):
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5; rr = r if i % 2 == 0 else r * 0.45
        (c.move_to if i == 0 else c.line_to)(x + math.cos(a) * rr, y + math.sin(a) * rr)
    c.close_path()
    if contorno: tinta(c, cor, max(3, r * 0.12))
    else: src(c, cor); c.fill()


def brilhos(c, x, y, R, t, n=6):
    for i in range(n):
        a = i * 6.283 / n + t * 0.8; k = max(0.0, math.sin(t * 6 + i * 1.7))
        estrela(c, x + math.cos(a) * R, y + math.sin(a) * R, 12 + 22 * k, (1, 0.93, 0.55, 0.5 + 0.5 * k))


def balao_fala(c, x, y, k, t):
    s = 1.25 * ease_out(min(1.0, k / 0.6)) - 0.25 * ease(max(0.0, (k - 0.6) / 0.4)) if k < 1 else 1.0
    if s <= 0: return
    c.save(); c.translate(x, y); c.scale(s, s); c.rotate(0.05 * math.sin(t * 3))
    rrect(c, -210, -135, 420, 270, 125); tinta(c, "#ffffff", 9)
    c.move_to(-120, 118); c.line_to(-200, 220); c.line_to(-40, 128); tinta(c, "#ffffff", 9)
    c.rectangle(-130, 105, 100, 22); src(c, "#ffffff"); c.fill()
    pul = 1 + 0.08 * math.sin(t * 9)
    c.save(); c.translate(-40, 0); c.scale(pul, pul)
    c.move_to(0, 55); c.curve_to(-120, -20, -60, -110, 0, -45); c.curve_to(60, -110, 120, -20, 0, 55); tinta(c, "#e2574c", 8)
    c.restore()
    for i, (sx, sy, rr) in enumerate([(95, -40, 40), (135, 50, 28), (62, 72, 22)]):
        estrela(c, sx, sy, rr * (0.8 + 0.3 * math.sin(t * 7 + i)), "#ffd23f", contorno=True)
    c.restore()


def braco_pulso(c, t, k):
    """Close do pulso com o barbante amarrado em laço (antebraço entrando de baixo em diagonal)."""
    c.save(); c.translate(540, 1240 + 4 * math.sin(t * 2.4)); c.rotate(-0.35)
    rrect(c, -150, 560, 300, 1000, 80); tinta(c, k["camisa"], 12)                                   # manga
    rrect(c, -118, -40, 236, 700, 105); tinta(c, k["pele"], 12)                                    # antebraço
    c.rectangle(-150, 556, 300, 26); src(c, k["camisa"]); c.fill()
    for i in range(4):
        rrect(c, -148 + i * 74, -390, 72, 150, 36); tinta(c, k["pele"], 10)
    rrect(c, -150, -320, 300, 330, 130); tinta(c, k["pele"], 12)                                  # mão fechada
    rrect(c, -150 + 18, -300, 120, 60, 30); src(c, (1, 1, 1, 0.15)); c.fill()
    elipse(c, 0, 70, 124, 28); traco(c, 26); elipse(c, 0, 70, 124, 28); traco(c, 14, "#fbf7ec")     # barbante no pulso
    for s in (-1, 1):
        c.move_to(-60, 52); c.curve_to(-60 + s * 95, 0, -60 + s * 115, 100, -60, 70); traco(c, 26)
        c.move_to(-60, 52); c.curve_to(-60 + s * 95, 0, -60 + s * 115, 100, -60, 70); traco(c, 14, "#fbf7ec")
    c.arc(-60, 60, 20, 0, 6.283); tinta(c, "#fbf7ec", 7)
    c.restore()
    c.move_to(470, 1250); c.curve_to(420 + 40 * math.sin(t * 2), 700, 560, 300, 520 + 30 * math.sin(t * 1.6), -900)
    traco(c, 24); c.move_to(470, 1250); c.curve_to(420 + 40 * math.sin(t * 2), 700, 560, 300, 520 + 30 * math.sin(t * 1.6), -900)
    traco(c, 12, "#fbf7ec")


# ================================================================================================ acabamento e legenda
_VIN = None


def acabamento(a, i):
    """Névoa clara leve + vinheta escura nos cantos (o 'lavado' da referência)."""
    global _VIN
    if _VIN is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
        _VIN = (1 - 0.32 * np.clip(d - 0.55, 0, 1) ** 1.4)[..., None].astype(np.float32)
    a = a * 0.95 + 0.05 * np.array([1.0, 0.97, 0.93], np.float32)
    return a * _VIN


class LegendaCidade:
    """1–3 palavras em caixa normal, Rubik pesada, branca com contorno escuro grosso; palavra falada em amarelo.
    Cada grupo entra com um pop curto."""
    def __init__(self, grupos, tam=92):
        self.grupos = grupos
        self.f = ImageFont.truetype(FONTE_LEG, tam); self.f.set_variation_by_axes([800])
        self.cache = {}

    def _img(self, gi, ativa):
        k = (gi, ativa)
        if k in self.cache: return self.cache[k]
        pal = [x["w"] for x in self.grupos[gi]]
        esp = self.f.getlength(" "); larg = [self.f.getlength(p) for p in pal]
        tw = int(sum(larg) + esp * (len(pal) - 1)) + 60; asc, desc = self.f.getmetrics(); th = asc + desc + 50
        im = Image.new("RGBA", (tw, th), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 30
        for i, p in enumerate(pal):
            d.text((x + 2, 30), p, font=self.f, fill=(43, 34, 56, 255), stroke_width=11, stroke_fill=(43, 34, 56, 255))
            x += larg[i] + esp
        x = 30
        for i, p in enumerate(pal):
            d.text((x, 24), p, font=self.f, fill=(255, 210, 63, 255) if i == ativa else (255, 255, 255, 255),
                   stroke_width=10, stroke_fill=(43, 34, 56, 255))
            x += larg[i] + esp
        self.cache[k] = np.asarray(im, np.float32) / 255
        return self.cache[k]

    def desenhar(self, a, t, y):
        for gi, g in enumerate(self.grupos):
            ini = 0.0 if gi == 0 else g[0]["s"] - 0.06
            fim = self.grupos[gi + 1][0]["s"] - 0.06 if gi + 1 < len(self.grupos) else 1e9
            if ini <= t < fim:
                ativa = max([i for i, w in enumerate(g) if w["s"] - 0.03 <= t] or [0])
                img = self._img(gi, ativa)
                s = 1.0 if gi == 0 else min(1.0, 0.75 + 0.35 * ease_out((t - ini) / 0.12) - 0.1 * ease((t - ini - 0.12) / 0.08))
                if s != 1.0:
                    pil = Image.fromarray((img * 255).astype(np.uint8)); img = np.asarray(pil.resize((max(1, int(pil.width * s)), max(1, int(pil.height * s)))), np.float32) / 255
                h, w = img.shape[:2]; x0, y0 = W // 2 - w // 2, int(y) - h // 2
                al = img[..., 3:4]
                a[y0:y0 + h, x0:x0 + w] = a[y0:y0 + h, x0:x0 + w] * (1 - al) + img[..., :3] * al
                return

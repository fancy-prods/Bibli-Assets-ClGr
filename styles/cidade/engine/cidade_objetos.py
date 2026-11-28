"""Estilo "cidade": objetos, cenários e elenco prontos (extraídos do nestacidade1, aprovado em 2026-11-27).

    from cidade import *            # motor: personagem, balao, ceu, nuvens, casario, calcada, acabamento, LegendaCidade
    from cidade_objetos import *    # este arquivo

Todos desenham em coordenadas do mundo (quadro 1080x1920 com a câmera em (540, 960, 1)) e recebem o contexto cairo `c`.
Elenco = dicionários de cores para `personagem(..., cores=X)`; troque as cores para criar gente nova.
"""
import math
from cidade import *  # noqa: F401,F403


# ================================================================ elenco


MENINO = dict(cabelo="#5a3a28", camisa="#e2574c", calca="#3f5f9e", iris="#6b4a2f", sardas=True)


VIZINHA = dict(adulto=True, cabelo="#2a1d18", cabelo_tipo="coque", pele="#d29a70", pele2="#b98258", camisa="#7fb38a",
               calca="#5a4a7a", iris="#5a3a28")


VELHO = dict(adulto=True, cabelo="#e3e0d8", cabelo_tipo="careca", oculos=True, bigode=True, camisa="#c9a46a", calca="#6b5a4a",
             iris="#5a87b8")


MOCA = dict(adulto=True, cabelo="#8a3f22", cabelo_tipo="trancas", camisa="#9a7fc4", calca="#2f3e5e", iris="#4e8a5a")


CRIANCA = dict(cabelo="#1f1a17", cabelo_tipo="coque", pele="#e0ad86", pele2="#c79470", camisa="#ffd23f", calca="#4f7fb5")


CB = ["#e2574c", "#ffd23f", "#5fa8d3", "#7fc48a", "#c98ad6", "#f08ab0", "#f7f2e6"]


PROF = dict(adulto=True, cabelo="#3a2a22", cabelo_tipo="coque", oculos=True, camisa="#5fa8d3", calca="#3f4a6e", iris="#4a6a3a")


PADEIRO = dict(adulto=True, cabelo="#4a3a30", cabelo_tipo="careca", bigode=True, camisa="#f7f2e6", calca="#7a6a5a",
               iris="#5a3a28", pele="#eab896", pele2="#d29d78")


VO = dict(adulto=True, cabelo="#ece8e0", cabelo_tipo="coque", oculos=True, camisa="#c98ad6", calca="#6b5a7a", iris="#5a87b8")


TAVINHO = dict(cabelo="#1f1a17", pele="#e0ad86", pele2="#c79470", camisa="#7fc48a", calca="#4f7fb5", iris="#3a2a20")


IRMA = dict(cabelo="#5a3a28", cabelo_tipo="trancas", camisa="#f08ab0", calca="#7fb5d6", sardas=True)


PRIMOS = [dict(cabelo="#2a1d18", camisa="#5fa8d3", calca="#3f4a6e"), dict(cabelo="#8a3f22", cabelo_tipo="trancas", camisa="#ffd23f"),
          dict(cabelo="#1f1a17", cabelo_tipo="coque", pele="#e0ad86", pele2="#c79470", camisa="#7fc48a"),
          dict(cabelo="#c9a46a", camisa="#c98ad6", calca="#5a4a7a")]


SENHORA = dict(adulto=True, cabelo="#b8b2a8", cabelo_tipo="coque", oculos=True, camisa="#c95f7a", calca="#5a6a7a", iris="#5a3a28",
               pele="#d29a70", pele2="#b98258")


JORGINHO = dict(cabelo="#c9a46a", camisa="#5fa8d3", calca="#3f4a6e", iris="#3a6a8a", pele="#eab896", pele2="#d29d78")


VERM = "#e2574c"


AMARELO = "#f2b233"


# ================================================================ gente com balão


def RB(ch):            # raio (sem escala) do balão de uma criança conforme ele enche, 0..1
    return 60 + 260 * ch


def menino_balao(c, x, y, esc, t, ch, expr="neutro", olhar=(0, -1), brilho=0.0, dx=240, cores=MENINO, cor=VERM, bracos="baixo"):
    r = RB(ch); alto = 870 + r * 1.3
    hx, hy = personagem(c, x, y, esc, t, cores, expr, olhar, bracos, 0.0)
    balao(c, x + dx * esc, y - alto * esc, r * esc, cor, t, 0.0, corda=(hx, hy), brilho=brilho)
    return x + dx * esc, y - alto * esc, r * esc


def adulto_balao(c, x, y, esc, t, cores, cor, r, expr="neutro", olhar=(0, 0), fase=0.0, dx=230, brilho=0.0, bracos="baixo"):
    hx, hy = personagem(c, x, y, esc, t, cores, expr, olhar, bracos, fase)
    balao(c, x + dx * esc, y - (1000 + r * 1.3) * esc, r * esc, cor, t, fase, corda=(hx, hy), brilho=brilho)


def gente(c, x, y, esc, t, cores, cor_b, r=150, fase=0.0, expr="neutro", olhar=(0, 0), brilho=0.0, alto=1450, dx=230):
    hx, hy = personagem(c, x, y, esc, t, cores, expr, olhar, "baixo", fase)
    balao(c, x + dx * esc, y - alto * esc, r * esc, cor_b, t, fase, corda=(hx, hy), brilho=brilho)


def balao_borrado(c, x, y, r, cor, t):
    balao(c, x, y, r, cor, t, 0.0, corda=(x - 40, y + r * 6))


def cabeca(x, y, esc, t, adulto=False, fase=0.0):
    """Centro e raio da cabeça (coordenadas do mundo) de um `personagem` com pés em (x, y)."""
    bob = 5 * math.sin(t * 2.6 + fase)
    return x, y + ((-744 if adulto else -590) + bob) * esc, (165 if adulto else 200) * esc


# ================================================================ formas, objetos e cenários


def poli(c, x, y, r, n, rot=0.0):
    for i in range(n):
        a = rot + i * 6.283 / n
        (c.move_to if i == 0 else c.line_to)(x + math.cos(a) * r, y + math.sin(a) * r)
    c.close_path()


def coracao(c, x, y, r, cor="#e2574c", lw=None):
    c.save(); c.translate(x, y); c.scale(r / 60, r / 60)
    c.move_to(0, 55); c.curve_to(-120, -20, -60, -110, 0, -45); c.curve_to(60, -110, 120, -20, 0, 55); c.restore()
    tinta(c, cor, lw or max(3, r * 0.12))


def coracoes(c, x, y, t, t0, n=5, R=1.0):
    if t < t0: return
    for i in range(n):
        dt = t - t0 - i * 0.08
        if dt <= 0: continue
        coracao(c, x + (i - n / 2) * 60 * R + 25 * math.sin(dt * 5 + i), y - 260 * dt * R - 40 * i, (22 + 10 * (i % 3)) * R * min(1, dt / 0.15))


def explosao(c, x, y, R, t, cor="#ffd23f", n=14):
    for i in range(2 * n):
        a = t * 0.6 + i * math.pi / n; rr = R if i % 2 == 0 else R * 0.62
        (c.move_to if i == 0 else c.line_to)(x + math.cos(a) * rr, y + math.sin(a) * rr)
    c.close_path(); tinta(c, cor, 10)


def letreiro(c, txt, x, y, tam, cor="#ffffff", fonte="Arial Black", lw=6, ink=INK, italico=False):
    c.select_font_face(fonte, 1 if italico else 0, 1); c.set_font_size(tam)
    e = c.text_extents(txt); c.move_to(x - e.width / 2 - e.x_bearing, y + e.height / 2)
    c.text_path(txt)
    if lw: tinta(c, cor, lw, ink)
    else: src(c, cor); c.fill()


def nuvem(c, x, y, s, cor=(1, 1, 1, 1), borda=True):
    c.new_path()
    for dx, dy, rr in ((-150, 20, 95), (-60, -40, 120), (60, -55, 135), (170, 0, 100), (0, 40, 110)):
        c.new_sub_path(); c.arc(x + dx * s, y + dy * s, rr * s, 0, 6.283)
    if borda:
        src(c, (0.78, 0.88, 0.95, 1)); c.set_line_width(14 * s); c.stroke_preserve()
    src(c, cor); c.fill()


def mar_de_nuvens(c, y, t, dens=1.0):
    for i in range(9):
        x = (i * 190 + t * 40 * (1 + i % 3)) % (W + 700) - 350
        nuvem(c, x, y + 40 * math.sin(i * 1.7), 1.6 + 0.4 * (i % 3))
    c.rectangle(-900, y + 60, W + 1800, 2400); src(c, "#ffffff"); c.fill()


def bola(c, x, y, r, rot):
    c.arc(x, y, r, 0, 6.283); tinta(c, "#ffffff", max(4, r * 0.09))
    c.save(); c.arc(x, y, r - 2, 0, 6.283); c.clip()
    poli(c, x, y, r * 0.3, 5, rot); src(c, INK); c.fill()
    for j in range(5):
        a = rot + j * 1.2566 + 0.63; poli(c, x + math.cos(a) * r * 0.82, y + math.sin(a) * r * 0.82, r * 0.26, 5, a); src(c, INK); c.fill()
    c.restore()


def chinelo(c, x, y, cor, ang=0.0, s=1.0):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    elipse(c, 0, 0, 42, 90); tinta(c, cor, 8)
    c.move_to(-34, 20); c.line_to(0, -50); c.line_to(34, 20); traco(c, 16); c.move_to(-34, 20); c.line_to(0, -50); c.line_to(34, 20); traco(c, 8, "#ffffff")
    c.restore()


def poste(c, x, y0, y1, w=60):
    rrect(c, x - w / 2, y0, w, y1 - y0, w / 2); tinta(c, "#7d8a96", 9)
    rrect(c, x - w * 1.4, y0 - 90, w * 2.8, 110, 30); tinta(c, "#5d6a76", 9)
    elipse(c, x, y0 + 30, w * 1.1, 26); tinta(c, "#fff3c8", 7)


def chapeu(c, x, y, R):
    """Chapéu de padeiro sobre a cabeça de centro (x, y) e raio R."""
    for dx, dy, rr in ((-0.45, -1.25, 0.42), (0.0, -1.45, 0.5), (0.45, -1.25, 0.42)):
        c.arc(x + dx * R, y + dy * R, rr * R, 0, 6.283); tinta(c, "#ffffff", 8)
    rrect(c, x - R * 0.8, y - R * 1.05, R * 1.6, R * 0.38, 12); tinta(c, "#ffffff", 8)


def baguete(c, x, y, s=1.0, ang=-0.5):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    elipse(c, 0, 0, 170, 42); tinta(c, "#e2a45a", 8)
    for j in range(4):
        c.move_to(-110 + j * 65, -14); c.line_to(-80 + j * 65, 14); traco(c, 7, "#b9762f")
    c.restore()


def paozinho(c, x, y, s=1.0):
    elipse(c, x, y, 62 * s, 42 * s); tinta(c, "#e6ad62", 7)
    c.move_to(x - 30 * s, y - 6 * s); c.curve_to(x - 10 * s, y - 22 * s, x + 10 * s, y - 22 * s, x + 30 * s, y - 6 * s); traco(c, 6, "#b9762f")


def balao_murcho(c, x, y, r, cor, t, mur, corda):
    """mur 0..1: 1 = murcho (achatado, enrugado, caído de lado)."""
    ky = 1 - 0.38 * mur; ang = 0.55 * mur + 0.08 * math.sin(t * 1.5)
    nx, ny = x + math.sin(ang) * -r * 1.17 * ky, y + math.cos(ang) * r * 1.17 * ky
    c.move_to(nx, ny); c.curve_to(nx - 30, ny + 120, corda[0] + 60, (ny + corda[1]) / 2, *corda); traco(c, 5)
    c.save(); c.translate(x, y); c.rotate(-ang); c.scale(1 + 0.12 * mur, ky)
    balao(c, 0, 0, r, cor, t, 0.0)
    for j in range(3):
        a = mur * (0.8 + 0.2 * j)
        if a > 0.2:
            c.move_to(-r * 0.55 + j * r * 0.45, -r * 0.7); c.curve_to(-r * 0.4 + j * r * 0.45, -r * 0.2, -r * 0.7 + j * r * 0.45, r * 0.1, -r * 0.5 + j * r * 0.45, r * 0.5)
            traco(c, 5, (0.17, 0.13, 0.22, 0.5 * a))
    c.restore()


def passaro(c, x, y, s, t, fase=0.0, vira=0.0, cor="#5fa8d3"):
    c.save(); c.translate(x, y); c.scale(s, s)
    asa = math.sin(t * 16 + fase)
    elipse(c, 0, 0, 70, 52); tinta(c, cor, 7)
    elipse(c, 10, 18, 40, 26); src(c, "#f7f2e6"); c.fill()
    c.save(); c.translate(-10, -10); c.rotate(-0.6 * asa); elipse(c, -30, -30, 52, 24); tinta(c, escurece(hex2(cor), 0.85), 6); c.restore()
    hx = 55 - 30 * vira
    c.arc(hx, -38, 36, 0, 6.283); tinta(c, cor, 7)
    bx = hx + (34 if vira < 0.5 else -34)
    c.move_to(bx, -44); c.line_to(bx + (30 if vira < 0.5 else -30), -36); c.line_to(bx, -28); c.close_path(); tinta(c, "#f2a33a", 5)
    ex = hx + (10 if vira < 0.5 else -10)
    c.arc(ex, -46, 12, 0, 6.283); tinta(c, "#ffffff", 4); c.arc(ex + 2, -45, 6, 0, 6.283); src(c, INK); c.fill()
    c.restore()


def sala(c, chao=1750, teto=160, papel="#f4d9c6", listra="#ecc8b4"):
    c.rectangle(-900, -1500, W + 1800, chao + 1500); src(c, papel); c.fill()
    for j in range(-8, 20):
        c.rectangle(j * 130, teto, 46, chao - teto); src(c, listra); c.fill()
    c.rectangle(-900, -1500, W + 1800, teto + 1500); tinta(c, "#f7efe4", 8)
    c.rectangle(-900, chao - 60, W + 1800, 60); tinta(c, "#c9a46a", 8)
    c.rectangle(-900, chao, W + 1800, 1800); tinta(c, "#c99a6a", 8)
    for j in range(-6, 16):
        c.move_to(j * 210, chao + 10); c.line_to(j * 210 - 160, chao + 1000); traco(c, 4, (0.17, 0.13, 0.22, 0.25))


def janela(c, x, y, w, h):
    rrect(c, x, y, w, h, 14); tinta(c, "#ffffff", 10)
    rrect(c, x + 22, y + 22, w - 44, h - 44, 8); tinta(c, "#b4def2", 6)
    nuvem(c, x + w * 0.35, y + h * 0.35, 0.35, borda=False)
    c.move_to(x + w / 2, y + 22); c.line_to(x + w / 2, y + h - 22); c.move_to(x + 22, y + h / 2); c.line_to(x + w - 22, y + h / 2)
    traco(c, 12, "#ffffff"); c.move_to(x + w / 2, y + 22); c.line_to(x + w / 2, y + h - 22); traco(c, 3)


def quadrinho(c, x, y, w, h, cor):
    rrect(c, x, y, w, h, 6); tinta(c, "#b07a45", 8); rrect(c, x + 18, y + 18, w - 36, h - 36, 4); tinta(c, cor, 5)
    coracao(c, x + w / 2, y + h / 2 + 6, min(w, h) * 0.18, "#ffffff", 4)


def sofa(c, x, y, w, cor="#7fb38a"):
    rrect(c, x, y - 330, w, 230, 50); tinta(c, cor, 9)
    rrect(c, x - 10, y - 140, w + 20, 140, 30); tinta(c, escurece(hex2(cor), 0.9), 9)
    for s in (0, 1):
        rrect(c, x - 60 + s * (w + 10), y - 240, 110, 240, 45); tinta(c, cor, 9)


def lustre(c, x, teto, t, ang_extra=0.0):
    a = 0.06 * math.sin(t * 2.2) + ang_extra
    c.save(); c.translate(x, teto); c.rotate(a)
    c.move_to(0, 0); c.line_to(0, 180); traco(c, 6)
    c.move_to(-90, 300); c.line_to(-50, 180); c.line_to(50, 180); c.line_to(90, 300); c.close_path(); tinta(c, "#ffd98a", 8)
    c.restore()


def lousa(c, x, y, w, h, t):
    rrect(c, x - 20, y - 20, w + 40, h + 40, 14); tinta(c, "#b07a45", 9)
    rrect(c, x, y, w, h, 6); tinta(c, "#3f6b55", 6)
    letreiro(c, "A  B  C", x + w * 0.3, y + h * 0.3, 90, (1, 1, 1, 0.85), "Comic Sans MS", 0)
    for j in range(3):
        c.move_to(x + 80, y + h * 0.55 + j * 70)
        for k in range(12): c.line_to(x + 80 + k * (w - 240) / 11, y + h * 0.55 + j * 70 + 10 * math.sin(k * 2.1 + j))
        traco(c, 6, (1, 1, 1, 0.6))


def carteira(c, x, y, w=420):
    rrect(c, x - w / 2, y - 40, w, 50, 12); tinta(c, "#d9a066", 8)
    for s in (-1, 1):
        c.rectangle(x + s * (w / 2 - 40) - 12, y + 10, 24, 330); tinta(c, "#8c95a0", 6)


def caderno(c, x, y, w, h, ang, t, estrela_k):
    c.save(); c.translate(x, y); c.rotate(ang)
    rrect(c, -w / 2 + 14, -h / 2 + 14, w, h, 16); src(c, (0.17, 0.13, 0.22, 0.25)); c.fill()
    rrect(c, -w / 2, -h / 2, w, h, 16); tinta(c, "#fbf7ec", 10)
    for j in range(1, int(h // 95)):
        c.move_to(-w / 2 + 20, -h / 2 + j * 95); c.line_to(w / 2 - 20, -h / 2 + j * 95); traco(c, 4, "#9cc3e6")
    c.move_to(-w / 2 + 120, -h / 2 + 10); c.line_to(-w / 2 + 120, h / 2 - 10); traco(c, 4, "#f08a8a")
    for j, txt in enumerate(["Minha casa", "tem janela", "azul e um", "jardim."]):
        c.select_font_face("Segoe Script", 0, 1); c.set_font_size(78); c.move_to(-w / 2 + 160, -h / 2 + 95 * (j + 2) - 18)
        c.text_path(txt); src(c, "#3a4a8a"); c.fill()
    if estrela_k > 0:
        s = 1 + 1.4 * (1 - ease_out(min(1, estrela_k / 0.18)))
        c.save(); c.translate(w * 0.28, h * 0.3); c.scale(s, s); c.rotate(0.2)
        estrela(c, 0, 0, 120, "#ffd23f", contorno=True); letreiro(c, "10", 0, 8, 60, "#e2574c", lw=0)
        c.restore()
    c.restore()


def escola(c, base, t):
    c.rectangle(-900, base - 820, W + 1800, 820); tinta(c, "#f6d98a", 9)
    c.rectangle(-900, base - 900, W + 1800, 90); tinta(c, "#c95a3d", 9)
    for jx in range(-3, 9):
        for jy in range(2):
            if jy == 1 and jx in (3, 4): continue
            rrect(c, jx * 170 - 40, base - 760 + jy * 300, 110, 150, 8); tinta(c, "#fff3c8" if (jx + jy) % 3 else "#7d8fa8", 7)
    rrect(c, 360, base - 420, 360, 420, 20); tinta(c, "#9b6a45", 9); c.move_to(540, base - 420); c.line_to(540, base); traco(c, 7)
    rrect(c, 300, base - 1120, 480, 180, 30); tinta(c, "#ffffff", 9); letreiro(c, "ESCOLA", 540, base - 1030, 96, VERM, lw=5)


def padaria_fundo(c, t):
    c.rectangle(-900, -1500, W + 1800, 4000); src(c, "#f7e3c4"); c.fill()
    for j in range(-8, 20):
        for k in range(-6, 22):
            c.rectangle(j * 120 + (k % 2) * 60, k * 90, 116, 86); src(c, "#f2d8b2" if (j + k) % 2 else "#f7e3c4"); c.fill()
    for j, yy in enumerate((420, 760)):
        c.rectangle(-900, yy, W + 1800, 34); tinta(c, "#b07a45", 8)
        for k in range(9):
            if (k + j) % 2: paozinho(c, -60 + k * 150, yy - 40, 1.0)
            else: baguete(c, -60 + k * 150, yy - 40, 0.55, -0.1)
    rrect(c, 260, 60, 560, 200, 30); tinta(c, "#ffffff", 9); letreiro(c, "PADARIA", 540, 160, 92, "#c95a3d", lw=5)


def balcao(c, y):
    c.rectangle(-900, y, W + 1800, 1600); tinta(c, "#c98a5a", 9)
    c.rectangle(-900, y, W + 1800, 50); tinta(c, "#e8b48a", 8)
    rrect(c, -60, y + 110, 1200, 330, 20); tinta(c, (0.75, 0.9, 0.95, 1), 8)
    for k in range(6):
        paozinho(c, 60 + k * 190, y + 340, 1.05)
    c.move_to(40, y + 140); c.line_to(140, y + 140); traco(c, 10, (1, 1, 1, 0.8))


def escada(c, t):
    c.rectangle(-900, -1500, W + 1800, 4000); src(c, "#e9d8f0"); c.fill()
    for j in range(-2, 12):
        x0, y0 = -300 + j * 170, 2100 - j * 150
        c.rectangle(x0, y0, 180, 2000); tinta(c, "#c99a6a", 8)
        c.rectangle(x0, y0, 180, 26); src(c, "#e0b585"); c.fill()
    for j in range(-1, 11, 2):
        c.move_to(-200 + j * 170, 1600 - j * 150); c.line_to(-200 + j * 170, 2100 - j * 150); traco(c, 18)
        c.move_to(-200 + j * 170, 1600 - j * 150); c.line_to(-200 + j * 170, 2100 - j * 150); traco(c, 8, "#f7f2e6")
    c.move_to(-500, 1780); c.line_to(1700, -200); traco(c, 40); c.move_to(-500, 1780); c.line_to(1700, -200); traco(c, 24, "#b07a45")


def mochila(c, x, y, s=1.0, cor="#5fa8d3"):
    rrect(c, x - 150 * s, y - 190 * s, 300 * s, 380 * s, 90 * s); tinta(c, cor, 9)
    rrect(c, x - 100 * s, y + 10 * s, 200 * s, 140 * s, 40 * s); tinta(c, escurece(hex2(cor), 0.88), 7)
    c.move_to(x - 60 * s, y - 190 * s); c.curve_to(x - 60 * s, y - 290 * s, x + 60 * s, y - 290 * s, x + 60 * s, y - 190 * s); traco(c, 18)


def raios_luz(c, x, y, t, a=1.0):
    for i in range(10):
        ang = -math.pi / 2 + (i - 4.5) * 0.17 + 0.03 * math.sin(t + i)
        c.move_to(x, y); c.line_to(x + math.cos(ang - 0.05) * 3000, y + math.sin(ang - 0.05) * 3000)
        c.line_to(x + math.cos(ang + 0.05) * 3000, y + math.sin(ang + 0.05) * 3000); c.close_path()
        src(c, (1, 0.93, 0.7, 0.10 * a)); c.fill()


def sala_aula(c, t):
    c.rectangle(-900, -1500, W + 1800, 3300); src(c, "#f6e7c4"); c.fill()
    c.rectangle(-900, 1700, W + 1800, 1800); tinta(c, "#c99a6a", 8)
    lousa(c, -100, 250, 1280, 620, t)


def rua_futebol(c, t):
    ceu(c, t); nuvens(c, t, -200); casario(c, 1250, t, 1.0, seed=12)


def quarto(c, t):
    sala(c, chao=1750, teto=150, papel="#d9ecf5", listra="#cce3ef"); janela(c, 640, 420, 360, 440); quadrinho(c, 120, 500, 200, 230, "#ffd23f")


def roda(c, x, y, r, t):
    c.arc(x, y, r, 0, 6.283); tinta(c, "#3a3440", 8); c.arc(x, y, r * 0.45, 0, 6.283); tinta(c, "#c9ccd2", 6)
    for j in range(3):
        a = t * 9 + j * 2.09; c.move_to(x, y); c.line_to(x + math.cos(a) * r * 0.45, y + math.sin(a) * r * 0.45); traco(c, 5)


def onibus(c, x, y, w, t, bal=None, menino=True):
    """Ônibus de lado, frente à direita, rodas no chão y. bal=(r, cor): balão saindo pela 2ª janela, para cima."""
    h = w * 0.42; x0 = x - w / 2; y0 = y - h - w * 0.07; nj = 5; jw = w * 0.78 / nj
    jx, jy = x0 + w * 0.04 + 1.5 * jw, y0 + h * 0.31
    if bal:   # balão atrás da carroceria: sai pela janela e passa do teto
        r, cor = bal; balao(c, jx + 10, y0 - r * 0.85, r, cor, t, 0.0, corda=(jx, jy + 40))
    rrect(c, x0, y0, w, h, w * 0.06); tinta(c, AMARELO, 10)
    c.rectangle(x0 + 8, y0 + h * 0.64, w - 16, h * 0.09); src(c, "#e2574c"); c.fill()
    for j in range(nj):
        xx = x0 + w * 0.04 + j * jw
        rrect(c, xx + 8, y0 + h * 0.12, jw - 16, h * 0.38, 14); tinta(c, "#bfe3f2", 7)
        c.move_to(xx + 26, y0 + h * 0.2); c.line_to(xx + 60, y0 + h * 0.15); traco(c, 6, (1, 1, 1, 0.7))
    if menino and not bal:   # balão pequeno dentro da 2ª janela
        balao(c, jx, jy - 10, h * 0.1, VERM, t, 0.0)
    if bal:
        c.move_to(jx, jy + 40); c.line_to(jx + 4, y0 + h * 0.12); traco(c, 5)
    rrect(c, x0 + w * 0.85, y0 + h * 0.12, w * 0.12, h * 0.62, 14); tinta(c, "#bfe3f2", 7)
    elipse(c, x0 + w - 12, y0 + h * 0.86, 16, 12); tinta(c, "#fff3c8", 5)
    roda(c, x0 + w * 0.2, y - w * 0.07, w * 0.075, t); roda(c, x0 + w * 0.76, y - w * 0.07, w * 0.075, t)


def rua_onibus(c, t, base=1300):
    ceu(c, t); nuvens(c, t, -150); casario(c, base, t, 1.0, seed=4)


def asfalto(c, y, t, vel=600):
    c.rectangle(-900, y, W + 1800, 1800); tinta(c, "#8e979f", 8)
    off = (t * vel) % 400
    for j in range(-4, 8): c.rectangle(j * 400 - off, y + 240, 200, 20); src(c, "#f7f2e6"); c.fill()


def onibus_dentro(c, t, teto=170, chao=1900):
    c.rectangle(-900, -1500, W + 1800, 4000); src(c, "#efe0c0"); c.fill()
    off = (t * 700) % 1300
    for j in range(-1, 4):          # janelas com a cidade correndo
        x = -260 + j * 470; rrect(c, x, 330, 400, 470, 30); c.save(); c.clip_preserve(); c.new_path()
        c.translate(-off, 0); ceu(c, t, 0, 900); casario(c, 860, t, 0.8, seed=4); c.translate(1300, 0); casario(c, 860, t, 0.8, seed=4)
        c.restore(); rrect(c, x, 330, 400, 470, 30); traco(c, 10)
    c.rectangle(-900, -1500, W + 1800, teto + 1500); tinta(c, "#d9c9a6", 8)
    rrect(c, -900, teto + 60, W + 1800, 26, 13); tinta(c, "#c9ccd2", 7)          # corrimão do teto
    c.rectangle(-900, chao, W + 1800, 1500); tinta(c, "#8a8f99", 8)


def banco(c, x, y, w=420):
    rrect(c, x - w / 2, y - 330, w, 360, 50); tinta(c, "#5fa8d3", 9)
    rrect(c, x - w / 2 - 20, y - 40, w + 40, 130, 40); tinta(c, "#4a8fbc", 9)


def vara(c, hx, hy, t, isca=True):
    tx, ty = hx + 330, hy - 420
    c.move_to(hx - 60, hy + 70); c.line_to(tx, ty); traco(c, 16, "#7a5232"); c.move_to(hx - 60, hy + 70); c.line_to(tx, ty); traco(c, 8, "#b98a5a")
    sw = 60 * math.sin(t * 2.4); lx, ly = tx + sw, ty + 620
    c.move_to(tx, ty); c.curve_to(tx + 10, ty + 200, lx, ly - 250, lx, ly - 70); traco(c, 3)
    if isca: coracao(c, lx, ly, 60 + 5 * math.sin(t * 7))
    return lx, ly


def balao_pergunta(c, x, y, k, t):
    s = ease_out(min(1.0, k / 0.4))
    if s <= 0: return
    c.save(); c.translate(x, y); c.scale(s, s); c.rotate(0.06 * math.sin(t * 4))
    rrect(c, -130, -120, 260, 240, 110); tinta(c, "#ffffff", 9)
    c.move_to(-60, 110); c.line_to(-130, 200); c.line_to(10, 118); tinta(c, "#ffffff", 9)
    c.rectangle(-70, 98, 90, 24); src(c, "#ffffff"); c.fill()
    letreiro(c, "?", 0, 60, 190, "#5fa8d3")
    c.restore()


def tenis(c, x, y, s, t, lado=1):
    c.save(); c.translate(x, y); c.scale(s * lado, s)
    c.move_to(-90, 0); c.curve_to(-100, -70, -40, -95, 0, -90); c.curve_to(40, -60, 110, -50, 120, -10); c.line_to(120, 10); c.line_to(-95, 10)
    c.close_path(); tinta(c, "#ffffff", 7)
    rrect(c, -100, -6, 225, 26, 12); tinta(c, "#e2574c", 6)
    c.move_to(-60, -40); c.line_to(-10, -60); c.line_to(-20, -35); c.line_to(40, -50); traco(c, 7, "#5fa8d3")
    for j in range(3): c.move_to(-20 + j * 16, -88 + j * 8); c.line_to(-4 + j * 16, -78 + j * 8); traco(c, 4)
    c.restore()

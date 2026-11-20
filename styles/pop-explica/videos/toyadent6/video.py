"""Toyadent Ultravioleta 6: "NÃO FUNCIONA ASSIM" (roteiro.md, plano v1).

    python video.py stills            -> storyboard.jpg
    python video.py stills 1.2 5 9.4  -> storyboard nos segundos pedidos
    python video.py audio             -> mix.wav (narração + SFX) e o relatório dos eventos
    python video.py preview 7.6       -> out/preview.mp4 (0 até o segundo pedido, com som)
    python video.py render            -> out/toyadent6.mp4 (metade dos núcleos, prioridade baixa)
"""
import sys, os, json, math, random, shutil
VDIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(VDIR, "..", "..", "engine")); sys.path.insert(0, VDIR)
_BIN = os.path.abspath(os.path.join(VDIR, *[".."] * 5, "ferramentas", "bin"))
if not shutil.which("ffmpeg") and os.path.isdir(_BIN):
    os.environ["PATH"] = _BIN + os.pathsep + os.environ.get("PATH", "")

from popx import *
from risonho import risonho, blend as rblend
from fantoche import fantoche, recipiente, BEBIDAS

SLUG = os.path.basename(VDIR)
AUDIO = os.path.join(VDIR, "narracao.mp3")
MIX = os.path.join(VDIR, "mix.wav")
WORDS = json.load(open(os.path.join(VDIR, "words.json"), encoding="utf-8"))
DUR = audio_duration(AUDIO) + 0.6
PI = math.pi

HIGHLIGHT = {
    "uva": "purple", "clarear": "yellow", "nããão": "red", "não": "red", "neutralização": "blue", "óptica": "blue",
    "café": "orange", "chá": "orange", "açaí": "orange", "amarelado": "yellow", "amarelo": "yellow", "roxo": "purple",
    "roxas": "purple", "branco": "white", "açúcar": "red", "ácido": "red", "mancha": "red", "cárie": "red",
    "toyadent": "purple", "ultravioleta": "purple", "flúor": "blue", "nano-hidroxiapatita": "blue", "esmalte": "blue",
    "link": "yellow",
}
for w in WORDS:
    c = HIGHLIGHT.get(w["w"].strip(".,!?;:").lower())
    if c: w["c"] = c
cap = Captions(WORDS)
cap_baixo = Captions(WORDS, y=1590)                      # no hook a headline ocupa o alto


def _k(w): return w["w"].strip(".,!?;:").lower()


def T(word, n=1):
    hits = [w["s"] for w in WORDS if _k(w) == word.lower()]
    if len(hits) < n: raise KeyError(f"palavra '{word}' (ocorrência {n}) não está no words.json")
    return hits[n - 1]


def T_END(word, n=1):
    hits = [w["e"] for w in WORDS if _k(w) == word.lower()]
    return hits[n - 1]


def lerp(a, b, k): return a + (b - a) * k


# ---------------------------------------------------------------- tempos do hook
T_UVA, T_CLAREAR = T("uva"), T("clarear")
T_GRITO, T_NAO, T_ASSIM = T("nããão"), T("não"), T("assim")
T_STOP, T_COR = T_END("assim"), T("calma")             # disco parando: congela e perde a cor; volta no "Calma"
T_DEIXA, T_ESSA = T("deixa"), T("essa")
FREEZE = .45

# ---------------------------------------------------------------- peças do hook
HL_Y = 250


def headline(ctx, t):
    """POV: A nova moda pra "clarear" os dentes  (base branca, "clarear" no marca-texto). Quadro 0 até "Calma"."""
    out = ease_in_out(prog(t, T_COR + .1, .35))
    if out >= 1: return
    y = HL_Y - 520 * out
    rot = -.025 + .006 * math.sin(t * 2.2)
    ctx.save(); ctx.translate(540, y); ctx.rotate(rot)
    w, h = 940, 250
    soft_shadow(ctx, -w / 2, -h / 2, w, h, 36, a=.28)
    rrect(ctx, -w / 2, -h / 2, w, h, 36); fill(ctx, "#ffffff"); ctx.fill_preserve()
    ctx.set_line_width(9); fill(ctx, INK); ctx.stroke()
    l1 = text_sprite("POV: A NOVA MODA PRA", 62, INK, stroke=0, shadow=False)
    blit(ctx, l1, 0, -52)
    a = text_sprite('"CLAREAR"', 74, INK, stroke=0, shadow=False)
    b = text_sprite("OS DENTES", 74, INK, stroke=0, shadow=False)
    gap = 26; tot = a[1] + gap + b[1]; xa = -tot / 2 + a[1] / 2; xb = tot / 2 - b[1] / 2
    mk = ease_out(prog(t, .15, .35))                       # marca-texto passando
    if mk > 0:
        ctx.save(); ctx.translate(xa - a[1] / 2 - 10, 50); ctx.rotate(-.02)
        rrect(ctx, 0, -40, (a[1] + 20) * mk, 80, 10); fill(ctx, "#ffe135"); ctx.fill(); ctx.restore()
    blit(ctx, a, xa, 48); blit(ctx, b, xb, 48)
    ctx.restore()


def impacto0(ctx, t, cx, cy):
    """Onda de choque e linhas de velocidade atrás do personagem no quadro 0 (retenção)."""
    p = ease_out(prog(t, 0.0, .55))
    if 0 < p < 1:
        ctx.arc(cx, cy, 160 + 1100 * p, 0, 6.28); ctx.set_line_width(46 * (1 - p) + 4)
        ctx.set_source_rgba(1, 1, 1, .7 * (1 - p)); ctx.stroke()
    q = prog(t, 0.0, .7)
    if q < 1:
        rnd = random.Random(11)
        for _ in range(24):
            a = rnd.uniform(0, 6.28); r0 = rnd.uniform(620, 900) - 500 * q; ln = rnd.uniform(160, 320)
            ctx.move_to(cx + math.cos(a) * (r0 + ln), cy + math.sin(a) * (r0 + ln))
            ctx.line_to(cx + math.cos(a) * r0, cy + math.sin(a) * r0)
            ctx.set_line_width(rnd.uniform(6, 14)); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.set_source_rgba(1, 1, 1, .5 * (1 - q)); ctx.stroke()


SRC = (1200, -80)                                           # de onde vem o grito (fora da tela, canto de cima)


def ondas_grito(ctx, t):
    """Ondas de som saindo do canto de cima (fora do quadro), duas rajadas: NÃÃÃO e NÃO FUNCIONA ASSIM."""
    for t0, t1 in ((T_GRITO, T_NAO - .1), (T_NAO, T_STOP)):
        if not (t0 <= t < t1 + .4): continue
        fade = 1 - ease_in_out(prog(t, t1, .4))
        for i in range(6):
            ph = ((t - t0) * 2.4 + i / 6) % 1.0
            r = 150 + 1500 * ph
            ctx.arc(SRC[0], SRC[1], r, PI * .5, PI * 1.05)
            ctx.set_line_width(34 * (1 - ph) + 6); ctx.set_source_rgba(1, 1, 1, .55 * (1 - ph) * fade); ctx.stroke()


def balao_grito(ctx, t):
    """Balão serrilhado "NÃÃÃO!" com rabicho para o canto de onde vem o grito."""
    if not (T_GRITO - .02 <= t < T_NAO + .1): return
    k = pop(t, T_GRITO - .02, .22) * (1 - ease_in_out(prog(t, T_NAO - .08, .16)))
    if k <= .001: return
    cx, cy = 660, 600
    sh = 10 * math.sin(t * 90)
    ctx.save(); ctx.translate(cx + sh, cy + sh * .6); ctx.rotate(-.06); ctx.scale(.85 * k, .85 * k)
    n = 22; pts = []
    for i in range(n * 2):
        a = i * PI / n; r = (1 if i % 2 == 0 else .78)
        pts.append((410 * r * math.cos(a), 210 * r * math.sin(a)))
    for lw, col in ((22, INK), (0, "#ffffff")):
        ctx.move_to(*pts[0])
        for p_ in pts[1:]: ctx.line_to(*p_)
        ctx.close_path()
        if lw: ctx.set_line_width(lw); ctx.set_line_join(cairo.LINE_JOIN_MITER); fill(ctx, col); ctx.stroke_preserve(); ctx.new_path()
        else: fill(ctx, "#fff3a8"); ctx.fill()
    ctx.move_to(250, -120); ctx.line_to(520, -520); ctx.line_to(330, -40); ctx.close_path()   # rabicho
    fill(ctx, "#fff3a8"); ctx.fill_preserve(); ctx.set_line_width(12); fill(ctx, INK); ctx.stroke()
    blit(ctx, text_sprite("NÃÃÃO!", 168, "#ff3b47", stroke=14), 0, 8, 1 + .05 * math.sin(t * 40))
    ctx.restore()


def carimbo(ctx, t):
    """Carimbo "NÃO FUNCIONA ASSIM!" no lugar do balão."""
    if t < T_NAO - .05: return
    k = pop(t, T_NAO - .05, .22) * (1 - ease_in_out(prog(t, T_COR - .05, .25)))
    if k <= .001: return
    ctx.save(); ctx.translate(560, 570); ctx.rotate(-.07); ctx.scale(k, k)
    w, h = 840, 310
    rrect(ctx, -w / 2, -h / 2, w, h, 34); fill(ctx, "#ffffff"); ctx.fill_preserve()
    ctx.set_line_width(18); fill(ctx, "#e02d3c"); ctx.stroke()
    rrect(ctx, -w / 2 + 22, -h / 2 + 22, w - 44, h - 44, 22); ctx.set_line_width(5); fill(ctx, "#e02d3c"); ctx.stroke()
    a = text_sprite("NÃO", 96, "#e02d3c", stroke=0, shadow=False)
    b = text_sprite("FUNCIONA", 96, "#e02d3c", stroke=0, shadow=False)
    tot = a[1] + 30 + b[1]
    blit(ctx, a, -tot / 2 + a[1] / 2, -54)
    blit(ctx, b, tot / 2 - b[1] / 2, -54, pop(t, T("funciona") - .03, .2))
    blit(ctx, text_sprite("ASSIM!", 118, "#e02d3c", stroke=0, shadow=False), 0, 66, pop(t, T_ASSIM - .03, .2))
    ctx.restore()


R_RI = dict(laugh=1, giggle=1, bottle=1, look=(-.7, 0), lid=.5)
R_OLHA = dict(laugh=0, giggle=.35, bottle=1, look=(-.95, -.15), lid=.4, brow=.5, tilt=-.05)
R_SORRI = dict(bottle=1, look=(0, 0), lid=.55, brow=.3, tilt=.06, by=-30)
R_SUSTO = dict(pop=1, gasp=1, cap=1, lean=1, bottle=1, brot=-.55, bx=-30, by=-60, sweat=.3)
R_TREME = dict(pop=.7, gasp=.65, worry=1, sweat=1, cap=.35, lean=.6, bottle=1, brot=-.35, by=-30)
R_CALMA = dict(grin=.35, worry=.7, blush=.8, sweat=.4, look=(.25, -.05), bottle=1, by=230, brot=.05, lid=.45)

R_KEYS = [(0, R_RI), (T_UVA - .05, R_RI), (T_UVA + .2, R_OLHA), (T_CLAREAR - .05, R_OLHA), (T_CLAREAR + .15, R_SORRI),
          (T_GRITO, R_SORRI), (T_GRITO + .1, R_SUSTO), (T_NAO - .05, R_SUSTO), (T_NAO + .2, R_TREME),
          (T_COR, R_TREME), (T_COR + .45, R_CALMA), (99, R_CALMA)]


def r_pose(t):
    for (t0, a), (t1, b) in zip(R_KEYS, R_KEYS[1:]):
        if t0 <= t <= t1:
            k = (t - t0) / (t1 - t0) if t1 > t0 else 1
            return rblend(a, b, ease_out(k) if b in (R_SUSTO, R_TREME) else ease_in_out(k))
    return rblend(R_CALMA, R_CALMA, 1)


def r_lugar(t):
    """Posição e escala: começa colado (scroll stopper), assenta; no grito recua para o fundo; no Calma volta um pouco."""
    z0 = lerp(1.5, 1.0, ease_out(prog(t, 0, .7)))
    x, y, s = 600, 860, 1.05 * z0
    r = ease_out(prog(t, T_GRITO, .3))                      # recuo
    x, y, s = lerp(x, 470, r), lerp(y, 1110, r), lerp(s, .72, r)
    c = ease_in_out(prog(t, T_COR + .1, .6))                # relaxa e volta um pouco
    x, y, s = lerp(x, 540, c), lerp(y, 1000, c), lerp(s, .86, c)
    return x, y, s


def hook(ctx, t):
    x, y, s = r_lugar(t)
    impacto0(ctx, t, x, y)
    ondas_grito(ctx, t)
    E = r_pose(t)
    if T_COR + .6 < t < T_ESSA:                             # concorda sem graça com a cabeça
        E["tilt"] = .06 * math.sin((t - T_COR) * 7)
    if t > T_COR + .8 and (t * 1.1) % 2.9 < .12: E["blink"] = 1
    risonho(ctx, t, x, y, s, **E)
    if t >= T_UVA - .05 and t < T_GRITO:                    # brilho na garrafa
        sparkles(ctx, t, T_UVA - .05, x - 330 * s, y + 140 * s, spread=(110, 160), n=5, seed=4)
    if t >= T_CLAREAR and t < T_GRITO:                      # "ting" nos dentões
        sparkles(ctx, t, T_CLAREAR, x, y + 170 * s, spread=(170, 70), n=4, seed=9)
    balao_grito(ctx, t)
    carimbo(ctx, t)
    headline(ctx, t)


# ---------------------------------------------------------------- corpo: tempos
T_VERD, T_NEUT, T_OPT = T("verdade"), T("neutralização"), T("óptica")
T_CAFE, T_CHA, T_ACAI, T_DEIXAM, T_AMAR1, T_DENTE2 = T("café"), T("chá"), T("açaí"), T("deixam"), T("amarelado"), T("dente", 2)
T_E3, T_CIRC, T_ROXO, T_OPOSTO, T_AMAR = T("e", 3), T("círculo"), T("roxo"), T("oposto"), T("amarelo")
T_DISF, T_OUTRO, T_FORM, T_BRANCO = T("disfarça"), T("outro"), T("formando"), T("branco")
T_SO, T_COR2, T_NAO2, T_ACUC, T_ACID, T_COBRAM = T("só"), T("corante"), T("não", 2), T("açúcar"), T("ácido"), T("cobram")
T_OU, T_TROCA, T_AMAR2, T_MANCHA, T_CARIE = T("ou"), T("troca"), T("amarelado", 2), T("mancha"), T("cárie")
T_FUNC, T_ROXO2, T_FEITO, T_ESCOV = T("funcionar"), T("roxo", 2), T("feito", 2), T("escovação")
T_TOY, T_PART, T_ESCOVADA = T("toyadent"), T("partículas"), T("escovada")
T_SEM, T_FLU, T_NANO, T_PROT = T("sem"), T("flúor"), T("nano-hidroxiapatita"), T("proteger")
T_SE, T_LINK = T("se", 2), T("link")

PRODUTO = pil_to_surface(Image.open(os.path.join(VDIR, "assets", "produto.png")))
DEMO = Clip(os.path.join(VDIR, "assets", "demo.mp4"), w=480, h=680, start=8.4)
PURPLE, PURPLE_HI = "#7b3fe4", "#a57cff"
RYB = ["#ffe135", "#ffc21a", "#ff9a1f", "#ff6a1f", "#f0372d", "#c8246e", "#8e2bbf", "#5a3ad1",
       "#2f6fe0", "#1fa6a0", "#45c255", "#a6d93a"]
UVA = BEBIDAS["suco_uva"][1]


def out_k(t, t1, d=0.25): return 1.0 - ease_in_out(prog(t, t1, d))


def scaled(ctx, cx, cy, k, fn):
    if k <= 0.001: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(k, k); ctx.translate(-cx, -cy); fn(); ctx.restore()


def stroke_ink(ctx, w=8):
    ctx.set_line_width(w); ctx.set_line_join(cairo.LINE_JOIN_ROUND); fill(ctx, INK); ctx.stroke()


def red_x(ctx, cx, cy, k, size=1.0):
    if k <= 0: return
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(.08); ctx.scale(k * size, k * size)
    ctx.arc(0, 0, 175, 0, 6.28); ctx.set_line_width(46); fill(ctx, INK); ctx.stroke_preserve()
    ctx.set_line_width(30); fill(ctx, "#ff3b47"); ctx.stroke()
    ctx.move_to(-122, 122); ctx.line_to(122, -122)
    ctx.set_line_width(46); fill(ctx, INK); ctx.stroke_preserve(); ctx.set_line_width(30); fill(ctx, "#ff3b47"); ctx.stroke()
    ctx.restore()


def garrafa_em_pe(ctx, t, cx, cy, s, k, bravo=0.0):
    """Garrafa genérica de refri de uva em pé (a mesma do hook); bravo > 0 põe carinha de mau."""
    if k <= 0: return
    ctx.save(); ctx.translate(cx, cy + 10 * math.sin(t * 2.3)); ctx.rotate(-.05 * math.sin(t * 1.9)); ctx.scale(s * k, s * k)
    ctx.translate(0, -136)
    recipiente(ctx, "garrafa", UVA, None, t, level=1.0)
    if bravo > 0:
        for sx in (-1, 1):
            ctx.arc(sx * 18, 112, 11, 0, 6.28); fill(ctx, "#ffffff", bravo); ctx.fill()
            ctx.arc(sx * 18 + 2, 115, 5, 0, 6.28); fill(ctx, INK, bravo); ctx.fill()
            ctx.move_to(sx * 34, 92); ctx.line_to(sx * 8, 103); ctx.set_line_width(6); fill(ctx, INK, bravo); ctx.stroke()
        ctx.move_to(-13, 140); ctx.curve_to(-5, 132, 5, 132, 13, 140); ctx.set_line_width(5); fill(ctx, INK, bravo); ctx.stroke()
    ctx.restore()


def color_wheel(ctx, t, cx, cy, r, k, hi_purple, hi_yellow):
    if k <= 0: return
    ctx.save(); ctx.translate(cx, cy); ctx.scale(k, k)
    rot = math.radians(3 * math.sin(t * 1.2))
    for i, col in enumerate(RYB):
        a0 = math.pi + i * math.pi / 6 - math.pi / 12 + rot
        bump = 1 + 0.12 * (hi_yellow if i == 0 else hi_purple if i == 6 else 0)
        ro, ri = r * bump, r * 0.52
        ctx.arc(0, 0, ro, a0, a0 + math.pi / 6); ctx.arc_negative(0, 0, ri, a0 + math.pi / 6, a0); ctx.close_path()
        fill(ctx, col); ctx.fill_preserve(); stroke_ink(ctx, 5)
    pa = min(hi_purple, hi_yellow)
    if pa > 0:
        ctx.set_line_width(10); fill(ctx, INK, pa)
        ctx.move_to(-r * 0.36, 0); ctx.line_to(r * 0.36, 0); ctx.stroke()
        for sgn in (-1, 1):
            ctx.move_to(sgn * r * 0.42, 0); ctx.line_to(sgn * r * 0.28, -16); ctx.line_to(sgn * r * 0.28, 16); ctx.close_path(); ctx.fill()
    ctx.restore()


def venn(ctx, t, cx, cy, r, k, slide, lens):
    """Amarelo e roxo se encontram; o meio clareia ("formando o branco", frase da embalagem)."""
    if k <= 0: return
    d = 260 - 170 * slide
    lx, rx = cx - d * k, cx + d * k; rr = r * k
    ctx.arc(lx, cy, rr, 0, 6.28); fill(ctx, "#ffe135"); ctx.fill_preserve(); stroke_ink(ctx, 7)
    ctx.arc(rx, cy, rr, 0, 6.28); fill(ctx, PURPLE); ctx.fill_preserve(); stroke_ink(ctx, 7)
    if lens > 0:
        ctx.save(); ctx.arc(lx, cy, rr, 0, 6.28); ctx.clip()
        ctx.arc(rx, cy, rr, 0, 6.28); ctx.set_source_rgba(.98, .97, 1, lens); ctx.fill_preserve()
        ctx.set_line_width(7); fill(ctx, INK, lens); ctx.stroke(); ctx.restore()
        if lens > .5: sparkles(ctx, t, T_BRANCO, cx, cy, spread=(60, 120), n=3, seed=7)


def particulas(ctx, t, t0, t1, cx, cy, col, n=14, seed=5, into=True, spread=520):
    if t < t0: return
    rnd = random.Random(seed)
    for i in range(n):
        a = rnd.uniform(0, 6.28); r0 = rnd.uniform(.7, 1) * spread; d0 = rnd.uniform(0, .5)
        p = ease_in_out(prog(t, t0 + d0 * (t1 - t0), (t1 - t0) * .5)) if into else 0
        rr = r0 * (1 - p) + (40 if into else 0)
        x = cx + math.cos(a + .3 * math.sin(t + i)) * rr; y = cy + math.sin(a + .3 * math.sin(t + i)) * rr * .8
        r = rnd.uniform(16, 32) * (1 - .6 * p) * pop(t, t0 + d0 * .3, .25)
        if r <= .5 or (into and p >= 1): continue
        ctx.arc(x, y, r + 3, 0, 6.28); fill(ctx, INK); ctx.fill()
        ctx.arc(x, y, r, 0, 6.28); fill(ctx, col); ctx.fill()
        ctx.arc(x - r * .3, y - r * .3, r * .3, 0, 6.28); ctx.set_source_rgba(1, 1, 1, .6); ctx.fill()


def nota(ctx, t, t0, cx, cy):
    """Notinha de conta caindo: 'MANCHA', 'CÁRIE', 'ESMALTE'."""
    if t < t0: return
    p = prog(t, t0, .45); y = cy - 1100 * (1 - ease_out(p)) + 18 * (1 - p) * math.sin(t * 9)
    rot = -.12 * math.sin((t - t0) * 5) * math.exp(-(t - t0) * 1.5) + .05
    ctx.save(); ctx.translate(cx, y); ctx.rotate(rot)
    w, h = 360, 450
    soft_shadow(ctx, -w / 2, -h / 2, w, h, 6, a=.25)
    ctx.move_to(-w / 2, -h / 2); ctx.line_to(w / 2, -h / 2); ctx.line_to(w / 2, h / 2)
    for i in range(12):
        ctx.line_to(w / 2 - (i + .5) * w / 12, h / 2 + (16 if i % 2 == 0 else 0))
    ctx.line_to(-w / 2, h / 2); ctx.close_path(); fill(ctx, "#fffdf6"); ctx.fill_preserve(); stroke_ink(ctx, 7)
    blit(ctx, text_sprite("CONTA", 56, INK, 900, stroke=0, shadow=False), 0, -h / 2 + 60)
    ctx.move_to(-w / 2 + 30, -h / 2 + 106); ctx.line_to(w / 2 - 30, -h / 2 + 106); ctx.set_line_width(4); ctx.set_dash([10, 8]); fill(ctx, INK); ctx.stroke(); ctx.set_dash([])
    for i, item in enumerate(("MANCHA", "CÁRIE", "ESMALTE")):
        yy = -h / 2 + 165 + i * 82; k = pop(t, t0 + .45 + .18 * i, .22)
        if k > 0:
            blit(ctx, text_sprite(item, 42, "#d62d3a", 900, stroke=0, shadow=False), -w / 2 + 40 + 105, yy, k)
            blit(ctx, text_sprite("X", 42, "#d62d3a", 900, stroke=0, shadow=False), w / 2 - 48, yy, k)
    ctx.restore()


def escova(ctx, t, cx, cy, k, s=1.0):
    """Escova de dentes com pasta roxa, inclinada, escovando no ar."""
    if k <= .001: return
    ctx.save(); ctx.translate(cx + 30 * math.sin(t * 9) * s, cy); ctx.rotate(-.5 + .06 * math.sin(t * 9)); ctx.scale(k * s, k * s)
    rrect(ctx, -330, -32, 520, 64, 32); fill(ctx, "#36c0c9"); ctx.fill_preserve(); stroke_ink(ctx, 9)
    rrect(ctx, -300, -12, 420, 24, 12); ctx.set_source_rgba(1, 1, 1, .35); ctx.fill()
    rrect(ctx, 150, -40, 200, 80, 22); fill(ctx, "#ffffff"); ctx.fill_preserve(); stroke_ink(ctx, 9)
    for i in range(7):                                      # cerdas
        rrect(ctx, 162 + i * 26, -118, 18, 84, 7); fill(ctx, "#e9f6ff"); ctx.fill_preserve(); stroke_ink(ctx, 5)
    ctx.move_to(150, -120); ctx.curve_to(190, -190, 260, -140, 300, -185); ctx.curve_to(340, -150, 360, -130, 350, -115)
    ctx.line_to(150, -115); ctx.close_path(); fill(ctx, PURPLE); ctx.fill_preserve(); stroke_ink(ctx, 8)
    ctx.arc(215, -150, 12, 0, 6.28); ctx.set_source_rgba(1, 1, 1, .6); ctx.fill()
    ctx.restore()


# ---------------------------------------------------------------- corpo: cenas
def s_truque(ctx, t):
    """"Essa moda copia um truque que existe de verdade: a neutralização óptica." """
    gk = pop(t, T_ESSA - .1, .3) * out_k(t, T_NEUT - .25, .25)
    garrafa_em_pe(ctx, t, 330, 1060, 2.1, gk)
    if gk > 0 and t >= T("truque") - .1:
        scaled(ctx, 770, 880, 1.4 * gk, lambda: seal(ctx, t, T("truque") - .05, 770, 880, ("TRUQUE", "REAL"), r=120))
    if gk > 0: sparkles(ctx, t, T("moda"), 330, 1000, spread=(150, 260), n=5, seed=12)
    if t >= T_NEUT - .15:
        particulas(ctx, t, T_OPT, T_OPT + 3, 540, 980, PURPLE_HI, n=6, seed=21, into=False, spread=500)
        particulas(ctx, t, T_OPT + .1, T_OPT + 3, 540, 980, "#ffe135", n=6, seed=27, into=False, spread=500)
        pill(ctx, t, T_NEUT - .1, 540, 900, "NEUTRALIZAÇÃO", bg="#1f5f8a", fg="#ffffff", size=78)
        pill(ctx, t, T_OPT - .05, 540, 1060, "ÓPTICA", bg="#ffffff", fg="#1f5f8a", size=78)


def s_amarelado(ctx, t):
    """Cortes rápidos espelhados (café, chá, açaí) e o dente amarelando."""
    if t < T_DEIXAM:
        who, d = ("ele", "cafe") if t < T_CHA else ("ela", "cha") if t < T_ACAI else ("ele", "acai")
        fantoche(ctx, t, 610, 1100, 1.05, who, turn=0, open=.75, tilt=-.2, drink=d, gulp_rate=1.6, flip=True)
        return
    k = pop(t, T_DEIXAM, .3)
    dirt = ease_in_out(prog(t, T_AMAR1, T_DENTE2 + .3 - T_AMAR1))
    particulas(ctx, t, T_DEIXAM - .1, T_DENTE2 + .2, 540, 940, "#d9a520", n=16, seed=14)
    scaled(ctx, 540, 940, k, lambda: tooth(ctx, t, 540, 940, 1.8, mood="sad" if dirt > .4 else "worried", dirt=dirt))
    if t >= T_AMAR1: pill(ctx, t, T_AMAR1, 540, 1470, "TOM AMARELADO", bg="#ffe135", fg=INK, size=50)


def s_circulo(ctx, t):
    """Círculo das cores: roxo oposto do amarelo; um disfarça o outro, o meio clareia."""
    cy = 900
    ck = pop(t, T_CIRC - .2, .3)
    if ck > 0.001:
        ctx.save(); ctx.translate(540, cy); ctx.scale(ck, ck); ctx.translate(-540, -cy)
        soft_shadow(ctx, 120, cy - 310, 840, 620, 44, a=0.22)
        rrect(ctx, 120, cy - 310, 840, 620, 44); fill(ctx, "#fff8e8"); ctx.fill()
        blit(ctx, text_sprite("CÍRCULO DAS CORES", 40, "#2a2238", 900, stroke=0, shadow=False), 540, cy - 258)
        ctx.restore()
    hp, hy = pop(t, T_ROXO, .3), pop(t, T_AMAR, .3)
    wk = ck * out_k(t, T_DISF - .1, .3)
    color_wheel(ctx, t, 540, cy + 15, 205, wk, min(1, hp), min(1, hy) if t >= T_OPOSTO else 0)
    vk = pop(t, T_DISF - .05, .3)
    slide = ease_in_out(prog(t, T_DISF + .1, .55)); lens = ease_in_out(prog(t, T_FORM, .6))
    venn(ctx, t, 540, cy + 20, 165, vk, slide, lens)
    if t < T_DISF - .05:
        pill(ctx, t, T_ROXO + .05, 810, cy + 240, "ROXO", bg=PURPLE, fg="#ffffff", size=40)
        pill(ctx, t, T_AMAR + .05, 270, cy + 240, "AMARELO", bg="#ffe135", fg=INK, size=40)
    if t >= T_BRANCO - .05:
        pill(ctx, t, T_BRANCO - .05, 540, cy + 420, "AMARELO + ROXO = BRANCO", bg="#ffffff", fg=INK, size=44)


def s_refri(ctx, t):
    """O corante do refri não foi feito pra isso (X); açúcar e ácido batem no dente; a conta cai."""
    m = ease_in_out(prog(t, T_ACUC - .35, .4))              # garrafa vai para o canto de cima, à direita
    gx, gy, gs = 540 + (860 - 540) * m, 1040 + (690 - 1040) * m, 2.2 + (.8 - 2.2) * m
    garrafa_em_pe(ctx, t, gx, gy, gs, pop(t, T_SO - .1, .3), bravo=ease_out(prog(t, T_COR2, .3)))
    red_x(ctx, gx, gy - 20 * (1 - m), pop(t, T_NAO2 + .02, .25), (1 - .5 * m) * 1.05)
    if t >= T_ACUC - .3:
        hit_ = max(0.0, 1 - abs(t - T_ACUC - .05) / .15, 1 - abs(t - T_ACID - .05) / .15)
        sx = 18 * hit_ * math.sin(t * 70)
        tk = pop(t, T_ACUC - .3, .3)
        scaled(ctx, 380, 1150, tk, lambda: tooth(ctx, t, 380 + sx, 1150, 1.5, mood="sad", dirt=.75))
        pill(ctx, t, T_ACUC, 780, 1560, "AÇÚCAR", bg="#ffffff", fg="#d62d3a", size=52)
        pill(ctx, t, T_ACID, 290, 1560, "ÁCIDO", bg="#7bd04a", fg=INK, size=52)
        nota(ctx, t, T_COBRAM - .05, 780, 1200)


R_OU = dict(grin=1, bottle=1, look=(0, 0), lid=.55, brow=.3, by=-20)
R_OU_MANCHA = dict(grin=1, bottle=1, look=(.4, .5), worry=.8, sweat=.4, stain=1.6, lid=.3, pop=.3)
R_OU_CARIE = dict(grin=.55, gasp=.25, bottle=1, look=(.4, .6), worry=1, sweat=1, stain=1.6, carie=1, pop=.6, brot=-.3, lean=.3)


def s_ouseja(ctx, t):
    """Callback: o Risonho com o sorrisão amarelo; "mancha" mancha os dentões, "cárie" abre o buraquinho."""
    if t < T_MANCHA: E = rblend(R_OU, R_OU, 1)
    elif t < T_CARIE: E = rblend(R_OU, R_OU_MANCHA, ease_out(prog(t, T_MANCHA, .3)))
    else: E = rblend(R_OU_MANCHA, R_OU_CARIE, ease_out(prog(t, T_CARIE, .25)))
    if t < T_MANCHA and (t * 1.1) % 2.7 < .12: E["blink"] = 1
    risonho(ctx, t, 560, 980, 1.0, **E)
    if T_AMAR2 - .05 <= t < T_MANCHA:
        sparkles(ctx, t, T_AMAR2 - .05, 560, 1150, spread=(170, 60), n=3, seed=31)
    pill(ctx, t, T_MANCHA, 330, 460, "MANCHA", bg="#ffffff", fg="#d62d3a", size=54)
    pill(ctx, t, T_CARIE, 760, 460, "CÁRIE", bg="#d62d3a", fg="#ffffff", size=54)


def s_feito(ctx, t):
    """Partículas roxas se juntam numa bola roxa; a escova com pasta roxa entra em "escovação"."""
    particulas(ctx, t, T_FUNC - .1, T_FEITO + .3, 540, 900, PURPLE_HI, n=22, seed=33, spread=560)
    bk = pop(t, T_ROXO2, .3)
    if bk > 0:
        bx, by = 540 - 180 * ease_in_out(prog(t, T_ESCOV - .3, .35)), 900
        glow(ctx, bx, by, 360 * bk, a=.6)
        ctx.arc(bx, by, 160 * bk * (1 + .05 * math.sin(t * 8)), 0, 6.28); fill(ctx, PURPLE); ctx.fill_preserve(); stroke_ink(ctx, 9)
        ctx.arc(bx - 48, by - 52, 42 * bk, 0, 6.28); ctx.set_source_rgba(1, 1, 1, .55); ctx.fill()
        if t >= T_FEITO: sparkles(ctx, t, T_FEITO, bx, by, spread=(210, 210), n=6, seed=5)
    escova(ctx, t, 640, 1260, pop(t, T_ESCOV - .1, .3), 1.0)


def s_produto(ctx, t):
    """Produto à direita; demo à esquerda; composição em pílulas à esquerda."""
    e1 = ease_in_out(prog(t, T_PART - .3, .4))              # produto: centro -> direita
    cx, cy, h = 540 + (840 - 540) * e1, 960 + (1000 - 960) * e1, 900 + (560 - 900) * e1
    if t < T_PART: sparkles(ctx, t, T_TOY + .05, cx, cy, spread=(240, 380), n=9, seed=13)
    else: particulas(ctx, t, T_PART, T_PART + 5, cx, cy, PURPLE_HI, n=10, seed=41, into=False, spread=300)
    product(ctx, t, T_TOY - .02, cx, cy, img=PRODUTO, h=h)
    dk = out_k(t, T_SEM - .3, .25)
    if dk > 0 and t >= T_PART - .1:
        scaled(ctx, 330, 950, dk, lambda: clip_card(ctx, t, T_PART - .05, DEMO, 330, 950, border=12, radius=30, tilt=-3))
        if t >= T_ESCOVADA - .05:
            scaled(ctx, 330, 1380, dk, lambda: pill(ctx, t, T_ESCOVADA - .05, 330, 1380, "A CADA ESCOVADA", bg="#ffd23f", fg=INK, size=40))
    if t >= T_SEM - .1:
        items = (("SEM AGENTE CLAREADOR", T_SEM), ("FLÚOR", T_FLU), ("NANO-HIDROXIAPATITA", T_NANO), ("PROTEGE O ESMALTE", T_PROT))
        for i, (txt, t0) in enumerate(items):
            pill(ctx, t, t0, 330, 720 + i * 170, txt, size=40, icon="check")


R_FIM = dict(grin=.3, blush=.6, look=(.7, -.5), lid=.4, brow=.4)


def s_final(ctx, t):
    product(ctx, t, T_SE - .05, 540, 860, img=PRODUTO, h=800)
    sparkles(ctx, t, T_SE, 540, 860, spread=(260, 380), n=8, seed=18)
    cta(ctx, t, T_SE + .25, 540, 1440, "LINK AQUI NO CANTO")
    rk = ease_out(prog(t, T_SE + .5, .45))                 # o Risonho espia do canto, sem graça
    if rk > 0:
        risonho(ctx, t, 1200 - 220 * rk, 1720, .5, **rblend(R_FIM, R_FIM, 1))


# ---------------------------------------------------------------- disco parando + tremor
def tempo_visual(t):
    if T_STOP <= t < T_COR:
        u = prog(t, T_STOP, FREEZE); return T_STOP + FREEZE * (u - u * u / 2)
    return t


def saturacao(t):
    if T_STOP <= t < T_COR: return 1 - ease_out(prog(t, T_STOP, .35))
    return 1.0


def tremor(t):
    """Tela tremendo nos dois gritos (forte no começo de cada rajada)."""
    a = 0.0
    for t0, t1, amp in ((T_GRITO, T_NAO - .1, 34), (T_NAO, T_STOP, 22)):
        if t0 <= t < t1 + .2: a = max(a, amp * (1 - .6 * prog(t, t0, t1 - t0)) * (1 - prog(t, t1, .2)))
    if t < .35: a = max(a, 16 * (1 - prog(t, 0, .35)))
    return a


SCENES = [
    {"t": 0, "theme": "purple", "draw": hook},
    {"t": T_GRITO, "theme": "red", "draw": hook, "d": 0},
    {"t": T_COR, "theme": "purple", "draw": hook, "d": 0},
    {"t": T_ESSA - .2, "theme": "teal", "draw": s_truque, "origin": (540, 1000), "bg": dict(rays=16, spin=-1)},
    {"t": T_CAFE - .12, "theme": "orange", "draw": s_amarelado, "origin": (610, 900), "bg": dict(rays=24, spin=-1, speed=7)},
    {"t": T_E3 - .05, "theme": "blue", "draw": s_circulo, "origin": (540, 900), "bg": dict(rays=14, speed=4)},
    {"t": T_SO - .1, "theme": "red", "draw": s_refri, "origin": (540, 1000), "bg": dict(rays=18, spin=-1)},
    {"t": T_OU - .1, "theme": "orange", "draw": s_ouseja, "origin": (560, 900), "bg": dict(rays=22, speed=6)},
    {"t": T_FUNC - .45, "theme": "blue", "draw": s_feito, "origin": (540, 900), "bg": dict(rays=16, spin=-1)},
    {"t": T_TOY - .3, "theme": "teal", "draw": s_produto, "origin": (540, 960), "bg": dict(rays=20, spin=-1, speed=6)},
    {"t": T_SE - .15, "theme": "purple", "draw": s_final, "origin": (540, 860), "bg": dict(rays=24, speed=4)},
]


def frame(ctx, t):
    tv = tempo_visual(t)
    a = tremor(tv)
    if a > 0:
        ctx.save(); ctx.translate(540, 960); ctx.scale(1.06, 1.06); ctx.translate(-540, -960)
        ctx.translate(a * math.sin(tv * 97), a * .7 * math.cos(tv * 83))
    timeline(ctx, tv, SCENES)
    if a > 0: ctx.restore()
    sat = saturacao(t)
    if sat < 1:
        ctx.set_operator(cairo.OPERATOR_HSL_SATURATION); ctx.set_source_rgba(.5, .5, .5, 1 - sat); ctx.paint()
        ctx.set_operator(cairo.OPERATOR_OVER); ctx.set_source_rgba(0, 0, 0, .18 * (1 - sat)); ctx.paint()
    if not (T_GRITO - .02 <= t < T_COR):                    # balão e carimbo já dizem as palavras
        (cap_baixo if t < T_ESSA - .1 else cap).draw(ctx, t)


# ---------------------------------------------------------------- som
SFX_ROOT = os.path.abspath(os.path.join(VDIR, *[".."] * 5, "binarios", "sfx"))
SR = 48000
QUICK = "01_impacts/Quick_Impact_01.wav"
POP = "08_cartoon_comedia/CARTOON POP.mp3"
POPS10 = "08_cartoon_comedia/Pop Sound Effects.wav"
POPS10_AT = (0.183, 1.025, 1.972, 2.995, 3.943, 4.910, 5.751, 6.699, 7.722, 8.670)
SWISH = "02_whooshes/Fast Swish.wav"
BOOM, WOOSH = "04_drops_bass/Bass Boom.mp3", "02_whooshes/Bass_Swoosh.mp3"
GLEAM = "11_magia_energia/Gleams_01.mp3"
BASS = "02_whooshes/Bass Whoosh Sound Effect By Techno.mp3"
DRINK = os.path.join(VDIR, "audio_src", "drink.mp3")     # SFX do Arthur: 4 goles separados
DRINK_AT = (1.24, 2.18, 3.22, 4.06)
DISCO = os.path.join(VDIR, "audio_src", "disco_parando.mp3")     # 6,30–7,04 s: o disco desacelerando


def hit(rel, t, gain, **o): return (rel, t, gain, o)


def pops(*ts, g=-14):
    out = []
    for i, x in enumerate(ts):
        if i % 2 == 0: out.append(hit(POP, x, g, pitch=(0.94, 1.06)[(i // 2) % 2]))
        else: out.append(hit(POPS10, x, g, clip=POPS10_AT[(i // 2) % 10], len=.35))
    return out


def sfx_events():
    return [
        hit(BOOM, 0.0, -11), hit(QUICK, 0.02, -12), *pops(0.04, g=-16), hit(WOOSH, 0.04, -16, len=.9, fade=.3),
        *pops(.2, g=-17),                                                    # marca-texto da headline
        hit(GLEAM, T_UVA - .05, -17, len=.9, fade=.4),
        hit(GLEAM, T_CLAREAR, -15, len=.8, fade=.4), *pops(T_CLAREAR + .05, g=-16),
        # grito
        hit(BOOM, T_GRITO, -9), hit(QUICK, T_GRITO, -9), hit(SWISH, T_GRITO + .03, -13),
        hit(QUICK, T_NAO - .05, -10), *pops(T_NAO - .03, T_ASSIM - .03, g=-14),
        hit(DISCO, T_STOP, -9, clip=6.30, len=.8, fade=.12),
        hit(QUICK, T_COR, -13), *pops(T_COR + .02, g=-16),
        # explicação
        hit(SWISH, T_ESSA - .2, -15), *pops(T_ESSA - .1, T("truque") - .05, T_NEUT - .1, T_OPT - .05),
        hit(SWISH, T_CAFE - .12, -15),
        *[hit(DRINK, x, -15, clip=DRINK_AT[i], len=.4, fade=.08) for i, x in enumerate((T_CAFE, T_CHA, T_ACAI))],
        *pops(T_DEIXAM, T_AMAR1, g=-14),
        hit(SWISH, T_E3 - .05, -15), *pops(T_CIRC - .2, T_ROXO + .05, T_AMAR + .05), hit(SWISH, T_DISF + .1, -16),
        hit(GLEAM, T_FORM + .1, -16, len=1.0, fade=.4), *pops(T_BRANCO - .05, g=-14),
        # refri
        hit(SWISH, T_SO - .1, -15), *pops(T_SO - .1, g=-14), hit(QUICK, T_NAO2 + .02, -8),
        hit(QUICK, T_ACUC, -12), *pops(T_ACUC + .01, g=-15), hit(QUICK, T_ACID, -12), *pops(T_ACID + .01, g=-15),
        hit(SWISH, T_COBRAM - .05, -14), *pops(T_COBRAM + .42, T_COBRAM + .6, T_COBRAM + .78, g=-16),
        # ou seja (Risonho)
        hit(SWISH, T_OU - .1, -15), hit(GLEAM, T_AMAR2, -17, len=.7, fade=.3),
        hit(QUICK, T_MANCHA, -11), *pops(T_MANCHA + .02, g=-14), hit(QUICK, T_CARIE, -9), *pops(T_CARIE + .02, g=-14),
        # produto
        hit(SWISH, T_FUNC - .45, -15), *pops(T_ROXO2, g=-14), hit(GLEAM, T_FEITO + .1, -18, len=1.2, fade=.5),
        hit(SWISH, T_ESCOV - .1, -16), *pops(T_ESCOV - .05, g=-15),
        hit(BASS, T_TOY - .12, -10), hit(QUICK, T_TOY, -9),
        *pops(T_PART - .05, T_ESCOVADA - .05, T_SEM, T_FLU, T_NANO, T_PROT),
        # CTA
        hit(BASS, T_SE - .15, -12), *pops(T_SE + .25, T_LINK - .05, g=-14), hit(SWISH, T_SE + .5, -18),
    ]


def load_audio(path):
    c = av.open(path)
    rs = av.AudioResampler(format="fltp", layout="stereo", rate=SR)
    ch = [o.to_ndarray() for fr in c.decode(audio=0) for o in rs.resample(fr)] + [o.to_ndarray() for o in rs.resample(None)]
    c.close()
    return np.concatenate(ch, axis=1).astype(np.float32)


def build_audio(report=False):
    n = int(DUR * SR)
    mixb = np.zeros((2, n), np.float32)
    voice = load_audio(AUDIO); voice *= 0.8 / np.abs(voice).max()
    mixb[:, :min(n, voice.shape[1])] += voice[:, :n]
    cache = {}
    for rel, t, gain, o in sfx_events():
        if rel not in cache:
            x = load_audio(os.path.join(SFX_ROOT, rel)); x /= np.abs(x).max() + 1e-9
            cache[rel] = (x, int(np.argmax(np.abs(x).max(0) > 0.3)) / SR)
        x, att = cache[rel]
        if o.get("pitch", 1.0) != 1.0:
            p = o["pitch"]; idx = np.arange(0, x.shape[1] - 1, p)
            x = np.stack([np.interp(idx, np.arange(x.shape[1]), c) for c in x]).astype(np.float32); att /= p
        if "clip" in o:
            s0 = int(max(0, o["clip"] - .02) * SR); seg = x[:, s0:s0 + int(o["len"] * SR)].copy(); at = .02
        else:
            at = o.get("at", att)
            seg = x[:, :int(o["len"] * SR)].copy() if "len" in o else x.copy()
        f = int(o.get("fade", 0.05) * SR)
        if f and seg.shape[1] > f: seg[:, -f:] *= np.linspace(1, 0, f, dtype=np.float32)
        i0 = int((t - at) * SR)
        if i0 < 0: seg = seg[:, -i0:]; i0 = 0
        i1 = min(n, i0 + seg.shape[1])
        mixb[:, i0:i1] += seg[:, :i1 - i0] * 10 ** (gain / 20)
        if report: print(f"{t:6.2f}s  {gain:4d} dB  {rel}")
    a = np.abs(mixb); th, kn = 0.70, 0.25                     # limitador suave: nada passa de 0,95
    mixb = np.where(a > th, np.sign(mixb) * (th + kn * np.tanh((a - th) / kn)), mixb).astype(np.float32)
    return mixb


def write_wav(path, x):
    c = av.open(path, "w"); s = c.add_stream("pcm_s16le", rate=SR); s.layout = "stereo"
    fr = av.AudioFrame.from_ndarray(np.ascontiguousarray((x * 32767).astype(np.int16).T.reshape(1, -1)), format="s16", layout="stereo")
    fr.sample_rate = SR
    for p in s.encode(fr): c.mux(p)
    for p in s.encode(None): c.mux(p)
    c.close()


def low_priority():
    try:
        import ctypes
        k = ctypes.windll.kernel32; k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)   # BELOW_NORMAL
    except Exception:
        pass


import av  # noqa: E402

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "stills"
    os.makedirs(os.path.join(VDIR, "out"), exist_ok=True)
    if mode == "stills":
        times = [float(x) for x in sys.argv[2:]] or None
        print(storyboard(frame, DUR, os.path.join(VDIR, "storyboard.jpg"), times=times))
    elif mode == "preview":
        low_priority(); write_wav(MIX, build_audio())
        end = float(sys.argv[2]) if len(sys.argv) > 2 else 7.6
        out = os.path.join(VDIR, "out", "preview.mp4")
        render(frame, end, out, audio=MIX); print(out)
    elif mode == "audio":
        write_wav(MIX, build_audio(report=True)); print(MIX)
    elif mode == "render":
        low_priority(); write_wav(MIX, build_audio())
        out = os.path.join(VDIR, "out", f"{SLUG}.mp4")
        print(render_parallel(__file__, DUR, out, audio=MIX, workers=max(1, os.cpu_count() // 2)))

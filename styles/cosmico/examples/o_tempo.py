"""Exemplo do estilo cosmico: protótipo "O Tempo" (cosmos1, aprovado em 2026-11-20 como prova do estilo).

    python examples/o_tempo.py --sheet                 folha de contato, tempos simulados (sem voz)
    python examples/o_tempo.py saida.mp4               vídeo mudo, tempos simulados
    python examples/o_tempo.py saida.mp4 --falas DIR   com as vozes do cosmos1 (DIR = binarios/videos/cosmos1/falas)

Mostra o padrão de um vídeo do estilo: o ser cósmico (aqui, uma ampulheta de galáxia) é específico do vídeo e
fica no script; câmera e estado de cada plano saem de `plano(t)`; o motor faz céu, brilho, legenda e passagens.
"""
import os, sys, math
import numpy as np, cairo
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
from cosmico import *  # noqa: F401,F403

FALAS = ["Você é a Morte?", "Não. Eu sou o seu Tempo.", "Meu tempo?",
         "Tudo o que você tinha pra gastar. Cada segundo passou por aqui.", "E quanto sobrou?", "Olha você mesmo."]
a = sys.argv[1:]
if "--falas" in a:
    LINHAS, DUR = falas_de_align(a[a.index("--falas") + 1], len(FALAS))
else:
    LINHAS, DUR = falas_simuladas(FALAS)
WORDS = [w for l in LINHAS for w in l["words"]]
L = {l["n"]: l["start"] for l in LINHAS}
CORTES = [L[n] - 0.05 for n in (2, 3, 4, 5)]
T_CADA = next(w["s"] for w in WORDS if w["w"] == "Cada")

# ---------------------------------------------------------------------------- ser cósmico deste vídeo: ampulheta
HG = (540, 650); TOPO, BASE, LARG = -720, 720, 380
BOY = (540, 1990, 0.9)

def ampulheta(c):
    c.move_to(-LARG + 10, TOPO)
    c.curve_to(-LARG - 70, -330, -70, -150, -34, -18); c.line_to(-34, 18)
    c.curve_to(-70, 150, -LARG - 70, 330, -LARG + 10, BASE)
    c.curve_to(-150, BASE + 25, 150, BASE + 25, LARG - 10, BASE)
    c.curve_to(LARG + 70, 330, 70, 150, 34, 18); c.line_to(34, -18)
    c.curve_to(70, -150, LARG + 70, -330, LARG - 10, TOPO)
    c.curve_to(150, TOPO - 25, -150, TOPO - 25, -LARG + 10, TOPO); c.close_path()

_r = np.random.default_rng(21)
def _monte(n, y_base, altura, larg):
    pts = []
    while len(pts) < n:
        x = _r.uniform(-larg, larg); y = _r.uniform(y_base - altura, y_base)
        if y > y_base - altura * (1 - (x / larg) ** 2) ** 1.2: pts.append((x, y, _r.uniform(1.5, 4.5), _r.uniform(0, 6.28)))
    return pts
MONTE = _monte(700, BASE - 8, 330, LARG - 25)          # tempo gasto
PUNHADO = _monte(38, -40, 80, 150)                      # o que sobrou
FIO = [(_r.uniform(-6, 6), _r.uniform(0, 1), _r.uniform(1.5, 3.2)) for _ in range(70)]

def desenha_ampulheta(ctx, gl, t, tex, alpha, olhar, piscar, brilho):
    if alpha <= 0.01: return
    for c in (ctx, gl): c.save(); c.translate(*HG)
    vidro_galaxia(ctx, ampulheta, tex, t, alpha)
    contorno_brilho(gl, ampulheta, alpha)
    ctx.save(); ampulheta(ctx); ctx.clip()
    ctx.move_to(-LARG + 25, BASE - 8)
    for i in range(41):
        x = -LARG + 25 + i * (2 * (LARG - 25)) / 40
        ctx.line_to(x, BASE - 8 - 330 * max(0, 1 - (x / (LARG - 25)) ** 2) ** 1.2)
    ctx.close_path()
    src(ctx, linear(0, BASE - 340, 0, BASE, [(0, hex2("#ffe9a8", 0.55 * alpha)), (1, hex2("#c77dff", 0.35 * alpha))])); ctx.fill()
    ctx.restore()
    for c, g in ((ctx, False), (gl, True)):
        k = 1.6 if g else 1.0
        for x, y, r, f in MONTE:
            c.arc(x, y, r * k, 0, 6.283)
            c.set_source_rgba(1, 0.93, 0.7, alpha * (0.6 + 0.4 * math.sin(t * 3 + f)) * (0.55 + brilho * 0.45) * (0.5 if g else 1)); c.fill()
        for x, y, r, f in PUNHADO:
            c.arc(x, y, r * k, 0, 6.283); c.set_source_rgba(1, 0.95, 0.75, alpha * (0.6 + 0.4 * math.sin(t * 4 + f))); c.fill()
        for dx, ph, r in FIO:
            c.arc(dx, -20 + ((ph + t * 0.55) % 1.0) * (BASE - 300), r * k, 0, 6.283); c.set_source_rgba(1, 0.95, 0.8, alpha * 0.9); c.fill()
        for yy in (TOPO - 30, BASE - 2):                # tampas douradas
            rrect(c, -LARG - 40, yy, 2 * LARG + 80, 34, 14)
            if g: c.set_source_rgba(1, 0.8, 0.4, 0.5 * alpha)
            else: src(c, linear(0, yy, 0, yy + 34, [(0, hex2("#ffe08a", alpha)), (0.5, hex2("#f2a93b", alpha)), (1, hex2("#a8641b", alpha))]))
            c.fill()
    rosto_cosmico(ctx, 0, -470, 1.0, alpha, olhar, piscar)
    for c in (ctx, gl): c.restore()

# ---------------------------------------------------------------------------- planos
def plano(t):
    st = dict(hg=0.0, olhar_hg=(0, 0.2), piscar=0.0, brilho=0.0, cone=1.0, pose=dict(olhar=(0.1, -1), curioso=1.0, luz=0.5))
    if t < CORTES[0]:                                   # 1. "Você é a Morte?"
        x = t / CORTES[0]
        st["cam"] = (540, lerp(1560, 1520, x), lerp(1.12, 1.2, ease(x)))
        st["escuro"] = 0.4 * (1 - min(1, t / 0.3))
    elif t < CORTES[1]:                                 # 2. "Não. Eu sou o seu Tempo." — o ser aparece, câmera sobe
        x = (t - L[2]) / (L[3] - L[2]); k = ease((t - CORTES[0]) / 1.0)
        st["cam"] = (540, lerp(1480, 930, k), lerp(1.05, 0.87, k) + 0.03 * x)
        st["hg"] = ease((t - CORTES[0]) / 0.6); st["olhar_hg"] = (0, lerp(-0.3, 0.6, k)); st["cone"] = 1 - 0.5 * k
        st["pose"] = dict(olhar=(0, -1), susto=0.25, luz=0.6)
        tb = t - (L[2] + 1.6); st["piscar"] = max(0, 1 - abs(tb) / 0.07)
    elif t < CORTES[2]:                                 # 3. "Meu tempo?" — close no susto, tremor curto
        x = (t - L[3]) / (L[4] - L[3])
        st["cam"] = (540 + 6 * max(0, 1 - (t - L[3]) / 0.25) * math.sin(t * 90), 1450, lerp(2.3, 2.55, ease(x)))
        st["hg"] = 1.0; st["cone"] = 0.5; st["pose"] = dict(olhar=(0, -1), susto=1.0, luz=1.0)
    elif t < CORTES[3]:                                 # 4. "Tudo o que você tinha pra gastar…" — desce pelo fio
        x = (t - L[4]) / (L[5] - L[4])
        st["cam"] = (540, lerp(1150, 1470, ease(x)), lerp(0.95, 1.03, x))
        st["hg"] = 1.0; st["cone"] = 0.4; st["olhar_hg"] = (0.1, 0.8); st["brilho"] = ease((t - T_CADA) / 0.5)
        st["pose"] = dict(olhar=(0, -1), susto=0.4, luz=0.7)
    else:                                               # 5–6. "E quanto sobrou?" / "Olha você mesmo."
        x = (t - L[5]) / (DUR - L[5]); olha = ease((t - L[6]) / 0.4)
        st["cam"] = (540, lerp(470, 560, ease(x)), lerp(1.85, 2.2, ease(x)))
        st["hg"] = 1.0; st["cone"] = 0.3; st["olhar_hg"] = (lerp(0, 0.2, olha), lerp(0.2, 1.0, olha))
        st["pose"] = dict(olhar=(0, -1), susto=0.3, luz=0.4)
    return st

def desenhar(ctx, gl, t, st, rec):
    bx, by, be = BOY
    cone_de_luz(ctx, gl, bx, by, st["cone"])
    desenha_ampulheta(ctx, gl, t, rec["tex"], st["hg"], st["olhar_hg"], st["piscar"], st["brilho"])
    protagonista(ctx, gl, t, bx, by, be, st["pose"])

if __name__ == "__main__":
    r = Render(plano, desenhar, LINHAS, DUR, CORTES)
    print(f"duração {DUR:.2f}s")
    if "--sheet" in a:
        r.folha(os.path.join(os.path.dirname(os.path.abspath(__file__)), "o_tempo_sheet.jpg")); sys.exit()
    saida = next((x for x in a if x.endswith(".mp4")), "o_tempo.mp4")
    wav = None
    if "--falas" in a:
        sfx = os.path.join(REPO, "..", "binarios", "sfx")
        wav = saida[:-4] + ".wav"
        mix(wav, DUR, LINHAS, os.path.join(sfx, "06_ambiencia", "Drone Ethereal Space.wav"),
            sfx=[(os.path.join(sfx, "02_whooshes", "Epic_Swishes_Simple_01.wav"), c - 0.25, 0.35, 0.1) for c in CORTES[1:]]
                + [(os.path.join(sfx, "11_magia_energia", "Time_Freeze_01.wav"), L[2] - 0.15, 0.45, 0.3),
                   (os.path.join(sfx, "11_magia_energia", "Gleams_03.mp3"), T_CADA, 0.35, 0.3)])
    r.video(saida, wav)

"""Exemplo do estilo causo: protótipo "A conta de luz da Cida" (história original, sem marca, sem voz).

    python examples/conta_de_luz.py --sheet        folha de contato (tempos simulados)
    python examples/conta_de_luz.py saida.mp4      vídeo mudo

Seis planos, um corte a cada ~2 s: susto em close → conta em primeira pessoa → "volta um pouco" (VHS) na frente
da casa → mão puxando o plugue → relógio de luz → close no disco girando.
"""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
from causo import *  # noqa: F401,F403

FALAS = ["A conta de luz dobrou.", "E a Cida nem tem ar-condicionado.", "Mas calma, volta um pouco.",
         "Ela desligou tudo da tomada", "e foi olhar o relógio de luz.", "Tudo desligado, e o disco girando."]
LINHAS, DUR = falas_simuladas(FALAS)
L = {l["n"]: l["start"] for l in LINHAS}
CIDA = dict(penteado="coque", cabelo="#3b2620", camisa="#e3895b", camisa2="#c9714a", calca="#3c4f7c")
CORTES = [L[2] - 0.08, L[3] - 0.08, L[4] - 0.08, L[5] - 0.08, L[6] - 0.08]

def cena(t):
    for i, c in enumerate(CORTES):
        if t < c: return i, (t - (CORTES[i - 1] if i else 0.0))
    return len(CORTES), t - CORTES[-1]

def plano(t):
    n, dt = cena(t)
    if n == 0:   # close no susto: entra empurrando a câmera desde o quadro 0 (scrollstopper)
        return dict(cam=(540, 900, lerp(1.0, 1.16, ease_out(dt / 0.45)) + 0.02 * dt), cap_y=330,
                    tremor=6 * max(0, 1 - dt / 0.5), glitch=8 * max(0, 1 - dt / 0.12))
    if n == 1:   # conta em primeira pessoa
        return dict(cam=(540, 960, lerp(1.0, 1.08, ease(dt / 2.2))), cap_y=1640, tremor=2.0)
    if n == 2:   # volta um pouco
        return dict(cam=(lerp(500, 600, dt / 2), 1180, 1.05), cap_y=1500, vhs=max(0.0, 1 - max(0, dt - 1.0) / 0.4))
    if n == 3:   # tomada
        return dict(cam=(560, 960, lerp(1.12, 1.0, ease_out(dt / 0.6))), cap_y=1500)
    if n == 4:   # relógio de luz
        return dict(cam=(560, 960, lerp(0.92, 1.02, ease(dt / 1.8))), cap_y=1640)
    return dict(cam=(540, 1020, lerp(1.7, 1.85, ease(dt / 2.0))), cap_y=1560)

def camadas(t, st):
    n, dt = cena(t)
    if n == 0:
        return [(26, 0.4, lambda c: interior(c, t)),
                (0, 1.0, lambda c: (pessoa(c, 540, 2350, 1.55, "susto", (0, 0), "segura", CIDA, t),
                                    conta(c, 560, 1700, 0.62, -0.06))),
                (40, 1.3, lambda c: folhagem_frente(c, 1000, 2050, 1.3, t))]
    if n == 1:
        def frente(c):
            b, ci = maos_pov(c, 540, 1060 + 6 * math.sin(t * 3), 600, 860, -0.04, CIDA)
            b(); conta(c, 540, 1060 + 6 * math.sin(t * 3), 1.0, -0.04); ci()
        return [(22, 0.5, lambda c: ceu_jardim(c, t)), (0, 1.0, frente)]
    if n == 2:
        return [(12, 0.5, lambda c: ceu_jardim(c, t)),
                (0, 1.0, lambda c: (fachada(c, t), pessoa(c, 560, 1790, 0.78, "relaxado", (0, 0), "baixo", CIDA, t)))]
    if n == 3:
        pl = ease(max(0, dt - 0.35) / 0.5)
        return [(16, 0.6, lambda c: interior(c, t, porta_x=-120, janela=False)),
                (0, 1.0, lambda c: (c.rectangle(-400, 560, W + 800, 900), src(c, P["parede"]), c.fill(),
                                    tomada(c, 420, 960, 1.4, pl, True, CIDA)))]
    if n == 4:
        return [(6, 0.7, lambda c: parede_reboco(c)),
                (0, 1.0, lambda c: (caixa_medidor(c, 520, 960, 0.85), medidor(c, 520, 960, 0.85, t, 1.2)))]
    return [(6, 0.7, lambda c: parede_reboco(c)), (0, 1.0, lambda c: medidor(c, 540, 960, 1.15, t, 1.2))]

if __name__ == "__main__":
    r = Render(plano, camadas, LINHAS, DUR)
    print(f"duração {DUR:.2f}s, cortes {[round(c, 2) for c in CORTES]}")
    a = sys.argv[1:]
    if "--sheet" in a:
        r.folha(os.path.join(os.path.dirname(os.path.abspath(__file__)), "conta_de_luz_sheet.jpg")); sys.exit()
    r.video(next((x for x in a if x.endswith(".mp4")), "conta_de_luz.mp4"))

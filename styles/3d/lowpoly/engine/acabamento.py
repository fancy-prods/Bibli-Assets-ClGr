"""Pós do estilo lowpoly (Python comum, sem Blender): 'crushed' leve + dither ordenado + ampliação sem suavizar.

Acabamento padrão = 'meio' (2026-11-26: Arthur escolheu entre B e C).
"""
import numpy as np
from PIL import Image

BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - .5
ACABAMENTOS = {
    'B': dict(niveis=14, preto=0, branco=1, sat=1.0, gama=1.0),
    'meio': dict(niveis=9, preto=.04, branco=.96, sat=1.15, gama=1.07),
    'C': dict(niveis=6, preto=.07, branco=.93, sat=1.3, gama=1.15),
}


def esmaga(a, preto, branco, sat, gama, verde=.85):
    """Pretos/brancos cortados e mais saturação; verde dominante segura (grama não vira neon)."""
    a = np.clip((a - preto) / (branco - preto), 0, 1) ** gama
    l = a.mean(2, keepdims=True)
    s = np.where((a[..., 1:2] > a[..., 0:1]) & (a[..., 1:2] > a[..., 2:3]), 1 + (sat - 1) * verde * .5, sat)
    return np.clip(l + (a - l) * s, 0, 1)


def aplica(img, acabamento='meio', escala=4):
    ac = ACABAMENTOS[acabamento] if isinstance(acabamento, str) else acabamento
    a = np.asarray(img.convert('RGB'), np.float32) / 255
    a = esmaga(a, ac['preto'], ac['branco'], ac['sat'], ac['gama'])
    h, w, _ = a.shape
    n = ac['niveis']
    lim = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w, None]
    q = np.clip(np.floor(a * (n - 1) + .5 + lim), 0, n - 1) / (n - 1)
    out = Image.fromarray((q * 255).astype(np.uint8))
    return out.resize((w * escala, h * escala), Image.NEAREST) if escala != 1 else out

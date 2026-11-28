"""Galeria do estilo cidade: um quadro por painel com elenco, objetos e cenários (confere que tudo desenha).

    python examples/galeria.py  ->  galeria.jpg ao lado deste script (não versionar)
"""
import os, sys, math
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, "..", "engine"))
from cidade_objetos import *  # noqa: F401,F403
import numpy as np, cairo
from PIL import Image

T = 1.3


def painel(fn):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
    c.rectangle(0, 0, W, H); src(c, "#ffffff"); c.fill(); fn(c); surf.flush()
    a = np.ndarray((H, W, 4), np.uint8, surf.get_data())[..., [2, 1, 0]].astype(np.float32) / 255
    return Image.fromarray(np.clip(acabamento(a, 0) * 255, 0, 255).astype(np.uint8)).resize((270, 480))


def rua(c):
    ceu(c, T); nuvens(c, T, 0); casario(c, 1250, T, 1.0, seed=5); calcada(c, 1250)
    for i, (x, k) in enumerate([(180, VELHO), (420, MOCA), (660, VIZINHA), (900, PROF)]):
        gente(c, x, 1800, 0.5, T, k, CB[i], 110, i, "feliz" if i % 2 else "neutro", alto=1650)


def criancas(c):
    ceu(c, T); casario(c, 1250, T, 1.0, seed=7); calcada(c, 1250)
    for i, k in enumerate([MENINO, TAVINHO, IRMA, JORGINHO]):
        menino_balao(c, 150 + i * 260, 1800, 0.5, T, 0.2 + 0.25 * i, ["neutro", "feliz", "susto", "preocupado"][i], (0, -1), cores=k, cor=CB[i])


def expressoes(c):
    ceu(c, T)
    for i, e in enumerate(["neutro", "feliz", "susto", "preocupado", "fala"]):
        personagem(c, 200 + (i % 3) * 340, 900 + (i // 3) * 900, 0.6, T, [MENINO, SENHORA, VO, PADEIRO, IRMA][i], e)


def onibus_(c): rua_onibus(c, T); calcada(c, 1300); asfalto(c, 1480, T, 0); onibus(c, 540, 1880, 1000, T, bal=(250, VERM))
def dentro(c): onibus_dentro(c, T); poste(c, 860, 230, 1900, 40); personagem(c, 330, 2120, 0.85, T, SENHORA, "feliz"); banco(c, 330, 1950)
def escola_(c): sala_aula(c, T); lousa(c, 540, 700, 700, 420, T); carteira(c, 540, 1600)
def padaria(c): padaria_fundo(c, T); personagem(c, 540, 2050, 0.9, T, PADEIRO, "feliz"); balcao(c, 1450); baguete(c, 700, 1350)
def futebol(c): rua_futebol(c, T); chinelo(c, 400, 1700, "#5fa8d3"); chinelo(c, 700, 1700, "#e2574c"); bola(c, 550, 1600, 60, T)
def casa(c): sala(c); janela(c, 60, 450, 380, 460); quadrinho(c, 620, 420, 220, 260, "#f2b48a"); sofa(c, 520, 1800, 700); lustre(c, 640, 160, T)
def quarto_(c): quarto(c, T); escada(c, T) if False else None; mochila(c, 540, 1500, 1.2)
def ceu_(c): ceu(c, T); mar_de_nuvens(c, 1300, T); [passaro(c, 200 + i * 220, 600 + 80 * i, 0.9, T, i) for i in range(4)]; raios_luz(c, 900, 200, T)
def miudos(c):
    ceu(c, T); coracoes(c, 300, 600, T, 0.5); explosao(c, 760, 600, 200, T); balao_murcho(c, 300, 1100, 120, "#5fa8d3", T, 0.9, (300, 1500))
    tenis(c, 760, 1200, 1.2, T); balao_pergunta(c, 300, 1600, 1.0, T); balao_fala(c, 760, 1650, 1.0, T); letreiro(c, "10", 540, 1900, 160, "#ffd23f")


ps = [rua, criancas, expressoes, onibus_, dentro, escola_, padaria, futebol, casa, quarto_, ceu_, miudos]
S = Image.new("RGB", (6 * 270, 2 * 480))
for i, f in enumerate(ps): S.paste(painel(f), ((i % 6) * 270, (i // 6) * 480))
out = os.path.join(AQUI, "galeria.jpg"); S.save(out, quality=85); print(out)

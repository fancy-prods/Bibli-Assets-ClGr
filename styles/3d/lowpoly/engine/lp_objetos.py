"""Objetos paramétricos do estilo lowpoly (dentro do Blender).

Todos: f(loc=(x, y, z), rot=graus_em_z, escala=1, **params) -> vazio raiz (filhos = peças).
Medidas em metros, frente virada para -Y (câmera padrão olha de -Y para +Y).
"""
import math

import bmesh
import numpy as np

from lp_base import (bolha, caixa, clareia, escurece, imagem, junta, mat_cor, mat_img, mat_luz, mat_vidro, objeto,
                     prisma, ret, revolve, rgb, ruido, tela, tex_madeira, tex_tecido_listras, tex_janelas_predio,
                     uv_caixa, uv_frente, vazio)

MADEIRA = rgb('a8693c')
MADEIRA_ESC = rgb('6e4a30')
METAL = rgb('9aa0aa')
PRETO = rgb('2a2a30')
BRANCO = rgb('ecebe6')


def _raiz(nome, loc, rot, escala):
    return vazio(nome, loc=loc, rot_z=rot, escala=escala)


def _madeira(cor=MADEIRA, escala=2.0):
    return mat_img('madeira_%02x%02x%02x' % cor, imagem('t_madeira_%02x%02x%02x' % cor, tex_madeira(cor)), escala_box=escala)


# ============================================================================ natureza
def pinheiro(loc=(0, 0, 0), rot=0, escala=1, altura=2.8, camadas=3, cor=rgb('3f8f4a'), seed=0):
    r = _raiz('pinheiro', loc, rot, escala)
    objeto('tronco', prisma([(0, .1, .1), (altura * .3, .08, .08)], 5), mat_cor(MADEIRA_ESC), r)
    for j in range(camadas):
        z0 = altura * (.25 + .5 * j / max(camadas - 1, 1) * .95)
        rr = .75 * (1 - .45 * j / max(camadas - 1, 1))
        c = cor if j % 2 == 0 else escurece(cor, .8)
        objeto('copa', prisma([(z0, rr, rr), (z0 + altura * .32, 0, 0)], 6, rot0=seed + j * .4), mat_cor(c), r)
    return r


def arvore(loc=(0, 0, 0), rot=0, escala=1, altura=2.6, raio=.9, cor=rgb('4fa24c'), seed=0):
    """Árvore de copa redonda (2–3 bolhas)."""
    r = _raiz('arvore', loc, rot, escala)
    objeto('tronco', prisma([(0, .12, .12), (altura * .55, .08, .08), (altura * .7, .05, .05)], 6), mat_cor(MADEIRA_ESC), r)
    rng = np.random.default_rng(seed)
    for k in range(3):
        off = ((rng.random() - .5) * raio * .8, (rng.random() - .5) * raio * .5, altura * (.62 + .12 * k))
        c = cor if k != 1 else escurece(cor, .85)
        objeto('copa', bolha(raio * (1 - .2 * k), .85, seed + k), mat_cor(c), r, off)
    return r


def arbusto(loc=(0, 0, 0), rot=0, escala=1, raio=.35, cor=rgb('4fa24c'), flores=None, seed=0):
    r = _raiz('arbusto', loc, rot, escala)
    bm = bolha(raio, .75, seed)
    for v in bm.verts:
        v.co.z = max(v.co.z, -raio * .1)
    objeto('arbusto', bm, mat_cor(cor), r, (0, 0, raio * .55))
    if flores:
        rng = np.random.default_rng(seed + 9)
        for k in range(6):
            a = rng.random() * 6.28
            objeto('flor', caixa(.05, .05, .05), mat_cor(flores, False), r,
                   (math.cos(a) * raio * .8, math.sin(a) * raio * .8 - .05, raio * (.5 + rng.random() * .5)))
    return r


def pedra(loc=(0, 0, 0), rot=0, escala=1, raio=.3, cor=rgb('9a9aa4'), seed=0):
    r = _raiz('pedra', loc, rot, escala)
    objeto('pedra', bolha(raio, .6, seed, .25, 1), mat_cor(cor), r, (0, 0, raio * .3))
    return r


def nuvem(loc=(0, 0, 0), rot=0, escala=1, largura=2.0, seed=0):
    r = _raiz('nuvem', loc, rot, escala)
    rng = np.random.default_rng(seed)
    for k in range(4):
        x = (k / 3 - .5) * largura
        objeto('n', bolha(largura * (.22 + .1 * rng.random()), .6, seed + k, .08), mat_cor(BRANCO, False), r, (x, 0, 0))
    return r


def vaso_planta(loc=(0, 0, 0), rot=0, escala=1, altura=.7, cor_vaso=rgb('c0603c'), cor=rgb('3f8f4a'), seed=0):
    r = _raiz('vaso_planta', loc, rot, escala)
    objeto('vaso', revolve([(0, .12), (.26, .16), (.3, .17), (.3, .15), (.06, .12)], 8, fecha_topo=False), mat_cor(cor_vaso), r)
    objeto('terra', revolve([(.27, .15), (.27, 0)], 8, fecha_base=False), mat_cor(rgb('4a3424')), r)
    rng = np.random.default_rng(seed)
    for k in range(7):
        a, inc = rng.random() * 6.28, .25 + rng.random() * .5
        bm = prisma([(0, .05, .015), (altura * (.6 + .4 * rng.random()), 0, 0)], 4)
        objeto('folha', bm, mat_cor(cor if k % 2 else escurece(cor, .8)), r, (0, 0, .27), (inc * math.sin(a), inc * math.cos(a), a))
    return r


# ============================================================================ exterior
def cerca(loc=(0, 0, 0), rot=0, escala=1, comprimento=6.0, altura=1.0, cor=MADEIRA):
    r = _raiz('cerca', loc, rot, escala)
    m = _madeira(cor, 1.2)
    tabuas = []
    n = int(comprimento / .32)
    for i in range(n):
        x = (i - (n - 1) / 2) * .32
        bm = bmesh.new()
        perfil = [(-.13, 0), (.13, 0), (.13, altura * .88), (0, altura), (-.13, altura * .88)]
        fr = [bm.verts.new((x + px, -.025, pz)) for px, pz in perfil]
        tr = [bm.verts.new((x + px, .025, pz)) for px, pz in perfil]
        bm.faces.new(list(reversed(fr)))
        bm.faces.new(tr)
        for j in range(5):
            bm.faces.new((fr[j], fr[(j + 1) % 5], tr[(j + 1) % 5], tr[j]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        tabuas.append(bm)
    for z in (.3, .7):
        tabuas.append(caixa(comprimento, .04, .08, z * altura, y0=.045))
    bm = junta(*tabuas)
    uv_caixa(bm, 1.2)
    objeto('cerca', bm, m, r)
    return r


def banco_praca(loc=(0, 0, 0), rot=0, escala=1, largura=1.6, cor=MADEIRA):
    r = _raiz('banco', loc, rot, escala)
    ripas = [caixa(largura, .1, .04, .44, y0=-.18 + i * .12) for i in range(4)]
    ripas += [caixa(largura, .04, .1, .55 + i * .14, y0=.22) for i in range(2)]
    bm = junta(*ripas)
    uv_caixa(bm, 1.5)
    objeto('ripas', bm, _madeira(cor), r)
    for s in (-1, 1):
        pe = junta(caixa(.05, .5, .05, .4, x0=s * largura * .42), caixa(.05, .05, .42, 0, s * largura * .42, -.2),
                   caixa(.05, .05, .82, 0, s * largura * .42, .22))
        objeto('pe', pe, mat_cor(PRETO), r)
    return r


def poste(loc=(0, 0, 0), rot=0, escala=1, altura=3.4, aceso=False):
    r = _raiz('poste', loc, rot, escala)
    objeto('haste', prisma([(0, .08, .08), (.3, .06, .06), (altura, .04, .04)], 6), mat_cor(rgb('3a4048')), r)
    objeto('braco', caixa(.5, .05, .05, altura - .05, x0=.22), mat_cor(rgb('3a4048')), r)
    objeto('luminaria', prisma([(-.12, .12, .08), (0, .06, .05)], 6), mat_cor(rgb('3a4048')), r, (.45, 0, altura))
    objeto('lampada', caixa(.16, .1, .02, -.14), mat_luz(rgb('fff0c0'), 8 if aceso else 1.5), r, (.45, 0, altura))
    return r


def carro(loc=(0, 0, 0), rot=0, escala=1, cor=rgb('d8483c')):
    """Carro compacto de lado para a câmera (comprimento em X)."""
    r = _raiz('carro', loc, rot, escala)
    objeto('corpo', caixa(3.8, 1.6, .55, .28), mat_cor(cor), r)
    cab = caixa(2.0, 1.4, .5, .82, x0=-.15)
    for v in cab.verts:
        if v.co.z > 1.0:
            v.co.x = v.co.x * .78 - .1
    objeto('cabine', cab, mat_cor(cor), r)
    vid = caixa(2.02, 1.42, .38, .86, x0=-.15)
    for v in vid.verts:
        if v.co.z > 1.0:
            v.co.x = v.co.x * .78 - .1
    objeto('vidros', vid, mat_cor(rgb('2a3a58'), False), r)
    for x in (-1.25, 1.25):
        for y in (-.72, .72):
            objeto('roda', prisma([(-.12, .3, .3), (.12, .3, .3)], 8), mat_cor(PRETO, False), r, (x, y, .3),
                   (math.pi / 2, 0, 0))
    for x, c in ((1.91, rgb('fff2c0')), (-1.91, rgb('e03030'))):
        objeto('farol', caixa(.02, .25, .12, .62, y0=-.55), mat_luz(c, 2), r, (x, 0, 0))
        objeto('farol', caixa(.02, .25, .12, .62, y0=.55), mat_luz(c, 2), r, (x, 0, 0))
    return r


def predio(loc=(0, 0, 0), rot=0, escala=1, largura=4.0, profundidade=4.0, andares=5, cor=rgb('d8c8a8'), seed=0):
    r = _raiz('predio', loc, rot, escala)
    altura = andares * 3.0
    bm = caixa(largura, profundidade, altura)
    uv_caixa(bm, 1 / 3.0)
    tex = imagem('t_predio_%02x%02x%02x_%d' % (*cor, seed), tex_janelas_predio(cor, seed=seed))
    objeto('predio', bm, mat_img('predio_%02x%02x%02x_%d' % (*cor, seed), tex), r)
    objeto('laje', caixa(largura + .2, profundidade + .2, .25, altura), mat_cor(escurece(cor, .75)), r)
    objeto('porta', caixa(1.2, .05, 2.2, 0, y0=-profundidade / 2 - .01), mat_cor(rgb('5a3a2a')), r)
    return r


def casa(loc=(0, 0, 0), rot=0, escala=1, largura=3.2, profundidade=2.6, cor=rgb('f0e2c8'), telhado=rgb('b8483c')):
    r = _raiz('casa', loc, rot, escala)
    objeto('paredes', caixa(largura, profundidade, 2.4), mat_cor(cor), r)
    bm = prisma([(2.4, largura * .74, profundidade * .74), (3.6, 0, 0)], 4, rot0=math.pi / 4)
    for v in bm.verts:
        if v.co.z > 3:
            v.co.x = 0
    objeto('telhado', bm, mat_cor(telhado), r)
    objeto('porta', caixa(.8, .04, 1.9, 0, x0=-.6, y0=-profundidade / 2 - .01), mat_cor(rgb('6e4024')), r)
    objeto('janela', caixa(.8, .04, .7, 1.1, x0=.7, y0=-profundidade / 2 - .01), mat_cor(rgb('5a7ab8'), False), r)
    objeto('moldura', caixa(.95, .03, .85, 1.03, x0=.7, y0=-profundidade / 2 - .005), mat_cor(BRANCO), r)
    return r


# ============================================================================ móveis
def mesa(loc=(0, 0, 0), rot=0, escala=1, largura=1.2, profundidade=.7, altura=.75, cor=MADEIRA):
    r = _raiz('mesa', loc, rot, escala)
    bm = junta(caixa(largura, profundidade, .05, altura - .05),
               *[caixa(.06, .06, altura - .05, 0, sx * (largura / 2 - .06), sy * (profundidade / 2 - .06))
                 for sx in (-1, 1) for sy in (-1, 1)])
    uv_caixa(bm, 2)
    objeto('mesa', bm, _madeira(cor), r)
    return r


def cadeira(loc=(0, 0, 0), rot=0, escala=1, cor=MADEIRA, assento=None):
    r = _raiz('cadeira', loc, rot, escala)
    pernas = [caixa(.04, .04, .45, 0, sx * .19, sy * .19) for sx in (-1, 1) for sy in (-1, 1)]
    encosto = [caixa(.04, .04, .5, .45, sx * .19, .19) for sx in (-1, 1)] + [caixa(.42, .03, .14, .78, y0=.19)]
    bm = junta(*pernas, *encosto)
    uv_caixa(bm, 2)
    objeto('estrutura', bm, _madeira(cor), r)
    objeto('assento', caixa(.44, .44, .05, .45), mat_cor(assento) if assento else _madeira(cor), r)
    return r


def sofa(loc=(0, 0, 0), rot=0, escala=1, largura=2.0, cor=rgb('5b7fb0')):
    r = _raiz('sofa', loc, rot, escala)
    m, m2 = mat_cor(cor), mat_cor(escurece(cor, .85))
    objeto('base', caixa(largura, .85, .25, .1), m2, r)
    objeto('encosto', caixa(largura, .22, .5, .35, y0=.32), m, r)
    for s in (-1, 1):
        objeto('braco', caixa(.2, .85, .3, .35, x0=s * (largura / 2 - .1)), m, r)
    n = 2 if largura < 2.2 else 3
    w = (largura - .4) / n
    for i in range(n):
        objeto('almofada', caixa(w - .03, .62, .14, .35, x0=-largura / 2 + .2 + w * (i + .5), y0=-.1), m, r)
    for sx in (-1, 1):
        for sy in (-1, 1):
            objeto('pe', caixa(.05, .05, .1), mat_cor(MADEIRA_ESC), r, (sx * (largura / 2 - .1), sy * .35, 0))
    return r


def cama(loc=(0, 0, 0), rot=0, escala=1, largura=1.4, comprimento=2.0, cor_lencol=rgb('e8e4dc'),
         cor_coberta=rgb('6a8fc8'), cor=MADEIRA):
    """Cabeceira em +Y (encostada na parede do fundo)."""
    r = _raiz('cama', loc, rot, escala)
    objeto('estrado', caixa(largura + .08, comprimento + .08, .3, .08), _madeira(cor), r)
    objeto('cabeceira', caixa(largura + .1, .08, .9, 0, y0=comprimento / 2 + .04), _madeira(cor), r)
    objeto('colchao', caixa(largura, comprimento, .2, .38), mat_cor(cor_lencol), r)
    objeto('coberta', caixa(largura + .04, comprimento * .62, .06, .54, y0=-comprimento * .19), mat_cor(cor_coberta), r)
    objeto('dobra', caixa(largura + .04, .12, .07, .54, y0=comprimento * .12), mat_cor(cor_lencol), r)
    for s in (-1, 1) if largura > 1.1 else (0,):
        objeto('travesseiro', caixa(largura * .4, .38, .14, .58, x0=s * largura * .23, y0=comprimento / 2 - .28),
               mat_cor(BRANCO), r)
    return r


def criado_mudo(loc=(0, 0, 0), rot=0, escala=1, cor=MADEIRA, abajur=True, aceso=True):
    r = _raiz('criado_mudo', loc, rot, escala)
    objeto('corpo', caixa(.45, .4, .5), _madeira(cor), r)
    objeto('gaveta', caixa(.38, .02, .16, .28, y0=-.205), _madeira(escurece(cor, .85)), r)
    objeto('puxador', caixa(.08, .02, .02, .35, y0=-.22), mat_cor(METAL, False), r)
    if abajur:
        objeto('base_abajur', revolve([(.5, .07), (.52, .07), (.54, .02), (.78, .02)], 6), mat_cor(BRANCO), r)
        objeto('cupula', revolve([(.72, .14), (.9, .09)], 8, fecha_base=False, fecha_topo=False),
               mat_luz(rgb('ffe2a8'), 3.0 if aceso else .4), r)
    return r


def estante(loc=(0, 0, 0), rot=0, escala=1, largura=1.0, altura=1.8, prateleiras=4, cor=MADEIRA, livros=True, seed=0):
    r = _raiz('estante', loc, rot, escala)
    p = .32
    partes = [caixa(.03, p, altura, 0, s * (largura / 2 - .015)) for s in (-1, 1)]
    partes += [caixa(largura, .02, altura, 0, y0=p / 2 - .01)]
    for i in range(prateleiras + 1):
        partes.append(caixa(largura, p, .03, i * (altura - .03) / prateleiras))
    bm = junta(*partes)
    uv_caixa(bm, 2)
    objeto('estante', bm, _madeira(cor), r)
    if livros:
        rng = np.random.default_rng(seed)
        cores = [rgb(c) for c in ('c0503c', '3c6ea8', 'e0b040', '4f8f5a', '8a4f9a', 'ecebe6', '2a2a30')]
        for i in range(prateleiras):
            z = i * (altura - .03) / prateleiras + .03
            x = -largura / 2 + .05
            while x < largura / 2 - .1:
                w, h = .03 + rng.random() * .04, .18 + rng.random() * .1
                if rng.random() < .15:
                    x += .08
                    continue
                objeto('livro', caixa(w, .22, h, z, x + w / 2), mat_cor(cores[rng.integers(len(cores))]), r)
                x += w + .005
    return r


def tapete(loc=(0, 0, 0), rot=0, escala=1, largura=2.0, profundidade=1.4, c1=rgb('c86a4a'), c2=rgb('e8c890')):
    r = _raiz('tapete', loc, rot, escala)
    a = tela(32, 32, c1)
    ret(a, 2, 2, 28, 28, c2)
    ret(a, 4, 4, 24, 24, c1)
    for k in range(6, 26, 5):
        ret(a, k, 14, 3, 3, c2)
    bm = caixa(largura, profundidade, .012)
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        for l in f.loops:
            l[uv].uv = (l.vert.co.x / largura + .5, l.vert.co.y / profundidade + .5)
    objeto('tapete', bm, mat_img('tapete_%02x%02x%02x' % c1, imagem('t_tapete_%02x%02x%02x' % c1, a)), r)
    return r


def quadro(loc=(0, 0, 0), rot=0, escala=1, largura=.6, altura=.45, seed=0, moldura=PRETO):
    """Quadro de parede (pendurado na parede do fundo, frente para -Y). Arte abstrata em pixel."""
    r = _raiz('quadro', loc, rot, escala)
    rng = np.random.default_rng(seed)
    pal = [rgb(c) for c in ('e8c890', 'c86a4a', '3c6ea8', '4f8f5a', 'ecebe6', 'f2b8a8')]
    a = tela(24, 18, pal[rng.integers(len(pal))])
    for _ in range(5):
        ret(a, int(rng.integers(0, 20)), int(rng.integers(0, 14)), int(rng.integers(3, 12)), int(rng.integers(3, 9)),
            pal[rng.integers(len(pal))])
    objeto('moldura', caixa(largura + .06, .03, altura + .06, -.03), mat_cor(moldura), r)
    bm = caixa(largura, .01, altura, 0, y0=-.02)
    uv_frente(bm, -largura / 2, largura / 2, 0, altura)
    objeto('tela', bm, mat_img('quadro_%d' % seed, imagem('t_quadro_%d' % seed, a)), r)
    return r


def janela(loc=(0, 0, 0), rot=0, escala=1, largura=1.2, altura=1.2, ceu=rgb('a8d0f0'), forca=1.6, cortina=None):
    """Janela na parede do fundo (vidro emite luz: dá o 'dia lá fora')."""
    r = _raiz('janela', loc, rot, escala)
    objeto('vidro', caixa(largura, .02, altura), mat_luz(ceu, forca), r)
    m = mat_cor(BRANCO)
    bm = junta(caixa(largura + .1, .06, .06, -.05), caixa(largura + .1, .06, .06, altura),
               caixa(.06, .06, altura, 0, -largura / 2 - .02), caixa(.06, .06, altura, 0, largura / 2 + .02),
               caixa(.04, .05, altura, 0), caixa(largura, .05, .04, altura / 2))
    objeto('caixilho', bm, m, r, (0, -.02, 0))
    if cortina:
        for s in (-1, 1):
            objeto('cortina', caixa(.3, .05, altura + .4, -.3, s * (largura / 2 + .12)), mat_cor(cortina), r, (0, -.08, 0))
    return r


def porta(loc=(0, 0, 0), rot=0, escala=1, cor=rgb('8a5a38')):
    r = _raiz('porta', loc, rot, escala)
    objeto('folha', caixa(.85, .04, 2.05), _madeira(cor, 1.5), r)
    objeto('batente', junta(caixa(.06, .08, 2.1, 0, -.455), caixa(.06, .08, 2.1, 0, .455), caixa(.97, .08, .06, 2.07)),
           mat_cor(BRANCO), r)
    objeto('macaneta', caixa(.1, .05, .03, 1.0, .3, -.04), mat_cor(METAL, False), r)
    return r


# ============================================================================ cozinha e banheiro
def bancada(loc=(0, 0, 0), rot=0, escala=1, largura=2.0, cor=BRANCO, tampo=rgb('3a3a44'), pia=True):
    r = _raiz('bancada', loc, rot, escala)
    objeto('gabinete', caixa(largura, .6, .86), mat_cor(cor), r)
    n = max(1, int(largura / .5))
    for i in range(n):
        x = -largura / 2 + (i + .5) * largura / n
        objeto('porta', caixa(largura / n - .03, .02, .7, .08, x, -.31), mat_cor(escurece(cor, .93)), r)
        objeto('puxador', caixa(.1, .02, .02, .7, x, -.33), mat_cor(METAL, False), r)
    objeto('tampo', caixa(largura + .04, .64, .04, .86), mat_cor(tampo), r)
    if pia:
        objeto('cuba', caixa(.5, .38, .02, .885, .3), mat_cor(rgb('6a6e78'), False), r)
        objeto('torneira', junta(caixa(.04, .04, .28, .9, .3, .2), caixa(.04, .18, .04, 1.14, .3, .12)), mat_cor(METAL, False), r)
    return r


def geladeira(loc=(0, 0, 0), rot=0, escala=1, cor=rgb('dfe3e8')):
    r = _raiz('geladeira', loc, rot, escala)
    objeto('corpo', caixa(.7, .7, 1.8), mat_cor(cor), r)
    objeto('fresta', caixa(.7, .02, .02, 1.25, y0=-.36), mat_cor(escurece(cor, .7), False), r)
    for z0, h in ((.35, .7), (1.35, .35)):
        objeto('puxador', caixa(.04, .04, h, z0, .28, -.38), mat_cor(METAL, False), r)
    return r


def fogao(loc=(0, 0, 0), rot=0, escala=1, cor=BRANCO):
    r = _raiz('fogao', loc, rot, escala)
    objeto('corpo', caixa(.6, .6, .86), mat_cor(cor), r)
    objeto('forno', caixa(.48, .02, .4, .2, y0=-.31), mat_cor(rgb('2a2a30'), False), r)
    objeto('mesa', caixa(.6, .6, .02, .86), mat_cor(rgb('2a2a30'), False), r)
    for sx in (-1, 1):
        for sy in (-1, 1):
            objeto('boca', revolve([(.88, .08), (.9, .08)], 8), mat_cor(rgb('555560'), False), r, (sx * .14, sy * .14, 0))
    return r


def pia_banheiro(loc=(0, 0, 0), rot=0, escala=1, largura=.8, cor=BRANCO, gabinete=MADEIRA, espelho=True):
    r = _raiz('pia_banheiro', loc, rot, escala)
    objeto('gabinete', caixa(largura, .48, .8), _madeira(gabinete), r)
    objeto('tampo', caixa(largura + .04, .5, .04, .8), mat_cor(cor), r)
    objeto('cuba', revolve([(.81, .17), (.86, .19)], 8, fecha_base=True, fecha_topo=False), mat_cor(cor), r, (0, -.02, 0))
    objeto('torneira', junta(caixa(.03, .03, .2, .84, 0, .18), caixa(.03, .14, .03, 1.02, 0, .12)), mat_cor(METAL, False), r)
    if espelho:
        objeto('espelho', caixa(largura * .8, .02, .75, 1.25, y0=.24), mat_luz(rgb('c8dcea'), .9), r)
        objeto('moldura', caixa(largura * .8 + .06, .02, .81, 1.22, y0=.25), mat_cor(METAL), r)
    return r


def vaso_sanitario(loc=(0, 0, 0), rot=0, escala=1, cor=BRANCO):
    r = _raiz('vaso_sanitario', loc, rot, escala)
    m = mat_cor(cor)
    objeto('base', revolve([(0, .13), (.3, .17), (.4, .2)], 8), m, r, (0, -.05, 0))
    objeto('assento', revolve([(.4, .21), (.43, .21)], 8), m, r, (0, -.05, 0))
    objeto('caixa', caixa(.4, .18, .38, .4, y0=.2), m, r)
    return r


def chuveiro(loc=(0, 0, 0), rot=0, escala=1, vidro=True):
    """Box de chuveiro (1 x 1 m), ducha na parede do fundo."""
    r = _raiz('chuveiro', loc, rot, escala)
    objeto('piso', caixa(1.0, 1.0, .05), mat_cor(rgb('dfe6ea')), r)
    objeto('cano', junta(caixa(.03, .03, 1.2, .9, 0, .48), caixa(.03, .3, .03, 2.08, 0, .34)), mat_cor(METAL, False), r)
    objeto('ducha', revolve([(-.04, .1), (0, .05)], 8), mat_cor(METAL, False), r, (0, .2, 2.06))
    if vidro:
        objeto('vidro', caixa(1.0, .02, 1.9, .05, y0=-.5), mat_vidro(), r)
        objeto('perfil', caixa(1.0, .03, .03, 1.95, y0=-.5), mat_cor(METAL, False), r)
    return r


def toalha(loc=(0, 0, 0), rot=0, escala=1, cor=rgb('6aa8c8')):
    r = _raiz('toalha', loc, rot, escala)
    objeto('barra', caixa(.6, .04, .03, 1.2), mat_cor(METAL, False), r)
    a = tex_tecido_listras(cor, clareia(cor, 1.2), 16, 8)
    bm = caixa(.45, .03, .6, .62, y0=-.03)
    uv_caixa(bm, 3)
    objeto('toalha', bm, mat_img('toalha_%02x%02x%02x' % cor, imagem('t_toalha_%02x%02x%02x' % cor, a)), r)
    return r


# ============================================================================ objetos pequenos / produto
PERFIS = {   # (z, r) em metros, para revolve()
    'garrafa': [(0, .04), (.17, .04), (.2, .025), (.23, .016), (.25, .016)],
    'frasco': [(0, .035), (.1, .035), (.11, .022), (.13, .022)],
    'pote': [(0, .045), (.07, .046), (.075, .042), (.09, .042)],
    'tubo': [(0, .02), (.13, .025), (.15, .012), (.16, .012)],
    'spray': [(0, .028), (.14, .028), (.15, .02), (.19, .02)],
    'lata': [(0, .033), (.005, .035), (.115, .035), (.122, .03)],
}


def frasco(loc=(0, 0, 0), rot=0, escala=1, tipo='frasco', cor=rgb('e0503c'), rotulo=rgb('f4e2c8'), tampa=PRETO, lados=8):
    """Embalagem genérica sem marca (faixa de rótulo lisa). tipo: chave de PERFIS."""
    r = _raiz('frasco_' + tipo, loc, rot, escala)
    perfil = PERFIS[tipo]
    corpo = perfil[:-1]
    zt = perfil[-2][0]
    a = tela(16, 32, cor)
    ret(a, 0, 10, 16, 12, rotulo)
    ret(a, 0, 11, 16, 1, escurece(rotulo, .8))
    ret(a, 0, 20, 16, 1, escurece(rotulo, .8))
    bm = revolve(corpo, lados)
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        for l in f.loops:
            l[uv].uv = (math.atan2(l.vert.co.y, l.vert.co.x) / math.pi, l.vert.co.z / zt)
    chave = '%s_%02x%02x%02x_%02x%02x%02x' % (tipo, *cor, *rotulo)
    objeto('corpo', bm, mat_img('frasco_' + chave, imagem('t_frasco_' + chave, a)), r)
    objeto('tampa', revolve(perfil[-2:], lados), mat_cor(tampa), r)
    if tipo == 'spray':
        objeto('gatilho', caixa(.02, .04, .03, .16, 0, -.03), mat_cor(tampa), r)
    return r


def caneca(loc=(0, 0, 0), rot=0, escala=1, cor=rgb('ecebe6')):
    r = _raiz('caneca', loc, rot, escala)
    objeto('corpo', revolve([(0, .04), (.1, .042)], 8, fecha_topo=False), mat_cor(cor), r)
    objeto('cafe', revolve([(.085, .04), (.085, 0)], 8, fecha_base=False), mat_cor(rgb('4a2c1c'), False), r)
    objeto('alca', junta(caixa(.04, .015, .015, .02, .055), caixa(.04, .015, .015, .075, .055), caixa(.015, .015, .07, .02, .075)),
           mat_cor(cor), r)
    return r


def celular(loc=(0, 0, 0), rot=0, escala=1, cor=PRETO, tela_cor=rgb('6aa0e0'), aceso=True):
    """Em pé, tela para -Y."""
    r = _raiz('celular', loc, rot, escala)
    objeto('corpo', caixa(.075, .009, .155), mat_cor(cor, False), r)
    objeto('tela', caixa(.066, .002, .142, .006, y0=-.005), mat_luz(tela_cor, 1.8 if aceso else .05), r)
    return r


def notebook(loc=(0, 0, 0), rot=0, escala=1, cor=rgb('b8bcc4'), abertura=105, tela_cor=rgb('8ab8e8')):
    r = _raiz('notebook', loc, rot, escala)
    objeto('base', caixa(.34, .23, .015), mat_cor(cor), r)
    objeto('teclado', caixa(.3, .12, .002, .015, y0=-.02), mat_cor(rgb('3a3a44'), False), r)
    tampa = vazio('dobradica', r, (0, .115, .015))
    tampa.rotation_euler = (math.radians(abertura - 90), 0, 0)
    objeto('tampa', caixa(.34, .012, .22), mat_cor(cor), tampa)
    objeto('tela', caixa(.31, .002, .19, .015, y0=-.007), mat_luz(tela_cor, 1.4), tampa)
    return r


def caixa_papelao(loc=(0, 0, 0), rot=0, escala=1, sx=.4, sy=.3, sz=.3, cor=rgb('c8945c')):
    r = _raiz('caixa_papelao', loc, rot, escala)
    objeto('caixa', caixa(sx, sy, sz), mat_cor(cor), r)
    objeto('fita', caixa(.06, sy + .004, .004, sz), mat_cor(rgb('d8c08a'), False), r)
    objeto('fita2', caixa(.06, .004, .12, sz - .12, y0=-sy / 2 - .002), mat_cor(rgb('d8c08a'), False), r)
    return r


# catálogo para a galeria (nome -> (função, kwargs de exemplo, tamanho aproximado para enquadrar))
OBJETOS = {
    'pinheiro': (pinheiro, {}, 3.0), 'arvore': (arvore, {}, 3.0), 'arbusto': (arbusto, {'flores': rgb('f0a0c0')}, .8),
    'pedra': (pedra, {}, .6), 'vaso_planta': (vaso_planta, {}, 1.0), 'cerca': (cerca, {'comprimento': 2.0}, 2.0),
    'banco_praca': (banco_praca, {}, 1.6), 'poste': (poste, {}, 3.4), 'carro': (carro, {}, 4.0),
    'casa': (casa, {}, 3.6), 'predio': (predio, {'andares': 3}, 9.0),
    'mesa': (mesa, {}, 1.2), 'cadeira': (cadeira, {}, 1.0), 'sofa': (sofa, {}, 2.0), 'cama': (cama, {}, 2.0),
    'criado_mudo': (criado_mudo, {}, .9), 'estante': (estante, {}, 1.8), 'tapete': (tapete, {}, 2.0),
    'quadro': (quadro, {}, .7), 'janela': (janela, {'cortina': rgb('e8c890')}, 1.6), 'porta': (porta, {}, 2.1),
    'bancada': (bancada, {}, 2.0), 'geladeira': (geladeira, {}, 1.8), 'fogao': (fogao, {}, .9),
    'pia_banheiro': (pia_banheiro, {}, 2.0), 'vaso_sanitario': (vaso_sanitario, {}, .8), 'chuveiro': (chuveiro, {}, 2.2),
    'toalha': (toalha, {}, 1.3),
    'frasco': (frasco, {}, .2), 'garrafa': (frasco, {'tipo': 'garrafa', 'cor': rgb('3c8fd0')}, .3),
    'pote': (frasco, {'tipo': 'pote', 'cor': rgb('ecebe6'), 'rotulo': rgb('8ac0a0')}, .15),
    'tubo': (frasco, {'tipo': 'tubo', 'cor': rgb('ecebe6'), 'rotulo': rgb('3c8fd0')}, .2),
    'spray': (frasco, {'tipo': 'spray', 'cor': rgb('8a5ac0')}, .22),
    'caneca': (caneca, {}, .15), 'celular': (celular, {}, .2), 'notebook': (notebook, {}, .4),
    'caixa_papelao': (caixa_papelao, {}, .5), 'nuvem': (nuvem, {}, 2.0),
}

"""Cenários prontos do estilo lowpoly (dentro do Blender). Cada um monta chão, fundo, móveis e luz.

Uso:  info = CENARIOS['sala'](**params)
info = {'cameras': {nome: (pos, alvo)}, 'marcas': {nome: (x, y, z)}}
- câmeras pensadas para 9:16 (personagem de ~1,77 m inteiro ou em plano médio);
- marcas = onde colocar personagem, produto etc. Personagem fica de frente para -Y.
Cômodos são "palco": parede do fundo + laterais, aberto para a câmera, sem teto.
"""
import math

import bmesh

import lp_base as B
import lp_objetos as O
from lp_base import rgb


# ============================================================================ peças comuns
def _ceu(ceu='entardecer', y=24, largura=60):
    topo, meio, base = B.CEUS[ceu]
    bm = bmesh.new()
    vs = [bm.verts.new(c) for c in ((-largura / 2, 0, -2), (largura / 2, 0, -2), (largura / 2, 0, 22), (-largura / 2, 0, 22))]
    bm.faces.new(vs)
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        for l in f.loops:
            l[uv].uv = ((l.vert.co.x + largura / 2) / largura, (l.vert.co.z + 2) / 24 * 2.2 - .2)
    img = B.imagem('ceu_' + ceu, B.tex_ceu(topo, meio, base), False)
    B.objeto('ceu', bm, B.mat_img('ceu_' + ceu, img, emissao=True), loc=(0, y, 0))


def _morros(y=16, cores=(rgb('7c8fc4'), rgb('9aa3d8'))):
    for i, (x, dy, r, h) in enumerate(((-6, 0, 4.5, 3.2), (2, 2, 6, 4), (9, -1, 4, 2.6), (-12, 2, 5, 3.6))):
        B.objeto('morro', B.prisma([(0, r, r * .6), (h, 0, 0)], 7, rot0=.3), B.mat_cor(cores[i % 2]), loc=(x, y + dy, 0))


def _chao(tex, sx, sy, escala_uv, x0=0.0, y0=0.0, z=0.0, nome='chao'):
    bm = B.plano(sx, sy, z, escala_uv, x0, y0)
    B.objeto(nome, bm, B.mat_img(nome, B.imagem('t_' + nome, tex)))


def comodo(largura=4.4, fundo=2.2, frente=-1.6, altura=3.8, piso=None, cor_parede=rgb('e8dcc4'),
           escala_piso=1.0, rodape=rgb('ecebe6'), azulejo_parede=None, meia_parede=None):
    """Chão + parede do fundo (y=fundo) + laterais (x=±largura/2) de y=frente a fundo.
    azulejo_parede: textura nas paredes; meia_parede: (textura, altura) = azulejo só embaixo."""
    piso = piso if piso is not None else B.tex_madeira(rgb('b07a48'))
    _chao(piso, largura, fundo - frente, escala_piso, y0=(fundo + frente) / 2, nome='piso')
    if azulejo_parede is not None:
        mp = B.mat_img('azulejo_parede', B.imagem('t_azulejo_parede', azulejo_parede), escala_box=1.2)
    else:
        mp = B.mat_img('parede_%02x%02x%02x' % cor_parede, B.imagem('t_parede_%02x%02x%02x' % cor_parede,
                                                                     B.tex_parede(cor_parede), False), escala_box=2.0)
    L = largura / 2
    B.objeto('parede_fundo', B.parede(-L - .05, fundo + .05, L + .05, fundo + .05, altura), mp)
    for s in (-1, 1):
        B.objeto('parede_lado', B.parede(s * (L + .05), frente, s * (L + .05), fundo + .1, altura), mp)
    if meia_parede is not None:
        tex, h = meia_parede
        mm = B.mat_img('meia_parede', B.imagem('t_meia_parede', tex), escala_box=1.2)
        B.objeto('meia_fundo', B.parede(-L, fundo - .005, L, fundo - .005, h, .02), mm)
        for s in (-1, 1):
            B.objeto('meia_lado', B.parede(s * (L - .005), frente, s * (L - .005), fundo, h, .02), mm)
    elif rodape:
        B.objeto('rodape', B.junta(B.parede(-L, fundo - .01, L, fundo - .01, .08, .03),
                                   *[B.parede(s * (L - .01), frente, s * (L - .01), fundo, .08, .03) for s in (-1, 1)]),
                 B.mat_cor(rodape))


def luz_interior(energia=110, cor_mundo=(.62, .58, .52), forca_mundo=.3, fundo=2.2):
    B.mundo(cor_mundo, forca_mundo)
    B.luz_area((0, fundo - 1.4, 3.0), 2.4, energia)
    B.luz_area((-1.6, -1.6, 2.2), 1.5, energia * .35, (.85, .9, 1.0))     # preenchimento frio vindo da frente


CAM_INTERIOR = {
    'geral': ((0.4, -4.6, 1.75), (0.1, 0.6, 1.0)),
    'medio': ((0.25, -2.6, 1.55), (0.0, 0.3, 1.25)),
    'close_produto': ((0.35, -1.25, 1.15), (0.25, 0.0, 0.95)),
}


# ============================================================================ cenários
def quintal(ceu='entardecer', casa=True, flores=True):
    B.mundo((.55, .6, .8), .9)
    B.sol(52, -30)
    _chao(B.tex_grama(), 28, 28, .5, y0=6, nome='grama')
    O.cerca(loc=(0, 2.0, 0), comprimento=9.6)
    for x, y, h in ((-2.2, 3.4, 2.6), (2.4, 3.8, 3.1), (-.4, 5.5, 3.4), (3.6, 5.0, 2.4), (-3.6, 4.8, 2.9)):
        O.pinheiro(loc=(x, y, 0), altura=h, seed=int(x * 10))
    for i, (x, y) in enumerate(((-1.6, 1.6), (1.3, 1.65), (3.0, 1.6))):
        O.arbusto(loc=(x, y, 0), flores=rgb('f0a0c0') if flores and i == 1 else None, seed=i)
    if casa:
        O.casa(loc=(-4.4, 7.5, 0), rot=10)
    _morros()
    _ceu(ceu)
    return {'cameras': {'geral': ((1.3, -6.2, 2.3), (0, 0, 1.1)), 'medio': ((0.35, -3.6, 1.55), (0.05, 0, 1.15)),
                        'close_produto': ((0.6, -1.6, 1.3), (0.45, 0, 1.1))},
            'marcas': {'personagem': (-.35, 0, 0), 'produto': (.45, -.05, 1.0)}}


def sala(cor_parede=rgb('e8dcc4'), cor_sofa=rgb('5b7fb0'), seed=0):
    comodo(cor_parede=cor_parede, escala_piso=1.6)
    O.janela(loc=(-.9, 2.19, 1.0), largura=1.3, altura=1.2, cortina=rgb('e8c890'))
    O.quadro(loc=(1.2, 2.19, 1.45), largura=.7, altura=.5, seed=seed)
    O.sofa(loc=(-.2, 1.65, 0), largura=2.2, cor=cor_sofa)
    O.tapete(loc=(-.1, .5, 0), largura=2.4, profundidade=1.6)
    O.mesa(loc=(-.1, .45, 0), largura=.9, profundidade=.5, altura=.4)
    O.caneca(loc=(.1, .4, .4))
    O.estante(loc=(1.75, 1.95, 0), largura=.8, altura=1.9, seed=seed)
    O.vaso_planta(loc=(-1.85, 1.8, 0), altura=.9)
    luz_interior()
    return {'cameras': CAM_INTERIOR, 'marcas': {'personagem': (.2, -.2, 0), 'produto': (.25, -.2, 1.0), 'sentado': (-.2, 1.4, .45)}}


def quarto(cor_parede=rgb('c8d8e8'), cor_coberta=rgb('6a8fc8'), noite=False, seed=1):
    comodo(cor_parede=cor_parede, piso=B.tex_madeira(rgb('9a6a40'), 6), escala_piso=1.6)
    O.cama(loc=(-.4, 1.15, 0), largura=1.5, comprimento=2.0, cor_coberta=cor_coberta)
    O.criado_mudo(loc=(.75, 1.95, 0), aceso=True)
    O.janela(loc=(1.55, 2.19, 1.0), largura=.9, altura=1.1, ceu=rgb('2a3a6e') if noite else rgb('a8d0f0'),
             forca=.6 if noite else 1.6, cortina=rgb('e8e4dc'))
    O.quadro(loc=(-.4, 2.19, 1.35), largura=.8, altura=.45, seed=seed)
    O.tapete(loc=(.9, .3, 0), largura=1.2, profundidade=1.6, c1=rgb('8a6ab0'), c2=rgb('e8e4dc'))
    luz_interior(energia=30 if noite else 110, forca_mundo=.08 if noite else .3)
    if noite:
        B.luz_ponto((.75, 1.95, .85), 40)
    return {'cameras': CAM_INTERIOR, 'marcas': {'personagem': (.6, -.1, 0), 'produto': (.6, -.1, 1.0), 'deitado': (-.4, 1.0, .6)}}


def cozinha(cor_parede=rgb('f0e8d0'), cor_armario=rgb('ecebe6')):
    comodo(cor_parede=cor_parede, piso=B.tex_azulejo(rgb('e8e4dc'), rgb('3a3a44'), rgb('8a8a8a'), 32, 8), escala_piso=.6,
           meia_parede=(B.tex_azulejo(rgb('d8eef0'), None, rgb('a8c0c8'), 32, 6), 1.5), rodape=None)
    O.bancada(loc=(-.2, 1.9, 0), largura=2.2, cor=cor_armario)
    O.fogao(loc=(1.2, 1.9, 0))
    O.geladeira(loc=(-1.75, 1.85, 0))
    O.janela(loc=(-.2, 2.19, 1.45), largura=1.0, altura=.8)
    O.caneca(loc=(.5, 1.85, .9), cor=rgb('c0503c'))
    O.vaso_planta(loc=(-.85, 1.95, .9), escala=.45)
    luz_interior()
    return {'cameras': CAM_INTERIOR, 'marcas': {'personagem': (.1, .7, 0), 'produto': (.2, 1.75, .9), 'bancada': (.2, 1.75, .9)}}


def banheiro(cor_azulejo=rgb('e8eef2')):
    comodo(largura=3.6, piso=B.tex_azulejo(rgb('b8c0c8'), rgb('a8b0b8'), rgb('8a929a'), 32, 8), escala_piso=.8,
           azulejo_parede=B.tex_azulejo(cor_azulejo, None, rgb('b8c4cc'), 32, 8), rodape=None)
    O.pia_banheiro(loc=(-.55, 1.95, 0), largura=.9)
    O.chuveiro(loc=(1.2, 1.65, 0))
    O.vaso_sanitario(loc=(.25, 1.95, 0))
    O.toalha(loc=(-1.79, .9, 0), rot=-90)
    O.frasco(loc=(-.85, 1.98, .84), tipo='frasco', cor=rgb('8ac0a0'))
    O.frasco(loc=(-.3, 2.0, .84), tipo='tubo', cor=rgb('ecebe6'), rotulo=rgb('3c8fd0'))
    luz_interior(cor_mundo=(.6, .64, .7))
    return {'cameras': CAM_INTERIOR, 'marcas': {'personagem': (-.4, .9, 0), 'produto': (-.6, 1.85, .84), 'pia': (-.55, 1.85, .84)}}


def rua(ceu='dia', seed=0):
    B.mundo((.6, .7, .9), .9)
    B.sol(48, 25)
    _chao(B.tex_calcada(), 30, 4.0, .8, y0=-.5, nome='calcada')
    _chao(B.tex_asfalto(), 30, 5.0, .5, y0=4.0, z=-.12, nome='asfalto')
    _chao(B.tex_calcada(), 30, 3.0, .8, y0=8.0, nome='calcada2')
    B.objeto('meio_fio', B.junta(B.caixa(30, .2, .14, -.12, y0=1.5), B.caixa(30, .2, .14, -.12, y0=6.5)), B.mat_cor(rgb('c8c4bc')))
    B.objeto('faixa', B.junta(*[B.caixa(1.4, .14, .01, -.12, x0=x, y0=4.0) for x in range(-14, 15, 3)]), B.mat_cor(rgb('f0d040'), False))
    for i, x in enumerate((-9, -4.5, 0, 4.5, 9)):
        O.predio(loc=(x, 11.5, 0), largura=4.3, profundidade=4, andares=2 + (i * 7 + seed) % 3,
                 cor=[rgb(c) for c in ('d8c8a8', 'b8c8d8', 'e0b8a0', 'c8d8b8', 'd8b8c8')][i], seed=i + seed)
    O.poste(loc=(2.2, 1.2, 0), rot=180)
    O.arvore(loc=(-2.6, 1.0, 0), altura=3.2)
    O.banco_praca(loc=(-.6, 1.05, 0), rot=180)
    O.carro(loc=(3.0, 3.0, -.12), cor=rgb('3c8fd0'))
    O.carro(loc=(-6.0, 5.0, -.12), rot=180, cor=rgb('e0b040'))
    _ceu(ceu, y=26)
    return {'cameras': {'geral': ((1.0, -7.5, 1.7), (0, 3, 2.9)), 'medio': ((.3, -3.4, 1.6), (0, 0, 1.2)),
                        'close_produto': ((.5, -1.4, 1.3), (.3, 0, 1.1))},
            'marcas': {'personagem': (0, -.2, 0), 'produto': (.3, -.3, 1.0)}}


def estudio(cor=rgb('f2c8a8'), pedestal=True):
    """Fundo infinito (ciclorama) para close de produto ou personagem sozinho."""
    pts = [(0, -3.0, 0), (0, 1.2, 0)] + [(0, 1.2 + math.sin(a) * 1.0, 1.0 - math.cos(a) * 1.0)
                                          for a in (math.radians(d) for d in (22.5, 45, 67.5, 90))] + [(0, 2.2, 6)]
    bm = bmesh.new()
    esq = [bm.verts.new((-6, y, z)) for _, y, z in pts]
    dir_ = [bm.verts.new((6, y, z)) for _, y, z in pts]
    for i in range(len(pts) - 1):
        bm.faces.new((esq[i], dir_[i], dir_[i + 1], esq[i + 1]))
    B.objeto('ciclorama', bm, B.mat_cor(cor, grao=False))
    if pedestal:
        B.objeto('pedestal', B.revolve([(0, .42), (.05, .42), (.06, .38), (.62, .38), (.65, .4)], 10),
                 B.mat_cor(B.escurece(cor, .82)), loc=(0, 0, 0))
    B.mundo((1, .95, .9), .25)
    B.luz_area((-1.6, -2.0, 2.6), 2.0, 110)
    B.luz_area((1.8, -1.2, 1.8), 1.5, 45, (.9, .95, 1))
    B.luz_area((0, 1.0, 3.2), 2.5, 35)
    return {'cameras': {'geral': ((0.3, -4.2, 1.6), (0, 0, 1.0)), 'medio': ((0.2, -2.4, 1.3), (0, 0, 1.0)),
                        'close_produto': ((0.15, -1.1, .95), (0, 0, .78))},
            'marcas': {'personagem': (-.5, -.3, 0), 'produto': (0, 0, .65)}}


CENARIOS = {'quintal': quintal, 'sala': sala, 'quarto': quarto, 'cozinha': cozinha, 'banheiro': banheiro,
            'rua': rua, 'estudio': estudio}

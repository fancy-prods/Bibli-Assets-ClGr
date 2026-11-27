"""Figurante humano do estilo lowpoly (dentro do Blender): proporção real (~1,77 m, cabeça 25 cm).

fig = Figurante(loc=(x, y, 0), rot=0, pele='moreno', cabelo='longo', cor_cabelo=..., camisa=..., ...)
fig.pose(POSES['oi'])            # dict de pose; ver POSES e pose_em() para trocas com overshoot
Origem: ferramentas/video/lowpoly1/cena.py (teste aprovado em 2026-11-26: "mais humano, cabeça menor, mais alto").
Peças rígidas articuladas (ombro, cotovelo, quadril, joelho, pescoço): combinam com o tremido e com "uma pose por frase".
"""
import math
import zlib

import bmesh
from mathutils import Euler

import lp_base as B
from lp_base import rgb

TONS_PELE = {'claro': rgb('f0c8a8'), 'medio': rgb('e0ac80'), 'moreno': rgb('c08a5c'), 'escuro': rgb('8a5a3c'),
             'retinto': rgb('5e3a28')}
CABELOS = ('curto', 'longo', 'rabo', 'careca')


def _cor(c, tabela=None):
    if isinstance(c, str):
        return (tabela or {}).get(c) or rgb(c)
    return tuple(c)


def rosto_tex(expr, pele, cabelo, estilo='curto', barba=False, cor_olho=(70, 52, 40)):
    """64x64 sobre 18x25 cm (pixel mais alto que largo). Olhos na metade da cabeça."""
    sombra = B.escurece(pele, .86)
    a = B.tela(64, 64, pele)
    if estilo != 'careca':
        B.ret(a, 0, 0, 64, 11, cabelo)
        for x in range(0, 64, 5):
            B.ret(a, x, 11, 3, 1 + (x // 5) % 3, cabelo)
        lat = 40 if estilo == 'longo' else 20
        B.ret(a, 0, 11, 6, lat, cabelo)
        B.ret(a, 58, 11, 6, lat, cabelo)
    else:
        B.ret(a, 0, 0, 64, 4, sombra)
    B.ret(a, 0, 31, 7, 33, sombra)
    B.ret(a, 57, 31, 7, 33, sombra)
    if estilo == 'longo':
        B.ret(a, 0, 11, 6, 40, cabelo)
        B.ret(a, 58, 11, 6, 40, cabelo)
    B.ret(a, 6, 58, 52, 6, sombra)
    sob_c = B.escurece(cabelo, .8) if estilo != 'careca' else B.escurece(pele, .55)
    sob = 23 if expr == 'surpreso' else 25
    for cx in (21, 43):
        B.ret(a, cx - 6, sob, 12, 2, sob_c)
        B.ret(a, cx - 6, 28, 12, 1, sombra)
    for cx in (21, 43):
        if expr == 'feliz':
            B.ret(a, cx - 4, 30, 8, 2, (50, 34, 30))
            B.ret(a, cx - 5, 32, 10, 1, sombra)
        else:
            hh = 4 if expr == 'surpreso' else 3
            B.ret(a, cx - 4, 29, 8, hh, (236, 232, 224))
            B.ret(a, cx - 2, 29, 4, hh, cor_olho)
            B.ret(a, cx - 1, 29 + hh // 2, 2, 1, (20, 16, 16))
    B.ret(a, 34, 32, 2, 9, sombra)
    B.ret(a, 28, 41, 8, 2, sombra)
    narina = B.escurece(pele, .62)
    B.ret(a, 26, 42, 2, 1, narina)
    B.ret(a, 36, 42, 2, 1, narina)
    labio = tuple(int(p * .78 + q * .22) for p, q in zip(B.escurece(pele, .8), (200, 90, 90)))
    boca = (80, 34, 36)
    if expr == 'feliz':
        B.ret(a, 24, 47, 16, 1, boca)
        B.ret(a, 22, 46, 2, 1, boca)
        B.ret(a, 40, 46, 2, 1, boca)
        B.ret(a, 25, 48, 14, 1, (232, 228, 220))
        B.ret(a, 26, 49, 12, 1, labio)
    elif expr == 'surpreso':
        B.ret(a, 28, 46, 8, 4, boca)
        B.ret(a, 28, 50, 8, 1, labio)
    else:
        B.ret(a, 25, 47, 14, 1, B.escurece(labio, .75))
        B.ret(a, 26, 48, 12, 1, labio)
    B.ret(a, 26, 52, 12, 1, sombra)
    if barba:
        bc = B.escurece(cabelo, .9)
        B.ret(a, 8, 44, 6, 16, bc)
        B.ret(a, 50, 44, 6, 16, bc)
        B.ret(a, 14, 52, 36, 8, bc)
        B.ret(a, 22, 44, 20, 2, bc)       # bigode
        B.ret(a, 26, 52, 12, 2, labio if expr != 'surpreso' else boca)
    return a


def camisa_tex(cor, pele, estampa='listras', gola='v'):
    a = B.tela(64, 64, cor)
    escura = B.escurece(cor, .8)
    if estampa == 'listras':
        for y in range(0, 64, 8):
            B.ret(a, 0, y, 64, 2, escura)
    elif estampa == 'xadrez':
        for v in range(0, 64, 12):
            B.ret(a, v, 0, 3, 64, escura)
            B.ret(a, 0, v, 64, 3, escura)
    B.ret(a, 0, 56, 64, 8, escura)
    B.granula(a, zlib.crc32(repr((cor, estampa)).encode()))
    if gola == 'v':
        B.ret(a, 22, 0, 20, 6, pele)
        for i in range(6):
            B.ret(a, 22 + i * 2, 6 + i, 20 - i * 4, 1, pele)
        B.ret(a, 16, 0, 6, 10, (240, 240, 235))
        B.ret(a, 42, 0, 6, 10, (240, 240, 235))
        for y in (20, 32, 44):
            B.ret(a, 31, y, 3, 3, (240, 240, 235))
    else:                                   # gola redonda (camiseta)
        B.ret(a, 24, 0, 16, 4, pele)
        B.ret(a, 22, 0, 2, 3, pele)
        B.ret(a, 40, 0, 2, 3, pele)
        B.ret(a, 22, 4, 20, 1, escura)
    return a


class Figurante:
    _n = 0

    def __init__(self, loc=(0, 0, 0), rot=0, pele='medio', cabelo='curto', cor_cabelo=rgb('3c2a1e'),
                 camisa=rgb('2f9e8f'), estampa='listras', gola='v', calca=rgb('3b4670'), sapato=rgb('2a2424'),
                 altura=1.0, corpo=1.0, barba=False, cor_olho=(70, 52, 40)):
        """altura: escala geral (0,92–1,08). corpo: largura de tronco e membros (0,9–1,2)."""
        Figurante._n += 1
        uid = f'f{Figurante._n}'
        pele, cor_cabelo = _cor(pele, TONS_PELE), _cor(cor_cabelo)
        camisa, calca, sapato = _cor(camisa), _cor(calca), _cor(sapato)
        k = corpo
        self.img = {e: B.imagem(f'rosto_{uid}_{e}', rosto_tex(e, pele, cor_cabelo, cabelo, barba, cor_olho), False)
                    for e in ('normal', 'feliz', 'surpreso')}
        self.m_rosto = B.mat_img(f'rosto_{uid}', self.img['normal'])
        m_camisa = B.mat_img(f'camisa_{uid}', B.imagem(f't_camisa_{uid}', camisa_tex(camisa, pele, estampa, gola), False))
        m_pele, m_cab = B.mat_cor(pele, grao=False), B.mat_cor(cor_cabelo)
        m_manga, m_calca, m_sap = B.mat_cor(camisa), B.mat_cor(calca), B.mat_cor(sapato)

        self.raiz = B.vazio('fig_' + uid, loc=loc, rot_z=rot, escala=altura)
        self.pelve = B.vazio('pelve', self.raiz, (0, 0, .93))
        B.objeto('quadril', B.prisma([(-.12, .155 * k, .1 * k), (.03, .15 * k, .1 * k)], 8), m_calca, self.pelve)
        bm = B.prisma([(0, .145 * k, .095 * k), (.12, .14 * k, .092 * k), (.30, .165 * k, .105 * k), (.44, .19 * k, .11 * k),
                       (.51, .17 * k, .1 * k), (.54, .07, .06)], 8)
        B.uv_frente(bm, -.19 * k, .19 * k, 0, .54)
        self.torso = B.objeto('torso', bm, m_camisa, self.pelve)
        self.pescoco = B.vazio('pescoco', self.torso, (0, 0, .52))
        B.objeto('pescoco_m', B.prisma([(0, .05, .052), (.1, .048, .05)], 6, False, False), m_pele, self.pescoco)
        self.cabeca = B.vazio('cabeca', self.pescoco, (0, .005, .07))
        bm = B.prisma([(0, .04, .045), (.035, .07, .075), (.09, .083, .098), (.16, .088, .104), (.215, .08, .098),
                       (.245, .05, .065), (.255, 0, 0)], 8)
        B.uv_frente(bm, -.09, .09, 0, .255, costas_uv=(.02, .98) if cabelo != 'careca' else (.5, .5), limite=.35,
                    mat_lado=1)
        B.objeto('cabeca_m', bm, [self.m_rosto, m_cab if cabelo != 'careca' else m_pele], self.cabeca)
        if cabelo != 'careca':
            bm = B.prisma([(.12, .093, .108), (.2, .092, .106), (.25, .07, .08), (.27, .035, .04), (.275, 0, 0)], 8, False, False)
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y < -.02 and f.calc_center_median().z < .2],
                             context='FACES')
            B.objeto('cabelo', bm, m_cab, self.cabeca)
        if cabelo == 'longo':
            B.objeto('cabelo_costas', B.caixa(.2, .05, .3, -.12, y0=.08), m_cab, self.cabeca)
            for s in (-1, 1):
                B.objeto('mecha', B.caixa(.035, .1, .22, -.06, s * .085, .02), m_cab, self.cabeca)
        elif cabelo == 'rabo':
            B.objeto('rabo', B.prisma([(-.12, .025, .025), (0, .04, .04), (.04, .03, .03)], 6), m_cab, self.cabeca, (0, .11, .16),
                     (math.radians(-20), 0, 0))
        for s in (1, -1):
            B.objeto(f'orelha{s}', B.caixa(.02, .035, .06, .1), m_pele, self.cabeca, (s * .088, .01, 0))
        self.ombro, self.cotovelo, self.quadril, self.joelho = {}, {}, {}, {}
        for s in (1, -1):
            self.ombro[s] = B.vazio(f'ombro{s}', self.torso, (s * .185 * k, 0, .46))
            B.objeto(f'manga{s}', B.prisma([(-.14, .064 * k, .064 * k), (0, .068 * k, .068 * k), (.035, .05, .05)], 6), m_manga,
                     self.ombro[s])
            B.objeto(f'braco{s}', B.prisma([(-.29, .047 * k, .047 * k), (-.13, .053 * k, .053 * k)], 6), m_pele, self.ombro[s])
            self.cotovelo[s] = B.vazio(f'cotovelo{s}', self.ombro[s], (0, 0, -.29))
            B.objeto(f'antebraco{s}', B.prisma([(-.25, .036, .036), (-.12, .046 * k, .046 * k), (0, .045 * k, .045 * k)], 6),
                     m_pele, self.cotovelo[s])
            B.objeto(f'mao{s}', B.prisma([(-.43, .02, .015), (-.39, .05, .022), (-.29, .05, .025), (-.25, .03, .022)], 6),
                     m_pele, self.cotovelo[s])
            self.quadril[s] = B.vazio(f'quadril{s}', self.pelve, (s * .085 * k, 0, -.05))
            B.objeto(f'coxa{s}', B.prisma([(-.43, .06 * k, .06 * k), (-.2, .078 * k, .078 * k), (0, .088 * k, .088 * k)], 6),
                     m_calca, self.quadril[s])
            self.joelho[s] = B.vazio(f'joelho{s}', self.quadril[s], (0, 0, -.43))
            B.objeto(f'canela{s}', B.prisma([(-.41, .045, .045), (-.25, .057 * k, .057 * k), (0, .06 * k, .06 * k)], 6),
                     m_calca, self.joelho[s])
            B.objeto(f'sapato{s}', B.caixa(.1, .26, .075, -.455), m_sap, self.joelho[s], (0, -.045, 0))
        self.giro0 = rot
        self.z0 = loc[2]
        self.pose(POSES['parado'])

    def pose(self, p):
        r = math.radians
        self.raiz.location.z = self.z0 + p.get('pulo', 0)
        self.raiz.rotation_euler = Euler((0, 0, r(self.giro0 + p.get('giro', 0))))
        self.torso.rotation_euler = Euler((r(p.get('inclina', 0)), 0, r(p.get('torce', 0))))
        cx, cz, cy = p.get('cabeca', (0, 0, 0))
        self.cabeca.rotation_euler = Euler((r(cx), r(cy), r(cz)))
        for s in (1, -1):
            ab, fr, cot, gira = _b4(p['braco'][s])
            # gira: braço gira no eixo vertical, levando o antebraço dobrado para o centro do corpo (cruzar braços)
            self.ombro[s].rotation_euler = Euler((r(-fr), r(-s * ab), r(-s * gira)), 'YXZ')
            self.cotovelo[s].rotation_euler = Euler((r(-cot), 0, 0))
            fr_p, jo = p.get('perna', {}).get(s, (0, 0))
            self.quadril[s].rotation_euler = Euler((r(-fr_p), r(-s * 3), 0))
            self.joelho[s].rotation_euler = Euler((r(jo), 0, 0))
        self.m_rosto.node_tree.nodes[self.m_rosto['tex_node']].image = self.img[p.get('rosto', 'normal')]


# braco: {lado: (abduzir, frente, cotovelo[, gira])} em graus; lado +1 = direita da tela
POSES = {
    'parado': {'braco': {1: (8, 0, 8), -1: (8, 0, 8)}},
    'oi': {'braco': {1: (150, 10, 25), -1: (10, 0, 10)}, 'cabeca': (0, 0, -6), 'rosto': 'feliz', 'torce': -4},
    'apresenta': {'braco': {1: (70, 35, 15), -1: (12, 10, 20)}, 'cabeca': (4, 18, -4), 'rosto': 'feliz', 'torce': 12, 'giro': 8},
    'pensa': {'braco': {1: (25, 40, 95), -1: (20, 50, 140)}, 'cabeca': (-6, 22, 8), 'rosto': 'surpreso', 'torce': 14, 'giro': 14,
              'inclina': -4},
    'uau': {'braco': {1: (160, 0, 15), -1: (160, 0, 15)}, 'cabeca': (-8, 0, 0), 'rosto': 'surpreso',
            'perna': {1: (10, 20), -1: (-5, 10)}},
    'bracos_cruzados': {'braco': {1: (4, 18, 100, 62), -1: (4, 14, 96, 66)}, 'cabeca': (-4, 0, 0), 'torce': -3},
    'aponta': {'braco': {1: (75, 60, 5), -1: (10, 0, 12)}, 'cabeca': (0, 12, 0), 'rosto': 'normal', 'torce': 10},
    'segura': {'braco': {1: (15, 55, 70), -1: (8, 0, 10)}, 'cabeca': (8, 10, 0), 'rosto': 'normal'},
    'triste': {'braco': {1: (4, 0, 4), -1: (4, 0, 4)}, 'cabeca': (18, 0, 0), 'inclina': 6},
}


def _b4(b):
    return tuple(b) + (0,) * (4 - len(b))


def mistura(pa, pb, k):
    def lerp(a, b):
        return a + (b - a) * k
    out = {'rosto': pb.get('rosto', 'normal') if k > .5 else pa.get('rosto', 'normal')}
    out['braco'] = {s: tuple(lerp(a, b) for a, b in zip(_b4(pa['braco'][s]), _b4(pb['braco'][s]))) for s in (1, -1)}
    out['perna'] = {s: tuple(lerp(a, b) for a, b in zip(pa.get('perna', {}).get(s, (0, 0)), pb.get('perna', {}).get(s, (0, 0))))
                    for s in (1, -1)}
    out['cabeca'] = tuple(lerp(a, b) for a, b in zip(pa.get('cabeca', (0, 0, 0)), pb.get('cabeca', (0, 0, 0))))
    for k2 in ('torce', 'giro', 'inclina', 'pulo'):
        out[k2] = lerp(pa.get(k2, 0), pb.get(k2, 0))
    return out


def back_out(x, s=1.9):
    x -= 1
    return x * x * ((s + 1) * x + s) + 1


def pose_em(linha, t, troca=.22):
    """linha: [(t0, nome_da_pose)]. Troca rápida com overshoot ("uma pose por frase") + respiração na cabeça."""
    i = max(j for j, (t0, _) in enumerate(linha) if t >= t0)
    atual = POSES[linha[i][1]]
    if i > 0:
        k = (t - linha[i][0]) / troca
        if k < 1:
            atual = mistura(POSES[linha[i - 1][1]], POSES[linha[i][1]], back_out(max(k, 0)))
    atual = {**atual, 'braco': dict(atual['braco'])}
    atual['cabeca'] = tuple(c + d for c, d in zip(atual.get('cabeca', (0, 0, 0)), (math.sin(t * 2.1) * 2, 0, math.sin(t * 1.3) * 2)))
    return atual

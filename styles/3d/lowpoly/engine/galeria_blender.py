"""Renders de conferência (dentro do Blender). Chamado por galeria.py.

blender -b --factory-startup --python galeria_blender.py -- --cenario sala --camera geral --out x.png
blender -b --factory-startup --python galeria_blender.py -- --objetos pinheiro,arvore,... --out x.png
"""
import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lp_base as B           # noqa: E402
import lp_cenarios as C       # noqa: E402
import lp_objetos as O        # noqa: E402
import lp_personagem as P     # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument('--cenario')
ap.add_argument('--camera', default='geral')
ap.add_argument('--objetos')
ap.add_argument('--elenco', action='store_true')
ap.add_argument('--out', required=True)
ap.add_argument('--largura', type=int, default=270)
ap.add_argument('--altura', type=int, default=480)
A = ap.parse_args(argv)

B.limpa()
B.configura_render(A.largura, A.altura)

ELENCO = [   # figurantes de exemplo (variedade de pele, cabelo, corpo e roupa)
    dict(pele='claro', cabelo='curto', cor_cabelo=B.rgb('c89a58'), camisa=B.rgb('c0503c'), estampa='lisa', gola='redonda',
         calca=B.rgb('5a5a62'), pose='bracos_cruzados'),
    dict(pele='moreno', cabelo='longo', cor_cabelo=B.rgb('2a1c14'), camisa=B.rgb('8a5ac0'), estampa='lisa', gola='redonda',
         calca=B.rgb('2f3a5a'), altura=.95, corpo=.92, pose='oi'),
    dict(pele='medio', cabelo='curto', camisa=B.rgb('2f9e8f'), pose='apresenta'),
    dict(pele='escuro', cabelo='careca', barba=True, cor_cabelo=B.rgb('1c1410'), camisa=B.rgb('e0b040'), estampa='xadrez',
         calca=B.rgb('4a3a2a'), corpo=1.15, pose='pensa'),
    dict(pele='retinto', cabelo='rabo', cor_cabelo=B.rgb('141010'), camisa=B.rgb('3c8fd0'), estampa='listras', gola='redonda',
         calca=B.rgb('2a2a30'), altura=.94, corpo=.95, pose='uau'),
]

if A.elenco:
    C.estudio(B.rgb('d8e4ec'), pedestal=False)
    for i, kw in enumerate(ELENCO):
        kw = dict(kw)
        pose = kw.pop('pose')
        f = P.Figurante(loc=((i - 2) * .62, (i % 2) * .35, 0), **kw)
        f.pose(P.POSES[pose])
    B.camera((0, -4.6, 1.3), (0, .1, .95), lente=24)
elif A.cenario:
    info = C.CENARIOS[A.cenario]()
    pos, alvo = info['cameras'][A.camera]
    B.camera(pos, alvo)
else:
    # vitrine: objetos normalizados para ~1 m numa grade 2 colunas, no estúdio claro
    C.estudio(B.rgb('e8e0d4'), pedestal=False)
    nomes = A.objetos.split(',')
    cols = 2
    linhas = math.ceil(len(nomes) / cols)
    for i, nome in enumerate(nomes):
        f, kw, tam = O.OBJETOS[nome]
        c, l = i % cols, i // cols
        x = (c - (cols - 1) / 2) * 1.25
        y = .9 - l * 1.4               # fileiras vêm para a frente (o fundo curva em y≈1,2)
        f(loc=(x, y, 0), rot=-20 if nome not in ('quadro', 'janela', 'porta', 'toalha') else 0, escala=1.0 / tam, **kw)
    meio_y = .9 - (linhas - 1) * .7
    B.camera((0, meio_y - 4.6 - linhas * .5, 2.6 + linhas * .8), (0, meio_y, .35), lente=40)

B.renderiza(A.out)

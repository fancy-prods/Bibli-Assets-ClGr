"""Galeria de conferência do estilo lowpoly: renderiza cenários e vitrines de objetos e monta folhas.

python galeria.py                      # tudo
python galeria.py --so cenarios        # ou objetos
python galeria.py --cenarios sala,rua --cameras geral,medio
Saída: binarios/lowpoly/galeria/ (fora do Git).
"""
import argparse
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import acabamento

AQUI = Path(__file__).resolve().parent
PROJ = AQUI.parents[4]
BLENDER = PROJ / 'ferramentas/blender/blender-4.3.2-windows-x64/blender.exe'
SAIDA = PROJ / 'binarios/lowpoly/galeria'
CENARIOS = ['quintal', 'sala', 'quarto', 'cozinha', 'banheiro', 'rua', 'estudio']
PAGINAS = [
    ['pinheiro', 'arvore', 'arbusto', 'pedra', 'vaso_planta', 'nuvem'],
    ['cerca', 'banco_praca', 'poste', 'carro', 'casa', 'predio'],
    ['mesa', 'cadeira', 'sofa', 'cama', 'criado_mudo', 'estante'],
    ['tapete', 'quadro', 'janela', 'porta', 'caixa_papelao', 'notebook'],
    ['bancada', 'geladeira', 'fogao', 'pia_banheiro', 'vaso_sanitario', 'chuveiro'],
    ['toalha', 'frasco', 'garrafa', 'pote', 'tubo', 'spray'],
    ['caneca', 'celular'],
]


def blender(*args):
    r = subprocess.run([str(BLENDER), '-b', '--factory-startup', '--python', str(AQUI / 'galeria_blender.py'), '--', *args],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode != 0 or 'Error' in r.stdout and 'Traceback' in r.stdout:
        print(r.stdout[-3000:], r.stderr[-2000:])
        raise SystemExit('falhou: ' + ' '.join(args))


def folha(itens, destino):
    """itens: [(rótulo, png cru)] -> folha com acabamento 'meio', 540x960 por quadro."""
    f = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 28)
    cols = min(len(itens), 5)
    linhas = (len(itens) + cols - 1) // cols
    out = Image.new('RGB', (540 * cols, 1004 * linhas), (20, 20, 24))
    d = ImageDraw.Draw(out)
    for i, (rot, png) in enumerate(itens):
        x, y = 540 * (i % cols), 1004 * (i // cols)
        out.paste(acabamento.aplica(Image.open(png), 'meio', 2), (x, y + 44))
        d.text((x + 12, y + 6), rot, font=f, fill=(255, 225, 70))
    out.save(destino)
    print(destino)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--so', choices=['cenarios', 'objetos', 'elenco'])
    ap.add_argument('--cenarios', default=','.join(CENARIOS))
    ap.add_argument('--cameras', default='geral')
    A = ap.parse_args()
    (SAIDA / 'cru').mkdir(parents=True, exist_ok=True)
    if A.so in (None, 'elenco'):
        png = SAIDA / 'cru' / 'elenco.png'
        blender('--elenco', '--out', str(png), '--largura', '480', '--altura', '480')
        im = acabamento.aplica(Image.open(png), 'meio', 2)
        im.save(SAIDA / 'elenco.png')
        print(SAIDA / 'elenco.png')
    if A.so in (None, 'cenarios'):
        itens = []
        for c in A.cenarios.split(','):
            for cam in A.cameras.split(','):
                png = SAIDA / 'cru' / f'{c}_{cam}.png'
                blender('--cenario', c, '--camera', cam, '--out', str(png))
                itens.append((f'{c} · {cam}', png))
        folha(itens, SAIDA / 'cenarios.png')
    if A.so in (None, 'objetos'):
        itens = []
        for i, pag in enumerate(PAGINAS):
            png = SAIDA / 'cru' / f'objetos_{i}.png'
            blender('--objetos', ','.join(pag), '--out', str(png))
            itens.append((' · '.join(pag[:3]) + (' …' if len(pag) > 3 else ''), png))
        folha(itens, SAIDA / 'objetos.png')


if __name__ == '__main__':
    main()

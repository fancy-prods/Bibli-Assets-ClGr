# Estilo lowpoly (v0, categoria 3D)

Primeiro estilo da categoria **3D** (`styles/3d/`), criada em 2026-11-26. Assets registrados em `catalog.json`.

3D low poly com textura em pixel art, para a Unfold e para anúncios em geral. Referência: vídeo "How to make low poly
videos with Claude" (guaxinim de terno amarelo, 2026-11-26). Tudo é gerado por código no Blender 4.3.2 portátil
(`ferramentas/blender/`), sem modelos baixados (modelos 3D de terceiros CC0 estão liberados pelo Arthur, se precisar).

## Receita (6 passos do vídeo de referência, como ficou aqui)
1. **Low poly**: poucas faces, flat shading. Sólidos por anéis (`prisma`/`revolve`), caixas e icosferas sacudidas (`bolha`).
2. **Texturas de pixel pintadas por código** (16–64 px, filtro `Closest`). Cores chapadas ganham **grão** (≈30% dos pixels
   um tom acima/abaixo), o que tira o ar de "boneco de borracha". **Pele nunca tem grão** (parece mancha); cores claras
   recebem grão discreto.
3. **Render pequeno (270×480) ampliado 4× sem suavizar** → 1080×1920.
4. **Tremido**: vértices presos a uma grade da tela (`lp_base.tremido`, grade = metade da resolução) + **dither**
   ordenado. Acabamento padrão `meio` (entre B e C, escolhido pelo Arthur em 2026-11-26): pretos/brancos levemente
   cortados, saturação 1,15, 9 níveis por canal; a grama tem saturação contida para não virar neon.
5. **Cortar e rotular**: objeto abre em duas metades que giram para mostrar o corte; rótulo em fonte pixel (sem antialias)
   com linha até um ponto 3D projetado. Exemplo: garrafa térmica com parede dupla/vácuo (`ferramentas/video/lowpoly1`).
6. **Uma pose por frase**: troca rápida (0,22 s) com overshoot (`lp_personagem.pose_em`), respiração leve na cabeça.

Scrollstopper vale aqui também: a câmera já se move no quadro 0.

## Personagem (`engine/lp_personagem.py`)
Proporção humana (o Arthur pediu "mais humano, cabeça menor, mais alto"): ~1,77 m, cabeça 25 cm, ombros 42 cm.
Peças rígidas articuladas (pescoço, ombro, cotovelo, quadril, joelho); rosto 64 px com 3 expressões (`normal`, `feliz`,
`surpreso`) trocadas junto com a pose.
- Parâmetros: `pele` (claro, medio, moreno, escuro, retinto ou hex), `cabelo` (curto, longo, rabo, careca), `cor_cabelo`,
  `barba`, `camisa`, `estampa` (listras, lisa, xadrez), `gola` (v, redonda), `calca`, `sapato`, `altura` (0,92–1,08),
  `corpo` (0,9–1,2).
- Poses: parado, oi, apresenta, pensa, uau, bracos_cruzados, aponta, segura, triste. Braço = (abduzir, frente, cotovelo,
  gira) em graus.
- O protagonista da Unfold ainda não foi definido (falta referência do Arthur).

## Objetos (`engine/lp_objetos.py`)
`f(loc, rot, escala, **params)`, metros, frente para -Y. Natureza: pinheiro, arvore, arbusto (flores), pedra, nuvem,
vaso_planta. Exterior: cerca, banco_praca, poste (aceso), carro, predio (andares), casa. Móveis: mesa, cadeira, sofa,
cama, criado_mudo (abajur aceso), estante (livros), tapete, quadro (arte pixel aleatória), janela (vidro emite luz,
cortina), porta. Cozinha/banheiro: bancada (pia), geladeira, fogao, pia_banheiro (espelho), vaso_sanitario, chuveiro
(box de vidro), toalha. Pequenos: frasco (perfis garrafa, frasco, pote, tubo, spray, lata; rótulo liso, sem marca),
caneca, celular (tela acesa), notebook (abertura), caixa_papelao.

## Cenários (`engine/lp_cenarios.py`)
quintal, sala, quarto (noite), cozinha, banheiro, rua, estudio (fundo infinito + pedestal para close de produto).
Cômodos são "palco": parede do fundo + laterais, sem teto, aberto para a câmera. Cada cenário devolve câmeras
(`geral`, `medio`, `close_produto`) e marcas (`personagem`, `produto`, ...).

## Render
- **Eevee não roda na GPU deste PC** (HW_UNSUPPORTED): Cycles na CPU, 16 amostras + denoise, metade dos núcleos
  (≈12 s por quadro a 270×480). 10 s de vídeo ≈ 1 h na fila. Testar Workbench se precisar de volume.
- Render de vídeo sempre pela fila (`ferramentas/fila`).

## Conferência
`python styles/3d/lowpoly/engine/galeria.py [--so elenco|cenarios|objetos]` → `binarios/lowpoly/galeria/` (elenco.png, cenarios.png,
objetos.png), já com o acabamento.

## Catálogo
Registrado em 2026-11-26 (aprovado pelo Arthur): `lowpoly.base`, `lowpoly.acabamento`, `lowpoly.figurante`,
`lowpoly.objetos`, `lowpoly.cenarios`, `lowpoly.galeria`.

# Estilo "causo": guia de produção (v0)

Historinha contada por um narrador, com personagem de nome, em vetor chapado com textura de papel e
profundidade de campo de câmera. Engenharia reversa do anúncio da Hidrotec caça-vazamentos
(@waldomirlucasnune; análise em `binarios/referencias/videos_2026-11-20/ANALISE.md`).
Protótipo: `examples/conta_de_luz.py` ("A conta de luz da Cida", história original, sem marca, sem voz).

O motor é `engine/causo.py` (pycairo + Pillow + numpy + ffmpeg). **Não altere o motor para um vídeo
específico**: cada vídeo é um script com `plano(t)` e `camadas(t, st)`.

---

## 1. Quando usar

- Anúncio de **serviço local** ou prestador (encanador, eletricista, dedetização, vidraceiro, clínica):
  a história mostra o problema na casa de alguém, o teste que o espectador pode fazer e a solução.
- Qualquer "causo" de 60–110 s com começo no meio da ação e virada.

Não serve para produto de TikTok Shop com foco em embalagem (para isso: `pop-explica`).

## 2. Estrutura do roteiro (da referência)

1. **Gancho no meio da ação**: o choque, em uma frase ("A conta de luz dobrou.").
2. Detalhe que piora ("E a Cida nem tem ar-condicionado.").
3. **"Mas calma, volta um pouco."** → efeito VHS de rebobinar e a cena tranquila de antes.
4. O **teste que todo mundo devia saber** (o espectador consegue repetir em casa).
5. Mecanismo do problema (casa em corte, cano na parede, fio escondido).
6. Solução: pesquisa no celular, liga, a empresa responde (tela dividida).
7. Processo mostrado passo a passo (equipamento, "quebra só um quadradinho").
8. Resultado + "O Fulano aprovou e recomenda".
9. CTA: repete o teste, **cidades atendidas**, nome da empresa, "o número tá aí na tela".

Narrador em terceira pessoa, frases curtas, jeito de falar da região do cliente ("tu", "bem de marola").
Sem valor em R$ inventado: o número vem do cliente ou não aparece.

## 3. Especificação técnica

- 1080×1920, 30 fps, H.264 CRF 18. Narrador rápido: ~3 palavras/s.
- **Corte seco a cada ~2 s** (a referência tem 48 cortes em 107 s). Cada plano tem movimento próprio
  (push-in, pull-out, pan, tremor de mão).
- **Scrollstopper**: o plano 0 já entra em movimento (push-in rápido + tremor + aberração de cor nos
  primeiros 4 quadros). Conferir quadro 0 ≠ quadro 3.
- Protótipo de estilo sem voz: `falas_simuladas()`.

## 4. Visual

- Vetor **chapado** com uma faixa de sombra lateral (`preenche(..., sombra=(px, cor))`), sem contorno,
  paleta quente apagada (`P`: parede bege, porta marrom, grama verde-oliva, céu claro).
- **Textura de papel** em todo quadro (mancha de baixa frequência + grão fino que muda a cada quadro).
- **Profundidade de campo**: cada plano é uma pilha de camadas `(blur_px, paralaxe_k, desenhar)`.
  Fundo borrado (16–26 px), personagem/objeto em foco nítido, às vezes planta borrada na frente (40 px).
- Tipos de plano que a referência alterna (usar todos ao longo do vídeo):
  - close do personagem com expressão forte (susto = olhos brancos enormes com contorno, cabelo espetado,
    boca aberta com língua);
  - **primeira pessoa**: mãos do personagem segurando o objeto (`maos_pov`), ou os pés olhando para baixo;
  - close de objeto que explica (conta, tomada, relógio de luz, celular);
  - plano aberto do lugar (fachada, sala) com o personagem pequeno;
  - casa em corte mostrando o problema escondido (a fazer: `casa_corte`).
- Personagem (`pessoa`): de frente, cabeça grande, olhos pequenos com contorno, corpo reto de camiseta e
  calça. Expressões: neutro, susto, relaxado, preocupado, desconfiado. Braços: baixo, segura, mao_cabeca,
  aponta. Penteados: curto, coque, franja. Cores por personagem (`cores`).

## 5. Legenda

- 2–3 palavras por vez, **nunca juntando duas falas**; quebra depois de pontuação.
- Caixa alta, Bahnschrift Bold Condensed 100 px (reserva: Rubik 800), branca com sombra escura difusa;
  **palavra falada em laranja** (#f2b233).
- Posição por plano (`cap_y`): longe do rosto em foco. Close de rosto → no alto (~330); objeto → embaixo
  (~1500–1650).

## 6. Efeitos

- "Volta um pouco": `vhs` (dessatura, linhas de varredura, faixa clara rolando, ◀◀, aberração de cor) por
  ~1,2 s e some.
- Susto: `glitch` (aberração de cor) nos 4 primeiros quadros + `tremor`.

## 7. Som (para o vídeo de verdade)

- Narração por cima de trilha leve e constante; pops/whooshes curtos nos cortes de objeto.
- Seguir as regras de som do `CLAUDE.md` do projeto (impacto seco nas ênfases, ganho final 0,95).

## 8. API do motor (resumo)

| Função | Para quê |
|---|---|
| `falas_simuladas(textos)` | tempos inventados → `(linhas, duração)` |
| `Render(plano, camadas, linhas, dur)` | `.folha(jpg)` e `.video(mp4, wav)` |
| `plano(t)` → `dict(cam=(cx, cy, escala), cap_y, tremor, glitch, vhs, legenda)` | estado do quadro |
| `camadas(t, st)` → `[(blur, k, desenhar(ctx)), …]` | pilha de trás para a frente |
| `pessoa`, `maos_pov` | personagens |
| `conta`, `tomada`, `caixa_medidor`, `medidor` | objetos |
| `interior`, `fachada`, `ceu_jardim`, `parede_reboco`, `folhagem_frente` | cenários |
| `preenche`, `P` (paleta), `vhs`, `rgb_split`, `Legenda` | peças avulsas |

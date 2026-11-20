# Estilo "cosmico": guia de produção (v0)

Diálogo curto entre um personagem pequeno e um ser cósmico gigante, com **uma palavra por vez** na tela.
Engenharia reversa do reel "Are you God?" (@frimmersif; análise em
`binarios/referencias/videos_2026-11-20/ANALISE.md`). Protótipo aprovado em 2026-11-20: `examples/o_tempo.py`
(cosmos1, "O Tempo").

O motor é `engine/cosmico.py` (pycairo + Pillow + numpy + PyAV + ffmpeg). **Não altere o motor para um vídeo
específico**: cada vídeo é um script que desenha o seu ser cósmico e define os planos.

---

## 1. Quando usar

- Histórias curtas com virada no fim (o que parecia uma coisa é outra).
- Ideia de um livro dramatizada como conversa (o "ser" é a ideia: o Tempo, o Dinheiro, o Hábito, o Medo).
- Conteúdo filosófico ou de reflexão, de 45 a 75 s.

Não serve para produto de TikTok Shop (para isso: `pop-explica`) nem para explicação com dados.

## 2. O que não copiar da referência

- O texto do "Are you God?" é a adaptação do conto *The Egg* (Andy Weir): **roteiros são sempre nossos**.
- O menino de moletom laranja e o Deus em forma de ovo são do criador. Os nossos: protagonista de moletom
  verde-água com um emblema no peito (`protagonista`) e um ser cósmico com forma própria de cada vídeo
  (ex.: ampulheta). Forma de ovo, não.

## 3. Especificação técnica

- 1080×1920, 30 fps, H.264 CRF 18, AAC 192k, ganho final ≤ 0,95.
- Ritmo: ~2,7 palavras/s; pausa de ~0,4 s entre falas (o diálogo corre, sem respiro longo).
- **Protótipo de estilo: sem ElevenLabs.** `falas_simuladas()` inventa os tempos e o vídeo sai mudo.
  Vídeo de verdade: uma mp3 por fala + `align.py` do pop-explica → `falas_de_align()`.
- Render pesado em segundo plano; o motor baixa a prioridade sozinho. ~20 s de render por segundo de vídeo.

## 4. Roteiro

- Duas vozes: o pequeno pergunta, o ser responde. Frases curtas (2 a 8 palavras).
- A primeira fala é uma pergunta que já cria mistério ("Você é a Morte?", "Quem é você?").
- Uma **imagem nova por frase** (~2 s): cada frase precisa de uma metáfora visual que se desenhe
  (balões de pensamento, multidão, planetinha, portais, grade de rostos, objeto nas mãos do ser…).
- A virada vem nos últimos 10 s e é mostrada, não só dita (na referência: o ovo de galáxia nas mãos).
- Escreva no roteiro, ao lado de cada fala, a imagem dela (ver `../../../ferramentas/video/cosmos1/roteiro.md`).

## 5. Legenda (o que mais segura a atenção)

- **Uma palavra por vez**, caixa alta, Rubik 900, até 900 px de largura (encolhe para caber), centro em y = 660.
- Creme com brilho amarelo suave, leve aberração vermelho/ciano (±4 px) e sombra escura.
- Palavras funcionais (é, o, que, pra, você…) a 72% de opacidade: as de sentido saltam.
- Entra com um "pop" de 0,09 s (escala 1,14 → 1). Há sempre uma palavra na tela, desde o quadro 0.
- Atravessa as passagens junto com a imagem (o borrão de zoom pega a palavra também).
- Composição: deixe a faixa y 575–745 sem rosto; o ser fica acima, o protagonista abaixo.

## 6. Visual

- Céu de galáxia (`ceu()`): gradiente escuro, nebulosa, estrelas, galáxias espirais. Paletas `roxo` (padrão),
  `azul` e `verde`. A referência muda de cor em momentos de virada (dia azul, verde-água); use `paleta` no plano.
- Ser cósmico: vidro com galáxia dentro (`vidro_galaxia`), contorno lavanda brilhante, rosto de luz
  (`rosto_cosmico`: olhos grandes brancos, íris índigo, sorriso de traço). **Gigante**, no alto do quadro;
  o protagonista pequeno embaixo. O contraste de tamanho é o efeito principal.
- Protagonista chibi com volume (gradientes, luz de borda lavanda do lado do ser) e um **emblema que brilha no
  peito** (`relogio` ou `orbe`). O emblema conta a história: pulsa no susto, apaga na tristeza.
- Brilho sempre atrás do que o cobre (camada `gl`, desfocada e somada).
- Cone de luz do alto (`cone_de_luz`) no primeiro plano, enfraquecendo quando o ser aparece.
- Nada parado: céu deriva, estrelas piscam, poeira em primeiro plano, respiração do personagem, câmera em
  movimento contínuo.

## 7. Câmera e passagens

- Cada plano: 1 a 4 s, com push-in ou tilt (nunca câmera parada).
- Planos típicos: aberto (ser + protagonista), close no susto (escala ~2,4 com tremor de 0,25 s),
  descida pelo corpo do ser, close no rosto do ser (escala ~2).
- Troca de plano = **borrão de zoom** de 0,28 s com flash leve (`zoom_blur`, automático em `cortes`).
  Corte seco quase nunca.

## 8. Som

- Leito musical constante, nunca silêncio (`06_ambiencia/Drone Ethereal Space.wav` a 0,22).
- Whoosh discreto em cada passagem (`02_whooshes/Epic_Swishes_Simple_01.wav` a 0,35).
- Entrada do ser: `11_magia_energia/Time_Freeze_01.wav`; brilho/revelação: `Gleams_*`.

## 9. Como fazer um vídeo

1. Roteiro com a imagem de cada fala → aprovação do Arthur.
2. Copie `examples/o_tempo.py`, troque o ser cósmico (forma em `caminho(c)` + `vidro_galaxia` + `rosto_cosmico`)
   e reescreva `plano(t)`.
3. `--sheet` (folha de contato, ~10 s, tempos simulados) até a composição fechar.
4. Prévia curta → vozes → vídeo inteiro.

## 10. API do motor (resumo)

| Função | Para quê |
|---|---|
| `falas_simuladas(textos)` / `falas_de_align(pasta, n)` | tempos de palavra → `(linhas, duração)` |
| `Render(plano, desenhar, linhas, dur, cortes, paletas=("roxo",))` | `.folha(jpg)` e `.video(mp4, wav)` |
| `plano(t)` → `dict(cam=(cx, cy, escala), escuro, legenda, paleta, …)` | estado do quadro; o resto é livre |
| `desenhar(ctx, gl, t, st, rec)` | desenha o mundo; `rec["tex"]` = textura de galáxia |
| `vidro_galaxia`, `contorno_brilho`, `rosto_cosmico` | ser cósmico de qualquer forma |
| `protagonista(ctx, gl, t, x, y, esc, pose, cores)` | pose: olhar, susto, curioso, luz, bracos |
| `cone_de_luz`, `ceu`, `textura_galaxia`, `zoom_blur`, `Legenda`, `mix` | peças avulsas |

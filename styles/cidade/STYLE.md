# Estilo "cidade": guia de produção (v0)

Aprovado em 2026-11-27 com o **nestacidade1** (regra 1, o balão de elogio; 1:07). Formato de canal de monetização
"Nesta cidade, todo mundo…" (análise das referências em `binarios/referencias/in_this_town_2026-11-27/ANALISE.md`,
fora do Git). Desenho próprio, inspirado no traço das referências: nada copiado delas.
Script completo de referência (fora da biblioteca): `ferramentas/video/nestacidade1/video.py`.

O motor é `engine/cidade.py`, que reaproveita do motor `causo` só a infraestrutura (`Render`, camadas com blur e
paralaxe, papel, `rgb_split`, ease). **Não altere os motores para um vídeo específico**: cada vídeo é um script
com `plano(t)` e `camadas(t, st)` e, se precisar de objeto novo, desenha no próprio script; o que se repetir em
outro vídeo sobe para `cidade_objetos.py` com aprovação do Arthur.

---

## 1. Quando usar

- Fábula com **regra absurda que é metáfora de uma verdade comum** ("todo mundo tem um balão no pulso; cada elogio
  enche um pouquinho"). Narrador criança fixo, em primeira pessoa.
- Vídeo de canal (monetização), 9:16, **mais de 1 minuto**.

## 2. Roteiro

1. **Hook (0–11 s)**: a regra em 3 frases curtas, a consequência ("Balão cheio? Você flutua.") e um mistério que
   não se resolve ("Só quem chega nas nuvens sabe."). Termina no narrador ("O meu balão está quase cheio.").
2. **Situações da cidade**: um ciclo por situação (lugar → alguém age → efeito da regra → reação curta),
   intercalando com exemplos engraçados da regra em outras pessoas (o padeiro que se elogia, o Jorginho que pede elogio).
3. **Final**: a última gota acontece; a consequência visual grande; **não revelar** o mistério ("Agora eu sei.")
   e corte seco para o preto. O gancho fica para a parte 2.
- Duração pela mensagem, mas acima de 60 s: se faltar, mais uma situação no meio, não enrolação.

## 3. Visual

- Contorno `INK` (#2b2238) em tudo, cores pastel chapadas, uma sombra interna por forma, brilho branco no balão.
- Personagem: `personagem(c, x, y, esc, t, cores, expr, olhar, bracos, fase)`, pés em (x, y); criança ~880 px,
  adulto ~1050 px com esc=1. `expr`: neutro, feliz, susto, preocupado, fala. `bracos`: baixo, alto, segura.
  Devolve a mão direita (onde amarrar o barbante). Cabelos: tufo (padrão), coque, trancas, careca.
- Gente nova = dicionário de cores novo (ver o elenco em `cidade_objetos.py`). Pele: variar só de leve.
- Profundidade: 3–4 camadas por plano (fundo com blur 6–14 e paralaxe 0,4–0,5; chão 0,75–0,85; personagens 1,0;
  objeto borrado passando na frente com blur 22–30 e paralaxe 1,5–1,7).
- `acabamento()` em todo quadro (névoa clara + vinheta) e papel com `forca=0.03`.

## 4. Câmera e montagem

- **Scrollstopper**: o quadro 0 já está em movimento (no nestacidade1: zoom-out com glitch e um balão enorme passando
  colado na câmera). Conferir quadro 0 × quadro 3.
- Um plano por fala (lista `SHOTS` de índice de palavra → função), cortes 0,06 s antes da palavra, transição animada
  em todo corte (alternar `zoom_blur` e `chicote`, ±0,1 s). Planos de 0,7 a 2,5 s; câmera sempre andando
  (push-in, pan, tilt seguindo o balão).
- Momentos de ênfase: soco de zoom + tremor no instante da palavra; brilho atrás do personagem, nunca por cima.

## 5. Legenda

`LegendaCidade(grupos)`: 1–3 palavras (até ~17 letras), Rubik pesada branca com contorno escuro, palavra falada em
amarelo, grupo quebra na pontuação e no corte. Altura por plano (`cap_y`, padrão 1640–1760); se cair em rosto,
mudar o `cap_y` daquele plano.

## 6. Som

- Voz: Davi Andrei (ElevenLabs eleven_v4), alinhada por palavra.
- **Sem música**: o Arthur coloca a trilha na pós. Só voz e SFX.
- Whoosh em todo corte **com o pico no corte** (os whooshes têm silêncio/subida antes do pico; cortar pelo começo
  deixa mudo). Pop quando o balão enche, boing na reação, sino/ambiência para trocar de lugar.
- Todo SFX com duração limitada. `08_cartoon_comedia/Pop Lock.wav` é música, não pop: nunca usar.
- Folga de pico 0,95.

## 7. Conferência

Folha de contato do vídeo inteiro e dos trechos novos; scrollstopper; níveis do mix por trecho (efeitos audíveis,
abaixo da voz); dizer o que não foi visto/ouvido.

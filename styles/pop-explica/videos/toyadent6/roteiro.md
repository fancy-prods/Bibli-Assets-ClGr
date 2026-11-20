# Toyadent Ultravioleta 6: "NÃO FUNCIONA ASSIM" (plano v1, 2026-11-19)

**Ângulo:** responde aos comentários do toyadent4 ("e se eu tomar Fanta Uva?"). Um personagem novo, risonho e meio
besta, pergunta se refri de uva clareia; o próprio narrador grita com ele ("NÃÃÃO! NÃO FUNCIONA ASSIM!"), a tela
treme, ele se assusta e recua; disco parando; pigarro; "calma, deixa eu te explicar".

**Áudio:** `narracao.mp3` = `audio_src/1_intro` (pontas cortadas, fim em 2,20 s) + 0,12 s + `2_body` (pontas cortadas),
montado por `montar_audio.py` → `partes.json` (intro 0 / body 2,32 / fim 48,36 s). Total **48,4 s**.
`words.json`: faster-whisper, 93% de casamento; "NÃÃÃO!" corrigido à mão para 2,46 s (pelo envelope).
Pigarro ≈ 4,9–5,3 s (sem palavra).

**Headline (quadro 0 até "Calma", 5,5 s):** `POV: A nova moda pra "clarear" os dentes`, no alto, com base própria
(faixa branca + "clarear" em marca-texto amarelo entre aspas). Legenda continua embaixo.

## Personagem novo
Proposta: **"o Risonho"**, magrelo, cabeça comprida (silhueta diferente do bobão redondo), boné virado para trás,
camiseta verde-limão, dentões amarelados à mostra, olhos meio caídos de quem acha que teve a ideia do século.
Segura a garrafa genérica de refri de uva (a do toyadent4, sem marca). Pele clara/média, sem traço caricato.
Desenhado em `video.py` (não entra no motor sem aprovação).

## Blocos

| Bloco | Trecho (s) | O que aparece | Tema |
|---|---|---|---|
| Hook: ideia | "E se eu tomar refri de uva pra clarear o dente?" (0–2,14) | **Quadro 0:** Risonho de perto, olhando a garrafa e rindo (ombros sacudindo), sorriso com **dentes amarelos**; headline já na tela; brilho em volta da garrafa em "uva" (1,0); em "clarear" (1,54) ele olha para a câmera com o sorrisão | `purple` |
| Grito | "NÃÃÃO!" (2,46–2,98) | **Efeito de grito:** tela treme forte, ondas de som/linhas de choque vindo da borda de cima (de fora do quadro), balão serrilhado "NÃÃÃO!" grande. Risonho leva susto: olhos saltam, cabelo/boné pula, **recua para trás** (encolhe e vai para o fundo), garrafa quase cai. Legenda some enquanto o balão ocupa | `red` |
| Não funciona | "NÃO FUNCIONA ASSIM!" (3,22–4,52) | Segunda onda de tremor; carimbo "NÃO FUNCIONA ASSIM" em vermelho; Risonho encolhido, suando | `red` |
| Disco parando | (4,52–5,54), pigarro | **Vinyl stop** (`disco_parando.mp3`): imagem desacelera, congela e perde a cor; o pigarro passa por cima do congelado | `red` |
| Calma | "Calma, deixa eu te explicar." (5,54–7,30) | Cor volta em "Calma"; Risonho relaxa, sem graça, gotinha de suor, abaixa a garrafa | `purple` |
| Truque real | "Essa moda copia um truque que existe de verdade: a neutralização óptica." (7,36–11,9) | Garrafa em pé no centro, selo "TRUQUE REAL" em "verdade" (9,36); pílulas "NEUTRALIZAÇÃO" / "ÓPTICA" (10,30 / 11,12) | `blue` |
| Amarelado | "Café, chá e açaí deixam um tom amarelado no seu dente." (11,9–15,6) | Cortes: café (11,92) → chá (12,64) → açaí (12,96); em "deixam" (13,42) dente-personagem amarelando até "dente" | `orange` |
| Círculo | "E no círculo das cores, o roxo é o oposto do amarelo: um disfarça o outro, formando o branco." (15,7–21,3) | Círculo cromático (15,80), roxo acende (17,04), amarelo do lado oposto (18,32); "disfarça" (19,18) as bolinhas se juntam; "branco" (20,88) o meio clareia + pílula "AMARELO + ROXO = BRANCO" (frase da embalagem) | `blue` |
| Refri não serve | "Só que o corante do refri não foi feito pra isso." (21,4–24,0) | Garrafa com carinha de mau; X vermelho em "não" (22,60) | `red` |
| Açúcar e ácido | "E o açúcar com o ácido ainda cobram o preço depois." (24,1–26,9) | Pílulas "AÇÚCAR" (24,30) e "ÁCIDO" (25,04) batem no dente; notinha de conta em "cobram" (25,70) | `red` |
| Ou seja | "Ou seja: você troca o amarelado por mancha e cárie." (27,0–30,3) | **Volta o Risonho** (callback): sorriso amarelo em "amarelado" (28,62) → manchas em "mancha" (29,52) → buraquinho em "cárie" (30,04); ele desmonta | `red` |
| Feito pra isso | "Pra funcionar de verdade, precisa de um roxo feito pra escovação." (30,4–34,3) | Partículas roxas se juntando numa bola roxa; escova aparece em "escovação" (33,60) | `purple` |
| Virada + produto | "É o caso da Toyadent Ultravioleta" (34,4–36,6) | `produto.png` com pop, brilho e sparkles em "Toyadent" (35,02) | `purple` |
| Mecanismo | "partículas roxas neutralizadoras a cada escovada" (36,7–39,7) | Produto de lado; `demo.mp4` em cartão (pasta azul) + pílula "A CADA ESCOVADA" | `purple` |
| Composição | "sem agente clareador agressivo, com flúor e nano-hidroxiapatita pra proteger o esmalte" (39,8–45,0) | Checklist: "SEM AGENTE CLAREADOR AGRESSIVO" (39,78), "FLÚOR" (41,72), "NANO-HIDROXIAPATITA" (42,38), "PROTEGE O ESMALTE" (43,68) | `purple` |
| CTA | "Se ainda não estiver esgotado, vou deixar o link aqui no canto." (45,1–48,4) | Produto + `cta(540, 1440, "LINK AQUI NO CANTO")`; Risonho pequeno no canto com o tubo, joinha | `purple` |

Destaques de legenda: "uva"/"roxo"/"roxas" purple, "clarear" yellow, "NÃÃÃO"/"NÃO" red, "neutralização óptica" blue,
"café"/"chá"/"açaí" orange, "amarelado"/"amarelo" yellow, "branco" white, "não" (refri) red, "açúcar"/"ácido"/"mancha"/"cárie" red,
"Toyadent" purple, "flúor"/"nano-hidroxiapatita"/"esmalte" blue, "link" yellow.

{{ "formando o branco": a embalagem diz "Amarelo + roxo = branco" (produto.md), então o meio do círculo pode clarear. O dente
   continua só "menos amarelado", sem virar branco de comercial. }}
{{ "sem agente clareador agressivo": a página diz "0 de agentes clareadores"; a frase narrada é mais fraca, então não há problema. }}

## Som

| Momento | Efeito (`binarios/sfx/`) | Nota |
|---|---|---|
| 0–2,1 s | risadinha? (não há na narração) | o riso é só visual; não acrescentar voz |
| "uva" (1,0) | brilho curto (`11_magia_energia/Gleams_01.mp3`) | |
| Grito (2,46) | `04_drops_bass/Bass Boom.mp3` + `Quick_Impact_01.wav`, tremor | o grito já é alto: SFX por baixo |
| Recuo | `02_whooshes/Fast Swish.wav` | |
| "NÃO FUNCIONA ASSIM" | `Quick_Impact_01.wav` no carimbo | |
| Disco parando (4,52) | `audio_src/disco_parando.mp3` (6,30–7,04 do arquivo) | o mesmo do toyadent4 |
| "Calma" (5,54) | pop, a cor volta | |
| Resto | igual ao toyadent4 (swish nas íris, pops um a um, X, conta, bass no produto, CTA) | |
Entrega **sem música**. Ganho final 0,95.

## Reuso

| Asset | Situação |
|---|---|
| Fundo, legenda, íris, pílulas, sparkles, produto, `cta`, `clip_card` + `demo.mp4`, dente-personagem, fantoches bebendo | reusar (motor) |
| Garrafa de uva, círculo cromático, venn, X vermelho, conta, partículas, congelar/perder cor (disco) | adaptar (toyadent4, com pele nova para o teste Frankenstein) |
| Headline com base | adaptar (`pill`/`text_sprite`) |
| **Risonho** (personagem novo, expressões: rindo, susto/recuo, suando, sem graça, dentes amarelo → manchado → cárie) | criar |
| Efeito de grito (ondas de som vindo de fora + balão serrilhado + tremor) | criar |
Taxa de reuso ≈ 14 de 16 = **88%**.

**Teste Frankenstein:** o corpo segue o do toyadent4 com outro tempo; trocar tema/raios, espelhar posições e mudar
enquadramentos para nenhum quadro repetir o toyadent4 nos mesmos momentos.

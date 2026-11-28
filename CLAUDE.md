# CLAUDE.md: regras de uso da biblioteca de assets

Este repositório é a biblioteca de assets reutilizáveis para vídeos animados gerados com o Claude. O objetivo é **minimizar gerações novas por vídeo**: o que pode ser reaproveitado vive aqui, catalogado e parametrizado.

## 1. Separação por estilo

- Cada estilo tem pasta própria em `/styles/<estilo>/`, com `STYLE.md` e `catalog.json` próprios.
- Em cada vídeo, consulte **apenas** o catálogo do estilo do vídeo atual, mais `/shared/catalog.json`.
- Estilos atuais: `palco` (v1 ativo), `pop-explica` (vídeos de produto para TikTok Shop; motor próprio e fluxo em `styles/pop-explica/AGENTS.md`) `desenho-na-tela` (placeholder, guia ainda não escrito) e `cosmico` (v0: diálogo com um ser cósmico gigante, céu de galáxia, uma palavra por vez; motor `styles/cosmico/engine/cosmico.py`) e `causo` (v0: historinha contada para anúncio de serviço local, vetor chapado com papel e profundidade de campo; motor `styles/causo/engine/causo.py`) e `cidade` (v0, aprovado 2026-11-27: fábula "Nesta cidade, todo mundo…" para canal de monetização, traço pastel com contorno, cabeça grande, sem música; motor `styles/cidade/engine/cidade.py` + `cidade_objetos.py`).
- **Categorias** (desde 2026-11-26): estilos podem ser agrupados em `/styles/<categoria>/<estilo>/`, com as mesmas regras de estilo
  (cada um com `STYLE.md` e `catalog.json`; ids continuam `<estilo>.<nome>`). Os estilos acima continuam direto em `/styles/`.
  - `3d`: `lowpoly` (v0: 3D low poly com textura em pixel art, grão, tremido e dither; figurante humano, cenários e objetos gerados
    por código no Blender; motor em `styles/3d/lowpoly/engine/`, guia em `styles/3d/lowpoly/STYLE.md`).

## 2. Assets não migram entre estilos; são redesenhados

O catálogo pode registrar "conceito existe em outro estilo" (em `notes`), mas o arquivo **nunca** é copiado de um estilo para outro.

## 3. Fluxo por vídeo

1. Ler o roteiro e listar os assets necessários.
2. Cruzar a lista com o catálogo e classificar cada item como:
   - **reusar**: o asset existe e serve como está;
   - **adaptar**: parametrizar algo existente (novo valor de parâmetro, preset novo);
   - **criar**: não existe nada aproveitável.
3. Apresentar esse relatório **antes de produzir**, com a taxa de reuso: `(reusar + adaptar) / total`, em %.
4. No fim, propor quais assets criados devem entrar na biblioteca, com justificativa. **Nada entra sem aprovação do Arthur.**

Ao usar um asset, acrescente o identificador do vídeo em `used_in` da entrada no catálogo.

## 4. Critério de entrada (as três perguntas)

1. **É genérico ou específico de um livro/vídeo?** Só o genérico entra.
2. **Quanto custa gerar de novo?** Se é trivial e sai consistente, não entra.
3. **Dá para parametrizar algo existente em vez de duplicar?** Se sim, adicione o parâmetro ao asset existente.

## 5. Revisão periódica

Um asset não reusado em 15 vídeos vai para `/archive/`: sai do catálogo ativo (`status: "archived"`, `path` atualizado), mas **não é apagado**.

## 6. Binários pesados

PNG grandes e vídeos não entram no Git. Ficam no Drive, com o link registrado no catálogo (campo `path` com a URL, ou em `notes`). O `.gitignore` bloqueia as extensões mais comuns. Exceção: `styles/pop-explica/videos/` versiona PNG/JPG/MP4/MP3 dos vídeos (as sessões na web entregam por commit); ver o `.gitignore` do estilo.

## 7. Esquema de cada entrada do catálogo

```json
{
  "id": "palco.olhos",
  "name": "Módulo de olhos paramétrico",
  "style": "palco",
  "type": "component",
  "dimension": "2d",
  "tags": ["olhos", "expressao"],
  "params": {"look_x": "-1..1"},
  "path": "styles/palco/characters/base/olho.svg",
  "used_in": [],
  "status": "active",
  "notes": ""
}
```

| Campo | Significado |
|---|---|
| `id` | Identificador único, `<estilo>.<nome>` (ou `shared.<nome>`) |
| `name` | Nome legível |
| `style` | Pasta do estilo, ou `shared` |
| `type` | `character`, `component`, `filter`, `preset`, `tool`, `module`, `ui`, `scene`, ... |
| `dimension` | `2d`, `3d` ou `2.5d` |
| `tags` | Palavras-chave para busca |
| `params` | Parâmetros aceitos e suas faixas |
| `path` | Caminho relativo à raiz do repositório (ou link do Drive para binários) |
| `used_in` | Lista de vídeos que usaram o asset |
| `status` | `active` ou `archived` |
| `notes` | Observações livres |

## 8. Ferramentas

- Montador do personagem do estilo palco:
  `python styles/palco/tools/compose_character.py params.json -o styles/palco/renders/nome.svg`
- Animação (idle + roteiro por canais) do estilo palco, um SVG por frame:
  `python styles/palco/tools/animate.py timeline.json -o styles/palco/renders/frames/`
  Não versione sequências completas de frames: mantenha no máximo 1 a cada 15 como amostra.
- Antes de commitar: todo SVG gerado deve fazer parse com `xml.etree.ElementTree`, todo `catalog.json` deve fazer parse e cada `path` local deve existir.

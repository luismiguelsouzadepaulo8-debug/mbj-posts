# Modelo "Creme melhorado"

Padrão visual aprovado pelo Luis em 23/12/2026. As regras estão na seção 7 de `gestor/manual-dos-agentes.md`.

## Como usar
1. Escreva um arquivo `post.json` com a lista de peças. Copie de `exemplos/carrossel.json`, `exemplos/story-semana.json` ou `exemplos/final-reel.json`.
2. Rode `node padrao/gerar.js post.json pasta-de-saida` (usa o Playwright já instalado no ambiente).
3. Se aparecer `ATENÇÃO`, corrija: título longo, texto fora da margem ou foto que não abriu.
4. Abra cada imagem e confira no tamanho real e pequena.

## Tipos de peça
| tipo | para que serve | campos |
| --- | --- | --- |
| `capa` | capa do carrossel | `titulo` (2 partes), `fotos` (1 para pergunta; 2 com `etiqueta` para duelo ou antes e depois) |
| `lamina` | lâminas de dentro | `titulo` (2 partes), `apoio` (até 2 linhas), `fotos` ou `colunas` + `linhas` (tabela de resumo); `ultima: true` na última |
| `story` | bom dia | `dia`, `frase`, `fotos`; `titulo` é opcional |
| `final_reel` | últimos 2 segundos do reel | `titulo` (2 partes), `fotos` |

Em cada foto: `arquivo` (caminho relativo ao post.json), `posicao` e `tamanho` (opcionais, como no CSS background).
As duas partes do título saem em verde e marrom. A cor da etiqueta segue o lado (esquerda marrom, direita verde); mude com `cor`.

## Pasta cenas/
- `madeirito-cafe.jpg` e `madeirito-celular.jpg`: cenas de IA, já com a logo original no avental.
- `fachada.jpg`, `estoque.jpg`, `estoque-ripas.jpg`, `caminhao.jpg`, `telhado.jpg`: usadas nos stories e nos exemplos.
- `plaina-1.jpg` e `plaina-2.jpg`: Pexels, fotos 5974239 e 5974407.

As fotos dos exemplos já foram usadas: em carrossel novo, procure foto nova (só a fachada se repete, na última lâmina).

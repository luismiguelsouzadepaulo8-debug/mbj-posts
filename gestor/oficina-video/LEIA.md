# Oficina de vídeo — Madeireira Bom Jesus

Código próprio (não é de terceiros) para reels animados com movimento de câmera, sem Blender e sem gastar crédito.
O Luis gostou do estilo de um vídeo que o Claude fez para ele e pediu, em 25/12/2026, para passar o que foi aprendido à equipe.

É MAIS UM formato para escolher, não o padrão novo. O visual confirmado em 24/12/2026, os critérios de aprovação, o guia da semana e o "pode postar" do Luis continuam valendo e mandam mais que este arquivo.

## Quando usar
- Bom para: duelo, número, comparação lado a lado, passo a passo, lista curta, peça sendo montada.
- Ruim para: mostrar textura de verdade ou provar resistência. Aí use foto ou vídeo real, ou 3D.

## O que tem aqui
- camera.py — põe imagens PNG no espaço, move a câmera em volta, desfoca, ilumina e grava o vídeo.
- efeitos.py — batida, passagem, toque, pancada de madeira e estalo, feitos por código, e a montagem com a narração.
- exemplo.py — teste de 4 s que funciona: `python3 exemplo.py Anton.ttf`

Copie os três arquivos para a sua pasta de trabalho e trabalhe lá. Não salve vídeo de teste no repositório.
Precisa de ffmpeg e: `pip install numpy scipy soundfile opencv-python-headless pillow`.
Fonte: `npm pack @fontsource/anton`; o arquivo vem em woff2, e o fonttools (com brotli) converte para ttf.

## Ordem de trabalho
1. Roteiro aprovado nos critérios.
2. Narração do Madeirito, uma tomada. O resultado do ElevenLabs (creative_get_flow_run_status) traz o segundo de cada palavra em "words". Anote.
3. Desenhe as peças em PNG com fundo transparente, no dobro do tamanho em que vão aparecer de perto.
4. Escreva a função cena(t), com cada entrada marcada no segundo da palavra.
5. Rode prancha() e OLHE. Só depois rode video().
6. Confira o vídeo pronto pelos critérios.

## O que aprendemos
Imagem
- A câmera se mexe devagar o tempo todo. É isso que dá cara de cinema, não a quantidade de efeito.
- Texto principal com a câmera parada (chame q.camera() antes). Texto inclinado lê mal e sai da tela.
- Luz atrás de pessoa, Madeirito ou produto: chame luz_atras() antes de pôr a figura, senão a luz estoura em cima.
- Fundo carregado atrás do texto: escureça ou desfoque só aquela parte.
- Cena clara (o fundo creme da loja): pronto(brilho=0). O brilho forte é para cena escura.
- O texto não pode encostar na borda nem quando a imagem está entrando maior. Confira o quadro 0.
- Reel é vertical. Se o pedido for para TV, computador ou site, pergunte antes: mudar depois é refazer tudo.

Som
- A imagem segue a voz, nunca o contrário. O cartão aparece na palavra que fala dele.
- Baixe os efeitos enquanto alguém fala (montar() já faz isso) e nunca ponha batida forte em cima de uma palavra: ela some.
- Palavra solta de uma sílaba pode sair cortada. Ouça o resultado inteiro; se der, transcreva com o whisper e compare com o roteiro.
- Se o ElevenLabs disser que está ocupado, nada foi cobrado. Não repita na mesma hora: avise e tente mais tarde.
- Cada letra custa mais ou menos 1 crédito. Conte os caracteres antes.

Conteúdo
- Número de exemplo precisa fechar a conta e levar "exemplo" escrito na tela. Preço, nunca.
- Fato que a equipe não confirmou não entra, nem como enfeite.

## Cuidados
- Este repositório é público: nada de nome de cliente, chave, senha ou conversa.
- Inspirar-se em um vídeo é copiar o jeito (ritmo, luz), nunca a imagem, o texto ou a marca de outra pessoa.

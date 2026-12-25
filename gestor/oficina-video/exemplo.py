"""Teste curto da oficina, sem narração. Rode: python3 exemplo.py Anton.ttf
Desenha as peças em PNG com o Pillow, salva a prancha de teste e um vídeo de 4 s."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import camera as c
import efeitos as e

FONTE = sys.argv[1]


def texto(palavras, arq, tam=150):
    """Padrão dos reels: Anton, maiúsculas, branco com contorno preto e uma palavra em amarelo."""
    f = ImageFont.truetype(FONTE, tam)
    larg = sum(f.getlength(p + ' ') for p, _ in palavras)
    im = Image.new('RGBA', (int(larg) + 40, int(tam * 1.6)))
    d, x = ImageDraw.Draw(im), 30
    for p, cor in palavras:
        d.text((x, tam * .1), p, font=f, fill=cor, stroke_width=12, stroke_fill='#111')
        x += f.getlength(p + ' ')
    im.save(arq)


def tabua(arq, cor):
    r = np.random.default_rng(sum(cor))
    y = np.linspace(0, 1, 220)[:, None]
    x = np.linspace(0, 1, 900)[None]
    veio = np.sin((y * 9 + .35 * np.sin(x * 7 + r.uniform(0, 6))) * 9) * 12 + r.normal(0, 3, (220, 900))
    a = np.clip(np.array(cor)[None, None] + veio[:, :, None], 0, 255).astype(np.uint8)
    Image.fromarray(a).convert('RGBA').save(arq)


BR, AM = '#FFFFFF', '#FFD21F'
texto([('QUAL', BR), ('AGUENTA?', AM)], 'titulo.png')
for i, cor in enumerate([(214, 160, 98), (138, 62, 40), (186, 122, 66)]):
    tabua(f'tabua{i}.png', cor)


def cena(t):
    q = c.Quadro(fundo=(196, 214, 224))
    k = c.suave(c.trecho(t, 0, 3.5))
    q.camera(y=80, z=c.mistura(-1500, -1900, k), ry=c.mistura(.45, -.2, k), rx=-.12)
    q.brilho(0, 200, 700, 500, forca=40)
    q.luz_atras()
    for i in range(3):                             # a primeira tábua já está na tela no quadro 0
        v = c.salta(c.trecho(t, -.3 + i * .35, .4))
        if v > 0:
            q.por(f'tabua{i}.png', y=-120 + i * 260 - (1 - v) * 500, rz=(1 - v) * .4, a=min(1, v))
    q.camera()                                     # texto sempre com a câmera parada
    q.por('titulo.png', y=-560, x=-90, s=.82 * c.mistura(1.08, 1, c.freia(c.trecho(t, 0, .3))))
    return q.pronto(brilho=0)


c.prancha(cena, [0, .5, 1, 2, 3.9], 'prancha.png')
e.montar(4, [(i * .35, e.madeira(), .9) for i in range(3)], 'som.wav')
c.video(cena, 4, 'teste.mp4', 'som.wav')

"""Efeitos sonoros feitos por código (grátis) e montagem com a narração. Precisa de numpy, scipy e soundfile.
Reel da loja NÃO leva música: o Luis coloca depois. Aqui são só efeitos."""
import numpy as np
import soundfile as sf
from scipy.signal import butter, resample_poly, sosfilt

SR = 48000
_r = np.random.default_rng(3)


def _t(s):
    return np.arange(int(s * SR)) / SR


def _filtro(x, f, tipo):
    return sosfilt(butter(2, f, tipo, fs=SR, output='sos'), x)


def batida():
    """Peso: algo cai, título entra."""
    t = _t(1.2)
    return np.tanh(2 * np.sin(2 * np.pi * (42 * t + 8 * (1 - np.exp(-t * 12)))) * np.exp(-t * 4)) * .8


def passagem(s=.5):
    """Vento curto: troca de cena."""
    t = _t(s)
    return _filtro(_r.standard_normal(len(t)), [500, 5000], 'band') * np.sin(np.pi * t / s) ** 2 * .35


def toque(f=620):
    """Etiqueta ou cartão aparecendo. Suba f a cada item de uma lista."""
    t = _t(.35)
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 17) * .3


def madeira():
    """Pancada seca de madeira."""
    t = _t(.25)
    return (np.sin(2 * np.pi * 210 * t) * np.exp(-t * 38) + np.sin(2 * np.pi * 470 * t) * np.exp(-t * 55) * .5
            + _filtro(_r.standard_normal(len(t)), 2500, 'low') * np.exp(-t * 90) * .5) * .7


def estalo():
    """Madeira rachando: vários estalos juntos."""
    t = _t(.5)
    x = np.zeros(len(t))
    for a in sorted(_r.uniform(0, .3, 9)):
        i = int(a * SR)
        n = len(t) - i
        x[i:] += _filtro(_r.standard_normal(n), 900, 'high') * np.exp(-_t(1)[:n] * 160) * _r.uniform(.3, 1)
    return x * .6


def montar(duracao, efeitos, saida, narracao=None, inicio_fala=0.):
    """efeitos = [(segundo, som, volume), ...]. A narração fica sempre na frente dos efeitos."""
    N = int(duracao * SR)
    fx, voz = np.zeros(N), np.zeros(N)
    for s, som, v in efeitos:
        i = int(s * SR)
        if 0 <= i < N:
            som = som[:N - i]
            fx[i:i + len(som)] += som * v
    if narracao:
        x, sr = sf.read(narracao)
        x = x.mean(1) if x.ndim > 1 else x
        x = resample_poly(x, SR, sr) if sr != SR else x
        i = int(inicio_fala * SR)
        if len(x) > N - i:
            raise ValueError('a narração não cabe na duração do vídeo')
        voz[i:i + len(x)] = x / max(1e-6, np.abs(x).max()) * .85
    fala = sosfilt(butter(1, 4, 'low', fs=SR, output='sos'), (np.abs(voz) > .03).astype(float))
    m = np.tanh(voz + fx * .5 * (1 - .5 * np.clip(fala * 1.6, 0, 1)))
    sf.write(saida, np.column_stack([m, m]) * .9, SR)

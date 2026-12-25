"""Oficina de vídeo da Madeireira Bom Jesus: câmera 3D sobre imagens prontas (PNG).
Código próprio, sem internet. Precisa de: numpy, opencv-python-headless, ffmpeg.
Vertical 1080 x 1920, 30 quadros por segundo. Veja LEIA.md e exemplo.py.

Coordenadas: (0, 0) é o centro da tela; x cresce para a direita, y para baixo, z para o fundo.
Com a câmera em z = -1700, uma imagem em z = 0 aparece no tamanho real, em pixels."""
import subprocess
import cv2
import numpy as np

W, H, F = 1080, 1920, 1700.0
FPS = 30
cv2.setNumThreads(1)
_cache = {}


# ---------- tempo e suavização
def prender(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def trecho(t, inicio, dur):
    """0 antes do início, 1 depois do fim."""
    return prender((t - inicio) / dur)


def mistura(a, b, k):
    return a + (b - a) * k


def suave(x):
    """Começa e termina devagar: movimento de câmera."""
    x = prender(x)
    return x * x * x * (x * (6 * x - 15) + 10)


def freia(x):
    """Entra rápido e freia: texto."""
    return 1 - (1 - prender(x)) ** 4


def salta(x):
    """Passa um pouco do ponto e volta: etiquetas e cartões."""
    return 0 if x <= 0 else 1 if x >= 1 else 1 + 2.6 * (x - 1) ** 3 + 1.6 * (x - 1) ** 2


# ---------- imagens
def _versoes(a):
    if a.shape[2] == 3:
        a = np.dstack([a, np.full(a.shape[:2], 255, np.uint8)])
    k = a[:, :, 3:].astype(np.float32) / 255
    a = np.dstack([(a[:, :, :3] * k).astype(np.uint8), a[:, :, 3]])
    m = [a]
    while min(m[-1].shape[:2]) > 40 and len(m) < 6:
        m.append(cv2.resize(m[-1], None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA))
    return m


def imagem(fonte):
    """Aceita caminho de PNG ou matriz BGR/BGRA. Guarda versões menores para não serrilhar."""
    if isinstance(fonte, str):
        if fonte not in _cache:
            a = cv2.imread(fonte, cv2.IMREAD_UNCHANGED)
            if a is None:
                raise FileNotFoundError(fonte)
            _cache[fonte] = _versoes(a)
        return _cache[fonte]
    return _versoes(fonte)


def _giro(rx, ry, rz):
    a, b, c = np.cos([rx, ry, rz])
    d, e, f = np.sin([rx, ry, rz])
    return (np.array([[c, -f, 0], [f, c, 0], [0, 0, 1.]]) @ np.array([[b, 0, e], [0, 1, 0], [-e, 0, b]])
            @ np.array([[1, 0, 0], [0, a, -d], [0, d, a]]))


class Quadro:
    def __init__(self, fundo=(20, 26, 30)):
        self.f = np.full((H, W, 3), fundo, np.uint8)          # BGR
        self.luz = np.zeros((H // 4, W // 4, 3), np.float32)  # luzes, num tamanho menor
        self.camera()

    def camera(self, x=0, y=0, z=-F, rx=0, ry=0, rz=0):
        """A câmera sempre olha para (x, y, 0) e gira em volta desse ponto."""
        q = _giro(rx, ry, rz)
        self.c = np.array([x, y, 0.]) + q @ np.array([0, 0, z], float)
        self.R = q.T

    def onde(self, x, y, z=0):
        """Posição na tela (a partir do centro) e escala de um ponto do espaço."""
        v = self.R @ (np.array([x, y, z], float) - self.c)
        return (F * v[0] / v[2], F * v[1] / v[2], F / v[2]) if v[2] > 30 else None

    def por(self, fonte, x=0, y=0, z=0, s=1., rx=0, ry=0, rz=0, a=1., corte=None, desfoque=0):
        """Põe uma imagem no espaço. s = tamanho, a = opacidade, desfoque de 0 a 4,
        corte = quantos pixels da largura já apareceram (texto surgindo da esquerda)."""
        if a <= .004:
            return
        m = imagem(fonte)
        h0, w0 = m[0].shape[:2]
        r = _giro(rx, ry, rz)
        A = np.eye(3)
        A[0, 2], A[1, 2] = -w0 / 2, -h0 / 2
        B = np.column_stack([r[:, 0] * s, r[:, 1] * s, [x, y, z]])
        K = np.array([[F, 0, W / 2], [0, F, H / 2], [0, 0, 1.]])
        M = K @ self.R @ (B - np.outer(self.c, [0, 0, 1])) @ A
        cw = w0 if corte is None else prender(corte, 1, w0)
        q = M @ np.array([[0, cw, cw, 0], [0, 0, h0, h0], [1, 1, 1, 1.]])
        if q[2].min() < 40:
            return
        q = q[:2] / q[2]
        x0, y0 = np.floor(q.min(1)).astype(int) - 1
        x1, y1 = np.ceil(q.max(1)).astype(int) + 2
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
        if x1 - x0 < 2 or y1 - y0 < 2:
            return
        esc = max(np.hypot(*(q[:, 1] - q[:, 0])) / cw, np.hypot(*(q[:, 3] - q[:, 0])) / h0)
        n = int(prender(round(np.log2(1 / max(esc, 1e-3)) + desfoque), 0, len(m) - 1))
        T = m[n]
        if corte is not None:
            T = T[:, :max(1, int(cw * T.shape[1] / w0))]
        D = np.diag([w0 / m[n].shape[1], h0 / m[n].shape[0], 1.])
        O = np.array([[1, 0, -x0], [0, 1, -y0], [0, 0, 1.]])
        w = cv2.warpPerspective(T, O @ M @ D, (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_LINEAR)
        if desfoque > 1:
            w = cv2.blur(w, (int(2 ** desfoque) | 1,) * 2)
        if a < 1:
            w = cv2.convertScaleAbs(w, alpha=a)
        resto = cv2.cvtColor(cv2.bitwise_not(w[:, :, 3]), cv2.COLOR_GRAY2BGR)
        self.f[y0:y1, x0:x1] = cv2.add(cv2.multiply(self.f[y0:y1, x0:x1], resto, scale=1 / 255.), w[:, :, :3])

    def brilho(self, x, y, rx, ry=None, cor=(.35, .75, 1.), forca=80):
        """Luz macia na tela, a partir do centro. cor em BGR de 0 a 1."""
        ry = ry or rx
        a, b = rx / 128, ry / 128
        M = np.array([[a, 0, (x + W / 2) / 4 - 64 * a], [0, b, (y + H / 2) / 4 - 64 * b]], np.float32)
        self.luz += cv2.warpAffine(_PONTO, M, (W // 4, H // 4))[:, :, None] * (np.array(cor, np.float32) * forca)

    def luz_atras(self):
        """Grava as luzes feitas até aqui. O que vier depois fica NA FRENTE delas.
        Use antes de pessoa, Madeirito ou produto, para a luz não estourar em cima."""
        self.f = cv2.add(self.f, cv2.resize(np.clip(self.luz, 0, 255).astype(np.uint8), (W, H)))
        self.luz[:] = 0

    def foco(self, y=0, altura=700, forca=1.):
        """Mantém nítida uma faixa em volta de y e desfoca o resto."""
        q = cv2.resize(self.f, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        q = cv2.resize(cv2.GaussianBlur(q, (0, 0), 3.2 * forca), (W, H))
        k = np.clip((np.abs(np.arange(H) - H / 2 - y) - altura * .45) / altura, 0, 1)
        k = (255 * k * k * (3 - 2 * k)).astype(np.uint8)
        k = np.ascontiguousarray(np.broadcast_to(k[:, None, None], (H, W, 3)))
        self.f = cv2.add(cv2.multiply(self.f, cv2.bitwise_not(k), scale=1 / 255.), cv2.multiply(q, k, scale=1 / 255.))

    def escurecer(self, k):
        """k = 0.5 deixa a cena na metade da luz: fundo para texto ou cartela final."""
        self.f = cv2.convertScaleAbs(self.f, alpha=k)

    def pronto(self, brilho=.5):
        """Junta luzes, brilho das partes claras e bordas mais escuras. Use brilho=0 em cena clara."""
        q = cv2.resize(self.f, (W // 4, H // 4), interpolation=cv2.INTER_AREA).astype(np.float32)
        g = self.luz + cv2.GaussianBlur(np.maximum(q - 150, 0), (0, 0), 5) * brilho
        f = cv2.add(self.f, cv2.resize(np.clip(g, 0, 255).astype(np.uint8), (W, H)))
        return cv2.multiply(f, _BORDA, scale=1 / 255.)


_g = np.exp(-np.linspace(-3, 3, 129) ** 2)
_PONTO = np.outer(_g, _g).astype(np.float32)
_PONTO[[0, -1]] = 0
_PONTO[:, [0, -1]] = 0
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
_BORDA = cv2.merge([(255 * np.clip(1.08 - .4 * (((_xx - W / 2) / 760) ** 2 * .5 + ((_yy - H / 2) / 1250) ** 2), .5, 1)
                     ).astype(np.uint8)] * 3)


def prancha(cena, tempos, saida, colunas=5):
    """Quadros de teste lado a lado. Olhe SEMPRE antes de renderizar o vídeo inteiro."""
    I = []
    for t in tempos:
        f = cv2.resize(cena(t), (360, 640), interpolation=cv2.INTER_AREA)
        cv2.putText(f, f'{t:.1f}s', (8, 26), 0, .8, (0, 255, 0), 2)
        I.append(f)
    while len(I) % colunas:
        I.append(np.zeros_like(I[0]))
    cv2.imwrite(saida, np.vstack([np.hstack(I[i:i + colunas]) for i in range(0, len(I), colunas)]))


def video(cena, duracao, saida, som=None):
    """cena(t) devolve o quadro pronto no segundo t. som = arquivo wav, se houver."""
    c = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
         '-r', str(FPS), '-i', '-']
    if som:
        c += ['-i', som, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '192k']
    c += ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-t', str(duracao),
          '-movflags', '+faststart', saida]
    p = subprocess.Popen(c, stdin=subprocess.PIPE)
    for n in range(round(duracao * FPS)):
        p.stdin.write(cv2.cvtColor(cena(n / FPS), cv2.COLOR_BGR2RGB).tobytes())
    p.stdin.close()
    if p.wait():
        raise RuntimeError('o ffmpeg falhou')

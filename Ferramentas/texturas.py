# Texturas novas (repetíveis) para os mapas novos -> Assets/ITM_Jogo/Favela/Texturas
import numpy as np, os, re, uuid
from PIL import Image, ImageDraw
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../Assets/ITM_Jogo/Favela/Texturas')
rng = np.random.default_rng(7)
N = 512

def ruido(escala, n=N):
    """Ruído suave e repetível (filtro no domínio da frequência)."""
    w = rng.standard_normal((n, n))
    f = np.fft.fft2(w)
    ky = np.fft.fftfreq(n)[:, None]; kx = np.fft.fftfreq(n)[None, :]
    k = np.sqrt(kx * kx + ky * ky)
    filtro = np.exp(-(k * n / escala) ** 2)
    r = np.real(np.fft.ifft2(f * filtro))
    r = (r - r.min()) / (r.max() - r.min() + 1e-9)
    return r

def fbm(escalas=(4, 12, 40, 120), pesos=(0.5, 0.25, 0.15, 0.1)):
    return sum(p * ruido(e) for e, p in zip(escalas, pesos))

def cor(a, b, t):
    a = np.array(a, float); b = np.array(b, float)
    return (a[None, None, :] * (1 - t[..., None]) + b[None, None, :] * t[..., None])

def guardar(nome, arr):
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).save(os.path.join(D, nome + '.png'))
    meta = os.path.join(D, nome + '.png.meta')
    if not os.path.exists(meta):
        m = open(os.path.join(D, 'areia.png.meta')).read()
        open(meta, 'w').write(re.sub(r'guid: \w+', 'guid: ' + uuid.uuid4().hex, m, count=1))

def mancha(c1, c2, escalas=(4, 12, 40, 120), contraste=1.0):
    t = fbm(escalas)
    t = np.clip((t - 0.5) * contraste + 0.5, 0, 1)
    return cor(c1, c2, t)

# chãos
guardar('neve', mancha((228, 236, 246), (255, 255, 255), contraste=1.6) - ruido(200)[..., None] * 12)
guardar('gelo', mancha((170, 210, 235), (225, 242, 252), (3, 8, 30), 1.4))
guardar('rocha_vermelha', mancha((150, 64, 34), (214, 120, 70), contraste=1.8))
guardar('lama', mancha((58, 48, 30), (98, 86, 52), contraste=1.5))
guardar('relva_escura', mancha((38, 70, 30), (74, 108, 44), contraste=1.6))
guardar('rocha_vulcanica', mancha((28, 26, 30), (72, 66, 70), contraste=1.8))
lava = mancha((150, 20, 0), (255, 170, 30), (3, 9, 30), 2.4)
guardar('lava', lava)
guardar('areia_fundo', mancha((160, 170, 150), (214, 205, 160), contraste=1.4))
guardar('areia_deserto', mancha((214, 170, 104), (240, 206, 140), contraste=1.4))
guardar('relva_campo', mancha((60, 130, 50), (90, 165, 70), contraste=1.2))

# metal (chão de nave): placas com rebites
im = Image.fromarray(mancha((70, 78, 92), (104, 112, 128), (4, 20), 1.2).astype(np.uint8)); d = ImageDraw.Draw(im)
for i in range(0, N, 128):
    d.line([(i, 0), (i, N)], fill=(40, 44, 54), width=4); d.line([(0, i), (N, i)], fill=(40, 44, 54), width=4)
    for j in range(0, N, 128):
        for dx, dy in ((10, 10), (118, 10), (10, 118), (118, 118)):
            d.ellipse([i + dx - 4, j + dy - 4, i + dx + 4, j + dy + 4], fill=(140, 148, 160))
guardar('metal_chao', np.array(im, float))

# pedra em blocos (Egito / medieval)
def blocos(c1, c2, junta, bw=128, bh=64):
    base = mancha(c1, c2, (6, 20, 60), 1.3).astype(np.uint8)
    im = Image.fromarray(base); d = ImageDraw.Draw(im)
    for r in range(0, N, bh):
        d.line([(0, r), (N, r)], fill=junta, width=5)
        off = 0 if (r // bh) % 2 == 0 else bw // 2
        for c in range(-bw, N + bw, bw):
            d.line([(c + off, r), (c + off, r + bh)], fill=junta, width=5)
    return np.array(im, float)
guardar('pedra_areia', blocos((196, 160, 104), (226, 196, 140), (150, 118, 72)))
guardar('pedra_castelo', blocos((120, 120, 118), (160, 158, 150), (80, 80, 80)))

# madeira (velho oeste)
t = ruido(30)[:, :1].repeat(N, 1) * 0.5 + fbm((60, 200))
im = Image.fromarray(cor((120, 72, 36), (176, 118, 64), np.clip(t, 0, 1)).astype(np.uint8)); d = ImageDraw.Draw(im)
for i in range(0, N, 64): d.line([(0, i), (N, i)], fill=(80, 46, 22), width=4)
guardar('madeira', np.array(im, float))

# muros: doce de Natal (riscas), néon (galáctico), coral, madeira de rancho
im = Image.new('RGB', (256, 128), (255, 255, 255)); d = ImageDraw.Draw(im)
for i in range(-128, 384, 64): d.polygon([(i, 0), (i + 32, 0), (i + 32 + 128, 128), (i + 128, 128)], fill=(220, 30, 40))
guardar('muro_doce', np.array(im, float))
im = Image.new('RGB', (256, 128), (20, 18, 40)); d = ImageDraw.Draw(im)
d.rectangle([0, 50, 256, 62], fill=(120, 240, 255)); d.rectangle([0, 0, 256, 6], fill=(220, 90, 255)); d.rectangle([0, 122, 256, 128], fill=(220, 90, 255))
guardar('muro_neon', np.array(im, float))
im = Image.new('RGB', (256, 128), (230, 230, 230)); d = ImageDraw.Draw(im)
for i in range(0, 256, 64): d.rectangle([i, 0, i + 31, 128], fill=(20, 20, 20))
guardar('muro_pb', np.array(im, float))
print('ok')

# Ícones da garagem de teste (v0.8e): os 4 das melhorias (velocidade, aceleração, manobra, força) e a placa em escudo.
# Saem em Assets/ITM_Jogo/Resources/ITM_UI/Sprites/garagem_*.png (com .meta de sprite).
import math, os, uuid
from PIL import Image, ImageDraw
PASTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../Assets/ITM_Jogo/Resources/ITM_UI/Sprites')
META = open(os.path.join(PASTA, 'circulo.png.meta')).read()
K = 4   # super-amostragem
ESC, BR = (42, 44, 51, 255), (246, 246, 241, 255)

def guardar(im, nome, tam):
    im = im.resize(tam, Image.LANCZOS); f = os.path.join(PASTA, nome + '.png'); im.save(f)
    if not os.path.exists(f + '.meta'):
        open(f + '.meta', 'w').write(META.replace('00c374a04d3d4b8faece4c74738a84ef', uuid.uuid4().hex))

def base():
    S = 256 * K; im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((6 * K, 6 * K, S - 6 * K, S - 6 * K), fill=ESC)
    d.ellipse((22 * K, 22 * K, S - 22 * K, S - 22 * K), fill=BR)
    return im, d, S / 2

def linha(d, a, b, w): d.line([(a[0] * K, a[1] * K), (b[0] * K, b[1] * K)], fill=ESC, width=int(w * K))

def ponto(d, c, r, cor=ESC): d.ellipse(((c[0] - r) * K, (c[1] - r) * K, (c[0] + r) * K, (c[1] + r) * K), fill=cor)

# velocidade: velocímetro com o ponteiro no máximo
im, d, c = base()
for k in range(9):
    a = math.radians(210 - k * 30); r0, r1 = 72, 88 if k % 2 == 0 else 80
    linha(d, (128 + math.cos(a) * r0, 140 - math.sin(a) * r0), (128 + math.cos(a) * r1, 140 - math.sin(a) * r1), 10)
a = math.radians(30); linha(d, (128, 140), (128 + math.cos(a) * 70, 140 - math.sin(a) * 70), 14); ponto(d, (128, 140), 15)
d.rectangle((98 * K, 172 * K, 158 * K, 186 * K), fill=ESC)
guardar(im, 'garagem_velocidade', (128, 128))

# aceleração: mostrador com o ponteiro a subir e uma seta curva
im, d, c = base()
d.arc((52 * K, 58 * K, 204 * K, 210 * K), 150, 30 + 360, fill=ESC, width=12 * K)
a = math.radians(120); linha(d, (128, 134), (128 + math.cos(a) * 64, 134 - math.sin(a) * 64), 14); ponto(d, (128, 134), 15)
d.polygon([(186 * K, 70 * K), (214 * K, 112 * K), (166 * K, 106 * K)], fill=ESC)
guardar(im, 'garagem_aceleracao', (128, 128))

# manobra: curva em S com seta
im, d, c = base()
pts = [(128 - 46 * math.sin(math.pi * t / 40.0), 62 + t * 1.5) for t in range(81)]
for p_ in pts: ponto(d, p_, 8)
d.polygon([(92 * K, 40 * K), (148 * K, 56 * K), (104 * K, 92 * K)], fill=ESC)
guardar(im, 'garagem_manobra', (128, 128))

# força: escudo
im, d, c = base()
esc = [(128, 52), (190, 74), (184, 138), (128, 200), (72, 138), (66, 74)]
d.polygon([(x * K, y * K) for x, y in esc], fill=ESC)
inn = [(128, 74), (170, 89), (166, 134), (128, 176), (90, 134), (86, 89)]
d.polygon([(x * K, y * K) for x, y in inn], fill=BR)
d.polygon([(128 * K, 74 * K), (170 * K, 89 * K), (166 * K, 134 * K), (128 * K, 176 * K)], fill=(150, 152, 160, 255))
guardar(im, 'garagem_forca', (128, 128))

# placa em escudo (preta, com bico em baixo), para o nome do kart e o VL
W, H = 512 * K, 256 * K
im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.polygon([(0, 0), (W, 0), (W, H * 0.62), (W / 2, H), (0, H * 0.62)], fill=(30, 31, 36, 255))
d.polygon([(12 * K, 12 * K), (W - 12 * K, 12 * K), (W - 12 * K, H * 0.6), (W / 2, H - 16 * K), (12 * K, H * 0.6)], fill=(46, 47, 54, 255))
guardar(im, 'garagem_escudo', (512, 256))
print('ok')

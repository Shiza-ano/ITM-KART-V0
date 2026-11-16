# v0.9p FUNDO DO MENU feito com as personagens 3D do jogo (sem arte de IA): céu de fim de tarde, raios, estrada com
# a linha de partida em xadrez e 5 pilotos (Paulo ao centro). Escreve Resources/ITM_UI/Fundos/fundo_menu.png (1920x1080).
# Precisa da pré-visualização (ver cartas_3d.py). Uso: python3 Ferramentas/fundo_menu.py
import json, math, os, sys, urllib.parse
sys.path.insert(0, '/home/claude/prev')
import shot  # noqa: F401
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFilter

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SAIDA = os.path.join(RAIZ, 'Assets/ITM_Jogo/Resources/ITM_UI/Fundos/fundo_menu.png')
W, H = 1920, 1080
# (id, x do centro, altura em píxeis, rodar)
PILOTOS = [(21, 830, 500, 18), (26, 1420, 500, -18), (5, 960, 450, 10), (28, 1300, 420, -10), (0, 1120, 600, 0)]


def mix(a, b, t): return tuple(int(a[k] + (b[k] - a[k]) * t) for k in range(3))


img = Image.new('RGBA', (W, H))
d = ImageDraw.Draw(img)
cima, meio, baixo = (52, 30, 120), (190, 70, 150), (255, 160, 80)
for y in range(H):
    t = y / (H * 0.68)
    c = mix(cima, meio, min(1, t * 1.6)) if t < 0.62 else mix(meio, baixo, min(1, (t - 0.62) / 0.38))
    d.line([(0, y), (W, y)], fill=c + (255,))
# raios a partir do horizonte
ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
cx, cy = 1130, 700
for k in range(22):
    a0 = math.pi + k * math.pi / 22; a1 = a0 + math.pi / 44
    od.polygon([(cx, cy), (cx + math.cos(a0) * 2600, cy + math.sin(a0) * 2600), (cx + math.cos(a1) * 2600, cy + math.sin(a1) * 2600)], fill=(255, 230, 190, 26))
img.alpha_composite(ov)
# sol
sol = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sol)
sd.ellipse([cx - 170, cy - 170, cx + 170, cy + 170], fill=(255, 220, 150, 200))
img.alpha_composite(sol.filter(ImageFilter.GaussianBlur(40)))
# colinas ao longe
col = Image.new('RGBA', (W, H), (0, 0, 0, 0)); cd = ImageDraw.Draw(col)
pts = [(0, 720)] + [(x, 690 - 40 * math.sin(x / 210) - 25 * math.sin(x / 77)) for x in range(0, W + 20, 20)] + [(W, 720), (W, H), (0, H)]
cd.polygon(pts, fill=(90, 40, 110, 255))
img.alpha_composite(col)
# estrada em perspetiva com a linha de partida em xadrez
est = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ed = ImageDraw.Draw(est)
ed.polygon([(cx - 120, 700), (cx + 120, 700), (cx + 1100, H), (cx - 1100, H)], fill=(52, 44, 70, 255))
for s in (-1, 1):
    ed.polygon([(cx + s * 120, 700), (cx + s * 132, 700), (cx + s * 1160, H), (cx + s * 1100, H)], fill=(240, 240, 240, 255))
n = 16
for i in range(n):
    for j in range(2):
        y0 = 880 + j * 40; y1 = y0 + 40
        fx = lambda y: (y - 700) / (H - 700)
        xl0 = cx - (120 + 980 * fx(y0)); xr0 = cx + (120 + 980 * fx(y0))
        xl1 = cx - (120 + 980 * fx(y1)); xr1 = cx + (120 + 980 * fx(y1))
        a = xl0 + (xr0 - xl0) * i / n; b = xl0 + (xr0 - xl0) * (i + 1) / n
        c_ = xl1 + (xr1 - xl1) * i / n; e = xl1 + (xr1 - xl1) * (i + 1) / n
        ed.polygon([(a, y0), (b, y0), (e, y1), (c_, y1)], fill=(250, 250, 250, 255) if (i + j) % 2 == 0 else (20, 20, 28, 255))
img.alpha_composite(est)

with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
    pg = b.new_page(viewport={'width': 900, 'height': 1100})
    for (cid, x, alto, ry) in PILOTOS:
        q = dict(items=[dict(id=cid, ry=ry)], el=4, fov=28, alpha=True)
        pg.goto('http://localhost:8765/prev/ver.html?q=' + urllib.parse.quote(json.dumps(q)))
        pg.wait_for_function('window.done===true', timeout=60000)
        pg.screenshot(path='/tmp/fm.png', omit_background=True)
        fig = Image.open('/tmp/fm.png').convert('RGBA')
        fig = fig.crop(fig.getbbox())
        k = alto / fig.height; fig = fig.resize((int(fig.width * k), alto), Image.LANCZOS)
        base = 940 if cid == 0 else 880
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([x - fig.width * 0.42, base - 22, x + fig.width * 0.42, base + 18], fill=(0, 0, 0, 120))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
        img.alpha_composite(fig, (int(x - fig.width / 2), base - alto))
    b.close()
# escurecer à esquerda (onde ficam os botões) e em baixo
gr = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(gr)
for x in range(700):
    gd.line([(x, 0), (x, H)], fill=(10, 8, 40, int(150 * (1 - x / 700) ** 1.4)))
img.alpha_composite(gr)
img.convert('RGB').save(SAIDA)
print('->', SAIDA)

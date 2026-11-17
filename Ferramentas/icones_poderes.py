# v0.9o ÍCONES DOS PODERES: um por personagem (e por skin). v0.9p: só o SÍMBOLO do efeito em grande, aro na cor da
# raridade e fundo com as cores da carta do piloto (o tester preferiu sem a cara). Grava Resources/ITM_UI/Poderes/NN_X.png
# (256x256) e o .meta de sprite. Uso: python3 Ferramentas/icones_poderes.py
import os, math, uuid
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
UI = os.path.join(AQUI, '..', 'Assets', 'ITM_Jogo', 'Resources', 'ITM_UI')
FICHEIROS = ["Paulo", "PauloJudo", "MechaPaulo", "PauloAnimatronic", "PauloGolden", "Dino", "MechaDino", "PauloIndianPride",
             "TeamDinoGuy", "TeamMagmaGuy", "Mourao", "JhonnyB", "Santos", "Magma", "PngGuy", "MJC", "Francesinha", "JoaoSujo",
             "Vicente", "SantosGym", "Helder", "Espectro", "CriaRio", "GunaPorto", "JoaoLimpo", "Mentelisa", "Dragao", "Gaviao",
             "Coxinha", "Paula", "MeiVox", "RuiTurbo", "MeiSakura", "RuiRetro"]
# raridade da base (0 Comum ... 6 Celestial) — igual ao ITMClasses (as skins usam a da base)
RAR = [0, 0, 3, 2, 2, 5, 5, 3, 1, 1, 0, 0, 0, 5, 2, 3, 4, 6, 0, 0, 1, 6, 1, 1, 6, 5, 6, 6, 4, 2, 4, 3, 4, 3]
CORES_RAR = ["9AA3AD", "3CB44B", "2F6BEA", "9B4DFF", "E63946", "FFB000", "7FE7FF"]
# símbolo do efeito de cada piloto (o mesmo da base nas skins)
SIMB = {0: 'escudo', 1: 'escudo', 2: 'missil', 3: 'onda', 4: 'onda', 5: 'orbita', 6: 'laser', 7: 'escudo_turbo', 8: 'picos', 9: 'picos',
        10: 'nata', 11: 'oleo', 12: 'triplo', 13: 'lava', 14: 'intangivel', 15: 'cartao', 16: 'tornado', 17: 'nuvem', 18: 'bola',
        19: 'triplo', 20: 'turbo2', 21: 'tempo', 22: 'chinelo', 23: 'chinelo', 24: 'nuvem', 25: 'hipnose', 26: 'asas', 27: 'mergulho',
        28: 'rolo', 29: 'bolha', 30: 'onda', 31: 'escudo_turbo', 32: 'onda', 33: 'escudo_turbo'}
# recorte da cara na carta (420x512): (x do centro, y do centro, lado)
CARA = {i: (210, 150, 250) for i in range(len(FICHEIROS))}
CARA.update({14: (210, 150, 220), 16: (210, 150, 270), 28: (210, 170, 260), 25: (215, 160, 230), 26: (210, 170, 260), 21: (210, 165, 260)})

S = 4                     # supersampling
N = 256 * S


def hexc(h, a=255): return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def P(x): return int(x * S)


def simbolo(d, nome, cx, cy, r):
    """desenha o símbolo do efeito centrado em (cx, cy) com raio r (em px já escalados)"""
    W = (255, 255, 255, 255); K = (20, 22, 40, 255)
    def circ(x, y, rr, fill, out=None, w=0): d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=fill, outline=out, width=w)
    def poly(pts, fill, out=K, w=None): d.polygon(pts, fill=fill, outline=out); 
    def raio(x0, y0, sc, cor=(255, 214, 40, 255)):
        pts = [(0, -1), (0.45, -1), (0.12, -0.1), (0.5, -0.1), (-0.2, 1), (0.02, 0.15), (-0.38, 0.15)]
        d.polygon([(x0 + px * sc, y0 + py * sc) for px, py in pts], fill=cor, outline=K)
    if nome == 'escudo':
        pts = [(cx, cy - r), (cx + r * 0.85, cy - r * 0.6), (cx + r * 0.7, cy + r * 0.4), (cx, cy + r), (cx - r * 0.7, cy + r * 0.4), (cx - r * 0.85, cy - r * 0.6)]
        d.polygon(pts, fill=(80, 170, 255, 255), outline=K); d.polygon([(cx, cy - r * 0.7), (cx + r * 0.55, cy - r * 0.42), (cx, cy + r * 0.2)], fill=(190, 230, 255, 255))
    elif nome == 'escudo_turbo':
        simbolo(d, 'escudo', cx - r * 0.2, cy, r * 0.85); raio(cx + r * 0.45, cy + r * 0.1, r * 0.6)
    elif nome in ('turbo2', 'triplo'):
        n = 3 if nome == 'triplo' else 2
        for k in range(n):
            ox = cx + (k - (n - 1) / 2) * r * 0.62
            d.polygon([(ox - r * 0.3, cy - r * 0.6), (ox + r * 0.3, cy), (ox - r * 0.3, cy + r * 0.6), (ox - r * 0.08, cy)], fill=(255, 140, 30, 255), outline=K)
    elif nome == 'missil':
        for k, oy in enumerate((-0.35, 0.35)):
            y = cy + oy * r; x0 = cx - r * 0.8; x1 = cx + r * 0.6
            d.rounded_rectangle([x0, y - r * 0.18, x1, y + r * 0.18], radius=r * 0.18, fill=(150, 150, 165, 255), outline=K)
            d.polygon([(x1, y - r * 0.18), (cx + r * 0.95, y), (x1, y + r * 0.18)], fill=(230, 60, 60, 255), outline=K)
            d.polygon([(x0 - r * 0.25, y - r * 0.12), (x0, y - r * 0.05), (x0, y + r * 0.05), (x0 - r * 0.25, y + r * 0.12)], fill=(255, 170, 30, 255))
    elif nome == 'onda':
        for k, rr in enumerate((1.0, 0.7, 0.4)):
            circ(cx, cy, r * rr, None, (255, 120 + k * 50, 40, 255), int(r * 0.13))
        circ(cx, cy, r * 0.18, (255, 230, 120, 255))
    elif nome == 'orbita':
        circ(cx, cy, r * 0.75, None, (255, 255, 255, 160), int(r * 0.06))
        for k in range(3):
            a = k * 2 * math.pi / 3 - math.pi / 2
            x, y = cx + math.cos(a) * r * 0.75, cy + math.sin(a) * r * 0.75
            d.ellipse([x - r * 0.26, y - r * 0.33, x + r * 0.26, y + r * 0.33], fill=(245, 240, 220, 255), outline=K, width=max(1, int(r * 0.05)))
            circ(x - r * 0.07, y - r * 0.06, r * 0.07, (80, 160, 70, 255))
    elif nome == 'laser':
        d.rounded_rectangle([cx - r, cy - r * 0.16, cx + r, cy + r * 0.16], radius=r * 0.16, fill=(255, 60, 50, 255))
        d.rounded_rectangle([cx - r, cy - r * 0.06, cx + r, cy + r * 0.06], radius=r * 0.06, fill=(255, 230, 220, 255))
        circ(cx - r * 0.75, cy, r * 0.3, (90, 230, 255, 255), K, max(1, int(r * 0.05)))
    elif nome == 'picos':
        pts = []
        for k in range(16):
            a = k * math.pi / 8; rr = r if k % 2 == 0 else r * 0.62
            pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
        d.polygon(pts, fill=(140, 70, 230, 255), outline=K); circ(cx, cy, r * 0.42, (190, 130, 255, 255))
    elif nome == 'nata':
        d.ellipse([cx - r, cy - r * 0.75, cx + r, cy + r * 0.75], fill=(200, 130, 50, 255), outline=K)
        d.ellipse([cx - r * 0.78, cy - r * 0.55, cx + r * 0.78, cy + r * 0.55], fill=(255, 210, 90, 255))
        for ox, oy in ((-0.3, -0.15), (0.25, 0.1), (0.05, -0.3), (-0.1, 0.25)): circ(cx + ox * r, cy + oy * r, r * 0.12, (120, 60, 20, 255))
    elif nome == 'oleo':
        d.polygon([(cx, cy - r), (cx + r * 0.65, cy + r * 0.25), (cx - r * 0.65, cy + r * 0.25)], fill=(30, 30, 40, 255))
        circ(cx, cy + r * 0.3, r * 0.65, (30, 30, 40, 255)); circ(cx - r * 0.2, cy + r * 0.2, r * 0.15, (130, 130, 170, 255))
    elif nome == 'lava':
        for ox, oy, rr in ((-0.4, 0.2, 0.42), (0.35, -0.1, 0.5), (0.05, 0.5, 0.3)):
            x, y = cx + ox * r, cy + oy * r
            d.polygon([(x, y - rr * r * 1.6), (x + rr * r * 0.9, y), (x - rr * r * 0.9, y)], fill=(255, 90, 20, 255))
            circ(x, y + rr * r * 0.2, rr * r, (255, 90, 20, 255)); circ(x - rr * r * 0.3, y, rr * r * 0.35, (255, 220, 80, 255))
    elif nome == 'intangivel':
        k = 4; t = 2 * r / k
        for i in range(k):
            for j in range(k):
                d.rectangle([cx - r + i * t, cy - r + j * t, cx - r + (i + 1) * t, cy - r + (j + 1) * t], fill=(235, 235, 240, 255) if (i + j) % 2 == 0 else (190, 190, 200, 255))
        circ(cx, cy - r * 0.35, r * 0.25, (70, 130, 220, 255)); d.rectangle([cx - r * 0.25, cy - r * 0.05, cx + r * 0.25, cy + r * 0.6], fill=(70, 130, 220, 255))
    elif nome == 'cartao':
        d.rounded_rectangle([cx - r * 0.55, cy - r * 0.8, cx + r * 0.45, cy + r * 0.75], radius=r * 0.1, fill=(225, 30, 40, 255), outline=K, width=max(1, int(r * 0.06)))
        d.line([(cx + r * 0.5, cy - r * 0.9), (cx + r * 0.85, cy - r * 1.1)], fill=(255, 220, 60, 255), width=int(r * 0.12))
        d.line([(cx + r * 0.6, cy - r * 0.6), (cx + r * 1.0, cy - r * 0.6)], fill=(255, 220, 60, 255), width=int(r * 0.12))
    elif nome == 'tornado':
        for k in range(5):
            w = r * (1.0 - k * 0.17); y = cy - r * 0.85 + k * r * 0.4
            d.ellipse([cx - w + k * r * 0.05, y - r * 0.16, cx + w + k * r * 0.05, y + r * 0.16], outline=(255, 110 + k * 25, 30, 255), width=int(r * 0.12))
    elif nome == 'nuvem':
        for ox, oy, rr in ((-0.45, 0.1, 0.42), (0.0, -0.15, 0.55), (0.45, 0.1, 0.42)): circ(cx + ox * r, cy + oy * r, rr * r, (110, 115, 135, 255))
        d.rectangle([cx - r * 0.85, cy + r * 0.1, cx + r * 0.85, cy + r * 0.5], fill=(110, 115, 135, 255))
        raio(cx, cy + r * 0.7, r * 0.45)
        for ox, oy in ((-0.8, -0.6), (0.85, -0.5)): circ(cx + ox * r, cy + oy * r, r * 0.09, (15, 15, 15, 255))
    elif nome == 'bola':
        circ(cx, cy, r, W, K, max(1, int(r * 0.07)))
        d.polygon([(cx + math.cos(a) * r * 0.35, cy + math.sin(a) * r * 0.35) for a in [k * 2 * math.pi / 5 - math.pi / 2 for k in range(5)]], fill=K)
    elif nome == 'tempo':
        circ(cx, cy, r, (160, 90, 255, 255), K, max(1, int(r * 0.07))); circ(cx, cy, r * 0.8, (235, 225, 255, 255))
        d.line([(cx, cy), (cx, cy - r * 0.6)], fill=K, width=int(r * 0.12)); d.line([(cx, cy), (cx + r * 0.42, cy + r * 0.1)], fill=K, width=int(r * 0.1))
    elif nome == 'chinelo':
        d.ellipse([cx - r * 0.45, cy - r * 0.95, cx + r * 0.45, cy + r * 0.95], fill=(40, 170, 80, 255), outline=K, width=max(1, int(r * 0.06)))
        d.line([(cx - r * 0.35, cy - r * 0.3), (cx, cy - r * 0.6), (cx + r * 0.35, cy - r * 0.3)], fill=(255, 220, 40, 255), width=int(r * 0.13))
    elif nome == 'hipnose':
        pts = [(cx + math.cos(t) * r * t / 12.5, cy + math.sin(t) * r * t / 12.5) for t in [i * 0.1 for i in range(126)]]
        d.line(pts, fill=(170, 80, 255, 255), width=int(r * 0.14))
    elif nome == 'asas':
        for s in (-1, 1):
            d.polygon([(cx, cy), (cx + s * r, cy - r * 0.7), (cx + s * r * 0.9, cy - r * 0.2), (cx + s * r * 0.7, cy + r * 0.25)], fill=(80, 170, 255, 255), outline=K)
        d.polygon([(cx - r * 0.25, cy + r * 0.2), (cx, cy + r), (cx + r * 0.25, cy + r * 0.2)], fill=(120, 220, 255, 255))
    elif nome == 'mergulho':
        d.polygon([(cx - r * 0.9, cy - r * 0.8), (cx + r * 0.35, cy + r * 0.15), (cx + r * 0.1, cy + r * 0.4), (cx + r * 0.9, cy + r * 0.85), (cx + r * 0.85, cy + r * 0.05), (cx + r * 0.62, cy + r * 0.3), (cx - r * 0.6, cy - r * 0.95)], fill=(255, 200, 40, 255), outline=K)
    elif nome == 'rolo':
        circ(cx + r * 0.15, cy, r * 0.75, (210, 130, 40, 255), K, max(1, int(r * 0.06)))
        for k in range(3): d.line([(cx - r, cy - r * 0.4 + k * r * 0.4), (cx - r * 0.55, cy - r * 0.4 + k * r * 0.4)], fill=W, width=int(r * 0.1))
    elif nome == 'bolha':
        circ(cx, cy, r, (255, 150, 230, 140), (255, 255, 255, 255), max(1, int(r * 0.07)))
        circ(cx - r * 0.35, cy - r * 0.35, r * 0.18, W); circ(cx + r * 0.15, cy + r * 0.15, r * 0.3, (255, 200, 40, 255), K, max(1, int(r * 0.05)))


def icone(i):
    """v0.9p: só o ÍCONE em grande (sem a cara): aro da raridade, fundo com as cores da carta do piloto e o símbolo."""
    carta = Image.open(os.path.join(UI, 'Cartas', '%02d_%s.png' % (i, FICHEIROS[i]))).convert('RGBA')
    c1 = carta.getpixel((60, 60)); c2 = carta.getpixel((60, carta.height // 2 + 40))
    im = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cr = hexc(CORES_RAR[RAR[i]])
    c = N // 2
    sombra = Image.new('RGBA', (N, N), (0, 0, 0, 0)); ImageDraw.Draw(sombra).ellipse([c - P(118), c - P(110), c + P(118), c + P(126)], fill=(0, 0, 0, 110))
    im.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(P(6))))
    d.ellipse([c - P(120), c - P(120), c + P(120), c + P(120)], fill=(20, 22, 40, 255))
    d.ellipse([c - P(113), c - P(113), c + P(113), c + P(113)], fill=cr)
    # fundo em degradê com as cores da carta
    R = P(100)
    grad = Image.new('RGBA', (2 * R, 2 * R))
    gd = ImageDraw.Draw(grad)
    for y in range(2 * R):
        t = y / (2 * R - 1)
        gd.line([(0, y), (2 * R, y)], fill=tuple(int(c1[k] * (1 - t) + c2[k] * t) for k in range(3)) + (255,))
    mask = Image.new('L', (2 * R, 2 * R), 0); ImageDraw.Draw(mask).ellipse([0, 0, 2 * R - 1, 2 * R - 1], fill=255)
    im.paste(grad, (c - R, c - R), mask)
    # disco claro e o símbolo em grande
    d.ellipse([c - P(78), c - P(78), c + P(78), c + P(78)], fill=(255, 250, 235, 235))
    simbolo(d, SIMB[i], c, c, P(58))
    br = Image.new('RGBA', (N, N), (0, 0, 0, 0)); ImageDraw.Draw(br).ellipse([c - P(84), c - P(100), c + P(64), c - P(36)], fill=(255, 255, 255, 45))
    im.alpha_composite(br)
    return im.resize((256, 256), Image.LANCZOS)


META = open(os.path.join(UI, 'Itens', 'turbo.png.meta')).read()


def main():
    pasta = os.path.join(UI, 'Poderes'); os.makedirs(pasta, exist_ok=True)
    if not os.path.exists(pasta + '.meta'):
        open(pasta + '.meta', 'w').write("fileFormatVersion: 2\nguid: %s\nfolderAsset: yes\nDefaultImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n" % uuid.uuid4().hex)
    for i in range(len(FICHEIROS)):
        f = os.path.join(pasta, '%02d_%s.png' % (i, FICHEIROS[i]))
        icone(i).save(f, optimize=True)
        if not os.path.exists(f + '.meta'):
            linhas = META.split('\n'); linhas[1] = 'guid: ' + uuid.uuid4().hex
            open(f + '.meta', 'w').write('\n'.join(linhas))
    print(len(FICHEIROS), 'ícones em', pasta)


if __name__ == '__main__':
    main()

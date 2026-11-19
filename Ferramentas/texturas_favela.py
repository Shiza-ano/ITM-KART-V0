# v0.9u TEXTURAS DAS CASAS DA FAVELA (Rio): fachadas em reboco claro (o jogo pinta-as com a cor da casa) com janelas
# de grade, portas, ar condicionado, toldos, lojas de porta de enrolar, grafitis e manchas; e o "tijolo baiano" à vista
# (casa por acabar: tijolo laranja furado, pilares e vigas de betão). 256x256 cada, em Assets/ITM_Jogo/Favela/Texturas.
# Uso: python3 Ferramentas/texturas_favela.py
import os, random, uuid
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
PASTA = os.path.join(AQUI, '..', 'Assets', 'ITM_Jogo', 'Favela', 'Texturas')
K = 2
S = 256 * K
rng = random.Random(77)


def reboco(base=(238, 236, 230)):
    im = Image.new('RGB', (S, S), base)
    px = im.load()
    for _ in range(9000):   # grão do reboco
        x, y = rng.randrange(S), rng.randrange(S); d = rng.randint(-14, 8)
        px[x, y] = tuple(max(0, min(255, c + d)) for c in px[x, y])
    d = ImageDraw.Draw(im)
    for _ in range(5):      # manchas de humidade
        x, y, r = rng.randrange(S), rng.randrange(S), rng.randint(20, 70) * K // 2
        d.ellipse((x - r, y - r, x + r, y + r), fill=tuple(c - 7 for c in base))
    im = im.filter(ImageFilter.GaussianBlur(2))
    d = ImageDraw.Draw(im)
    for x in range(0, S, 2):   # sujidade a escorrer de baixo
        h = rng.randint(10, 40) * K
        d.line((x, S - h, x, S), fill=tuple(int(c * 0.82) for c in base))
    return im


def janela(d, x, y, w, h, grade=True, persiana=None):
    d.rectangle((x - 6, y - 6, x + w + 6, y + h + 10), fill=(250, 250, 248))           # moldura/peitoril
    d.rectangle((x, y, x + w, y + h), fill=(40, 52, 70))
    d.rectangle((x + 4, y + 4, x + w // 2 - 2, y + h // 2), fill=(70, 92, 120))       # reflexo
    if persiana:
        for k in range(0, h, 10): d.line((x, y + k, x + w, y + k), fill=persiana, width=6)
    if grade:
        for k in range(1, 5): d.line((x + k * w // 5, y, x + k * w // 5, y + h), fill=(30, 30, 34), width=4)
        d.line((x, y + h // 2, x + w, y + h // 2), fill=(30, 30, 34), width=4)


def porta(d, x, w, h, cor=(120, 78, 48)):
    d.rectangle((x - 6, S - h - 6, x + w + 6, S), fill=(250, 250, 248))
    d.rectangle((x, S - h, x + w, S), fill=cor)
    for k in range(3): d.rectangle((x + 10, S - h + 14 + k * (h - 20) // 3, x + w - 10, S - h + 6 + (k + 1) * (h - 20) // 3), outline=tuple(int(c * 0.75) for c in cor), width=4)
    d.ellipse((x + w - 22, S - h // 2 - 6, x + w - 10, S - h // 2 + 6), fill=(210, 190, 90))


def ar_condicionado(d, x, y):
    d.rectangle((x, y, x + 70, y + 46), fill=(232, 232, 228), outline=(160, 160, 160), width=3)
    for k in range(6): d.line((x + 8, y + 8 + k * 6, x + 62, y + 8 + k * 6), fill=(170, 170, 170), width=2)
    d.line((x + 35, y + 46, x + 30, y + 120), fill=(60, 60, 60), width=3)   # tubo a pingar


def grafite(d, x, y):
    cores = [(30, 30, 40), (220, 40, 120), (40, 170, 90), (250, 200, 40), (40, 120, 220)]
    for _ in range(3):
        c = rng.choice(cores); pts = [(x + rng.randint(0, 160), y + rng.randint(0, 60)) for _ in range(7)]
        d.line(pts, fill=c, width=rng.randint(6, 12), joint='curve')


def fachada(v):
    im = reboco(); d = ImageDraw.Draw(im)
    if v == 0:      # duas janelas de grade, porta de madeira, ar condicionado
        janela(d, 40, 70, 130, 150); janela(d, 330, 70, 130, 150)
        porta(d, 205, 100, 230); ar_condicionado(d, 360, 250)
    elif v == 1:    # janela grande com persiana, porta azul, reboco a cair (tijolo à mostra)
        janela(d, 70, 80, 200, 150, grade=False, persiana=(225, 225, 220))
        porta(d, 340, 110, 240, (40, 90, 170))
        d.polygon([(30, 300), (120, 280), (160, 340), (90, 400), (20, 380)], fill=(190, 110, 80))
        for k in range(5): d.line((25, 300 + k * 20, 155, 300 + k * 20), fill=(220, 200, 180), width=3)
    elif v == 2:    # loja: porta de enrolar + letreiro em branco + janela por cima
        janela(d, 160, 40, 190, 120)
        d.rectangle((30, 210, 480, 250), fill=(250, 250, 250))
        for k in range(5): d.rectangle((60 + k * 80, 220, 110 + k * 80, 240), fill=(60, 60, 70))
        d.rectangle((40, 262, 470, S), fill=(150, 156, 164))
        for y in range(266, S, 14): d.line((40, y, 470, y), fill=(110, 116, 124), width=4)
        grafite(d, 120, 360)
    else:           # janela com portadas, grafite e fios
        janela(d, 60, 60, 150, 140); janela(d, 300, 60, 150, 140, grade=False, persiana=(200, 200, 196))
        for x in (40, 216): d.rectangle((x, 56, x + 18, 206), fill=(60, 130, 80))
        porta(d, 60, 100, 220, (170, 60, 50)); grafite(d, 260, 330)
        d.line((0, 30, S, 50), fill=(25, 25, 25), width=4); d.line((0, 44, S, 70), fill=(25, 25, 25), width=3)
    d.rectangle((0, 0, S, 12), fill=(210, 208, 200))   # rufo da laje
    return im.resize((256, 256), Image.LANCZOS)


def bloco():
    """tijolo baiano (laranja furado) à vista, pilares e viga de betão e uma janela por rebocar"""
    im = Image.new('RGB', (S, S), (205, 120, 70)); d = ImageDraw.Draw(im)
    bw, bh = 64, 40
    for row in range(S // bh + 1):
        off = (row % 2) * bw // 2
        for col in range(-1, S // bw + 1):
            x, y = col * bw + off, row * bh
            c = rng.randint(-18, 14)
            d.rectangle((x + 3, y + 3, x + bw - 3, y + bh - 3), fill=(205 + c, 118 + c, 66 + c // 2))
            for k in range(3): d.rectangle((x + 10 + k * 16, y + 13, x + 18 + k * 16, y + bh - 13), fill=(150 + c, 80 + c, 45))
    d.rectangle((0, 0, S, 34), fill=(160, 160, 156)); d.rectangle((0, S - 20, S, S), fill=(150, 150, 146))
    for x in (0, S - 40): d.rectangle((x, 0, x + 40, S), fill=(165, 165, 160))
    d.rectangle((180, 120, 340, 280), fill=(30, 30, 34))
    d.rectangle((176, 280, 344, 292), fill=(165, 165, 160))
    im = im.filter(ImageFilter.GaussianBlur(0.8))
    return im.resize((256, 256), Image.LANCZOS)


def meta(png):
    m = png + '.meta'
    if os.path.exists(m): return
    base = open(os.path.join(PASTA, 'fachada.png.meta')).read().split('\n')
    open(m, 'w').write('\n'.join('guid: ' + uuid.uuid4().hex if l.startswith('guid: ') else l for l in base))


if __name__ == '__main__':
    for v in range(4):
        f = os.path.join(PASTA, 'favela_casa%d.png' % v); fachada(v).save(f); meta(f)
    f = os.path.join(PASTA, 'favela_bloco.png'); bloco().save(f); meta(f)
    print('texturas da favela feitas')

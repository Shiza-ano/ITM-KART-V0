# v0.9o CARTAS NOVAS DAS PERSONAGENS (sem numeração): recorta as 30 cartas das duas folhas (5 x 3 cada) em
# Ferramentas/cartas_fonte/ e grava as 3 versões de cada uma em Resources/ITM_UI:
#   Cartas/      normal
#   CartasPrata/ cinzento azulado, moldura prateada e a etiqueta PRATEADO
#   CartasOuro/  dourado, moldura de ouro, brilhos e a etiqueta DOURADO
# Os ficheiros são os mesmos de antes (NN_Ficheiro.png, 420 x 512), por isso o jogo não muda nada.
# Uso: python3 Ferramentas/cartas_novas.py
import os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps

AQUI = os.path.dirname(os.path.abspath(__file__))
UI = os.path.join(AQUI, '..', 'Assets', 'ITM_Jogo', 'Resources', 'ITM_UI')
FONTE = os.path.join(AQUI, '..', 'Assets', 'ITM_Jogo', 'Resources', 'ITM_Fonte', 'LilitaOne-Regular.ttf')
FICHEIROS = ["Paulo", "PauloJudo", "MechaPaulo", "PauloAnimatronic", "PauloGolden", "Dino", "MechaDino", "PauloIndianPride",
             "TeamDinoGuy", "TeamMagmaGuy", "Mourao", "JhonnyB", "Santos", "Magma", "PngGuy", "MJC", "Francesinha", "JoaoSujo",
             "Vicente", "SantosGym", "Helder", "Espectro", "CriaRio", "GunaPorto", "JoaoLimpo", "Mentelisa", "Dragao", "Gaviao",
             "Coxinha", "Paula"]
# ids pela ordem das cartas nas folhas (linha a linha)
FOLHAS = {
    'folha1.png': [0, 10, 11, 12, 18, 1, 8, 9, 20, 22, 23, 3, 14, 19, 29],
    'folha2.png': [2, 7, 15, 4, 16, 28, 5, 6, 13, 25, 17, 21, 24, 26, 27],
}
COLS = [0, 289, 581, 869, 1159, 1448]
LINHAS = [0, 361, 720, 1086]
W, H = 420, 512


def recortar(folha, c, l):
    x0, x1 = COLS[c] + 3, COLS[c + 1] - 3
    y0, y1 = LINHAS[l] + 3, LINHAS[l + 1] - 3
    w = x1 - x0
    h = int(round(w * H / W))                       # mesma proporção das cartas do jogo (corta um bocadinho em cima e em baixo)
    sobra = (y1 - y0) - h
    if sobra > 0: y0 = y1 - h                       # corta só em cima (o nome e a raridade ficam inteiros em baixo)
    im = folha.crop((x0, y0, x1, y1)).resize((W, H), Image.LANCZOS)
    return im.filter(ImageFilter.UnsharpMask(radius=1.2, percent=60, threshold=2))


def etiqueta(im, texto, fundo, letra):
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONTE, 26)
    b = d.textbbox((0, 0), texto, font=f)
    tw, th = b[2] - b[0], b[3] - b[1]
    x, y = 18, 16
    d.rounded_rectangle([x, y, x + tw + 28, y + th + 18], radius=18, fill=fundo)
    d.text((x + 14, y + 7 - b[1]), texto, font=f, fill=letra)


def moldura(im, cor, esp=6):
    d = ImageDraw.Draw(im)
    for k in range(esp): d.rectangle([k, k, W - 1 - k, H - 1 - k], outline=cor)


def prata(im):
    g = ImageOps.grayscale(im)
    g = ImageEnhance.Contrast(g).enhance(0.9)
    p = ImageOps.colorize(g, black=(38, 42, 52), white=(236, 240, 248), mid=(150, 156, 170))
    p = Image.blend(p, im, 0.08)
    moldura(p, (224, 228, 236))
    etiqueta(p, 'PRATEADO', (232, 236, 244), (34, 40, 60))
    return p


def ouro(im, id_):
    g = ImageOps.grayscale(im)
    o = ImageOps.colorize(g, black=(48, 32, 6), white=(255, 238, 170), mid=(214, 168, 62))
    o = Image.blend(o, im, 0.1)
    d = ImageDraw.Draw(o)
    rng = random.Random(id_)
    for _ in range(16):                              # brilhos (estrelinhas de 4 pontas)
        x, y, r = rng.randint(20, W - 20), rng.randint(40, H - 150), rng.choice([3, 4, 6])
        d.polygon([(x, y - r * 2), (x + r * 0.5, y), (x, y + r * 2), (x - r * 0.5, y)], fill=(255, 252, 230))
        d.polygon([(x - r * 2, y), (x, y + r * 0.5), (x + r * 2, y), (x, y - r * 0.5)], fill=(255, 252, 230))
    moldura(o, (244, 190, 50))
    etiqueta(o, 'DOURADO', (244, 190, 50), (60, 36, 4))
    return o


def main():
    feitas = 0
    for nome, ids in FOLHAS.items():
        folha = Image.open(os.path.join(AQUI, 'cartas_fonte', nome)).convert('RGB')
        for k, id_ in enumerate(ids):
            c, l = k % 5, k // 5
            im = recortar(folha, c, l)
            f = '%02d_%s.png' % (id_, FICHEIROS[id_])
            im.save(os.path.join(UI, 'Cartas', f), optimize=True)
            prata(im).save(os.path.join(UI, 'CartasPrata', f), optimize=True)
            ouro(im, id_).save(os.path.join(UI, 'CartasOuro', f), optimize=True)
            feitas += 1
    print(feitas, 'cartas x 3 versões')


if __name__ == '__main__':
    main()

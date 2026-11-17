# peles no estilo Kenney para 5 personagens do ITM (recolorir as peles CC0 do Kenney por zona e cor)
import numpy as np
from PIL import Image, ImageDraw, ImageFont
K = '/home/claude/ext/ken/'
BASE = dict(skater=K + 'animated-characters-2/Skins/skaterMaleA.png', skaterF=K + 'animated-characters-2/Skins/skaterFemaleA.png',
            survivor=K + 'animated-characters-1/Skins/survivorMaleB.png', criminal=K + 'animated-characters-2/Skins/criminalMaleA.png')
HEAD, SHIRT, SHOES, TOPO = (0, 0, 640, 490), (0, 490, 640, 1024), (640, 130, 825, 525), (640, 0, 1024, 130)
SKINC, SKINC2, PANTS = (825, 130, 1024, 525), (640, 525, 1024, 770), (610, 765, 1024, 1024)
TEE = (135, 490, 505, 1024)
FONTE = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def h(c): return np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], float)
def lum(a): return a[..., 0] * 0.3 + a[..., 1] * 0.59 + a[..., 2] * 0.11 + 1

class Pele:
    def __init__(s, base):
        s.o = np.array(Image.open(BASE[base]).convert('RGB')).astype(float)   # original (para comparar cores)
        s.a = s.o.copy()
        s.feito = np.zeros(s.o.shape[:2], bool)
    def troca(s, caixa, src, dst, tol=40, sombra=True):
        x0, y0, x1, y1 = caixa
        O = s.o[y0:y1, x0:x1]; A = s.a[y0:y1, x0:x1]; F = s.feito[y0:y1, x0:x1]
        m = (np.linalg.norm(O - h(src), axis=2) < tol) & ~F
        r = (lum(O) / lum(h(src)))[..., None] if sombra else 1.0
        nv = np.clip(h(dst)[None, None, :] * r, 0, 255)
        A[m] = (nv if not np.isscalar(r) else np.broadcast_to(h(dst), A.shape))[m]
        F[m] = True
    def encher(s, caixa, cor):
        x0, y0, x1, y1 = caixa; s.a[y0:y1, x0:x1] = h(cor); s.feito[y0:y1, x0:x1] = True
    def img(s): return Image.fromarray(s.a.astype('uint8'))

def corrente(d, cx=320, y0=772):   # frente do peito (v0.9t: a frente do tronco está em y 760..1024 da pele)
    for k in range(-9, 10):
        x = cx + k * 9; y = y0 + abs(k) * -4.5 + 45
        d.ellipse([x - 5, y - 4, x + 5, y + 4], fill=(240, 196, 60), outline=(150, 110, 20))

def mourao():
    p = Pele('skater')
    p.troca(HEAD, '4d160e', '5a3a24', 60)                    # cabelo castanho
    p.encher(TEE, '1c1c20')                                  # t-shirt preta
    for z in (HEAD, SKINC, SKINC2, TOPO): p.troca(z, 'f59170', 'f4c9a4', 45); p.troca(z, 'e4783f', 'd9a07a', 40)
    for z in (SKINC, SKINC2): p.troca(z, '232e36', 'f4c9a4', 60, sombra=False)    # sem luvas
    p.troca(SHIRT, 'fefefe', 'd8c29a', 30); p.troca(SHIRT, 'd9e1e6', 'c2ab80', 30); p.troca(SHIRT, '232e36', 'a88e62', 60)   # casaco bege aberto
    p.troca(PANTS, '155076', 'a9c9ea', 70); p.troca(PANTS, '232e36', '7d9cc0', 50)                                          # calças claras
    p.troca(SHOES, '3abf9a', 'f2f2f2', 90)
    im = p.img(); d = ImageDraw.Draw(im)
    d.rectangle([135, 490, 505, 760], fill=(216, 194, 154))           # costas do casaco
    for x0 in (205, 378): d.rectangle([x0, 760, x0 + 57, 1024], fill=(212, 190, 150))   # casaco aberto à frente
    for x0 in (262, 378): d.line([(x0, 760), (x0, 1024)], fill=(170, 145, 105), width=3)
    corrente(d); return im

def guna():
    p = Pele('skater')
    p.troca(HEAD, '4d160e', '1a1414', 60)
    p.encher(TEE, '1b2344')                                  # fato de treino azul-escuro
    for z in (HEAD, SKINC, SKINC2, TOPO): p.troca(z, 'f59170', 'f1c6a0', 45); p.troca(z, 'e4783f', 'd8a27c', 40)
    for z in (SKINC, SKINC2): p.troca(z, '232e36', 'f1c6a0', 60, sombra=False)
    p.troca(SHIRT, 'fefefe', '1b2344', 30); p.troca(SHIRT, 'd9e1e6', '232c52', 30); p.troca(SHIRT, '232e36', 'f2f2f2', 60, sombra=False)   # riscas brancas
    p.troca(PANTS, '155076', '1b2344', 70); p.troca(PANTS, '232e36', '141a34', 50)
    p.troca(SHOES, '3abf9a', 'f2f2f2', 90)
    im = p.img(); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 640, 150], fill=(22, 22, 26))                       # boné preto (topo da cabeça)
    d.rectangle([150, 120, 490, 160], fill=(30, 30, 36))                   # pala
    d.line([(320, 760), (320, 1024)], fill=(235, 235, 235), width=5)      # fecho do casaco
    corrente(d); return im

def helder():
    p = Pele('criminal')
    p.troca(HEAD, '220f0f', '6a4026', 22)                    # careca (o cabelo e o bigode passam a pele)
    for z in (HEAD, SKINC, SKINC2, SHIRT, TOPO, PANTS): p.troca(z, 'f58c6a', '6a4026', 45); p.troca(z, 'f59372', '6a4026', 45)
    p.troca(SHIRT, 'ffffff', '2a64e0', 40); p.troca(SHIRT, '037e60', '1d4cb4', 70); p.troca(SHIRT, '39ad90', '1d4cb4', 70)   # polo azul
    p.troca(PANTS, 'ffffff', '232327', 40)                   # calças pretas
    for z in (SKINC, SKINC2): p.troca(z, 'ffffff', '2a64e0', 40)
    im = p.img(); d = ImageDraw.Draw(im)
    for x in (285, 356):                                     # olhos e sorriso de novo (o cabelo/bigode saíram)
        d.ellipse([x - 9, 211, x + 9, 231], fill=(20, 14, 14)); d.ellipse([x - 5, 214, x - 1, 218], fill=(255, 255, 255))
    d.chord([300, 248, 342, 280], 0, 180, fill=(60, 20, 18)); d.rectangle([306, 264, 336, 270], fill=(250, 250, 245))
    d.rectangle([380, 800, 400, 820], fill=(250, 200, 40))   # emblema no polo
    d.ellipse([180, 30, 300, 80], fill=(150, 100, 70))       # brilho da careca
    return im

def paula():
    p = Pele('skaterF')
    p.troca(HEAD, '220f0f', '141010', 40); p.troca(HEAD, '3abf9a', '141010', 80)
    for z in (HEAD, SKINC, SKINC2, SHIRT, TOPO): p.troca(z, 'f59271', '7a4a30', 45); p.troca(z, 'df773f', '6a3e28', 45); p.troca(z, 'dbb6a8', '8a5a40', 30)
    p.troca(SHIRT, 'ea3333', '18181c', 60); p.troca(SHIRT, 'cc2223', '18181c', 50)        # mangas compridas pretas
    p.troca(PANTS, '252525', '2f4fa0', 50); p.troca(PANTS, '1e1e1e', '2f4fa0', 50); p.troca(PANTS, '171717', '2a4690', 50)  # saia/calças azuis
    p.troca(SHOES, 'ea3333', 'f2f2f2', 80)
    im = p.img(); d = ImageDraw.Draw(im)
    d.rectangle([150, 490, 500, 1024], fill=(31, 154, 134))  # t-shirt verde-água lisa
    f1 = ImageFont.truetype(FONTE, 17); f2 = ImageFont.truetype(FONTE, 38)
    for k, t in enumerate(('Deus me livre', 'de não ser')): d.text((320, 832 + k * 22), t, font=f1, fill='white', anchor='mm')
    d.text((320, 892), 'Baiano', font=f2, fill='white', anchor='mm')
    return im

def joao_sujo():
    p = Pele('survivor')
    p.troca(HEAD, 'a36841', '6a4428', 50)
    for z in (HEAD, SKINC, SKINC2, SHIRT, TOPO, PANTS): p.troca(z, 'f58c6a', 'e6bf96', 40); p.troca(z, 'f59373', 'e6bf96', 40); p.troca(z, 'f69878', 'e6bf96', 40)
    p.troca(SHIRT, 'ffffff', '2a2a2e', 40); p.troca(SHIRT, 'cedbe3', '26262a', 40); p.troca(SHIRT, 'bfd6e1', '202024', 40)   # roupa preta
    for z in (SHIRT, SKINC, SKINC2, PANTS, HEAD): p.troca(z, '726256', '6f8a2a', 45); p.troca(z, '4b433d', '55702a', 40)              # nódoas verdes
    p.troca(PANTS, '262626', '5e4632', 40); p.troca(PANTS, '1d1918', '4a3626', 40)
    im = p.img(); d = ImageDraw.Draw(im)
    rng = np.random.RandomState(17)
    for _ in range(40):   # salpicos de sujidade
        x, y = rng.randint(0, 1024), rng.randint(0, 1024); r = rng.randint(4, 14)
        if 230 < x < 420 and 120 < y < 260: continue      # não na cara
        d.ellipse([x - r, y - r, x + r, y + r], fill=(110, 140, 40))
    return im

PERS = {10: ('Mourao', mourao), 17: ('JoaoSujo', joao_sujo), 20: ('Helder', helder), 23: ('GunaPorto', guna), 29: ('Paula', paula)}
if __name__ == '__main__':
    for i, (n, f) in PERS.items():
        f().save('/home/claude/kn/skins/kn_pele_%d.png' % i); print(i, n)

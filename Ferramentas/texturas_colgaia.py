# Texturas do mapa do COLÉGIO DE GAIA (v0.6): chão dos corredores, cacifos, portas das salas,
# quadros de avisos, bolas gigantes, ecrãs/cartazes da escola. -> Assets/ITM_Jogo/Favela/Texturas
# Escala usada nas texturas "de parede" (cacifos): 512 px = 4 m (as caixas g_caixa:tex repetem a cada 4 m).
# As que vão em "painel:<tex>" ocupam o painel inteiro (a imagem toda estica para o tamanho do painel).
import os, re, uuid, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../Assets/ITM_Jogo/Favela/Texturas')
rng = np.random.default_rng(33)

def fonte(t):
    for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'):
        if os.path.exists(f): return ImageFont.truetype(f, t)
    return ImageFont.load_default()

def guardar(nome, im):
    im.convert('RGB').save(os.path.join(D, nome + '.png'))
    meta = os.path.join(D, nome + '.png.meta')
    if not os.path.exists(meta):
        m = open(os.path.join(D, 'areia.png.meta')).read()
        open(meta, 'w').write(re.sub(r'guid: \w+', 'guid: ' + uuid.uuid4().hex, m, count=1))

def grao(im, forca=10):
    a = np.asarray(im).astype(float)
    a += rng.normal(0, forca, a.shape[:2])[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def centro(d, xy, txt, f, cor):
    b = d.textbbox((0, 0), txt, font=f)
    d.text((xy[0] - (b[2] - b[0]) / 2, xy[1] - (b[3] - b[1]) / 2 - b[1]), txt, font=f, fill=cor)

# ---------------------------------------------------------------- chão dos corredores (estrada interior)
# a estrada estica a textura: 1 vez na largura (~12 m) e 1 vez a cada 10 m -> 24 x 20 ladrilhos de 0,5 m
def piso():
    W = H = 512
    im = Image.new('RGB', (W, H), (205, 198, 182))
    d = ImageDraw.Draw(im)
    nx, nz = 24, 20
    for i in range(nx):
        for k in range(nz):
            x0, x1 = i * W / nx, (i + 1) * W / nx
            y0, y1 = k * H / nz, (k + 1) * H / nz
            # xadrez suave (bege / cinzento claro) com uma faixa verde-escola a cada 6 ladrilhos
            base = (212, 205, 188) if (i + k) % 2 == 0 else (190, 186, 176)
            if i in (2, 21): base = (64, 110, 88)
            v = rng.integers(-8, 8)
            d.rectangle([x0, y0, x1, y1], fill=tuple(int(c + v) for c in base))
    # juntas
    for i in range(nx + 1):
        x = i * W / nx; d.line([(x, 0), (x, H)], fill=(150, 145, 136), width=2)
    for k in range(nz + 1):
        y = k * H / nz; d.line([(0, y), (W, y)], fill=(150, 145, 136), width=2)
    # "granito" (pintas)
    a = np.asarray(im).astype(float)
    m = rng.random(a.shape[:2]) < 0.05
    a[m] *= rng.uniform(0.7, 1.15, m.sum())[:, None]
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    guardar('piso_escola', grao(im, 4))

# ---------------------------------------------------------------- cacifos (512 px = 4 m; os cacifos são os 2 m de baixo)
def cacifos():
    W = H = 512
    im = Image.new('RGB', (W, H), (226, 218, 196))      # parede creme por cima
    d = ImageDraw.Draw(im)
    d.rectangle([0, 230, W, 256], fill=(58, 104, 82))   # friso verde
    cores = [(47, 92, 168), (40, 82, 150)]
    f = fonte(13)
    for i in range(8):                                  # 8 colunas de 0,5 m
        for k in range(2):                              # 2 andares de 1 m (cada 128 px)
            x0 = i * 64; y0 = 256 + k * 128
            c = cores[(i + k) % 2]
            d.rectangle([x0, y0, x0 + 63, y0 + 127], fill=c)
            d.rectangle([x0, y0, x0 + 63, y0 + 127], outline=(25, 45, 80), width=3)
            for v in range(4):                          # ranhuras de ventilação
                yy = y0 + 12 + v * 7
                d.rectangle([x0 + 14, yy, x0 + 50, yy + 3], fill=(22, 40, 74))
            d.rectangle([x0 + 50, y0 + 58, x0 + 55, y0 + 78], fill=(200, 200, 205))   # puxador
            d.rectangle([x0 + 18, y0 + 92, x0 + 46, y0 + 106], fill=(235, 235, 225))  # etiqueta
            centro(d, (x0 + 32, y0 + 99), str(100 + i * 2 + k), f, (30, 30, 30))
    d.rectangle([0, 500, W, H], fill=(70, 70, 72))       # rodapé
    guardar('cacifos', grao(im, 5))

# ---------------------------------------------------------------- porta de sala (painel inteiro = porta com aro)
def porta(nome, numero, cor_porta):
    W, H = 256, 512
    im = Image.new('RGB', (W, H), (60, 104, 82))         # aro verde
    d = ImageDraw.Draw(im)
    d.rectangle([14, 14, W - 14, H], fill=cor_porta)
    # veios de madeira
    for x in range(16, W - 14, 6):
        t = int(rng.integers(-10, 10))
        d.line([(x, 16), (x + int(rng.integers(-3, 3)), H)], fill=tuple(max(0, c + t - 12) for c in cor_porta), width=2)
    d.rectangle([60, 60, 120, 230], fill=(160, 200, 220), outline=(40, 40, 40), width=4)   # vidro
    d.line([(60, 60), (120, 230)], fill=(200, 230, 240), width=2)
    d.rectangle([190, 270, 210, 300], fill=(210, 210, 215))   # maçaneta
    d.rectangle([150, 40, 236, 90], fill=(245, 245, 240), outline=(40, 40, 40), width=3)   # placa
    centro(d, (193, 65), numero, fonte(30), (20, 40, 90))
    guardar(nome, grao(im, 4))

# ---------------------------------------------------------------- quadro de avisos (cortiça com papéis)
def quadro():
    W, H = 512, 320
    im = Image.new('RGB', (W, H), (110, 70, 40))
    d = ImageDraw.Draw(im)
    a = np.zeros((H - 24, W - 24, 3))
    a[:] = (182, 132, 82)
    a += rng.normal(0, 18, a.shape[:2])[..., None]
    im.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (12, 12))
    textos = ['TORNEIO\nDE FUTSAL', 'VISITA DE\nESTUDO', 'CLUBE DE\nROBÓTICA', 'ITM KART\nCAMPEONATO', 'EXAMES\nNACIONAIS', 'ECO-\nESCOLAS', 'BAR:\nMENU', 'CNC\nOFICINA']
    cores = [(255, 255, 255), (255, 240, 140), (180, 225, 255), (255, 200, 210), (210, 255, 200)]
    f = fonte(12)
    for k in range(9):
        x = 28 + (k % 5) * 95 + int(rng.integers(-8, 8)); y = 26 + (k // 5) * 145 + int(rng.integers(-6, 14))
        w, h = int(rng.integers(70, 88)), int(rng.integers(95, 120))
        c = cores[k % len(cores)]
        pap = Image.new('RGBA', (w, h), c + (255,))
        dp = ImageDraw.Draw(pap)
        t = textos[k % len(textos)]
        if k == 3: dp.rectangle([0, 0, w, 18], fill=(255, 159, 28, 255))
        dp.multiline_text((6, 22), t, font=f, fill=(30, 30, 40), spacing=2)
        for l in range(4): dp.line([(6, 70 + l * 8), (w - 8, 70 + l * 8)], fill=(150, 150, 160), width=1)
        pap = pap.rotate(float(rng.uniform(-7, 7)), expand=True)
        im.paste(pap, (x, y), pap)
        d.ellipse([x + w // 2 - 5, y + 2, x + w // 2 + 5, y + 12], fill=(220, 30, 40))
    guardar('quadro_avisos', grao(im, 3))

# ---------------------------------------------------------------- quadro de giz / ecrã da sala, cartazes
def quadro_giz():
    W, H = 512, 256
    im = Image.new('RGB', (W, H), (90, 70, 50))
    d = ImageDraw.Draw(im)
    d.rectangle([10, 10, W - 10, H - 10], fill=(36, 72, 54))
    f = fonte(28); g = fonte(20)
    d.text((30, 26), 'Física: v = d / t', font=f, fill=(235, 235, 225))
    d.text((30, 70), 'kart: 30 m/s  ->  108 km/h', font=g, fill=(235, 235, 225))
    d.text((30, 104), 'E = ½ m v²', font=f, fill=(255, 230, 140))
    d.line([(300, 200), (480, 60)], fill=(235, 235, 225), width=3)
    d.line([(300, 200), (480, 200)], fill=(235, 235, 225), width=3)
    d.text((40, 180), 'TPC: pág. 67', font=g, fill=(200, 230, 255))
    guardar('quadro_giz', grao(im, 6))

def cartaz_escola():
    W, H = 384, 512
    im = Image.new('RGB', (W, H), (16, 36, 84))
    d = ImageDraw.Draw(im)
    for k in range(10): d.line([(0, 380 + k * 14), (W, 330 + k * 14)], fill=(255, 159, 28), width=5)
    centro(d, (W / 2, 70), 'COLÉGIO', fonte(52), (255, 255, 255))
    centro(d, (W / 2, 130), 'DE GAIA', fonte(52), (255, 210, 63))
    centro(d, (W / 2, 200), 'desde 1933', fonte(26), (190, 210, 255))
    centro(d, (W / 2, 270), 'ITM · ENSINO', fonte(28), (255, 255, 255))
    centro(d, (W / 2, 305), 'PROFISSIONAL', fonte(28), (255, 255, 255))
    guardar('cartaz_escola', grao(im, 3))

def placa_sala(nome, txt, fundo, letra=(255, 255, 255)):
    W, H = 512, 128
    im = Image.new('RGB', (W, H), fundo)
    d = ImageDraw.Draw(im)
    d.rectangle([6, 6, W - 6, H - 6], outline=letra, width=4)
    centro(d, (W / 2, H / 2), txt, fonte(52), letra)
    guardar(nome, im)

# ---------------------------------------------------------------- bolas gigantes (equiretangular para a esfera do Unity)
def bola_futebol():
    W, H = 1024, 512
    a = np.ones((H, W, 3)) * 245
    # pentágonos pretos: centros de um icosaedro truncado (12 vértices de um icosaedro)
    phi = (1 + 5 ** 0.5) / 2
    vs = []
    for s1 in (-1, 1):
        for s2 in (-1, 1):
            vs += [(0, s1, s2 * phi), (s1, s2 * phi, 0), (s2 * phi, 0, s1)]
    vs = np.array(vs, float); vs /= np.linalg.norm(vs, axis=1)[:, None]
    u = (np.arange(W) + 0.5) / W * 2 * np.pi; v = (np.arange(H) + 0.5) / H * np.pi
    U, V = np.meshgrid(u, v)
    P = np.stack([np.sin(V) * np.cos(U), np.cos(V), np.sin(V) * np.sin(U)], -1)
    dots = P @ vs.T
    best = dots.max(-1)
    a[best > 0.95] = (25, 25, 30)
    # costuras
    second = np.sort(dots, -1)[..., -2]
    a[(best - second < 0.012) & (best < 0.95)] = (150, 150, 155)
    im = Image.fromarray(a.astype(np.uint8))
    guardar('bola_futebol', grao(im, 3))

def bola_basquete():
    W, H = 1024, 512
    a = np.zeros((H, W, 3)); a[:] = (222, 110, 36)
    a += rng.normal(0, 9, (H, W))[..., None]
    u = (np.arange(W) + 0.5) / W * 2 * np.pi; v = (np.arange(H) + 0.5) / H * np.pi
    U, V = np.meshgrid(u, v)
    X, Y, Z = np.sin(V) * np.cos(U), np.cos(V), np.sin(V) * np.sin(U)
    linhas = (np.abs(Y) < 0.025) | (np.abs(X) < 0.025) | (np.abs(np.abs(Z) - 0.62 - 0.25 * Y * Y) < 0.025)
    a[linhas] = (25, 18, 14)
    guardar('bola_basquete', Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))

if __name__ == '__main__':
    piso(); cacifos(); quadro(); quadro_giz(); cartaz_escola(); bola_futebol(); bola_basquete()
    porta('porta_sala', 'D1.4', (150, 96, 54)); porta('porta_lab', 'LAB 3', (70, 90, 120))
    placa_sala('placa_biblioteca', 'BIBLIOTECA', (16, 36, 84))
    placa_sala('placa_refeitorio', 'REFEITÓRIO', (160, 40, 40))
    placa_sala('placa_capela', 'CAPELA', (240, 236, 220), (60, 50, 30))
    placa_sala('placa_piscina', 'PISCINA', (20, 110, 170))
    placa_sala('placa_ginasio', 'PAVILHÃO A', (230, 120, 20))
    placa_sala('placa_cnc', 'OFICINA CNC', (40, 40, 44), (255, 210, 63))
    placa_sala('placa_setor_a', 'SETOR A', (36, 84, 63))
    placa_sala('placa_setor_d', 'SETOR D', (36, 84, 63))
    placa_sala('placa_setor_c', 'SETOR C', (36, 84, 63))
    placa_sala('placa_internato', 'INTERNATO', (240, 236, 220), (60, 50, 30))
    placa_sala('placa_saida', 'SAÍDA  >>', (20, 150, 70))
    placa_sala('placa_pre', 'PRÉ-ESCOLAR', (255, 159, 28), (16, 36, 84))
    print('texturas do Colégio feitas')

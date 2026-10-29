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

# ---------------------------------------------------------------- outras bolas gigantes (obstáculos dos outros mapas)
def esfera_uv(W=1024, H=512):
    u = (np.arange(W) + 0.5) / W * 2 * np.pi; v = (np.arange(H) + 0.5) / H * np.pi
    U, V = np.meshgrid(u, v)
    return U, V, np.sin(V) * np.cos(U), np.cos(V), np.sin(V) * np.sin(U)

def ruido_bola(H, W, escala, semente):
    r = np.random.default_rng(semente)
    a = r.standard_normal((H // escala + 2, W // escala + 2))
    im = Image.fromarray(((a - a.min()) / (a.max() - a.min()) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
    return np.asarray(im).astype(float) / 255

def bolas_extra():
    U, V, X, Y, Z = esfera_uv()
    H, W = U.shape
    # praia: 6 gomos coloridos + tampas brancas
    cores = np.array([(230, 57, 70), (255, 255, 255), (255, 210, 63), (255, 255, 255), (47, 107, 234), (255, 255, 255)], float)
    a = cores[(U / (2 * np.pi) * 6).astype(int) % 6]
    a[np.abs(Y) > 0.93] = (255, 255, 255)
    guardar('bola_praia', Image.fromarray(a.astype(np.uint8)))
    # neve
    n = ruido_bola(H, W, 16, 1) * 0.6 + ruido_bola(H, W, 4, 2) * 0.4
    a = np.stack([228 + n * 27, 236 + n * 19, 246 + n * 9], -1)
    guardar('bola_neve', Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
    # lua (crateras)
    n = ruido_bola(H, W, 24, 3)
    a = np.stack([n * 70 + 120] * 3, -1)
    r = np.random.default_rng(4)
    for _ in range(40):
        c = r.standard_normal(3); c /= np.linalg.norm(c); rad = r.uniform(0.05, 0.22)
        d = X * c[0] + Y * c[1] + Z * c[2]
        m = d > math.cos(rad); a[m] *= 0.7
        borda = (d > math.cos(rad * 1.15)) & ~m; a[borda] *= 1.2
    guardar('bola_lua', Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
    # papel amarrotado (escritório)
    n = ruido_bola(H, W, 10, 5)
    a = np.stack([238 - n * 50] * 3, -1); a[..., 2] += 6
    for k in range(18):
        yy = int(k * H / 18); a[yy:yy + 2, :] = (150, 170, 220)
    guardar('bola_papel', Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
    # pedregulho (canyon, submerso)
    n = ruido_bola(H, W, 20, 6) * 0.7 + ruido_bola(H, W, 5, 7) * 0.3
    a = np.stack([110 + n * 80, 90 + n * 65, 70 + n * 50], -1)
    guardar('bola_rocha', Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
    # almôndega gigante (pizzaria)
    n = ruido_bola(H, W, 8, 8)
    a = np.stack([100 + n * 70, 50 + n * 35, 30 + n * 20], -1)
    a[n > 0.75] = (200, 40, 30)   # molho
    guardar('bola_almondega', Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))

# ---------------------------------------------------------------- fachada do colégio (como as fotos: verde-água, faixas brancas
# grossas em cada piso, janelas largas com caixilho branco). Um piso de 3,6 m por repetição (o tipo "predio" repete a cada 3,6 m).
def fachada_colegio():
    W = H = 512
    menta = np.array((168, 196, 180), float)
    a = np.zeros((H, W, 3)); a[:] = menta
    n = np.asarray(Image.fromarray((rng.random((64, 64)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(float) / 255
    a += (n[..., None] - 0.5) * 14
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    px = W / 3.6                                   # píxeis por metro
    # faixa branca da laje (em cima) e friso fino a meio da parede
    d.rectangle([0, 0, W, int(0.55 * px)], fill=(242, 242, 236))
    d.rectangle([0, int(0.55 * px), W, int(0.62 * px)], fill=(205, 205, 198))
    # janela larga (2,6 m x 1,7 m) com caixilho branco, vidro escuro e peitoril
    x0, x1 = int(0.5 * px), int(3.1 * px); y0, y1 = int(0.95 * px), int(2.65 * px)
    d.rectangle([x0 - 8, y0 - 8, x1 + 8, y1 + 8], fill=(238, 238, 232))
    d.rectangle([x0, y0, x1, y1], fill=(52, 66, 74))
    for k in range(1, 4):                          # caixilhos verticais
        x = x0 + (x1 - x0) * k // 4
        d.rectangle([x - 3, y0, x + 3, y1], fill=(238, 238, 232))
    d.rectangle([x0, y0 + int(0.45 * px) - 3, x1, y0 + int(0.45 * px) + 3], fill=(238, 238, 232))   # bandeira
    d.line([(x0 + 10, y1 - 8), (x0 + 60, y0 + 30)], fill=(110, 130, 140), width=3)                    # reflexo
    d.rectangle([x0 - 14, y1 + 8, x1 + 14, y1 + 20], fill=(250, 250, 246))                            # peitoril
    # estores (alguns meio fechados)
    if True:
        d.rectangle([x0, y0 + int(0.45 * px) + 4, x0 + (x1 - x0) // 2 - 4, y0 + int(0.9 * px)], fill=(226, 222, 206))
    # sujidade da chuva por baixo do peitoril
    a = np.asarray(im).astype(float)
    for x in range(x0, x1, 6):
        h = int(rng.integers(10, 50))
        a[y1 + 20:y1 + 20 + h, x:x + 3] *= 0.94
    guardar('fachada_escola', grao(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), 3))

# ---------------------------------------------------------------- calçadão de Copacabana (ondas paralelas à praia, em mosaico de
# pedrinhas pretas e brancas, como na foto). 512 px = 4 m; 2 ondas por repetição.
def calcadao_copacabana():
    N = 512
    y, x = np.mgrid[0:N, 0:N].astype(float)
    # cada pedrinha ~ 6 px (5 cm), com juntas
    cel = 6
    cx, cy = (x // cel), (y // cel)
    jit = np.random.default_rng(11).random((N // cel + 1, N // cel + 1))
    xm, ym = (cx + 0.5) * cel, (cy + 0.5) * cel        # a cor decide-se pelo centro da pedra (fica "aos quadradinhos")
    P = N / 2.0                                         # período das ondas (2 por textura)
    onda = (ym + 34 * np.sin(2 * np.pi * xm / N * 2)) % P
    preto = np.abs(onda - P / 2) < P * 0.2
    a = np.where(preto[..., None], np.array([38, 38, 40.0]), np.array([236, 232, 222.0]))
    a *= (0.88 + 0.2 * jit[cy.astype(int), cx.astype(int)])[..., None]
    junta = ((x % cel) < 1) | ((y % cel) < 1)
    a[junta] = a[junta] * 0.6 + np.array([90, 88, 84]) * 0.4
    guardar('calcada_copacabana', Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))

if __name__ == '__main__':
    calcadao_copacabana()
    fachada_colegio()
    bolas_extra()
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

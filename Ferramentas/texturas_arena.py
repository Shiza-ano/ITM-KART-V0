# Texturas da NEO QUÍMICA ARENA (v0.7) -> Assets/ITM_Jogo/Favela/Texturas (como as do Colégio).
# "Parede" (g_caixa:tex): 512 px = 4 m. "painel:<tex>": a imagem estica para o painel inteiro.
# Sem emblemas de clubes nem marcas: só as cores (preto e branco), letras e desenhos nossos.
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from texturas_colgaia import guardar, grao, fonte, centro, rng

def piso_estadio():
    # betão polido cinzento com juntas e faixas amarelas de segurança (corredores e túnel)
    W = H = 512
    im = Image.new('RGB', (W, H), (150, 152, 156))
    im = grao(im, 9)
    d = ImageDraw.Draw(im)
    for k in range(1, 4):
        d.line([(0, k * H // 4), (W, k * H // 4)], fill=(118, 120, 124), width=3)
    d.line([(W // 2, 0), (W // 2, H)], fill=(118, 120, 124), width=3)
    for x in (18, W - 30):
        d.rectangle([x, 0, x + 12, H], fill=(236, 196, 40))
    guardar('piso_estadio', im.filter(ImageFilter.GaussianBlur(0.6)))

def relva_estadio():
    # relvado do campo com as faixas cortadas (escuro / claro), visto ao longo da pista
    W = H = 512
    a = np.zeros((H, W, 3), float)
    for y in range(H):
        claro = (y // 64) % 2 == 0
        a[y] = (64, 140, 52) if claro else (48, 118, 42)
    a += rng.normal(0, 7, (H, W))[..., None]
    guardar('relva_estadio', Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))

def bancada():
    # cadeiras cinzentas em filas (vistas de frente): 512 px = 4 m de largura, uma fila por degrau
    W = H = 512
    im = Image.new('RGB', (W, H), (62, 64, 70))
    d = ImageDraw.Draw(im)
    for fila in range(4):
        y0 = fila * 128
        d.rectangle([0, y0 + 96, W, y0 + 128], fill=(92, 94, 100))          # espelho do degrau (betão)
        for k in range(10):
            x0 = k * 51 + 4
            cor = (210, 212, 216) if (k + fila) % 7 else (24, 24, 26)        # algumas cadeiras pretas
            d.rounded_rectangle([x0, y0 + 30, x0 + 42, y0 + 92], 8, fill=cor)
            d.rectangle([x0 + 4, y0 + 78, x0 + 38, y0 + 92], fill=tuple(int(c * 0.8) for c in cor))
    guardar('bancada', grao(im, 6))

def mosaico_orgulho():
    # mosaico da bancada norte: adeptos de preto com letras brancas
    W, H = 2048, 512
    a = np.zeros((H, W, 3), float)
    a[...] = (22, 22, 24)
    # "adeptos": pontinhos
    n = 60000
    xs = rng.integers(0, W, n); ys = rng.integers(0, H, n)
    tons = rng.choice([20, 30, 40, 200], n, p=[0.4, 0.3, 0.2, 0.1])
    a[ys, xs] = tons[:, None]
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    centro(d, (W // 2, H // 2 - 70), 'TU ÉS', fonte(170), (244, 244, 240))
    centro(d, (W // 2, H // 2 + 110), 'ORGULHO', fonte(210), (244, 244, 240))
    guardar('mosaico_orgulho', im)

def placas_led():
    W, H = 2048, 128
    im = Image.new('RGB', (W, H), (8, 8, 12))
    d = ImageDraw.Draw(im)
    textos = ['ITM KART', 'COLÉGIO DE GAIA', 'ARENA', 'ITM', 'BOA SORTE, PILOTOS!']
    x = 20; k = 0
    while x < W:
        t = textos[k % len(textos)]; k += 1
        f = fonte(72)
        b = d.textbbox((0, 0), t, font=f)
        cor = [(255, 255, 255), (255, 210, 63), (64, 200, 255)][k % 3]
        d.text((x, 22), t, font=f, fill=cor)
        x += (b[2] - b[0]) + 90
        d.rectangle([x - 50, 30, x - 40, 98], fill=(60, 60, 70))
    guardar('placas_led', im)

def telao():
    W, H = 1024, 512
    im = Image.new('RGB', (W, H), (6, 8, 14))
    d = ImageDraw.Draw(im)
    d.rectangle([20, 20, W - 20, H - 20], outline=(70, 80, 110), width=6)
    centro(d, (W // 2, 90), 'ITM KART · CAMPEONATO', fonte(54), (255, 210, 63))
    centro(d, (W // 2 - 260, 260), 'CASA', fonte(70), (240, 240, 240))
    centro(d, (W // 2 + 260, 260), 'VISITA', fonte(70), (240, 240, 240))
    centro(d, (W // 2, 260), '3 x 1', fonte(140), (255, 255, 255))
    centro(d, (W // 2, 420), "VOLTA 1/3   ·   90'+4", fonte(48), (64, 200, 255))
    guardar('telao', im)

def cacifos_vestiario():
    # cacifos de madeira abertos com camisolas às riscas pretas e brancas penduradas (parede: 4 m)
    W = H = 512
    im = Image.new('RGB', (W, H), (40, 30, 24))
    d = ImageDraw.Draw(im)
    for k in range(4):
        x0 = k * 128
        d.rectangle([x0 + 4, 40, x0 + 124, 470], fill=(150, 104, 62))
        d.rectangle([x0 + 12, 48, x0 + 116, 460], fill=(48, 36, 28))
        # camisola
        cx = x0 + 64
        d.polygon([(cx - 40, 150), (cx - 22, 120), (cx + 22, 120), (cx + 40, 150), (cx + 30, 170), (cx + 26, 300), (cx - 26, 300), (cx - 30, 170)], fill=(240, 240, 240))
        for r in range(-24, 25, 12):
            d.rectangle([cx + r - 3, 124, cx + r + 3, 298], fill=(20, 20, 22))
        centro(d, (cx, 215), str(k * 3 + 7), fonte(34), (200, 30, 40))
        d.rectangle([x0 + 18, 330, x0 + 110, 344], fill=(80, 60, 44))     # prateleira
        d.ellipse([cx - 16, 380, cx + 16, 440], fill=(240, 240, 240))       # chuteiras / bola
        d.text((x0 + 30, 58), 'Nº', font=fonte(22), fill=(230, 210, 170))
    d.rectangle([0, 470, W, H], fill=(60, 46, 36))                          # banco corrido
    guardar('cacifos_vestiario', grao(im, 5))

def azulejo_balneario():
    W = H = 512
    im = Image.new('RGB', (W, H), (236, 238, 240))
    d = ImageDraw.Draw(im)
    for k in range(0, W, 32):
        d.line([(k, 0), (k, H)], fill=(196, 200, 206), width=2)
        d.line([(0, k), (W, k)], fill=(196, 200, 206), width=2)
    d.rectangle([0, 300, W, 330], fill=(24, 24, 26))                        # faixa preta
    guardar('azulejo_balneario', grao(im, 3))

def tunel_jogadores():
    # parede do túnel: riscas pretas e brancas na diagonal e letras (lado a lado com a pista)
    W, H = 1024, 512
    im = Image.new('RGB', (W, H), (20, 20, 22))
    d = ImageDraw.Draw(im)
    for k in range(-20, 40):
        x = k * 60
        d.polygon([(x, H), (x + 30, H), (x + 30 + H * 0.5, 0), (x + H * 0.5, 0)], fill=(236, 236, 232))
    d.rectangle([0, 170, W, 340], fill=(14, 14, 16))
    centro(d, (W // 2, 255), 'AQUI SE JOGA COM O CORAÇÃO', fonte(58), (244, 244, 240))
    guardar('tunel_jogadores', im)

def placa(nome, txt, sub, fundo, letra=(255, 255, 255), W=1024, H=256):
    im = Image.new('RGB', (W, H), fundo)
    d = ImageDraw.Draw(im)
    d.rectangle([10, 10, W - 10, H - 10], outline=letra, width=6)
    centro(d, (W // 2, H // 2 - (28 if sub else 0)), txt, fonte(96 if len(txt) < 14 else 72), letra)
    if sub: centro(d, (W // 2, H // 2 + 66), sub, fonte(40), letra)
    guardar(nome, im)

def montra_loja():
    W, H = 1024, 512
    im = Image.new('RGB', (W, H), (30, 30, 34))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 110], fill=(14, 14, 16))
    centro(d, (W // 2, 56), 'LOJA OFICIAL', fonte(70), (244, 244, 240))
    for k in range(5):
        cx = 110 + k * 200
        d.polygon([(cx - 60, 200), (cx - 34, 160), (cx + 34, 160), (cx + 60, 200), (cx + 44, 220), (cx + 40, 400), (cx - 40, 400), (cx - 44, 220)],
                  fill=(244, 244, 240) if k % 2 == 0 else (20, 20, 22))
        if k % 2 == 0:
            for r in range(-36, 37, 18): d.rectangle([cx + r - 4, 164, cx + r + 4, 398], fill=(20, 20, 22))
        centro(d, (cx, 440), '€ 89', fonte(30), (255, 210, 63))
    guardar('montra_loja', im)

def museu():
    W, H = 1024, 512
    im = Image.new('RGB', (W, H), (16, 16, 18))
    d = ImageDraw.Draw(im)
    for k in range(6):
        x0 = 30 + k * 165
        d.rectangle([x0, 140, x0 + 140, 330], fill=(60 + k * 10, 60 + k * 10, 64 + k * 10))
        d.rectangle([x0 + 10, 150, x0 + 130, 320], fill=(200 - k * 12, 200 - k * 12, 196 - k * 12))
    centro(d, (W // 2, 70), 'MUSEU DO TORCEDOR', fonte(64), (244, 244, 240))
    centro(d, (W // 2, 420), 'desde 1910 · histórias dos adeptos', fonte(36), (255, 210, 63))
    guardar('museu_torcedor', im)

if __name__ == '__main__':
    piso_estadio(); relva_estadio(); bancada(); mosaico_orgulho(); placas_led(); telao()
    cacifos_vestiario(); azulejo_balneario(); tunel_jogadores(); montra_loja(); museu()
    placa('placa_vestiario', 'VESTIÁRIO', 'equipa da casa', (20, 20, 22))
    placa('placa_aquecimento', 'AQUECIMENTO', 'relvado sintético', (20, 20, 22))
    placa('placa_lanchonete', 'LANCHONETE', 'cachorro-quente · pastel · refrigerante', (196, 30, 36))
    placa('placa_wc', 'WC', 'casas de banho', (30, 80, 160))
    placa('placa_setor_sul', 'SETOR SUL', 'portões 13 · 14 · 15', (20, 20, 22))
    placa('placa_setor_leste', 'SETOR LESTE', 'portões 6 · 7 · 8', (20, 20, 22))
    placa('placa_setor_norte', 'SETOR NORTE', 'portões 1 · 2', (20, 20, 22))
    placa('placa_acesso_campo', 'ACESSO AO CAMPO', 'só jogadores e equipas', (236, 236, 232), (20, 20, 22))
    placa('placa_sala_imprensa', 'SALA DE IMPRENSA', 'conferências', (20, 20, 22))
    print('texturas da Arena: ok')

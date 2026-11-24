# V2.1g · ARTE DOS 6 BIOMAS DO MODO HISTÓRIA (como os episódios do Angry Birds Go: cada bioma tem uma imagem própria
# desenhada e um SÍMBOLO único, em vez de uma foto qualquer de um mapa). Cartoon plano com contorno azul-escuro.
# Gera Assets/ITM_Jogo/Resources/ITM_UI/Biomas/<id>.png (500x1040, para os cartões) e s_<id>.png (256x256, símbolo).
# Uso: python3 Ferramentas/biomas_arte.py [--prev /tmp/x.png]
import os, sys, math, random, subprocess

AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(AQUI, '..', 'Assets', 'ITM_Jogo', 'Resources', 'ITM_UI', 'Biomas')
O = '#12164A'


def st(fill, w=7):
    return 'fill="%s" stroke="%s" stroke-width="%s" stroke-linejoin="round" stroke-linecap="round"' % (fill, O, w)


def ceu(id_, cores):
    pts = ''.join('<stop offset="%s" stop-color="%s"/>' % (k / (len(cores) - 1), c) for k, c in enumerate(cores))
    return '<defs><linearGradient id="%s" x1="0" y1="0" x2="0" y2="1">%s</linearGradient></defs><rect width="500" height="1040" fill="url(#%s)"/>' % (id_, pts, id_)


def estrela_pts(cx, cy, r, ri, n=5, rot=-90):
    return ' '.join('%.1f,%.1f' % (cx + math.cos(math.radians(rot + k * 180.0 / n)) * (r if k % 2 == 0 else ri),
                                   cy + math.sin(math.radians(rot + k * 180.0 / n)) * (r if k % 2 == 0 else ri)) for k in range(n * 2))


def nuvem(x, y, e, cor='#ffffff'):
    return ''.join('<circle cx="%s" cy="%s" r="%s" %s/>' % (x + dx * e, y + dy * e, r * e, st(cor, 5)) for dx, dy, r in ((-30, 6, 22), (0, -8, 30), (32, 4, 24))) + \
        ''.join('<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (x + dx * e, y + dy * e, (r - 3) * e, cor) for dx, dy, r in ((-30, 6, 22), (0, -8, 30), (32, 4, 24)))


def casa(x, y, w, h, cor, telhado='#d8552c'):
    s = '<rect x="%s" y="%s" width="%s" height="%s" %s/>' % (x, y, w, h, st(cor, 5))
    s += '<polygon points="%s,%s %s,%s %s,%s" %s/>' % (x - 4, y, x + w / 2, y - w * 0.45, x + w + 4, y, st(telhado, 5))
    for r in range(int(h // 34)):
        for c in range(max(1, int(w // 26))):
            s += '<rect x="%s" y="%s" width="12" height="16" rx="2" fill="%s"/>' % (x + 8 + c * 24, y + 10 + r * 34, '#2a3a6a' if (r + c) % 3 else '#ffe48a')
    return s


ARTE = {}
# 1. PORTO: pôr do sol, Ponte Luís I em arco sobre o Douro, casas coloridas da Ribeira e um barco rabelo
s = ceu('cp', ['#ffb347', '#ff7a59', '#c94b7a'])
s += '<circle cx="250" cy="330" r="90" fill="#ffe08a"/>' + nuvem(110, 200, 1.1) + nuvem(390, 150, 0.9)
s += '<path d="M0 520 Q250 300 500 520" fill="none" stroke="%s" stroke-width="30"/><path d="M0 520 Q250 300 500 520" fill="none" stroke="#5a6e8a" stroke-width="18"/>' % O
for k in range(9):
    x = 30 + k * 55; y = 520 - (1 - ((x - 250) / 250.0) ** 2) * 220 * 0.98
    s += '<line x1="%s" y1="%s" x2="%s" y2="430" stroke="%s" stroke-width="6"/>' % (x, max(y, 300), x, O)
s += '<rect x="-10" y="420" width="520" height="22" %s/>' % st('#5a6e8a', 6)
cores = ['#ffcf3f', '#ff6a5c', '#4fb3ff', '#7ed36a', '#ff9ad5', '#ffa64d', '#b28bff']
x = -10
for k in range(8):
    w = 58 + (k % 3) * 10; h = 170 + (k * 37) % 90
    s += casa(x, 760 - h, w, h, cores[k % len(cores)]); x += w + 2
s += '<rect x="0" y="740" width="500" height="300" %s/>' % st('#2b6fd8', 0)
for k in range(6): s += '<path d="M%s %s q20 -10 40 0" fill="none" stroke="#8fd0ff" stroke-width="6" stroke-linecap="round"/>' % (40 + (k * 83) % 420, 790 + k * 34)
s += '<path d="M120 860 Q250 900 380 860 L360 900 Q250 925 140 900z" %s/>' % st('#8a4a24')
s += '<rect x="235" y="760" width="8" height="100" fill="%s"/><path d="M243 770 h70 v70 h-70z" %s/><path d="M260 770 v70 M278 770 v70 M296 770 v70" stroke="#ff6a5c" stroke-width="10"/>' % (O, st('#f2e6c8', 5))
for x in (180, 300): s += '<ellipse cx="%s" cy="858" rx="22" ry="16" %s/>' % (x, st('#7a4a26', 5))
ARTE['porto'] = s

# 2. ATLÂNTICO NORTE: aurora boreal, montanhas com neve, o vulcão dos Açores a fumegar, uma baleia e um pinheiro
s = ceu('ca', ['#0d1b4a', '#1e4a7a', '#3aa0a8'])
for k, c in enumerate(('#5affc8', '#7ae0ff', '#b28bff')):
    s += '<path d="M-20 %s C120 %s 300 %s 520 %s" fill="none" stroke="%s" stroke-width="%s" opacity=".55" stroke-linecap="round"/>' % (220 + k * 40, 120 + k * 60, 330 - k * 30, 200 + k * 50, c, 34 - k * 8)
random.seed(4)
for k in range(30): s += '<circle cx="%s" cy="%s" r="%s" fill="#fff"/>' % (random.randint(0, 500), random.randint(60, 400), random.choice((2, 3, 4)))
s += '<polygon points="-20,700 120,380 260,700" %s/><polygon points="120,380 160,470 130,450 100,480 82,466" fill="#fff"/>' % st('#6a8ab0')
s += '<polygon points="180,720 380,420 560,720" %s/><polygon points="380,420 430,500 400,485 365,510 340,480" fill="#fff"/>' % st('#4a6a90')
s += '<polygon points="230,760 320,560 380,560 470,760" %s/><ellipse cx="350" cy="562" rx="32" ry="10" fill="#ff7a1f" stroke="%s" stroke-width="5"/>' % (st('#5a4a40'), O)
for k in range(4): s += '<circle cx="%s" cy="%s" r="%s" %s/>' % (345 + k * 10, 520 - k * 50, 22 + k * 8, st('#c9d0dc', 5))
s += '<rect x="0" y="740" width="500" height="300" fill="#1f6fb0"/>'
s += '<path d="M330 830 q10 -60 -20 -90 q30 10 50 40 q20 -30 50 -40 q-30 30 -20 90z" %s/>' % st('#2a4a7a')
s += '<polygon points="90,840 130,740 170,840" %s/><polygon points="100,800 130,700 160,800" %s/><rect x="122" y="840" width="16" height="22" %s/>' % (st('#2f8a5a'), st('#3aa06a'), st('#7a4a26', 5))
s += '<polygon points="%s" %s/>' % (estrela_pts(130, 696, 16, 7), st('#ffd21f', 4))
for k in range(5): s += '<path d="M%s %s q20 -10 40 0" fill="none" stroke="#8fe8ff" stroke-width="6" stroke-linecap="round"/>' % (30 + (k * 97) % 420, 900 + k * 22)
ARTE['atlantico'] = s

# 3. BRASIL: céu tropical, o Pão de Açúcar com o bondinho, o morro com o Cristo de braços abertos, praia e coqueiros
s = ceu('cb', ['#3ac8ff', '#8fe0ff', '#fff2b0'])
s += '<circle cx="390" cy="200" r="70" fill="#ffd21f" stroke="%s" stroke-width="7"/>' % O + nuvem(120, 170, 1.0)
s += '<path d="M-20 720 Q60 420 150 420 Q230 420 250 720z" %s/>' % st('#3a9a4a')
s += '<rect x="90" y="330" width="16" height="80" %s/><rect x="58" y="350" width="80" height="14" rx="4" %s/>' % (st('#f4f4f2', 5), st('#f4f4f2', 5))
s += '<circle cx="98" cy="320" r="11" %s/>' % st('#f4f4f2', 5)
s += '<path d="M200 720 Q260 480 340 360 Q420 470 480 720z" %s/>' % st('#2f7a3a')
s += '<line x1="100" y1="420" x2="340" y2="372" stroke="%s" stroke-width="4"/><rect x="214" y="392" width="26" height="20" rx="4" %s/>' % (O, st('#ff4f4f', 4))
s += '<rect x="0" y="700" width="500" height="120" fill="#2b9bff"/><path d="M0 800 Q250 760 500 800 V1040 H0z" %s/>' % st('#ffe08a', 0)
for (x, h, sx) in ((70, 260, 1), (430, 230, -1)):
    s += '<path d="M%s 960 q%s -%s %s -%s" fill="none" stroke="%s" stroke-width="22" stroke-linecap="round"/><path d="M%s 960 q%s -%s %s -%s" fill="none" stroke="#a8743a" stroke-width="12" stroke-linecap="round"/>' % (x, sx * 20, h / 2, sx * 30, h, O, x, sx * 20, h / 2, sx * 30, h)
    tx, ty = x + sx * 30, 960 - h
    for a in (-160, -120, -60, -20, 200):
        r = math.radians(a)
        s += '<path d="M%s %s q%s %s %s %s" fill="none" stroke="%s" stroke-width="20" stroke-linecap="round"/><path d="M%s %s q%s %s %s %s" fill="none" stroke="#3ac24a" stroke-width="11" stroke-linecap="round"/>' % (
            tx, ty, math.cos(r) * 40, math.sin(r) * 40 - 30, math.cos(r) * 80, math.sin(r) * 80 + 10, O, tx, ty, math.cos(r) * 40, math.sin(r) * 40 - 30, math.cos(r) * 80, math.sin(r) * 80 + 10)
s += '<circle cx="250" cy="880" r="30" %s/><path d="M222 870 Q250 850 278 870 M226 895 Q250 912 274 895" fill="none" stroke="#ff4f4f" stroke-width="8"/>' % st('#fff')
ARTE['brasil'] = s

# 4. FAROESTE: sol enorme, mesas de pedra vermelha, catos, um crânio de boi e o rasto de um dinossauro
s = ceu('cf', ['#ff8a3a', '#ffb347', '#ffe08a'])
s += '<circle cx="250" cy="420" r="150" fill="#fff0a0" stroke="%s" stroke-width="7"/>' % O
for k in range(3): s += '<rect x="0" y="%s" width="500" height="10" fill="#ff8a3a" opacity=".6"/>' % (400 + k * 40)
s += '<path d="M-20 640 V470 H90 L110 500 V640z" %s/><path d="M330 650 V430 H470 V470 H520 V650z" %s/>' % (st('#c8552c'), st('#b8452a'))
s += '<path d="M-10 500 h100 M340 470 h130" stroke="#e8743a" stroke-width="10"/>'
s += '<path d="M0 620 Q250 580 500 620 V1040 H0z" %s/>' % st('#f0b04a', 0)
s += '<path d="M0 700 Q250 660 500 700 V1040 H0z" fill="#e8a040"/>'
def cato(x, y, h):
    return ('<rect x="%s" y="%s" width="34" height="%s" rx="17" %s/>' % (x, y - h, h, st('#3aa04a')) +
            '<path d="M%s %s h-26 v-50" fill="none" stroke="%s" stroke-width="30" stroke-linecap="round"/><path d="M%s %s h-26 v-50" fill="none" stroke="#3aa04a" stroke-width="17" stroke-linecap="round"/>' % (x + 4, y - h * 0.45, O, x + 4, y - h * 0.45) +
            '<path d="M%s %s h26 v-40" fill="none" stroke="%s" stroke-width="30" stroke-linecap="round"/><path d="M%s %s h26 v-40" fill="none" stroke="#3aa04a" stroke-width="17" stroke-linecap="round"/>' % (x + 30, y - h * 0.62, O, x + 30, y - h * 0.62))
s += cato(80, 860, 220) + cato(380, 800, 160)
s += '<path d="M210 840 q40 -30 80 0 l-10 30 q-30 14 -60 0z" %s/><circle cx="235" cy="848" r="7" fill="%s"/><circle cx="265" cy="848" r="7" fill="%s"/>' % (st('#f4efe0'), O, O)
s += '<path d="M210 836 q-30 -10 -40 -34 M290 836 q30 -10 40 -34" fill="none" stroke="%s" stroke-width="14" stroke-linecap="round"/><path d="M210 836 q-30 -10 -40 -34 M290 836 q30 -10 40 -34" fill="none" stroke="#f4efe0" stroke-width="7" stroke-linecap="round"/>' % (O, )
for k in range(3): s += '<path d="M%s %s l10 -16 l6 14 l8 -14 l2 18z" fill="#b8742a"/>' % (150 + k * 70, 950 - k * 30)
ARTE['faroeste'] = s

# 5. RIVIERA DO FUTURO: noite de néon, arranha-céus futuristas, um carro voador, o porto com um iate e o mar
s = ceu('cr', ['#1a0a3a', '#4a1a7a', '#ff4fa0'])
random.seed(9)
for k in range(24): s += '<circle cx="%s" cy="%s" r="%s" fill="#fff"/>' % (random.randint(0, 500), random.randint(40, 380), random.choice((2, 3)))
s += '<circle cx="380" cy="190" r="56" fill="#ffd0f0" stroke="%s" stroke-width="6"/><ellipse cx="380" cy="190" rx="96" ry="18" fill="none" stroke="#7affff" stroke-width="8"/>' % O
for (x, w, h, c) in ((10, 70, 380, '#3a2a8a'), (90, 60, 470, '#5a3aa8'), (160, 90, 330, '#2a1a6a'), (260, 64, 520, '#4a2a9a'), (330, 80, 400, '#3a2a8a'), (420, 70, 300, '#5a3aa8')):
    s += '<rect x="%s" y="%s" width="%s" height="%s" rx="10" %s/>' % (x, 760 - h, w, h, st(c, 6))
    for r in range(int(h // 40)):
        s += '<rect x="%s" y="%s" width="%s" height="8" rx="4" fill="%s"/>' % (x + 10, 780 - h + r * 40, w - 20, ('#7affff', '#ff7ad0', '#ffe14a')[(r + x) % 3])
    s += '<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#7affff" stroke-width="4"/>' % (x + w / 2, 760 - h, x + w / 2, 730 - h)
s += '<path d="M120 300 q40 -26 90 0 l-10 14 h-70z" %s/><ellipse cx="165" cy="292" rx="22" ry="10" fill="#7affff"/><path d="M130 318 h60" stroke="#ff4fa0" stroke-width="8" stroke-linecap="round"/>' % st('#eef2f6', 6)
s += '<rect x="0" y="740" width="500" height="300" fill="#2a1a6a"/>'
for k in range(6): s += '<path d="M%s %s h60" stroke="%s" stroke-width="6" stroke-linecap="round" opacity=".8"/>' % ((k * 91) % 440, 800 + k * 30, ('#ff7ad0', '#7affff')[k % 2])
s += '<path d="M150 880 h220 l-30 36 h-170z" %s/><path d="M200 880 v-30 h100 l20 30z" %s/><rect x="214" y="858" width="20" height="12" rx="3" fill="#7affff"/><rect x="246" y="858" width="20" height="12" rx="3" fill="#7affff"/>' % (st('#f4f6f8'), st('#d8dde5', 6))
ARTE['riviera'] = s

# 6. REINO DO ESPECTRO: noite roxa, lua cheia, o castelo assombrado no monte, fantasmas, morcegos e abóboras
s = ceu('ce', ['#0a0620', '#2a0a4a', '#6a1a8a'])
s += '<circle cx="320" cy="260" r="120" fill="#f4f0d0" stroke="%s" stroke-width="7"/><circle cx="280" cy="230" r="18" fill="#e0dab0"/><circle cx="350" cy="300" r="26" fill="#e0dab0"/>' % O
s += '<path d="M-20 760 Q200 520 520 700 V800 H-20z" %s/>' % st('#1a0a2a')
s += '<rect x="170" y="420" width="160" height="200" %s/>' % st('#3a2a4a')
for (x, h) in ((150, 260), (300, 300), (225, 340)):
    s += '<rect x="%s" y="%s" width="50" height="%s" %s/><polygon points="%s,%s %s,%s %s,%s" %s/>' % (x, 640 - h, h, st('#4a3a5a'), x - 8, 640 - h, x + 25, 640 - h - 70, x + 58, 640 - h, st('#6a2aa8'))
    s += '<rect x="%s" y="%s" width="16" height="22" rx="8" fill="#ffd21f"/>' % (x + 17, 680 - h)
s += '<path d="M220 620 v-50 a30 30 0 0 1 60 0 v50z" fill="#ffd21f" stroke="%s" stroke-width="6"/>' % O
def fantasma(x, y, e):
    return ('<path d="M%s %s v-%s a%s %s 0 0 1 %s 0 v%s l-%s -%s l-%s %s l-%s -%s z" %s/>' % (x, y, 50 * e, 30 * e, 30 * e, 60 * e, 50 * e, 15 * e, 12 * e, 15 * e, 12 * e, 15 * e, 12 * e, st('#f4f6ff', 6)) +
            '<circle cx="%s" cy="%s" r="%s" fill="%s"/><circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (x + 20 * e, y - 50 * e, 6 * e, O, x + 40 * e, y - 50 * e, 6 * e, O))
s += fantasma(60, 520, 1.2) + fantasma(400, 470, 0.9)
for (x, y) in ((110, 170), (180, 240), (440, 380)):
    s += '<path d="M%s %s q-14 -18 -34 -6 q10 4 8 14 q14 -10 26 -8 q12 -2 26 8 q-2 -10 8 -14 q-20 -12 -34 6z" fill="%s"/>' % (x, y, O)
s += '<rect x="0" y="780" width="500" height="260" fill="#1a0a2a"/>'
for (x, y, r) in ((110, 880, 44), (380, 900, 38)):
    s += ''.join('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" %s/>' % (x + dx, y, r * 0.55, r * 0.9, st('#ff7a1a', 5)) for dx in (-r * 0.5, r * 0.5, 0))
    s += '<polygon points="%s,%s %s,%s %s,%s" fill="#ffd21f"/><polygon points="%s,%s %s,%s %s,%s" fill="#ffd21f"/>' % (x - 20, y - 6, x - 8, y - 22, x - 2, y - 6, x + 2, y - 6, x + 8, y - 22, x + 20, y - 6)
    s += '<path d="M%s %s q%s 16 %s 0" fill="#ffd21f" stroke="%s" stroke-width="3"/><rect x="%s" y="%s" width="8" height="16" %s/>' % (x - 22, y + 10, 22, 44, O, x - 4, y - r * 0.9 - 12, st('#3aa04a', 4))
ARTE['espectro'] = s

# ------------------------------------------------------------------ símbolos (256x256): um emblema redondo por bioma
def emblema(cor, dentro):
    return ('<circle cx="128" cy="128" r="112" %s/><circle cx="128" cy="128" r="92" fill="none" stroke="#fff" stroke-width="6" opacity=".5"/>' % st(cor, 12) + dentro)
SIMB = {
    'porto': emblema('#2f6bea', '<path d="M40 170 Q128 50 216 170" fill="none" stroke="%s" stroke-width="22"/><path d="M40 170 Q128 50 216 170" fill="none" stroke="#ffd21f" stroke-width="10"/><rect x="34" y="104" width="188" height="16" %s/><path d="M70 196 Q128 214 186 196 l-12 18 h-92z" %s/>' % (O, st('#ffd21f', 6), st('#f2e6c8', 6))),
    'atlantico': emblema('#2fa8a0', ''.join('<line x1="128" y1="128" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="22" stroke-linecap="round"/><line x1="128" y1="128" x2="%.1f" y2="%.1f" stroke="#fff" stroke-width="10" stroke-linecap="round"/>' % (128 + math.cos(a) * 72, 128 + math.sin(a) * 72, O, 128 + math.cos(a) * 72, 128 + math.sin(a) * 72) for a in [k * math.pi / 3 for k in range(6)]) + '<circle cx="128" cy="128" r="16" %s/>' % st('#8fe8ff', 6)),
    'brasil': emblema('#2f9e4a', '<polygon points="128,50 214,128 128,206 42,128" %s/><circle cx="128" cy="128" r="44" %s/><path d="M86 120 Q128 100 170 130" fill="none" stroke="#fff" stroke-width="9"/>' % (st('#ffd21f', 8), st('#2b4fd8', 7))),
    'faroeste': emblema('#e8742a', '<polygon points="%s" %s/><circle cx="128" cy="128" r="22" %s/>' % (estrela_pts(128, 132, 84, 40, 6), st('#ffd21f', 8), st('#e8a040', 6))),
    'riviera': emblema('#ff4fa0', '<circle cx="128" cy="128" r="46" %s/><ellipse cx="128" cy="128" rx="92" ry="26" transform="rotate(-20 128 128)" fill="none" stroke="%s" stroke-width="20"/><ellipse cx="128" cy="128" rx="92" ry="26" transform="rotate(-20 128 128)" fill="none" stroke="#7affff" stroke-width="9"/>' % (st('#ffd0f0', 7), O)),
    'espectro': emblema('#b040ff', '<path d="M78 196 v-74 a50 50 0 0 1 100 0 v74 l-17 -14 l-17 14 l-16 -14 l-17 14 l-16 -14z" %s/><circle cx="110" cy="122" r="10" fill="%s"/><circle cx="146" cy="122" r="10" fill="%s"/><ellipse cx="128" cy="154" rx="10" ry="12" fill="%s"/>' % (st('#f4f6ff', 8), O, O, O)),
}


def gravar(nome, svg, w, h):
    f = '/tmp/biomas_svg_%s.svg' % nome; open(f, 'w').write(svg)
    subprocess.run(['rsvg-convert', '-w', str(w), '-h', str(h), f, '-o', os.path.join(SAIDA, nome + '.png')], check=True)


if __name__ == '__main__':
    os.makedirs(SAIDA, exist_ok=True)
    for k, corpo in ARTE.items():
        gravar(k, '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 1040" width="500" height="1040">%s</svg>' % corpo, 500, 1040)
    for k, corpo in SIMB.items():
        gravar('s_' + k, '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256">%s</svg>' % corpo, 256, 256)
    if '--prev' in sys.argv:
        from PIL import Image
        ks = list(ARTE)
        o = Image.new('RGBA', (6 * 260, 560), (20, 24, 70, 255))
        for i, k in enumerate(ks):
            o.alpha_composite(Image.open(os.path.join(SAIDA, k + '.png')).convert('RGBA').resize((250, 520)), (i * 260 + 5, 30))
            o.alpha_composite(Image.open(os.path.join(SAIDA, 's_' + k + '.png')).convert('RGBA').resize((90, 90)), (i * 260 + 85, 0))
        o.save(sys.argv[sys.argv.index('--prev') + 1])
    print('biomas:', len(ARTE))

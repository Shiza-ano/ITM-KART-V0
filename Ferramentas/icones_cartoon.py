# V2.1f · ÍCONES DOS POWER-UPS EM ESTILO CARTOON (os 3D antigos pareciam "imagens do Google", disse o tester).
# Desenho plano: contorno grosso azul-escuro (#12164A, o mesmo dos botões do jogo), cores chapadas, um brilho e uma
# sombra por baixo. Gera SVG e converte com o rsvg-convert para Assets/ITM_Jogo/Resources/ITM_UI/Itens/<nome>.png (256x256).
# Uso: python3 Ferramentas/icones_cartoon.py [nome ...] [--prev /tmp/x.png]
import os, sys, math, subprocess

AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(AQUI, '..', 'Assets', 'ITM_Jogo', 'Resources', 'ITM_UI', 'Itens')
O = '#12164A'
SW = 9


def st(fill, w=SW):
    return 'fill="%s" stroke="%s" stroke-width="%s" stroke-linejoin="round" stroke-linecap="round"' % (fill, O, w)


def brilho(cx, cy, rx, ry, rot=-30, op=0.75):
    return '<ellipse cx="%s" cy="%s" rx="%s" ry="%s" transform="rotate(%s %s %s)" fill="#fff" opacity="%s"/>' % (cx, cy, rx, ry, rot, cx, cy, op)


def estrela(cx, cy, r, ri=None, n=5, rot=-90):
    ri = ri or r * 0.45
    pts = []
    for k in range(n * 2):
        a = math.radians(rot + k * 180.0 / n); rr = r if k % 2 == 0 else ri
        pts.append('%.1f,%.1f' % (cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    return ' '.join(pts)


def nuvem(cx, cy, esc, cor, cor2):
    bs = [(-48, 10, 34), (-18, -14, 42), (24, -10, 38), (50, 14, 30), (0, 22, 40)]
    fora = ''.join('<circle cx="%s" cy="%s" r="%s" %s/>' % (cx + x * esc, cy + y * esc, r * esc, st(cor, SW * 2)) for x, y, r in bs)
    dentro = ''.join('<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (cx + x * esc, cy + y * esc, r * esc, cor) for x, y, r in bs)
    luz = ''.join('<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (cx + (x - 6) * esc, cy + (y - 8) * esc, r * esc * 0.62, cor2) for x, y, r in bs[:4])
    return fora + dentro + luz


I = {}
I['bola'] = ('<circle cx="128" cy="128" r="100" %s/>' % st('#fff') +
    '<clipPath id="c"><circle cx="128" cy="128" r="96"/></clipPath><g clip-path="url(#c)">' +
    '<path d="M128 150 a70 70 0 0 0 96 -40 v120 h-200 v-120 a70 70 0 0 0 104 40z" fill="#d6dbe8"/>' +
    '<polygon points="%s" %s/>' % (estrela(128, 122, 30, 30 * 0.81, 5).split(' ')[0::2] and ' '.join(estrela(128, 122, 30, 30, 5).split(' ')[0::2]), st('#22263a', 6)) +
    ''.join('<polygon points="%s" %s/>' % (' '.join(estrela(128 + math.cos(math.radians(-90 + k * 72)) * 92, 122 + math.sin(math.radians(-90 + k * 72)) * 92, 28, 28, 5, -90 + k * 72 + 36).split(' ')[0::2]), st('#22263a', 6)) for k in range(5)) +
    ''.join('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="6"/>' % (128 + math.cos(math.radians(-90 + k * 72)) * 30, 122 + math.sin(math.radians(-90 + k * 72)) * 30, 128 + math.cos(math.radians(-90 + k * 72)) * 64, 122 + math.sin(math.radians(-90 + k * 72)) * 64, O) for k in range(5)) +
    '</g><circle cx="128" cy="128" r="100" fill="none" stroke="%s" stroke-width="%s"/>' % (O, SW) + brilho(88, 72, 22, 12))
I['bolhaima'] = ('<circle cx="128" cy="128" r="102" %s opacity="1"/>' % st('#bfefff') +
    '<path d="M86 84 v52 a42 42 0 0 0 84 0 v-52 h-26 v52 a16 16 0 0 1 -32 0 v-52z" %s/>' % st('#ff3b5c') +
    '<rect x="86" y="72" width="26" height="22" %s/><rect x="144" y="72" width="26" height="22" %s/>' % (st('#f4f6fa'), st('#f4f6fa')) +
    '<path d="M40 128 a88 88 0 0 1 60 -84" fill="none" stroke="#fff" stroke-width="12" stroke-linecap="round" opacity=".9"/>' + brilho(180, 190, 10, 6, 30, .6))
I['bomba'] = ('<path d="M150 70 q30 -36 64 -26" fill="none" stroke="%s" stroke-width="16" stroke-linecap="round"/><path d="M150 70 q30 -36 64 -26" fill="none" stroke="#c9a46a" stroke-width="7" stroke-linecap="round"/>' % O +
    '<polygon points="%s" %s/>' % (estrela(214, 44, 30, 14, 8), st('#ffd21f', 7)) + '<polygon points="%s" fill="#ff7a1f"/>' % estrela(214, 44, 14, 7, 8) +
    '<rect x="128" y="62" width="40" height="34" rx="6" transform="rotate(35 148 79)" %s/>' % st('#5a6072') +
    '<circle cx="116" cy="146" r="82" %s/>' % st('#2a2d3a') + '<path d="M60 170 a70 70 0 0 0 120 10" fill="none" stroke="#1a1c26" stroke-width="18" stroke-linecap="round"/>' + brilho(84, 112, 20, 12, -40, .55))
I['escudo'] = ('<path d="M128 22 l88 30 v62 c0 60 -40 100 -88 122 c-48 -22 -88 -62 -88 -122 v-62z" %s/>' % st('#2b6fd8') +
    '<path d="M128 46 l66 22 v48 c0 44 -28 74 -66 92 c-38 -18 -66 -48 -66 -92 v-48z" fill="#7fd0ff" stroke="%s" stroke-width="5"/>' % O +
    '<polygon points="%s" %s/>' % (estrela(128, 124, 46, 20), st('#ffd21f', 7)) + brilho(84, 72, 14, 8, -20, .7))
I['fumo'] = nuvem(128, 140, 1.25, '#c9d0dc', '#eef2f7') + '<circle cx="66" cy="70" r="14" %s/><circle cx="42" cy="48" r="8" %s/>' % (st('#c9d0dc', 6), st('#c9d0dc', 5))
I['hipnose'] = ('<circle cx="128" cy="128" r="100" %s/>' % st('#9b3cff') +
    '<path d="%s" fill="none" stroke="#fff" stroke-width="13" stroke-linecap="round"/>' % ('M128 128 ' + ' '.join('L%.1f %.1f' % (128 + math.cos(t) * t * 6.2, 128 + math.sin(t) * t * 6.2) for t in [k * 0.2 for k in range(1, 70)])) +
    '<circle cx="128" cy="128" r="100" fill="none" stroke="%s" stroke-width="%s"/>' % (O, SW) + brilho(80, 70, 18, 10, -40, .5))
I['intangivel'] = ('<path d="M60 220 v-110 a68 68 0 0 1 136 0 v110 l-22 -18 l-23 18 l-23 -18 l-23 18 l-23 -18z" %s/>' % st('#f4f6ff') +
    '<path d="M174 120 v84" stroke="#c8cff0" stroke-width="14" stroke-linecap="round"/>' +
    '<ellipse cx="104" cy="112" rx="11" ry="16" fill="%s"/><ellipse cx="150" cy="112" rx="11" ry="16" fill="%s"/>' % (O, O) +
    '<ellipse cx="127" cy="150" rx="12" ry="9" fill="%s"/><circle cx="100" cy="106" r="4" fill="#fff"/><circle cx="146" cy="106" r="4" fill="#fff"/>' % O +
    '<ellipse cx="86" cy="136" rx="9" ry="5" fill="#ff9ac0"/><ellipse cx="168" cy="136" rx="9" ry="5" fill="#ff9ac0"/>' + brilho(88, 70, 16, 9, -30, .8))
I['laser'] = ('<rect x="150" y="104" width="94" height="22" rx="11" fill="#ff4fd8" opacity=".45"/><rect x="150" y="109" width="98" height="12" rx="6" %s/>' % st('#ff9af0', 5) +
    '<path d="M30 92 h110 l14 14 v20 l-14 14 h-60 l-14 50 h-34 l12 -50 h-14z" %s/>' % st('#3a8aff') +
    '<rect x="50" y="96" width="70" height="14" rx="7" fill="#9fd0ff"/><circle cx="98" cy="128" r="12" %s/>' % st('#ffd21f', 6) +
    '<rect x="136" y="100" width="22" height="34" rx="6" %s/>' % st('#c9ced6', 7) + brilho(70, 98, 14, 4, 0, .8))
I['lava'] = ('<path d="M24 222 l74 -132 h60 l74 132z" %s/>' % st('#6a4a3a') + '<path d="M70 222 l46 -100 h12 l-26 100z" fill="#5a3a2c"/>' +
    '<path d="M98 90 h60 l10 22 q-12 18 -22 0 q-8 30 -20 4 q-10 22 -18 -2 q-12 14 -20 -2z" %s/>' % st('#ff7a1f', 7) +
    '<circle cx="118" cy="56" r="14" %s/><circle cx="148" cy="40" r="10" %s/><circle cx="96" cy="34" r="8" %s/>' % (st('#ffd21f', 6), st('#ff7a1f', 6), st('#ffd21f', 5)) +
    '<ellipse cx="128" cy="92" rx="30" ry="8" fill="#ffd21f"/>')
I['lenda'] = ('<path d="M34 176 l-10 -100 l52 44 l52 -78 l52 78 l52 -44 l-10 100z" %s/>' % st('#ffc93c') +
    '<rect x="30" y="170" width="196" height="40" rx="10" %s/>' % st('#f0a020') +
    ''.join('<circle cx="%s" cy="%s" r="%s" %s/>' % (x, y, r, st(c, 6)) for x, y, r, c in ((24, 74, 12, '#ffc93c'), (128, 40, 13, '#ffc93c'), (232, 74, 12, '#ffc93c'), (80, 190, 11, '#ff3b5c'), (128, 190, 13, '#3a8aff'), (176, 190, 11, '#3ad06a'))) +
    '<polygon points="%s" fill="#fff" opacity=".9"/>' % estrela(128, 120, 22, 9) + brilho(62, 130, 10, 22, 10, .55))
I['mergulho'] = ('<path d="M100 30 h56 v100 h40 l-68 92 l-68 -92 h40z" %s/>' % st('#ff9a1f') + '<path d="M114 44 h14 v96 h-14z" fill="#ffd27a"/>' +
    ''.join('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="10" stroke-linecap="round"/>' % (x, y, x + 16, y + 34, O) for x, y in ((44, 40), (66, 22), (190, 40), (212, 60))))
I['moedas'] = ''.join('<circle cx="%s" cy="%s" r="56" %s/><circle cx="%s" cy="%s" r="40" fill="none" stroke="#e09a10" stroke-width="7"/><polygon points="%s" %s/>' % (x, y, st('#ffd21f'), x, y, estrela(x, y, 26, 11), st('#fff3b0', 5)) for x, y in ((92, 150), (164, 150), (128, 92))) + brilho(104, 62, 14, 7, -30, .8)
I['muro'] = ('<rect x="22" y="44" width="212" height="168" rx="10" %s/>' % st('#e8603c') +
    ''.join('<rect x="%s" y="%s" width="%s" height="34" rx="5" %s/>' % (x, 50 + r * 40, w, st('#ff8a5c', 6)) for r in range(4) for (x, w) in (((30, 60), (98, 60), (166, 60)) if r % 2 == 0 else ((30, 26), (64, 60), (132, 60), (200, 26)))))
I['musica'] = ('<path d="M92 60 l120 -30 v130" fill="none" stroke="%s" stroke-width="30" stroke-linejoin="round"/><path d="M92 60 l120 -30 v130" fill="none" stroke="#ff4fa0" stroke-width="14" stroke-linejoin="round"/>' % O +
    '<path d="M92 60 v124" stroke="%s" stroke-width="30"/><path d="M92 58 v126" stroke="#ff4fa0" stroke-width="14"/>' % O +
    '<ellipse cx="66" cy="186" rx="34" ry="26" transform="rotate(-20 66 186)" %s/><ellipse cx="186" cy="162" rx="34" ry="26" transform="rotate(-20 186 162)" %s/>' % (st('#ff4fa0'), st('#ff4fa0')) +
    '<path d="M98 64 l108 -27 v18 l-108 27z" fill="#ff4fa0"/>' + brilho(56, 176, 10, 6, -20, .8) + brilho(176, 152, 10, 6, -20, .8))
I['nata'] = ('<path d="M26 128 l14 70 h176 l14 -70z" %s/>' % st('#d88a3a') + ''.join('<line x1="%s" y1="140" x2="%s" y2="194" stroke="#a8601e" stroke-width="7"/>' % (x, x + (x - 128) * 0.1) for x in range(52, 220, 24)) +
    '<ellipse cx="128" cy="124" rx="104" ry="54" %s/>' % st('#f0b04a') + '<ellipse cx="128" cy="120" rx="86" ry="42" fill="#ffe08a" stroke="#d88a3a" stroke-width="5"/>' +
    ''.join('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="#7a3e1e"/>' % (x, y, rx, ry) for x, y, rx, ry in ((100, 110, 14, 9), (150, 104, 11, 7), (128, 134, 16, 9), (172, 128, 9, 6), (84, 132, 8, 5))))
I['nuvem'] = nuvem(128, 140, 1.25, '#7ed33a', '#b8f070') + ''.join('<circle cx="%s" cy="%s" r="7" fill="%s"/>' % (x, y, O) for x, y in ((40, 56), (214, 70), (196, 214), (60, 216))) + '<path d="M104 132 q8 -10 16 0 M136 132 q8 -10 16 0" fill="none" stroke="%s" stroke-width="7" stroke-linecap="round"/><path d="M110 160 q18 -12 36 0" fill="none" stroke="%s" stroke-width="7" stroke-linecap="round"/>' % (O, O)
I['oleo'] = ('<ellipse cx="128" cy="206" rx="104" ry="26" %s/>' % st('#22263a') + '<path d="M128 24 c40 60 70 96 70 130 a70 70 0 0 1 -140 0 c0 -34 30 -70 70 -130z" %s/>' % st('#2a2d3a') +
    '<path d="M150 70 c20 30 36 54 36 80" fill="none" stroke="#6a7090" stroke-width="10" stroke-linecap="round"/>' + brilho(100, 150, 12, 22, 0, .35) + '<ellipse cx="70" cy="202" rx="20" ry="5" fill="#6a7090"/>')
I['onda'] = ('<path d="M18 200 c30 -10 40 -110 110 -130 c60 -16 100 30 92 74 c-6 34 -50 40 -60 14 c-8 -22 18 -34 30 -18 c0 -40 -50 -50 -76 -18 c-30 36 -16 90 -2 100 h-80z" %s/>' % st('#2b9bff') +
    '<path d="M40 196 c24 -20 34 -80 80 -104" fill="none" stroke="#bfefff" stroke-width="10" stroke-linecap="round"/>' +
    '<path d="M10 224 q30 -14 60 0 t60 0 t60 0 t60 0" fill="none" stroke="%s" stroke-width="16" stroke-linecap="round"/><path d="M10 224 q30 -14 60 0 t60 0 t60 0 t60 0" fill="none" stroke="#7fd8ff" stroke-width="7" stroke-linecap="round"/>' % O)
I['orbita'] = ('<ellipse cx="128" cy="128" rx="108" ry="46" transform="rotate(-20 128 128)" fill="none" stroke="%s" stroke-width="18"/><ellipse cx="128" cy="128" rx="108" ry="46" transform="rotate(-20 128 128)" fill="none" stroke="#ffd21f" stroke-width="8"/>' % O +
    '<circle cx="128" cy="128" r="50" %s/>' % st('#ff9a1f') + brilho(110, 108, 14, 8, -30, .7) +
    ''.join('<circle cx="%s" cy="%s" r="18" %s/>' % (x, y, st('#3a8aff', 7)) for x, y in ((30, 150), (214, 74), (150, 186))))
I['picos'] = (''.join('<polygon points="%s" %s/>' % (estrela(128, 128, 110, 52, 10, -90), st('#c9ced6')) for _ in (0,)) +
    '<circle cx="128" cy="128" r="62" %s/>' % st('#9b3cff') + brilho(106, 104, 16, 10, -35, .6) + '<circle cx="128" cy="128" r="62" fill="none" stroke="#7a20e0" stroke-width="6" opacity=".0"/>')
I['tempo'] = ('<rect x="112" y="18" width="32" height="26" rx="6" %s/><rect x="120" y="40" width="16" height="18" %s/>' % (st('#f0b93a'), st('#d89a20', 6)) +
    '<circle cx="128" cy="144" r="92" %s/>' % st('#ffc93c') + '<circle cx="128" cy="144" r="72" fill="#fff" stroke="%s" stroke-width="6"/>' % O +
    ''.join('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="6" stroke-linecap="round"/>' % (128 + math.cos(a) * 58, 144 + math.sin(a) * 58, 128 + math.cos(a) * 66, 144 + math.sin(a) * 66, O) for a in [k * math.pi / 6 for k in range(12)]) +
    '<path d="M128 144 L128 98 M128 144 L162 162" stroke="%s" stroke-width="9" stroke-linecap="round"/><circle cx="128" cy="144" r="8" fill="#ff3b5c"/>' % O + brilho(76, 96, 14, 8, -40, .7))
I['tornado'] = ''.join('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" %s/>' % (128 + math.sin(k) * 8, 40 + k * 30, 100 - k * 13, 18 - k * 1.2, st('#c9d0dc' if k % 2 == 0 else '#eef2f7', 8)) for k in range(7)) + '<path d="M118 232 q10 6 20 -2" fill="none" stroke="%s" stroke-width="8" stroke-linecap="round"/>' % O
def foguete(x, y, rot, c):
    return ('<g transform="rotate(%s %s %s)"><path d="M%s %s l-14 26 h28z" %s/>' % (rot, x, y, x, y + 54, st('#ffd21f', 6)) +
            '<path d="M%s %s c-24 0 -26 -40 0 -78 c26 38 24 78 0 78z" %s/>' % (x, y + 50, st(c, 7)) +
            '<path d="M%s %s c-18 -4 -18 -26 0 -40" fill="none" stroke="#fff" stroke-width="5" opacity=".7"/>' % (x - 6, y + 40) +
            '<circle cx="%s" cy="%s" r="8" %s/>' % (x, y + 6, st('#bfefff', 5)) +
            '<path d="M%s %s l-14 18 v-20z M%s %s l14 18 v-20z" %s/></g>' % (x - 14, y + 26, x + 14, y + 26, st(c, 6)))
I['triplo'] = '<g transform="translate(128 132) scale(1.7) translate(-128 -100)">' + foguete(84, 96, -16, '#ff3b5c') + foguete(172, 96, 16, '#ff3b5c') + foguete(128, 74, 0, '#ff9a1f') + '</g>'
I['trovoada'] = nuvem(128, 100, 1.2, '#6a7090', '#9aa0bc') + '<polygon points="140,120 96,184 126,184 104,240 170,160 138,160 158,120" %s/>' % st('#ffd21f', 8)
I['turbo'] = ('<path d="M100 196 q28 70 56 0z" %s/><path d="M114 196 q14 38 28 0z" fill="#ffd21f"/>' % st('#ff7a1f', 7) +
    '<rect x="88" y="54" width="80" height="146" rx="34" %s/>' % st('#2b6fd8') + '<rect x="88" y="104" width="80" height="34" %s/>' % st('#f4f6fa', 6) +
    '<rect x="112" y="26" width="32" height="32" rx="6" %s/><rect x="100" y="20" width="56" height="14" rx="6" %s/>' % (st('#c9ced6', 7), st('#ff3b5c', 7)) +
    '<polygon points="%s" fill="#2b6fd8"/>' % '128,108 116,128 128,128 120,138 140,116 128,116 136,108' + brilho(106, 78, 8, 16, 0, .6))
I['voo'] = (''.join('<path d="M128 130 c-%s -60 -%s -90 -%s -76 c10 10 4 22 -12 26 c20 4 22 18 6 28 c22 2 22 18 2 28 c40 6 70 2 %s -6z" transform="translate(%s 0) scale(%s 1)" %s/>' % (20, 60, 106, 116, 256 if s < 0 else 0, s, st('#ffffff')) for s in (1, -1)) +
    '<circle cx="128" cy="134" r="26" %s/>' % st('#ffd21f') + brilho(118, 124, 8, 5, -30, .9))

SOMBRA = ('<filter id="sb" x="-20%" y="-20%" width="140%" height="140%"><feOffset dx="4" dy="7" in="SourceAlpha" result="o"/>'
          '<feComponentTransfer in="o" result="s"><feFuncA type="linear" slope="0.28"/></feComponentTransfer>'
          '<feMerge><feMergeNode in="s"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')


def svg(nome):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256"><defs>%s</defs>'
            '<g filter="url(#sb)" transform="translate(128 128) scale(0.9) translate(-128 -128)">%s</g></svg>' % (SOMBRA, I[nome]))


if __name__ == '__main__':
    args = sys.argv[1:]; prev = None
    if '--prev' in args:
        i = args.index('--prev'); prev = args[i + 1]; args = args[:i] + args[i + 2:]
    nomes = args or sorted(I)
    os.makedirs('/tmp/icones_svg', exist_ok=True)
    for n in nomes:
        f = '/tmp/icones_svg/%s.svg' % n
        open(f, 'w').write(svg(n))
        subprocess.run(['rsvg-convert', '-w', '256', '-h', '256', f, '-o', os.path.join(SAIDA, n + '.png')], check=True)
    print('ícones:', len(nomes))
    if prev:
        from PIL import Image, ImageDraw
        o = Image.new('RGBA', (9 * 128, 3 * 150), (60, 70, 120, 255)); d = ImageDraw.Draw(o)
        for i, n in enumerate(nomes):
            im = Image.open(os.path.join(SAIDA, n + '.png')).resize((120, 120)); x = (i % 9) * 128; y = (i // 9) * 150
            o.alpha_composite(im, (x + 4, y)); d.text((x + 10, y + 126), n, fill=(255, 255, 255, 255))
        o.save(prev)

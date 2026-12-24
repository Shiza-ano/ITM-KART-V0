"""REMAKE (18/12/2026) — ÍCONES dos itens e dos poderes no estilo RETA (desenhados em vetor com cairo).

Cada item tem uma silhueta e uma cor só dele, contorno grosso azul-noite e um brilho em diagonal: lê-se a 50 m.
Os ícones dos PODERES dos pilotos juntam a cabeça do piloto (Cabecas/Normal) com o símbolo do poder num selo.

Uso: python3 Ferramentas/remake/icones_rk.py [itens|poderes|tudo]
"""
import math, os, re, sys, uuid
import cairocffi as cairo
from PIL import Image

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
UI = os.path.join(R, 'Assets/ITM_Jogo/Resources/ITM_UI/')
NOITE = (18 / 255, 20 / 255, 42 / 255)
L = 256


def hexc(h, a=1.0): return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)


def novo():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, L, L); c = cairo.Context(s)
    c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND)
    return s, c


def pintar(c, cor, contorno=12):
    c.set_source_rgba(*NOITE, 1); c.set_line_width(contorno); c.stroke_preserve()
    c.set_source_rgba(*hexc(cor)); c.fill()


def brilho(c, x, y, w, h):
    c.save(); c.set_source_rgba(1, 1, 1, 0.35); c.move_to(x, y + h); c.line_to(x + w * 0.35, y); c.line_to(x + w * 0.5, y); c.line_to(x + w * 0.15, y + h); c.close_path(); c.fill(); c.restore()


def circ(c, x, y, r, cor, cont=12): c.new_path(); c.arc(x, y, r, 0, 2 * math.pi); pintar(c, cor, cont)


def poli(c, pts, cor, cont=12):
    c.new_path(); c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.close_path(); pintar(c, cor, cont)


def rret(c, x, y, w, h, r, cor, cont=12):
    c.new_path(); c.move_to(x + r, y); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path(); pintar(c, cor, cont)


def traco(c, pts, cor, w=14, cont=True):
    c.new_path(); c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    if cont: c.set_source_rgba(*NOITE, 1); c.set_line_width(w + 12); c.stroke_preserve()
    c.set_source_rgba(*hexc(cor)); c.set_line_width(w); c.stroke()


def arco(c, x, y, r, a0, a1, cor, w=14):
    c.new_path(); c.arc(x, y, r, a0, a1); c.set_source_rgba(*NOITE, 1); c.set_line_width(w + 12); c.stroke_preserve()
    c.set_source_rgba(*hexc(cor)); c.set_line_width(w); c.stroke()


def estrela(c, x, y, r1, r2, n, cor, rot=-math.pi / 2, cont=12):
    pts = []
    for k in range(n * 2):
        r = r1 if k % 2 == 0 else r2; a = rot + k * math.pi / n
        pts.append((x + math.cos(a) * r, y + math.sin(a) * r))
    poli(c, pts, cor, cont)


def nata(c, x, y, r):
    circ(c, x, y, r, 'C47A2C'); circ(c, x, y, r * 0.78, 'FFD35A', 0)
    for dx, dy, rr in ((-0.3, -0.2, 0.18), (0.25, 0.1, 0.22), (-0.05, 0.35, 0.14)):
        c.new_path(); c.arc(x + dx * r, y + dy * r, rr * r, 0, 2 * math.pi); c.set_source_rgba(*hexc('6B3410')); c.fill()


def moeda(c, x, y, r, cor='FFC93C'):
    circ(c, x, y, r, cor); circ(c, x, y, r * 0.68, 'FFE58A', 6)


# ---------------------------------------------------------------- um desenho por item
def d_turbo(c):
    for k, cor in enumerate(('2EE6A6', '7CF5CF', 'C8FFEE')):
        x = 34 + k * 52; poli(c, [(x, 52), (x + 64, 128), (x, 204), (x + 26, 204), (x + 90, 128), (x + 26, 52)], cor)
def d_escudo(c):
    poli(c, [(128, 30), (214, 64), (204, 150), (128, 226), (52, 150), (42, 64)], '4FC3FF'); poli(c, [(128, 62), (184, 84), (178, 144), (128, 194)], 'A8E6FF', 0); brilho(c, 70, 50, 120, 120)
def d_oleo(c):
    c.new_path(); c.move_to(128, 40); c.curve_to(150, 90, 196, 120, 196, 160); c.curve_to(196, 205, 162, 226, 128, 226); c.curve_to(94, 226, 60, 205, 60, 160); c.curve_to(60, 120, 106, 90, 128, 40); pintar(c, '2B2433')
    c.new_path(); c.arc(104, 170, 16, 0, 2 * math.pi); c.set_source_rgba(0.55, 0.45, 1, 0.8); c.fill()
def d_nata(c): nata(c, 128, 132, 92)
def d_moedas(c):
    for k in range(3): moeda(c, 128 - 34 + k * 34, 150 - k * 30, 58)
def d_triplo(c):
    for k in range(3): poli(c, [(40 + k * 50, 70), (90 + k * 50, 128), (40 + k * 50, 186), (62 + k * 50, 186), (112 + k * 50, 128), (62 + k * 50, 70)], 'FF5C7A')
    c.set_source_rgba(*NOITE, 1)
def d_bola(c):
    circ(c, 128, 128, 94, 'F4F4F4')
    for a in range(5):
        aa = a * 2 * math.pi / 5 - math.pi / 2
        pts = [(128 + math.cos(aa + k * 2 * math.pi / 5) * 26 + math.cos(aa) * 62, 128 + math.sin(aa + k * 2 * math.pi / 5) * 26 + math.sin(aa) * 62) for k in range(5)]
        poli(c, pts, '1A1C2E', 0)
    estrela(c, 128, 128, 30, 30, 5, '1A1C2E', cont=0)
def d_muro(c):
    for row in range(4):
        for col in range(3):
            off = 30 if row % 2 else 0
            rret(c, 30 + off + col * 66 - (30 if row % 2 and col == 0 else 0), 40 + row * 46, 62, 42, 6, 'E0613A', 8)
def d_lenda(c):
    estrela(c, 128, 136, 104, 46, 5, 'FFC93C'); estrela(c, 128, 136, 52, 24, 5, 'FFF2A8', 0)
def d_trovoada(c): poli(c, [(150, 24), (62, 142), (118, 142), (96, 232), (196, 104), (138, 104), (170, 24)], 'FFE14D')
def d_fumo(c):
    for x, y, r in ((90, 150, 52), (150, 140, 60), (124, 100, 50), (176, 170, 40), (80, 186, 34)): circ(c, x, y, r, 'B6BCD8', 10)
def d_picos(c): estrela(c, 128, 128, 108, 64, 12, '9B5CFF'); circ(c, 128, 128, 52, 'C9A8FF', 8)
def d_onda(c):
    circ(c, 128, 128, 26, 'FF8A3A')
    for r in (56, 86, 112): arco(c, 128, 128, r, -0.9, 0.9, 'FF8A3A', 12); arco(c, 128, 128, r, math.pi - 0.9, math.pi + 0.9, 'FF8A3A', 12)
def d_bomba(c):
    circ(c, 120, 146, 80, '2A2D3E'); traco(c, [(170, 80), (196, 50), (214, 46)], 'C9A26B', 10); estrela(c, 214, 40, 26, 10, 8, 'FFD34A', cont=6); brilho(c, 72, 90, 70, 80)
def d_intangivel(c):
    c.new_path(); c.move_to(70, 220); c.line_to(70, 110); c.curve_to(70, 40, 186, 40, 186, 110); c.line_to(186, 220)
    for k in range(4): c.line_to(186 - (k + 0.5) * 29, 200 if k % 2 == 0 else 220)
    c.close_path(); c.set_dash([18, 12]); c.set_source_rgba(*hexc('7FE7FF')); c.set_line_width(12); c.stroke(); c.set_dash([])
    for x in (104, 152): circ(c, x, 118, 12, '7FE7FF', 0)
def d_tempo(c):
    poli(c, [(60, 36), (196, 36), (138, 128), (196, 220), (60, 220), (118, 128)], 'D9C8FF'); poli(c, [(96, 190), (160, 190), (128, 150)], 'FFB000', 0)
def d_bolhaima(c):
    circ(c, 128, 128, 100, 'FF9AD6'); c.new_path(); c.arc(128, 128, 100, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 0.25); c.fill()
    arco(c, 128, 140, 40, math.pi, 2 * math.pi, 'E63946', 22); traco(c, [(88, 140), (88, 172)], 'E6E6E6', 22); traco(c, [(168, 140), (168, 172)], 'E6E6E6', 22)
def d_orbita(c):
    c.new_path(); c.arc(128, 128, 84, 0, 2 * math.pi); c.set_source_rgba(*hexc('2EE6A6', 0.6)); c.set_line_width(8); c.stroke()
    for k in range(3):
        a = k * 2 * math.pi / 3; x, y = 128 + math.cos(a) * 84, 128 + math.sin(a) * 84
        c.save(); c.translate(x, y); c.scale(0.8, 1); circ(c, 0, 0, 34, 'F4EBD0', 10); c.restore()
def d_tornado(c):
    for k in range(6):
        w = 180 - k * 26; y = 44 + k * 30; rret(c, 128 - w / 2 + k * 6, y, w, 24, 12, 'FF7A1A' if k % 2 else 'FFB04D', 8)
def d_hipnose(c):
    c.new_path()
    for k in range(260): a = k * 0.12; r = 4 + k * 0.38; (c.move_to if k == 0 else c.line_to)(128 + math.cos(a) * r, 128 + math.sin(a) * r)
    c.set_source_rgba(*NOITE, 1); c.set_line_width(26); c.stroke_preserve(); c.set_source_rgba(*hexc('B060FF')); c.set_line_width(14); c.stroke()
def d_laser(c):
    traco(c, [(30, 200), (226, 56)], 'FF2D55', 30); traco(c, [(30, 200), (226, 56)], 'FFD1DA', 8, False); circ(c, 44, 190, 28, 'C0C6D9')
def d_lava(c):
    c.new_path(); c.move_to(128, 30); c.curve_to(160, 96, 200, 120, 200, 162); c.curve_to(200, 206, 166, 228, 128, 228); c.curve_to(90, 228, 56, 206, 56, 162); c.curve_to(56, 120, 96, 96, 128, 30); pintar(c, 'FF4D12')
    circ(c, 128, 172, 34, 'FFD34A', 0)
def d_voo(c):
    for s in (-1, 1):
        pts = [(128, 120)] + [(128 + s * (30 + k * 30), 120 - 70 + k * 22) for k in range(4)] + [(128 + s * 120, 160), (128 + s * 20, 170)]
        poli(c, pts, '4F8BFF')
def d_mergulho(c):
    poli(c, [(50, 50), (150, 90), (206, 206), (100, 150)], 'B8743A'); poli(c, [(206, 206), (176, 170), (170, 206)], 'FFD34A', 8)
def d_musica(c): circ(c, 90, 186, 36, 'FFE14D'); traco(c, [(122, 186), (122, 50), (196, 70), (196, 110), (122, 92)], 'FFE14D', 16)

def d_nuvem(c):
    for x, y, r in ((88, 110, 46), (146, 96, 56), (186, 124, 38), (118, 132, 44)): circ(c, x, y, r, '5A5F78', 10)
    poli(c, [(140, 140), (104, 196), (128, 196), (114, 236), (166, 176), (140, 176), (156, 140)], 'FFE14D', 8)
    for x, y in ((60, 60), (200, 70), (210, 190)): circ(c, x, y, 7, '1A1C2E', 0)
def d_ippon(c):
    c.new_path(); c.arc(128, 150, 80, math.pi, 2 * math.pi); c.set_source_rgba(*NOITE, 1); c.set_line_width(32); c.stroke_preserve(); c.set_source_rgba(*hexc('F4F4F4')); c.set_line_width(20); c.stroke()
    poli(c, [(208, 150), (226, 112), (186, 120)], 'F4F4F4', 8); rret(c, 88, 170, 80, 26, 6, '1A1C2E', 8)
def d_rolo(c):
    poli(c, [(128, 30), (210, 190), (180, 220), (76, 220), (46, 190)], 'E89B3A'); brilho(c, 80, 80, 90, 120)
    for x, y in ((110, 150), (150, 170), (128, 110)): circ(c, x, y, 6, 'B86A1C', 0)

# --- poderes novos
def d_refletir(c):
    d_escudo(c); traco(c, [(176, 120), (96, 120)], 'FFE14D', 16); poli(c, [(80, 120), (110, 96), (110, 144)], 'FFE14D', 8)
def d_fornada(c):
    rret(c, 30, 150, 196, 30, 8, 'B8BEC4', 10)
    for k in range(3): nata(c, 66 + k * 62, 130, 34)
def d_troca(c):
    traco(c, [(56, 96), (196, 96)], '2EE6A6', 18); poli(c, [(214, 96), (182, 70), (182, 122)], '2EE6A6', 8)
    traco(c, [(200, 168), (60, 168)], 'FF5C7A', 18); poli(c, [(42, 168), (74, 142), (74, 194)], 'FF5C7A', 8)
def d_falta(c):
    c.save(); c.translate(128, 128); c.rotate(-0.15); rret(c, -96, -96, 192, 192, 18, 'F4F1E6', 10)
    traco(c, [(-56, -56), (56, 56)], 'E63946', 26); traco(c, [(56, -56), (-56, 56)], 'E63946', 26); c.restore()
def d_compra(c):
    c.save(); c.translate(128, 128); c.rotate(-0.2); rret(c, -100, -64, 200, 128, 16, 'FFC93C', 10); rret(c, -100, -40, 200, 22, 0, '2A2D3E', 0)
    rret(c, -76, 6, 44, 32, 6, 'E8A33A', 6); c.restore(); brilho(c, 60, 70, 120, 120)
def d_ricochete(c):
    c.save(); c.translate(100, 150); c.rotate(-0.6); rret(c, -36, -70, 72, 140, 34, '2BC46A', 10); traco(c, [(-24, -36), (0, -10), (24, -36)], 'FFE14D', 10); c.restore()
    for k, (x, y) in enumerate(((150, 90), (196, 120), (220, 60))): circ(c, x, y, 10 - k * 2, 'FFFFFF', 6)
    c.new_path(); c.move_to(130, 100); c.curve_to(160, 40, 200, 40, 214, 90); c.set_dash([10, 10]); c.set_source_rgba(1, 1, 1, 0.9); c.set_line_width(6); c.stroke(); c.set_dash([])
def d_martelada(c):
    c.save(); c.translate(128, 128); c.rotate(-0.7); rret(c, -14, -10, 28, 120, 10, 'FFD21F', 10); rret(c, -64, -70, 128, 64, 24, 'E8262C', 10)
    rret(c, -70, -62, 16, 48, 6, '1D6FE0', 6); rret(c, 54, -62, 16, 48, 6, '1D6FE0', 6); c.restore()
def d_grito(c):
    poli(c, [(40, 100), (84, 100), (130, 60), (130, 196), (84, 156), (40, 156)], 'FF4FD8')
    for r in (40, 70, 100): arco(c, 120, 128, r, -0.6, 0.6, 'FF4FD8', 12)
def d_pitstop(c):
    circ(c, 110, 140, 82, '23252F'); circ(c, 110, 140, 44, 'B8BEC4', 8); circ(c, 110, 140, 12, '23252F', 0)
    c.save(); c.translate(178, 78); c.rotate(0.8); rret(c, -12, -10, 24, 110, 8, 'FFE14D', 8); circ(c, 0, -10, 30, 'FFE14D', 8); rret(c, -10, -44, 20, 30, 4, '23252F', 0); c.restore()
def d_zonatonta(c):
    c.save(); c.translate(128, 150); c.scale(1, 0.4); circ(c, 0, 0, 100, '2EE6A6', 10); c.restore()
    rret(c, 104, 40, 48, 140, 8, 'F4FFF9', 10); rret(c, 58, 86, 140, 48, 8, 'F4FFF9', 10); rret(c, 112, 48, 32, 124, 4, '2EE6A6', 0); rret(c, 66, 94, 124, 32, 4, '2EE6A6', 0)
def d_abanao(c):
    for s, cor in ((-1, 'E8262C'), (1, 'FFD21F')):
        c.save(); c.translate(128 + s * 44, 110); c.rotate(s * 0.4); circ(c, 0, -20, 44, cor); rret(c, -9, 20, 18, 70, 8, '6B3D17', 8); c.restore()
    for x in (40, 216): traco(c, [(x, 150), (x - 10, 170), (x + 10, 190), (x, 210)], 'FF8A3A', 8)
def d_aura(c):
    estrela(c, 128, 128, 112, 76, 14, 'FFD54A'); circ(c, 128, 128, 66, 'B35CFF', 10); circ(c, 128, 128, 36, 'FFF2A8', 0)
def d_moedasfalsas(c):
    moeda(c, 128, 128, 96, 'C9A23A')
    c.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(110)
    c.move_to(96, 168); c.text_path('?'); pintar(c, 'E63946', 8)
def d_apagar(c):
    c.save(); c.translate(120, 128); c.rotate(-0.12); rret(c, -76, -96, 152, 192, 10, 'FBF9F2', 10)
    for k in range(4): traco(c, [(-50, -54 + k * 34), (50, -54 + k * 34)], 'D6D2C4', 8, False)
    c.restore()
    c.save(); c.translate(184, 176); c.rotate(-0.7); rret(c, -26, -46, 52, 92, 10, 'FF8FB8', 10); rret(c, -26, 16, 52, 30, 6, '4F8BFF', 0); c.restore()


ITENS = {'turbo': d_turbo, 'escudo': d_escudo, 'oleo': d_oleo, 'nata': d_nata, 'moedas': d_moedas, 'triplo': d_triplo, 'bola': d_bola,
         'muro': d_muro, 'lenda': d_lenda, 'trovoada': d_trovoada, 'fumo': d_fumo, 'picos': d_picos, 'onda': d_onda, 'bomba': d_bomba,
         'intangivel': d_intangivel, 'tempo': d_tempo, 'bolhaima': d_bolhaima, 'orbita': d_orbita, 'tornado': d_tornado, 'hipnose': d_hipnose,
         'nuvem': d_nuvem, 'ippon': d_ippon, 'rolo': d_rolo, 'laser': d_laser, 'lava': d_lava, 'voo': d_voo, 'mergulho': d_mergulho, 'musica': d_musica,
         'refletir': d_refletir, 'fornada': d_fornada, 'troca': d_troca, 'falta': d_falta, 'compra': d_compra, 'ricochete': d_ricochete,
         'martelada': d_martelada, 'grito': d_grito, 'pitstop': d_pitstop, 'zonatonta': d_zonatonta, 'abanao': d_abanao, 'aura': d_aura,
         'moedasfalsas': d_moedasfalsas, 'apagar': d_apagar}


def meta(ref, novo):
    if os.path.exists(novo + '.meta'): return
    m = open(ref + '.meta').read()
    m = re.sub(r'guid: \w+', 'guid: ' + uuid.uuid5(uuid.NAMESPACE_URL, 'itm-rk/' + os.path.relpath(novo, UI)).hex, m, count=1)
    open(novo + '.meta', 'w').write(m)


def itens():
    for nome, fn in ITENS.items():
        s, c = novo(); fn(c); s.flush()
        out = os.path.join(UI, 'Itens', nome + '.png'); s.write_to_png(out)
        meta(os.path.join(UI, 'Itens/turbo.png'), out)
    print(len(ITENS), 'ícones de itens')


# ícone de cada PODER: símbolo do poder (ITMPoderes) por cima da cabeça do piloto
PODER_ICONE = {0: 'refletir', 1: 'ippon', 3: 'onda', 5: 'orbita', 8: 'laser', 10: 'fornada', 11: 'troca', 12: 'lenda', 13: 'lava', 14: 'intangivel',
               15: 'falta', 16: 'tornado', 17: 'nuvem', 18: 'compra', 20: 'triplo', 21: 'tempo', 22: 'ricochete', 23: 'martelada', 25: 'hipnose',
               26: 'voo', 27: 'mergulho', 28: 'rolo', 29: 'bolhaima', 30: 'grito', 31: 'pitstop', 34: 'zonatonta', 35: 'abanao', 36: 'aura',
               37: 'moedasfalsas', 38: 'apagar', 91: 'hipnose', 92: 'ricochete', 93: 'intangivel', 94: 'lava', 95: 'apagar'}
CORES_RAR = ["9AA3AD", "3CB44B", "2F6BEA", "9B4DFF", "E63946", "FFB000", "7FE7FF"]


def poderes():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import cartas_rk as cr
    feitos = 0
    for b, ic in PODER_ICONE.items():
        cab = os.path.join(UI, 'Cabecas/Normal/%02d_%s.png' % (b, cr.FICH[b]))
        simb = os.path.join(UI, 'Itens/%s.png' % (ic if ic in ITENS else 'nuvem'))
        if not os.path.exists(cab): continue
        cor = hexc(CORES_RAR[cr.RAR[b]])
        s, c = novo()
        # azulejo com os cantos cortados (cor da raridade + interior azul-noite)
        k = 30
        def oct_(m):
            c.new_path(); pts = [(k + m, m), (L - k - m, m), (L - m, k + m), (L - m, L - k - m), (L - k - m, L - m), (k + m, L - m), (m, L - k - m), (m, k + m)]
            c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.close_path()
        oct_(4); c.set_source_rgba(*cor); c.fill(); oct_(14); c.set_source_rgba(30 / 255, 34 / 255, 64 / 255, 1); c.fill()
        s.flush(); base = Image.frombuffer('RGBA', (L, L), bytes(s.get_data()), 'raw', 'BGRA', 0, 1).copy()
        cabi = Image.open(cab).convert('RGBA').resize((210, 210), Image.LANCZOS); base.alpha_composite(cabi, (10, 18))
        si = Image.open(simb).convert('RGBA').resize((118, 118), Image.LANCZOS); base.alpha_composite(si, (L - 128, L - 128))
        out = os.path.join(UI, 'Poderes/%02d_%s.png' % (b, cr.FICH[b])); base.save(out)
        meta(os.path.join(UI, 'Itens/turbo.png'), out); feitos += 1
    print(feitos, 'ícones de poderes')


if __name__ == '__main__':
    o = sys.argv[1] if len(sys.argv) > 1 else 'tudo'
    if o in ('itens', 'tudo'): itens()
    if o in ('poderes', 'tudo'): poderes()

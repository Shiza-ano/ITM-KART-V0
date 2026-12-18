"""REMAKE (18/12/2026) — PEÇAS DA INTERFACE no estilo RETA (desenhadas em vetor com cairo).

Estilo: formas INCLINADAS (como uma faixa de estrada vista em perspetiva) e cantos CORTADOS a 45°, contorno azul-noite
fino, brilho em faixa em cima e "lábio" mais escuro em baixo. As peças são brancas/cinzentas para o jogo as pintar com
a cor que quiser (Image.color). Tamanhos e margens de corte (9-slice) iguais aos de antes, para não mexer nos ecrãs.

Uso: python3 Ferramentas/remake/ui_rk.py
"""
import math, os
import cairocffi as cairo

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
SP = os.path.join(R, 'Assets/ITM_Jogo/Resources/ITM_UI/Sprites')
NOITE = (18 / 255, 20 / 255, 42 / 255)


def sup(w, h):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(s)
    c.set_line_join(cairo.LINE_JOIN_MITER); c.set_line_cap(cairo.LINE_CAP_ROUND)
    return s, c


def caminho(c, pts):
    c.new_path(); c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.close_path()


def chanfro(x, y, w, h, k):
    return [(x + k, y), (x + w - k, y), (x + w, y + k), (x + w, y + h - k), (x + w - k, y + h), (x + k, y + h), (x, y + h - k), (x, y + k)]


def peca(c, pts, contorno=5, brilho=True, labio=True, w=None, h=None):
    """forma branca com contorno noite, brilho em cima e lábio em baixo (para tingir)"""
    caminho(c, pts); c.set_source_rgba(1, 1, 1, 1); c.fill_preserve()
    c.save(); c.clip()
    ys = [p[1] for p in pts]; y0, y1 = min(ys), max(ys)
    if labio:
        c.rectangle(0, y1 - (y1 - y0) * 0.22, 4000, 4000); c.set_source_rgba(0.74, 0.76, 0.84, 1); c.fill()
    if brilho:
        c.rectangle(0, y0, 4000, (y1 - y0) * 0.16); c.set_source_rgba(1, 1, 1, 1); c.fill()
        c.rectangle(0, y0 + (y1 - y0) * 0.16, 4000, 3); c.set_source_rgba(0.9, 0.92, 0.97, 1); c.fill()
    c.restore()
    caminho(c, pts); c.set_source_rgba(*NOITE, 1); c.set_line_width(contorno); c.stroke()


def gravar(s, nome): s.flush(); s.write_to_png(os.path.join(SP, nome))


def botao():   # 256x128, margens 60/46: paralelogramo inclinado com cantos cortados
    s, c = sup(256, 128); k = 22; m = 6
    pts = [(m + k + 18, m), (256 - m, m), (256 - m - 18, 128 - m - 10), (m, 128 - m - 10)]
    pts = [(m + 18 + 10, m), (256 - m, m), (256 - m - 18, 128 - m - 10), (m + 10, 128 - m - 10), (m, 128 - m - 22)][:4]
    pts = [(m + 26, m), (256 - m, m), (256 - m - 26, 118 - m), (m, 118 - m)]
    peca(c, pts, 5); gravar(s, 'botao.png')


def pilula():   # 256x128, margens 64/0: etiqueta inclinada
    s, c = sup(256, 128); m = 5
    peca(c, [(m + 30, m), (256 - m, m), (256 - m - 30, 128 - m), (m, 128 - m)], 5, True, False); gravar(s, 'pilula.png')


def hexagono():   # 512x128, margens 64/0: tag com as pontas em seta
    s, c = sup(512, 128); m = 5
    peca(c, [(m + 40, m), (512 - m - 40, m), (512 - m, 64), (512 - m - 40, 128 - m), (m + 40, 128 - m), (m, 64)], 5); gravar(s, 'hexagono.png')


def painel():   # 256x256, margens 48: cantos cortados, sem brilho (fundo de conteúdo)
    s, c = sup(256, 256)
    caminho(c, chanfro(3, 3, 250, 250, 30)); c.set_source_rgba(1, 1, 1, 1); c.fill()
    gravar(s, 'painel.png')


def moldura():   # 256x256, margens 48: só o contorno (com marcas nos cantos)
    s, c = sup(256, 256)
    caminho(c, chanfro(8, 8, 240, 240, 30)); c.set_source_rgba(1, 1, 1, 1); c.set_line_width(8); c.stroke()
    for (x, y, dx, dy) in ((8, 46, 0, 1), (46, 8, 1, 0), (248, 46, 0, 1), (210, 8, 1, 0), (8, 210, 0, -1), (46, 248, 1, 0), (248, 210, 0, -1), (210, 248, 1, 0)):
        pass
    gravar(s, 'moldura.png')


def seta(nome, dirx):
    s, c = sup(256, 256)
    def pts(ox):
        p = [(70, 40), (150, 40), (226, 128), (150, 216), (70, 216), (146, 128)]
        return [(256 - x if dirx < 0 else x) + ox for x, _ in [(q[0], 0) for q in p]], [q[1] for q in p]
    xs, ys = pts(0)
    caminho(c, list(zip(xs, ys))); c.set_source_rgba(1, 1, 1, 1); c.fill_preserve(); c.set_source_rgba(*NOITE, 1); c.set_line_width(8); c.stroke()
    gravar(s, nome)


def linha(c, pts, w=22):
    c.new_path(); c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.set_source_rgba(1, 1, 1, 1); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()


def icone(nome, fn):
    s, c = sup(256, 256); fn(c); gravar(s, nome)


def i_voltas(c):
    c.new_path(); c.arc(128, 128, 82, 0.6, 2 * math.pi - 0.2); c.set_source_rgba(1, 1, 1, 1); c.set_line_width(26); c.stroke()
    caminho(c, [(226, 104), (196, 160), (160, 112)]); c.fill()
def i_ab(c):
    c.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(92); c.set_source_rgba(1, 1, 1, 1)
    c.move_to(24, 160); c.show_text('A'); c.move_to(160, 160); c.show_text('B'); linha(c, [(98, 128), (154, 128)], 14); caminho(c, [(170, 128), (146, 110), (146, 146)]); c.fill()
def i_fruta(c):
    c.new_path(); c.arc(128, 146, 80, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 1); c.fill()
    caminho(c, [(128, 70), (170, 30), (190, 50), (140, 80)]); c.fill(); linha(c, [(128, 70), (120, 40)], 12)
def i_relogio(c):
    c.new_path(); c.arc(128, 144, 84, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 1); c.set_line_width(22); c.stroke()
    c.rectangle(106, 28, 44, 24); c.fill(); linha(c, [(128, 144), (128, 96)], 16); linha(c, [(128, 144), (166, 170)], 16)
def i_taca(c):
    caminho(c, [(70, 40), (186, 40), (176, 120), (150, 150), (106, 150), (80, 120)]); c.set_source_rgba(1, 1, 1, 1); c.fill()
    c.rectangle(116, 150, 24, 40); c.fill(); caminho(c, chanfro(76, 188, 104, 34, 8)); c.fill()
    for s_ in (-1, 1): c.new_path(); c.arc(128 + s_ * 70, 80, 26, 0, 2 * math.pi); c.set_line_width(14); c.stroke()
def i_opcoes(c):   # 3 cursores (afinações) em vez da roda dentada
    for k, x in enumerate((70, 128, 186)):
        linha(c, [(x, 40), (x, 216)], 14); caminho(c, chanfro(x - 26, (60, 140, 96)[k], 52, 40, 10)); c.fill()
def i_sair(c):
    caminho(c, chanfro(46, 36, 110, 184, 12)); c.set_source_rgba(1, 1, 1, 1); c.set_line_width(20); c.stroke()
    linha(c, [(110, 128), (216, 128)], 22); caminho(c, [(236, 128), (196, 92), (196, 164)]); c.fill()
def i_voltar(c): linha(c, [(210, 128), (60, 128)], 26); caminho(c, [(30, 128), (98, 70), (98, 186)]); c.set_source_rgba(1, 1, 1, 1); c.fill()
def i_controlos(c):
    caminho(c, [(40, 90), (216, 90), (236, 190), (196, 200), (168, 160), (88, 160), (60, 200), (20, 190)]); c.set_source_rgba(1, 1, 1, 1); c.fill()
    c.set_source_rgba(0, 0, 0, 0); c.set_operator(cairo.OPERATOR_CLEAR)
    c.rectangle(64, 112, 42, 12); c.fill(); c.rectangle(79, 97, 12, 42); c.fill()
    for x, y in ((172, 108), (192, 128)): c.new_path(); c.arc(x, y, 10, 0, 2 * math.pi); c.fill()
    c.set_operator(cairo.OPERATOR_OVER)
def i_creditos(c):
    for k, (x, r) in enumerate(((70, 26), (186, 26), (128, 36))):
        c.new_path(); c.arc(x, 100 if k < 2 else 78, r, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 1); c.fill()
    caminho(c, [(40, 220), (60, 140), (196, 140), (216, 220)]); c.fill()
def i_cadeado(c):
    c.new_path(); c.arc(128, 104, 50, math.pi, 2 * math.pi); c.set_source_rgba(1, 1, 1, 1); c.set_line_width(24); c.stroke()
    c.move_to(78, 104); c.line_to(78, 124); c.move_to(178, 104); c.line_to(178, 124); c.stroke()
    caminho(c, chanfro(52, 118, 152, 112, 16)); c.fill()
    c.set_operator(cairo.OPERATOR_CLEAR); c.rectangle(120, 150, 16, 46); c.fill(); c.set_operator(cairo.OPERATOR_OVER)


def moeda():   # 512 (moeda dourada no estilo novo)
    s, c = sup(512, 512)
    c.new_path(); c.arc(256, 256, 226, 0, 2 * math.pi); c.set_source_rgba(1, 0.79, 0.24, 1); c.fill_preserve(); c.set_source_rgba(*NOITE, 1); c.set_line_width(16); c.stroke()
    c.new_path(); c.arc(256, 256, 160, 0, 2 * math.pi); c.set_source_rgba(1, 0.9, 0.55, 1); c.fill()
    caminho(c, [(256, 150), (336, 256), (256, 362), (176, 256)]); c.set_source_rgba(0.88, 0.58, 0.1, 1); c.fill()
    gravar(s, 'moeda.png')


def joia():
    s, c = sup(256, 256)
    caminho(c, [(70, 60), (186, 60), (226, 110), (128, 220), (30, 110)]); c.set_source_rgba(0.25, 0.95, 0.8, 1); c.fill_preserve(); c.set_source_rgba(*NOITE, 1); c.set_line_width(10); c.stroke()
    caminho(c, [(70, 60), (110, 110), (30, 110)]); c.set_source_rgba(0.6, 1, 0.92, 1); c.fill(); caminho(c, [(110, 110), (128, 220), (30, 110)]); c.set_source_rgba(0.12, 0.7, 0.6, 1); c.fill()
    gravar(s, 'joia.png')


def garagem():
    def g(nome, fn):
        s, c = sup(128, 128); c.scale(0.5, 0.5); fn(c); gravar(s, nome)
    def vel(c):
        c.new_path(); c.arc(128, 150, 90, math.pi, 2 * math.pi); c.set_source_rgba(1, 1, 1, 1); c.set_line_width(24); c.stroke()
        linha(c, [(128, 150), (186, 92)], 18); c.new_path(); c.arc(128, 150, 16, 0, 2 * math.pi); c.fill()
    def acel(c):
        for k in range(2): caminho(c, [(40, 150 - k * 64), (128, 70 - k * 64 + 40), (216, 150 - k * 64), (216, 200 - k * 64), (128, 120 - k * 64 + 40), (40, 200 - k * 64)]); c.set_source_rgba(1, 1, 1, 1); c.fill()
    def man(c):
        c.new_path(); c.arc(128, 128, 90, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 1); c.set_line_width(22); c.stroke()
        linha(c, [(40, 128), (216, 128)], 20); linha(c, [(128, 128), (128, 216)], 20); c.new_path(); c.arc(128, 128, 26, 0, 2 * math.pi); c.fill()
    def forca(c):
        caminho(c, [(60, 90), (196, 90), (226, 210), (30, 210)]); c.set_source_rgba(1, 1, 1, 1); c.fill()
        c.new_path(); c.arc(128, 70, 30, 0, 2 * math.pi); c.set_line_width(18); c.stroke()
    g('garagem_velocidade.png', vel); g('garagem_aceleracao.png', acel); g('garagem_manobra.png', man); g('garagem_forca.png', forca)
    s, c = sup(512, 256)   # escudo/brasão da garagem: placa inclinada com os cantos cortados
    caminho(c, [(40, 10), (502, 10), (472, 200), (256, 246), (10, 200)]); c.set_source_rgba(0.18, 0.2, 0.32, 1); c.fill_preserve(); c.set_source_rgba(*NOITE, 1); c.set_line_width(8); c.stroke()
    gravar(s, 'garagem_escudo.png')


if __name__ == '__main__':
    garagem()
    botao(); pilula(); hexagono(); painel(); moldura()
    seta('seta_dir.png', 1); seta('seta_esq.png', -1)
    for n, f in (('icone_modo_voltas.png', i_voltas), ('icone_modo_ab.png', i_ab), ('icone_modo_fruta.png', i_fruta), ('icone_modo_relogio.png', i_relogio),
                 ('icone_modo_taca.png', i_taca), ('icone_opcoes.png', i_opcoes), ('icone_sair.png', i_sair), ('icone_voltar.png', i_voltar),
                 ('icone_controlos.png', i_controlos), ('icone_creditos.png', i_creditos), ('icone_cadeado.png', i_cadeado)):
        icone(n, f)
    moeda(); joia()
    print('peças da interface feitas')

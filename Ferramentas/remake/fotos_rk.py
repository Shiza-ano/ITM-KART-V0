"""REMAKE (18/12/2026) — FOTOS DE AÇÃO dos pilotos (para os CARTÕES DE BATALHA da apresentação da corrida e do perfil).

Em vez da carta (modelo parado de frente), cada piloto aparece a meio do SEU emote exclusivo, com a câmara de baixo
(contrapicado), luz de recorte da cor da raridade, o nome gigante por trás e linhas de velocidade — como um poster.
Saída: Resources/ITM_UI/Fotos/NN_Ficheiro.png (600×760, com transparência nos cantos cortados).
Uso:  python3 Ferramentas/remake/fotos_rk.py [ids]
"""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cartas_rk import (NOMES, FICH, RAR, CORES_RAR, NOMES_RAR, REMOVIDOS, UI, F_TIT, F_TXT, NOITE, PAINEL, TEXTO,
                       base_de, rgb, mix, meta, meta_pasta, render, chanfro, fonte, placa)
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFilter, ImageChops

W, H = 600, 760
# momento do emote em que a pose fica mais "de poster" (por defeito 0,9 s)
MOMENTO = {}


def fundo(cor, nome, seed):
    rr = random.Random(seed)
    bg = Image.new('RGBA', (W, H), NOITE + (255,)); d = ImageDraw.Draw(bg)
    # foco de luz atrás do piloto (radial, cor da raridade)
    luz = Image.new('L', (W, H), 0); ld = ImageDraw.Draw(luz)
    for k in range(40, 0, -1):
        r = k * 12; ld.ellipse([W / 2 - r, 330 - r * 1.1, W / 2 + r, 330 + r * 1.1], fill=int(200 * (1 - k / 40) ** 1.6))
    bg = Image.composite(Image.new('RGBA', (W, H), mix(cor, NOITE, 0.25) + (255,)), bg, luz.filter(ImageFilter.GaussianBlur(12)))
    d = ImageDraw.Draw(bg)
    # raios a sair do centro (estilo poster de anime)
    for k in range(28):
        a = k / 28 * math.tau + rr.uniform(-0.05, 0.05); a2 = a + 0.06
        p = [(W / 2, 340), (W / 2 + math.cos(a) * 900, 340 + math.sin(a) * 900), (W / 2 + math.cos(a2) * 900, 340 + math.sin(a2) * 900)]
        d.polygon(p, fill=mix(cor, NOITE, 0.55 if k % 2 else 0.7) + (255,))
    bg = bg.filter(ImageFilter.GaussianBlur(1))
    # nome gigante por trás (contorno), na vertical inclinada
    txt = Image.new('RGBA', (H * 2, H * 2), (0, 0, 0, 0)); td = ImageDraw.Draw(txt)
    n = nome.upper(); f = fonte(F_TIT, 150)
    while td.textlength(n, font=f) > H * 1.3 and f.size > 60: f = fonte(F_TIT, f.size - 6)
    for dy in (-170, 0, 170):
        td.text((H, H + dy), n, font=f, anchor='mm', fill=(0, 0, 0, 0), stroke_width=3, stroke_fill=mix(cor, TEXTO, 0.4) + (70 if dy else 120,))
    txt = txt.rotate(76, resample=Image.BICUBIC)
    bg.alpha_composite(txt.crop((H - W // 2, H - H // 2, H - W // 2 + W, H + H // 2)))
    # linhas de velocidade diagonais
    ln = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d2 = ImageDraw.Draw(ln)
    for k in range(34):
        y = rr.uniform(-100, H); x = rr.uniform(-200, W); L = rr.uniform(120, 420)
        d2.line([(x, y), (x + L, y + L * 0.35)], fill=(255, 255, 255, rr.randint(14, 46)), width=rr.choice((2, 3, 5)))
    bg.alpha_composite(ln)
    # chão: faixa de asfalto inclinada em baixo
    ch = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d3 = ImageDraw.Draw(ch)
    d3.polygon([(0, 600), (W, 560), (W, H), (0, H)], fill=(10, 11, 24, 235))
    d3.line([(0, 600), (W, 560)], fill=cor + (255,), width=6)
    for x in range(-40, W, 70): d3.line([(x, 680 - x * 0.067), (x + 36, 680 - (x + 36) * 0.067)], fill=(255, 255, 255, 120), width=5)
    bg.alpha_composite(ch)
    return bg


def foto(st, i):
    pg = st['pg']
    b = base_de(i); cor = rgb(CORES_RAR[RAR[b]])
    # experimenta 4 momentos do emote e fica com a pose mais aberta (mais larga para a altura = mais ação)
    melhor, fig = -1, None
    for t in ([MOMENTO[b]] if b in MOMENTO else (1.1, 1.8)):
        q = dict(items=[dict(id=i, ry=-34, e=100 + b, t=t)], el=-9, fov=34, alpha=True)
        try: render(pg, q, 640, 780, '/tmp/fot_fig.png')
        except Exception as ex:
            # o emote encravou a página: página nova e desiste do emote (fica a pose normal)
            print('  falhou t=%s (%s)' % (t, str(ex)[:60]), flush=True)
            pg.close(); pg = st['pg'] = st['br'].new_page(); break
        f0 = Image.open('/tmp/fot_fig.png').convert('RGBA'); bb = f0.getbbox()
        if not bb: continue
        v = (bb[2] - bb[0]) / max(1, bb[3] - bb[1]) + (0.15 if bb[3] < 710 else 0)   # + salto (pés no ar)
        if v > melhor: melhor, fig = v, f0.crop(bb)
    if fig is None:   # o emote não deu: pose normal
        render(pg, dict(items=[dict(id=i, ry=-34)], el=-9, fov=34, alpha=True), 640, 780, '/tmp/fot_fig.png')
        fig = Image.open('/tmp/fot_fig.png').convert('RGBA'); fig = fig.crop(fig.getbbox())
    fig = fig.rotate(-5, resample=Image.BICUBIC, expand=True)
    k = min(560 / fig.width, 600 / fig.height); fig = fig.resize((max(1, int(fig.width * k)), max(1, int(fig.height * k))), Image.LANCZOS)
    bg = fundo(cor, NOMES[b], i * 31 + 7)
    x = (W - fig.width) // 2; y = 640 - fig.height
    # luz de recorte: contorno da cor da raridade + sombra dura
    a = fig.split()[3]
    aro = Image.new('RGBA', fig.size, cor + (0,)); aro.putalpha(a.filter(ImageFilter.MaxFilter(9)))
    sh = Image.new('RGBA', fig.size, (4, 5, 14, 0)); sh.putalpha(a.point(lambda v: int(v * 0.6)))
    bg.alpha_composite(sh, (x + 14, y + 10)); bg.alpha_composite(aro, (x, y)); bg.alpha_composite(fig, (x, y))
    # vinheta e grão
    vin = Image.new('L', (W, H), 0); vd = ImageDraw.Draw(vin)
    for k2 in range(30): vd.rectangle([k2 * 3, k2 * 3, W - k2 * 3, H - k2 * 3], outline=int(150 * (1 - k2 / 30)))
    bg.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, 255)), (0, 0), ) if False else None
    bg = Image.composite(Image.new('RGBA', (W, H), (6, 7, 18, 255)), bg, vin.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.8)))
    # moldura de cantos cortados
    c = 30; ol = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ol)
    pts = [(c, 2), (W - c, 2), (W - 3, c), (W - 3, H - c), (W - c, H - 3), (c, H - 3), (2, H - c), (2, c), (c, 2)]
    od.line(pts, fill=cor + (255,), width=8)
    bg.alpha_composite(ol); bg.putalpha(chanfro(W, H, c))
    pasta = os.path.join(UI, 'Fotos'); os.makedirs(pasta, exist_ok=True); meta_pasta(pasta)
    out = os.path.join(pasta, '%02d_%s.png' % (i, FICH[i]))
    bg.save(out)
    meta(os.path.join(UI, 'Cartas/00_Paulo.png'), out)
    return out


if __name__ == '__main__':
    ids = [int(x) for x in sys.argv[1].split(',')] if len(sys.argv) > 1 else [i for i in range(len(NOMES)) if i not in REMOVIDOS]
    with sync_playwright() as p:
        br = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        st = dict(br=br, pg=br.new_page())
        for i in ids:
            try: print(foto(st, i), flush=True)
            except Exception as ex:
                print('FALHOU', i, str(ex)[:80], flush=True)
                st['pg'].close(); st['pg'] = br.new_page()
        br.close()

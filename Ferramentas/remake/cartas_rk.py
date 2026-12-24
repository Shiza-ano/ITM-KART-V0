"""REMAKE (18/12/2026) — CARTAS, RETRATOS e CABEÇAS dos pilotos no estilo novo da interface ("RETA").

Molde novo: fundo asfalto-noite com uma faixa inclinada da cor da raridade atrás do piloto, linhas de velocidade,
cantos cortados (sem cantos redondos), placa inclinada com o nome em Bungee e a raridade em Barlow Condensed.
As listas (nomes, ficheiros, raridades, skins) são lidas do próprio jogo (ITMElenco.cs / ITMClasses.cs).

Uso:  python3 Ferramentas/remake/cartas_rk.py [o que: cartas,retratos,cabecas,versoes] [ids]
      (versões = prateado, dourado, possuído, equipa Dino, equipa Magma: só das BASES)
Precisa da pré-visualização (/home/claude/prev) com o elenco gerado pelo personagens_hd.py.
"""
import json, math, os, re, sys, uuid, urllib.parse
sys.path.insert(0, '/home/claude/prev')
import shot  # noqa: F401  (arranca o servidor local)
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFilter, ImageFont

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
UI = os.path.join(R, 'Assets/ITM_Jogo/Resources/ITM_UI/')
F_TIT = os.path.join(R, 'Assets/ITM_Jogo/Resources/ITM_Fonte/Bungee.ttf')
F_TXT = os.path.join(R, 'Assets/ITM_Jogo/Resources/ITM_Fonte/BarlowCondensed-Bold.ttf')

# ---- listas lidas do jogo
_el = open(os.path.join(R, 'Assets/ITM_Personagens/Scripts/ITMElenco.cs')).read()
NOMES = re.findall(r'"([^"]+)"', _el[_el.index('Nomes ='):_el.index('Ficheiros =')])
FICH = re.findall(r'"([^"]+)"', _el[_el.index('Ficheiros ='):_el.index('public static int Total')])
_cl = open(os.path.join(R, 'Assets/ITM_Jogo/Scripts/ITMClasses.cs')).read()
_rar = _cl[_cl.index('static readonly Raridade[] raridade'):_cl.index('// ------------------------------------------------------------ PESO')]
RAR_N = ['Comum', 'Raro', 'SuperRaro', 'Epico', 'Mitico', 'Lendario', 'Celestial']
RAR = [RAR_N.index(x) for x in re.findall(r'Raridade\.(\w+)', _rar.split('{', 1)[1])]
RAR = RAR[:39] + [0] * 52 + RAR[39:43]   # 24/12: bases 91–94 (ITMSkins.Linha)
_gr = _cl[_cl.index('static readonly int[][] Grupos'):]
GRUPOS = [[int(n) for n in g.split(',')] for g in re.findall(r'new\[\] \{ ([\d, ]+) \}', _gr[:_gr.index('};')])]
REMOVIDOS = {7}
NOMES_RAR = ["COMUM", "RARO", "SUPER RARO", "ÉPICO", "MÍTICO", "LENDÁRIO", "CELESTIAL"]
CORES_RAR = ["9AA3AD", "3CB44B", "2F6BEA", "9B4DFF", "E63946", "FFB000", "7FE7FF"]
PASTAS = ["Cartas", "CartasPrata", "CartasOuro", "CartasSombra", "CartasDino", "CartasMagma"]
VERSAO = ["", "PRATEADO", "DOURADO", "POSSUÍDO", "EQUIPA DINO", "EQUIPA MAGMA"]
COR_V = {1: "D9DEE8", 2: "FFD34A", 3: "A15CFF", 4: "5FA8FF", 5: "FF8A3A"}

# paleta RETA (igual à do jogo, ITMUI)
NOITE = (18, 20, 42); PAINEL = (30, 34, 64); LINHA = (59, 65, 117); TEXTO = (242, 243, 255); AMARELO = (255, 225, 77)


def base_de(i):
    for g in GRUPOS:
        if i in g: return g[0]
    return i


def rgb(h): return tuple(int(h[k:k + 2], 16) for k in (0, 2, 4))
def mix(a, b, t): return tuple(int(a[k] + (b[k] - a[k]) * t) for k in range(3))


def meta(ref, novo):
    if os.path.exists(novo + '.meta'): return
    m = open(ref + '.meta').read()
    m = re.sub(r'guid: \w+', 'guid: ' + uuid.uuid5(uuid.NAMESPACE_URL, 'itm-rk/' + os.path.relpath(novo, UI)).hex, m, count=1)
    open(novo + '.meta', 'w').write(m)


def meta_pasta(p):
    if not os.path.exists(p + '.meta'):
        open(p + '.meta', 'w').write("fileFormatVersion: 2\nguid: %s\nfolderAsset: yes\nDefaultImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n" % uuid.uuid5(uuid.NAMESPACE_URL, 'itm-rk/pasta/' + p).hex)


ELENCO = json.load(open('/home/claude/prev/elenco.json')) if os.path.exists('/home/claude/prev/elenco.json') else dict(chars={})


def cabeca(i):
    c = ELENCO['chars'][str(i)]; k = c['rig'].get('cabeca')
    return c['nodes'][k]['nome'] if k in c['nodes'] else ''


def render(pg, q, w, h, out):
    pg.set_viewport_size({'width': w, 'height': h})
    pg.goto('http://localhost:8765/prev/ver.html?q=' + urllib.parse.quote(json.dumps(q)))
    pg.wait_for_function('window.done===true', timeout=int(os.environ.get('ITM_TIMEOUT', '60000')))
    pg.screenshot(path=out, omit_background=True)


def chanfro(w, h, c):
    """máscara com os 4 cantos cortados a 45° (c píxeis)"""
    m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).polygon([(c, 0), (w - c, 0), (w, c), (w, h - c), (w - c, h), (c, h), (0, h - c), (0, c)], fill=255)
    return m


def fundo_reta(w, h, cor, inclinar=-14, faixa=0.42):
    """asfalto-noite + faixa inclinada da cor pedida + linhas de velocidade + grão"""
    bg = Image.new('RGBA', (w, h), NOITE + (255,)); d = ImageDraw.Draw(bg)
    for y in range(h): d.line([(0, y), (w, y)], fill=mix(NOITE, PAINEL, y / h) + (255,))
    # faixa diagonal (a "estrada" da cor da raridade)
    fx = Image.new('RGBA', (w * 2, h * 2), (0, 0, 0, 0)); fd = ImageDraw.Draw(fx)
    L = int(min(w, h) * faixa)
    fd.rectangle([0, h - L // 2, w * 2, h + L // 2], fill=cor + (255,))
    fd.rectangle([0, h - L // 2 - 10, w * 2, h - L // 2 - 4], fill=mix(cor, (255, 255, 255), 0.45) + (255,))
    fd.rectangle([0, h + L // 2 + 4, w * 2, h + L // 2 + 10], fill=mix(cor, (0, 0, 0), 0.35) + (255,))
    # tracejado central (linha da estrada)
    for x in range(0, w * 2, 46): fd.rectangle([x, h - 3, x + 24, h + 3], fill=(255, 255, 255, 120))
    fx = fx.rotate(inclinar, resample=Image.BICUBIC, center=(w, h))
    bg.alpha_composite(fx.crop((w // 2, h // 2 + int(h * 0.06), w // 2 + w, h // 2 + h + int(h * 0.06))))
    # linhas de velocidade
    ln = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ld = ImageDraw.Draw(ln)
    import random
    rr = random.Random(w * 7 + h)
    for k in range(26):
        y = rr.uniform(0, h); x = rr.uniform(-w * 0.2, w); L2 = rr.uniform(w * 0.15, w * 0.5)
        ld.line([(x, y), (x + L2, y - L2 * math.tan(math.radians(-inclinar)))], fill=(255, 255, 255, rr.randint(10, 34)), width=rr.choice((1, 2, 3)))
    bg.alpha_composite(ln)
    # pontos de meio-tom no canto de cima
    pt = Image.new('RGBA', (w, h), (0, 0, 0, 0)); pd = ImageDraw.Draw(pt)
    for gy in range(0, int(h * 0.35), 12):
        for gx in range(0, w, 12):
            rad = max(0.0, 3.2 * (1 - gy / (h * 0.35)) * (1 - gx / w))
            if rad > 0.4: pd.ellipse([gx - rad, gy - rad, gx + rad, gy + rad], fill=cor + (70,))
    bg.alpha_composite(pt)
    return bg


def fonte(caminho, tam): return ImageFont.truetype(caminho, tam)


def placa(img, x0, y0, x1, y1, cor, inclinar=14):
    """paralelogramo inclinado com sombra dura (o 'botão' do estilo RETA)"""
    d = ImageDraw.Draw(img)
    dx = (y1 - y0) * math.tan(math.radians(inclinar))
    d.polygon([(x0 + dx + 6, y0 + 6), (x1 + 6, y0 + 6), (x1 - dx + 6, y1 + 6), (x0 + 6, y1 + 6)], fill=(6, 7, 18, 200))
    d.polygon([(x0 + dx, y0), (x1, y0), (x1 - dx, y1), (x0, y1)], fill=cor)


def etiqueta(img, x, y, txt, cor_f, cor_t, f):
    d = ImageDraw.Draw(img); tw = d.textlength(txt, font=f); h = f.size + 10
    placa(img, x, y, x + tw + 26, y + h, cor_f, 12)
    d.text((x + 13 + tw / 2, y + h / 2), txt, font=f, fill=cor_t, anchor='mm')


def carta(pg, i, v=0):
    W, H = 420, 512
    b = base_de(i); rr = RAR[b]; cr = rgb(CORES_RAR[rr])
    cor = rgb(COR_V[v]) if v else cr
    q = dict(items=[dict(id=i, ry=-22)], el=6, fov=30, alpha=True)
    if v: q.update(var=v, imp=(v == 3 and i in (13, 21)), cabeca=cabeca(i))
    render(pg, q, 840, 900, '/tmp/rkc_fig.png')
    fig = Image.open('/tmp/rkc_fig.png').convert('RGBA').resize((420, 450), Image.LANCZOS)
    bg = fundo_reta(W, H, cor)
    # sombra dura da personagem (deslocada, sem desfocar muito: o estilo é "recortado")
    sh = Image.new('RGBA', fig.size, NOITE + (0,)); sh.putalpha(fig.split()[3].point(lambda a: int(a * 0.55)))
    bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(2)), (10, 8)); bg.alpha_composite(fig, (0, -6))
    # placa do nome (inclinada, cor da raridade) e etiqueta da raridade
    placa(bg, 14, 404, W - 14, 470, cor)
    d = ImageDraw.Draw(bg)
    nome = NOMES[i].upper(); f = fonte(F_TIT, 36)
    while d.textlength(nome, font=f) > W - 80: f = fonte(F_TIT, f.size - 2)
    escuro = sum(cor) > 400
    d.text((W / 2, 437), nome, font=f, fill=NOITE if escuro else TEXTO, anchor='mm')
    etiqueta(bg, 30, 474, NOMES_RAR[rr] + (" · " + VERSAO[v] if v else ""), PAINEL, cor, fonte(F_TXT, 22))
    # número do piloto e marca da skin
    d.text((W - 26, 26), '#%02d' % i, font=fonte(F_TXT, 26), fill=TEXTO + (200,), anchor='rt')
    if b != i: etiqueta(bg, 16, 16, "SKIN · " + NOMES[b].upper(), AMARELO, NOITE, fonte(F_TXT, 20))
    # moldura com os cantos cortados
    m = chanfro(W, H, 26)
    ol = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ol); c = 26
    pts = [(c, 2), (W - c, 2), (W - 3, c), (W - 3, H - c), (W - c, H - 3), (c, H - 3), (2, H - c), (2, c), (c, 2)]
    od.line(pts, fill=cor + (255,), width=6); od.line([(p[0], p[1]) for p in pts], fill=(6, 7, 18, 255), width=2)
    bg.alpha_composite(ol); bg.putalpha(m)
    pasta = os.path.join(UI, PASTAS[v]); os.makedirs(pasta, exist_ok=True); meta_pasta(pasta)
    out = os.path.join(pasta, '%02d_%s.png' % (i, FICH[i]))
    bg.save(out)
    meta(os.path.join(UI, 'Cartas/00_Paulo.png'), out)
    return out


def retrato(pg, i):
    b = base_de(i); cr = rgb(CORES_RAR[RAR[b]])
    render(pg, dict(items=[dict(id=i, ry=-10)], el=4, fov=30, alpha=True), 1372, 1372, '/tmp/rkc_ret.png')
    fig = Image.open('/tmp/rkc_ret.png').convert('RGBA')
    bb = fig.getbbox() or (0, 0, 1372, 1372)
    cy = bb[1] + (bb[3] - bb[1]) * 0.25
    crop = fig.crop((0, int(cy - 330), 1372, int(cy + 356))).resize((686, 343), Image.LANCZOS)
    bg = fundo_reta(686, 343, cr, -10, 0.5)
    sh = Image.new('RGBA', crop.size, NOITE + (0,)); sh.putalpha(crop.split()[3].point(lambda a: int(a * 0.5)))
    bg.alpha_composite(sh, (12, 8)); bg.alpha_composite(crop)
    out = os.path.join(UI, 'Retratos/%02d_%s.png' % (i, FICH[i]))
    bg.convert('RGB').save(out)
    meta(os.path.join(UI, 'Retratos/00_Paulo.png'), out)


SEM_FOCO = {28: 0.72, 75: 0.72, 76: 0.72}


def cabeca_img(pg, i, v=0):
    k = cabeca(i) if i not in SEM_FOCO else ''
    q = dict(items=[dict(id=i, ry=-18)], el=6, fov=26, alpha=True)
    if k: q.update(foco=k, margem=1.15)
    if v: q.update(var=v, imp=(v == 3 and i in (13, 21)), cabeca=cabeca(i))
    render(pg, q, 640, 640, '/tmp/rkc_cab.png')
    fig = Image.open('/tmp/rkc_cab.png').convert('RGBA')
    if not k:
        bb = fig.getbbox(); fig = fig.crop((bb[0], bb[1], bb[2], bb[1] + int((bb[3] - bb[1]) * SEM_FOCO.get(i, 0.4))))
    bb = fig.getbbox()
    if bb: fig = fig.crop(bb)
    L = 256; m = 14
    esc = min((L - 2 * m) / fig.width, (L - 2 * m) / fig.height)
    fig = fig.resize((max(1, int(fig.width * esc)), max(1, int(fig.height * esc))), Image.LANCZOS)
    out = Image.new('RGBA', (L, L), (0, 0, 0, 0))
    pos = ((L - fig.width) // 2, L - m - fig.height)
    a = Image.new('L', (L, L), 0); a.paste(fig.split()[3], pos)
    cont = a.filter(ImageFilter.MaxFilter(9))
    out.paste(NOITE + (255,), (0, 0), cont)
    out.alpha_composite(fig, pos)
    pasta = os.path.join(UI, 'Cabecas'); meta_pasta(pasta)
    pasta = os.path.join(pasta, PASTAS[v].replace('Cartas', '') or 'Normal'); os.makedirs(pasta, exist_ok=True); meta_pasta(pasta)
    dest = os.path.join(pasta, '%02d_%s.png' % (i, FICH[i]))
    out.save(dest)
    meta(os.path.join(UI, 'Cartas/00_Paulo.png'), dest)


def existe_versao(i, v):   # = ITMVariantes.Existe (o Dino, o Magma e o Espectro não têm equipas)
    return not (v >= 4 and base_de(i) in (5, 13, 21))


if __name__ == '__main__':
    oque = sys.argv[1].split(',') if len(sys.argv) > 1 else ['cartas', 'retratos', 'cabecas', 'versoes']
    ids = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else [i for i in range(len(NOMES)) if i not in REMOVIDOS]
    bases = [i for i in ids if base_de(i) == i]
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        pg = b.new_page()
        for i in ids:
            if 'cartas' in oque: carta(pg, i)
            if 'retratos' in oque: retrato(pg, i)
            if 'cabecas' in oque: cabeca_img(pg, i)
            print('feito', i, NOMES[i], flush=True)
        if 'versoes' in oque:
            for i in bases:
                for v in range(1, 6):
                    if not existe_versao(i, v): continue
                    carta(pg, i, v); cabeca_img(pg, i, v)
                print('versões', i, NOMES[i], flush=True)
        b.close()

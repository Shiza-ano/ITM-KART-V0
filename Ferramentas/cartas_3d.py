# v0.9p CARTAS DAS PERSONAGENS feitas a partir dos MODELOS 3D do jogo (todas com o mesmo molde, sem imagens de IA):
# fundo SEMPRE na cor da raridade (v0.9v; a versão só muda a personagem e o selo), raios atrás da personagem, placa com o nome e a raridade, fita "SKIN DE …"
# nas skins e selo da versão (prateado, dourado, possuído, imponente, equipa dino, equipa magma).
# Também refaz os RETRATOS (cabeça e ombros) com o mesmo fundo.
# Precisa da pré-visualização: python3 Ferramentas/personagens_hd.py /home/claude/prev/elenco.json (e three.js em node_modules).
# Uso: python3 Ferramentas/cartas_3d.py [versões, ex.: 0,1,2,3,4,5] [ids, ex.: 0,5,21]
import json, os, re, sys, uuid, urllib.parse, colorsys
sys.path.insert(0, '/home/claude/prev')
import shot  # noqa: F401  (arranca o servidor local)
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFilter, ImageFont

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
UI = os.path.join(RAIZ, 'Assets/ITM_Jogo/Resources/ITM_UI/')
FONTE = os.path.join(RAIZ, 'Assets/ITM_Jogo/Resources/ITM_Fonte/LilitaOne-Regular.ttf')
NOMES = ["Paulo", "Paulo Judo", "Mecha Paulo", "Paulo Animatronic", "Paulo Golden Animatronic", "Dino", "Mecha Dino", "Indian Pride", "Team Dino Guy", "Team Magma Guy", "Mourão", "Jhonny B.", "Santos", "Magma", ".PNG Guy", "MJC", "Francesinha", "João o Sujo", "Vicente", "Santos Gym", "Hélder", "Espectro", "Cria do Rio", "Guna do Porto", "João o Limpo", "Mentelisa", "Dragão Azul", "Gavião", "Coxinha", "Paula", "Mei Vox", "Rui Turbo", "Mei Sakura", "Rui Retro"]
FICH = ["Paulo", "PauloJudo", "MechaPaulo", "PauloAnimatronic", "PauloGolden", "Dino", "MechaDino", "PauloIndianPride", "TeamDinoGuy", "TeamMagmaGuy", "Mourao", "JhonnyB", "Santos", "Magma", "PngGuy", "MJC", "Francesinha", "JoaoSujo", "Vicente", "SantosGym", "Helder", "Espectro", "CriaRio", "GunaPorto", "JoaoLimpo", "Mentelisa", "Dragao", "Gaviao", "Coxinha", "Paula", "MeiVox", "RuiTurbo", "MeiSakura", "RuiRetro"]
RAR = [0, 0, 3, 3, 3, 5, 5, 3, 2, 2, 0, 0, 0, 4, 1, 1, 2, 5, 0, 0, 1, 6, 2, 2, 5, 4, 6, 5, 2, 1, 4, 3, 4, 3]   # = ITMClasses
NOMES_RAR = [0, 0, 3, 3, 3, 5, 5, 3, 2, 2, 0, 0, 0, 4, 1, 1, 2, 5, 0, 0, 1, 6, 2, 2, 5, 4, 6, 5, 2, 1, 4, 3, 4, 3]
CORES_RAR = [0, 0, 3, 3, 3, 5, 5, 3, 2, 2, 0, 0, 0, 4, 1, 1, 2, 5, 0, 0, 1, 6, 2, 2, 5, 4, 6, 5, 2, 1, 4, 3, 4, 3]
SKINS = [[0, 1], [3, 4], [12, 19], [17, 24], [8, 9], [22, 23], [5, 6], [30, 32], [31, 33]]   # = ITMSkins (a primeira é a base)
REMOVIDOS = {7}
PASTAS = ["Cartas", "CartasPrata", "CartasOuro", "CartasSombra", "CartasDino", "CartasMagma"]
VERSAO = ["", "PRATEADO", "DOURADO", "POSSUÍDO", "EQUIPA DINO", "EQUIPA MAGMA"]
# fundo de cada versão (cima, baixo); a normal usa a cor da raridade
FUNDO_V = {1: ("E9EDF3", "6E7787"), 2: ("FFE48A", "A8700C"), 3: ("8A44D0", "12051E"), 4: ("8AB8FF", "102A70"), 5: ("FFA445", "5E1204")}


def base_de(i):
    for g in SKINS:
        if i in g: return g[0]
    return i


def rgb(h): return tuple(int(h[k:k + 2], 16) for k in (0, 2, 4))


def mix(a, b, t): return tuple(int(a[k] + (b[k] - a[k]) * t) for k in range(3))


def nome_versao(i, v):
    if v == 3 and i in (13, 21): return "IMPONENTE"
    if v == 2 and i == 4: return "DIAMANTE"
    if v == 2 and i == 3: return "SOMBRA"
    if v == 1 and i == 3: return "FANTASMA"
    return VERSAO[v]


def meta(ref, novo):
    if os.path.exists(novo + '.meta'): return
    m = open(ref + '.meta').read()
    m = re.sub(r'guid: \w+', 'guid: ' + uuid.uuid4().hex, m, count=1)
    open(novo + '.meta', 'w').write(m)


def meta_pasta(p):
    if not os.path.exists(p + '.meta'):
        open(p + '.meta', 'w').write("fileFormatVersion: 2\nguid: %s\nfolderAsset: yes\nDefaultImporter:\n  externalObjects: {}\n  userData: \n  assetBundleName: \n  assetBundleVariant: \n" % uuid.uuid4().hex)


ELENCO = json.load(open('/home/claude/prev/elenco.json'))


def cabeca(i):
    c = ELENCO['chars'][str(i)]; k = c['rig'].get('cabeca')
    return c['nodes'][k]['nome'] if k in c['nodes'] else ''


def render(pg, q, w, h, out):
    pg.set_viewport_size({'width': w, 'height': h})
    pg.goto('http://localhost:8765/prev/ver.html?q=' + urllib.parse.quote(json.dumps(q)))
    pg.wait_for_function('window.done===true', timeout=60000)
    pg.screenshot(path=out, omit_background=True)


def fundo(w, h, cima, baixo):
    bg = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(bg)
    for y in range(h): d.line([(0, y), (w, y)], fill=mix(cima, baixo, y / (h - 1)) + (255,))
    # raios atrás da personagem (como nos ecrãs do jogo)
    ov = Image.new('RGBA', (w, h), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    cx, cy = w / 2, h * 0.42
    import math
    for k in range(16):
        a0 = k * math.pi * 2 / 16; a1 = a0 + math.pi / 16
        od.polygon([(cx, cy), (cx + math.cos(a0) * w * 1.2, cy + math.sin(a0) * w * 1.2), (cx + math.cos(a1) * w * 1.2, cy + math.sin(a1) * w * 1.2)], fill=(255, 255, 255, 22))
    bg.alpha_composite(ov)
    # brilho por trás da cabeça e vinheta nos cantos
    gl = Image.new('RGBA', (w, h), (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
    gd.ellipse([w * 0.12, h * 0.08, w * 0.88, h * 0.7], fill=(255, 255, 255, 60))
    bg.alpha_composite(gl.filter(ImageFilter.GaussianBlur(w * 0.08)))
    vg = Image.new('L', (w, h), 0); vd = ImageDraw.Draw(vg); vd.rectangle([0, 0, w, h], fill=90); vd.ellipse([-w * 0.25, -h * 0.15, w * 1.25, h * 1.1], fill=0)
    bg.alpha_composite(Image.new('RGBA', (w, h), (0, 0, 0, 255)), (0, 0)) if False else None
    sombra = Image.new('RGBA', (w, h), (0, 0, 0, 0)); sombra.putalpha(vg.filter(ImageFilter.GaussianBlur(30)))
    bg.alpha_composite(sombra)
    return bg


def fita(d, x, y, txt, cor_f, cor_t, f):
    tw = d.textlength(txt, font=f)
    d.rounded_rectangle([x, y, x + tw + 22, y + f.size + 12], radius=(f.size + 12) // 2, fill=cor_f, outline=(16, 20, 60), width=2)
    d.text((x + 11, y + 6 + f.size / 2), txt, font=f, fill=cor_t, anchor='lm')


def carta(pg, i, v):
    W, H = 420, 512
    rr = RAR[base_de(i)]; cr = rgb(CORES_RAR[rr])
    # v0.9v: o fundo é SEMPRE o da raridade (a versão muda só a personagem e o selo), para as cartas ficarem coesas
    cima, baixo = mix(cr, (255, 255, 255), 0.35), mix(cr, (0, 0, 0), 0.5)
    cv = rgb(FUNDO_V[v][0]) if v else cima   # cor do selo da versão
    q = dict(items=[dict(id=i, ry=-22)], el=6, fov=30, alpha=True)
    if v: q.update(var=v, imp=(v == 3 and i in (13, 21)), cabeca=cabeca(i))
    render(pg, q, 840, 900, '/tmp/fig.png')
    fig = Image.open('/tmp/fig.png').convert('RGBA').resize((420, 450), Image.LANCZOS)
    bg = fundo(W, H, cima, baixo)
    # sombra no chão e a personagem
    ch = Image.new('RGBA', (W, H), (0, 0, 0, 0)); cd = ImageDraw.Draw(ch); cd.ellipse([110, 392, 310, 422], fill=(0, 0, 0, 90))
    bg.alpha_composite(ch.filter(ImageFilter.GaussianBlur(6)))
    sh = Image.new('RGBA', fig.size, (0, 0, 0, 0)); sh.putalpha(fig.split()[3].point(lambda a: int(a * 0.35)))
    bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)), (6, 10)); bg.alpha_composite(fig, (0, 0))
    d = ImageDraw.Draw(bg)
    # placa com o nome e a raridade
    d.rounded_rectangle([18, 404, W - 18, H - 18], radius=18, fill=(16, 22, 70, 240), outline=cr + (255,), width=3)
    nome = NOMES[i].upper(); f = ImageFont.truetype(FONTE, 44)
    while d.textlength(nome, font=f) > W - 70: f = ImageFont.truetype(FONTE, f.size - 2)
    d.text((W / 2, 440), nome, font=f, fill='white', anchor='mm', stroke_width=2, stroke_fill=(8, 10, 34))
    d.text((W / 2, 476), NOMES_RAR[rr], font=ImageFont.truetype(FONTE, 22), fill=cr, anchor='mm', stroke_width=2, stroke_fill=(8, 10, 34))
    fs = ImageFont.truetype(FONTE, 20)
    b = base_de(i)
    if b != i: fita(d, 16, 16, "SKIN DE " + NOMES[b].upper(), (255, 210, 63), (20, 24, 60), fs)
    if v:
        t = nome_versao(i, v); tw = d.textlength(t, font=fs)
        fita(d, W - 16 - tw - 22, 16 if b == i else 54, t, cv, (20, 24, 60) if sum(cv) > 380 else (255, 255, 255), fs)
    # moldura
    mol = Image.new('RGBA', (W, H), (0, 0, 0, 0)); md = ImageDraw.Draw(mol)
    md.rounded_rectangle([1, 1, W - 2, H - 2], radius=26, outline=(16, 20, 60, 255), width=4)
    md.rounded_rectangle([5, 5, W - 6, H - 6], radius=22, outline=cr + (255,), width=5)
    bg.alpha_composite(mol)
    # cantos transparentes
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, W - 1, H - 1], radius=26, fill=255)
    bg.putalpha(m)
    pasta = os.path.join(UI, PASTAS[v]); os.makedirs(pasta, exist_ok=True); meta_pasta(pasta)
    out = os.path.join(pasta, '%02d_%s.png' % (i, FICH[i]))
    bg.save(out, optimize=True)
    meta(os.path.join(UI, 'Cartas/00_Paulo.png'), out)
    return out


def retrato(pg, i):
    rr = RAR[base_de(i)]; cr = rgb(CORES_RAR[rr])
    c = ELENCO['chars'][str(i)]
    render(pg, dict(items=[dict(id=i, ry=-10)], el=4, fov=30, alpha=True), 1372, 1372, '/tmp/ret.png')
    fig = Image.open('/tmp/ret.png').convert('RGBA')
    bb = fig.getbbox() or (0, 0, 1372, 1372)
    alto = bb[3] - bb[1]
    # cabeça e ombros: o terço de cima da personagem
    cy = bb[1] + alto * 0.25
    crop = fig.crop((0, int(cy - 330), 1372, int(cy + 356))).resize((686, 343), Image.LANCZOS)
    bg = fundo(686, 343, mix(cr, (255, 255, 255), 0.35), mix(cr, (0, 0, 0), 0.45))
    bg.alpha_composite(crop)
    out = os.path.join(UI, 'Retratos/%02d_%s.png' % (i, FICH[i]))
    bg.convert('RGB').save(out)
    meta(os.path.join(UI, 'Retratos/00_Paulo.png'), out)


SEM_FOCO = {28: 0.72}   # a Coxinha: a cara está no corpo, não no osso da cabeça
EXISTE_EQ = lambda i, v: not (v >= 4 and base_de(i) in (5, 13, 21))   # = ITMVariantes.Existe


def cabeca_img(pg, i, v):
    """v0.9p: só a CABEÇA da personagem (com chifres/óculos da versão), fundo transparente e contorno escuro (garagem)."""
    k = cabeca(i) if i not in SEM_FOCO else ''
    q = dict(items=[dict(id=i, ry=-18)], el=6, fov=26, alpha=True)
    if k: q.update(foco=k, margem=1.15)
    if v: q.update(var=v, imp=(v == 3 and i in (13, 21)), cabeca=cabeca(i))
    render(pg, q, 640, 640, '/tmp/cab.png')
    fig = Image.open('/tmp/cab.png').convert('RGBA')
    if not k:   # sem osso da cabeça: o terço de cima da figura
        bb = fig.getbbox(); fig = fig.crop((bb[0], bb[1], bb[2], bb[1] + int((bb[3] - bb[1]) * SEM_FOCO.get(i, 0.4))))
    bb = fig.getbbox()
    if bb: fig = fig.crop(bb)
    L = 256; m = 14
    esc = min((L - 2 * m) / fig.width, (L - 2 * m) / fig.height)
    fig = fig.resize((max(1, int(fig.width * esc)), max(1, int(fig.height * esc))), Image.LANCZOS)
    out = Image.new('RGBA', (L, L), (0, 0, 0, 0))
    pos = ((L - fig.width) // 2, L - m - fig.height)
    a = Image.new('L', (L, L), 0); a.paste(fig.split()[3], pos)
    cont = a.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(1.2))
    out.paste((14, 16, 48, 255), (0, 0), cont)
    out.alpha_composite(fig, pos)
    pasta = os.path.join(UI, 'Cabecas'); os.makedirs(pasta, exist_ok=True); meta_pasta(pasta)
    pasta = os.path.join(pasta, PASTAS[v].replace('Cartas', '') or 'Normal'); os.makedirs(pasta, exist_ok=True); meta_pasta(pasta)
    dest = os.path.join(pasta, '%02d_%s.png' % (i, FICH[i]))
    out.save(dest, optimize=True)
    meta(os.path.join(UI, 'Cartas/00_Paulo.png'), dest)


if __name__ == '__main__':
    vs = [int(x) for x in sys.argv[1].split(',')] if len(sys.argv) > 1 else list(range(6))
    ids = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else [i for i in range(len(NOMES)) if i not in REMOVIDOS]
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
        pg = b.new_page()
        for v in vs:
            for i in ids:
                if v == -1: retrato(pg, i)
                elif v <= -10:   # cabeças: -10 = normal, -11 = prateada, ... -15 = equipa magma
                    if EXISTE_EQ(i, -10 - v): cabeca_img(pg, i, -10 - v)
                else:
                    if EXISTE_EQ(i, v): carta(pg, i, v)
            print('versão', v, 'feita', flush=True)
        b.close()

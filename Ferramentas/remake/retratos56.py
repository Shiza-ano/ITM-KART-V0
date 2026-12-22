"""22/12: cartas, cabeças, retratos, fotos, ícones de karts e de decoração a partir das imagens do ESTÚDIO do Unity (ordem "estudio").
python3 retratos56.py PASTA_DO_ESTUDIO [oque: cartas,retratos,cabecas,versoes,fotos,karts,deco] [ids]"""
import sys, types, os
E = sys.argv[1]
class _P:                                   # os scripts antigos abriam um navegador; aqui não é preciso
    def __getattr__(s, n): return lambda *a, **k: None
for n in ('shot', 'playwright', 'playwright.sync_api'): m = types.ModuleType(n); m.sync_playwright = _P; sys.modules[n] = m
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
argv = sys.argv; sys.argv = ['x']
import cartas_rk as C, fotos_rk as F
from PIL import Image, ImageFilter
sys.argv = argv
PESC = {}
for l in open(os.path.join(E, 'lista.txt')):
    q = l.split()
    if q and q[0] == 'c': PESC[int(q[1]), int(q[2])] = float(q[3])

def limpa(im):                              # bordas meio transparentes sem halo preto
    return im

def abre(n): return limpa(Image.open(os.path.join(E, n + '.png')).convert('RGBA'))

def render(pg, q, w, h, out):
    i = q['items'][0]['id']; v = q.get('var', 0)
    if q.get('el') == -9: im = abre('f_%d' % i)
    else:
        im = abre('c_%d_%d' % (i, v))
        if q.get('fov') == 26:              # cabeça: do pescoço para cima
            y = int(im.height * (1 - PESC.get((i, v), .45))) + 14; a = im.split()[3]
            corte = Image.new('L', im.size, 0); corte.paste(255, (0, 0, im.width, y)); from PIL import ImageChops
            im.putalpha(ImageChops.multiply(a, corte.filter(ImageFilter.GaussianBlur(3))))
            if v:                           # só a cabeça: sem as faíscas soltas das versões
                import numpy as np; from scipy import ndimage as nd; A = np.array(im); L, n = nd.label(A[..., 3] > 60)
                if n > 1: m = nd.binary_dilation(L == 1 + np.argmax(nd.sum(np.ones_like(L), L, range(1, n + 1))), iterations=2); A[~m] = 0; im = Image.fromarray(A)
            im.save(out); return
    bb = im.getbbox() or (0, 0) + im.size; im = im.crop(bb)
    if w == h:                              # retrato: a cabeça enche a faixa (metade de cima)
        k = min(w * .8 / im.width, h * .8 / im.height)
    else: k = min(w * .94 / im.width, h * .9 / im.height)
    im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS); o = Image.new('RGBA', (w, h), (0, 0, 0, 0)); o.paste(im, ((w - im.width) // 2, h - im.height - int(h * .04)), im); o.save(out)

C.render = F.render = render
C.cabeca = lambda i: 'Cabeca'
C.SEM_FOCO = {}

def feito(p): return os.path.exists(os.path.join(E, p + '.png'))

def icone(orig, pasta, nome, W, H):
    im = abre(orig); bb = im.getbbox(); 
    if not bb: return
    im = im.crop(bb); k = min(W * .94 / im.width, H * .94 / im.height); im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS)
    o = Image.new('RGBA', (W, H), (0, 0, 0, 0)); o.paste(im, ((W - im.width) // 2, (H - im.height) // 2), im); p = os.path.join(C.UI, pasta); os.makedirs(p, exist_ok=True); C.meta_pasta(p)
    f = os.path.join(p, nome + '.png'); o.save(f); C.meta(os.path.join(C.UI, 'Cartas/00_Paulo.png'), f)

if __name__ == '__main__':
    oque = argv[2].split(',') if len(argv) > 2 else 'cartas,retratos,cabecas,versoes,fotos,karts,deco'.split(',')
    ids = [int(x) for x in argv[3].split(',')] if len(argv) > 3 else [i for i in range(len(C.NOMES)) if i not in C.REMOVIDOS and feito('c_%d_0' % i)]
    for i in ids:
        if 'cartas' in oque: C.carta(None, i)
        if 'retratos' in oque: C.retrato(None, i)
        if 'cabecas' in oque: C.cabeca_img(None, i)
        if 'fotos' in oque and feito('f_%d' % i): F.foto(dict(pg=None), i)
        if 'versoes' in oque and C.base_de(i) == i:
            for v in range(1, 6):
                if C.existe_versao(i, v) and feito('c_%d_%d' % (i, v)): C.carta(None, i, v); C.cabeca_img(None, i, v)
        print(i, C.NOMES[i], flush=True)
    for f in sorted(os.listdir(E)):
        if f.startswith('k_') and 'karts' in oque: icone(f[:-4], 'Karts', f[2:-4], 384, 288)
        if f.startswith('d_') and 'deco' in oque: icone(f[:-4], 'Deco', f[2:-4], 256, 256)

"""21/12/2026 (noite) — RELEVO A SÉRIO À VOLTA DAS PISTAS (heightmaps do "Terrain Sample" do Augusto).

Carimba montanhas/cristas/vulcões REAIS (heightmaps de 16 bits do pacote Terrain Asset Pack) na faixa de fora do mapa,
para o horizonte deixar de ser plano. Regras para NUNCA estragar a pista nem o cenário:
  - o relevo só cresce a mais de D0 m da berma (força 0) e chega à força toda a D1 m (suave, smoothstep);
  - perto de qualquer objeto do mapa (casas, árvores, rochas, postes...) também não mexe (força 0 até 6 m, toda a 25 m);
  - debaixo de água (abaixo do nível do mar do mapa) não mexe;
  - só SOBE o terreno (nunca o baixa), e o hmax do mapa é aumentado se for preciso.
As encostas íngremes passam para a camada de rocha do mapa e os picos dos mapas de neve ficam com neve.
O original fica em Ferramentas/remake/relevo_original/<mapa>_altura.bytes (e volta antes de cada corrida: dá para repetir).
Uso: python3 Ferramentas/remake/relevo_montanhas.py [mapa ...]     Pré-visualização: --prev (PNG em /tmp/relevo_<mapa>.png)
"""
import json, math, os, sys, random, shutil
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from scipy.ndimage import zoom, gaussian_filter

AQUI = os.path.dirname(os.path.abspath(__file__))
PASTA = os.path.join(AQUI, '..', '..', 'Assets', 'ITM_Jogo', 'Editor', 'Mapas')
ORIG = os.path.join(AQUI, 'relevo_original')
HM = os.path.join(AQUI, 'heightmaps')          # PNG 16 bits (cópias pequenas dos heightmaps do pacote)

# mapa: (carimbos, altura máx. das montanhas em m, D0, D1, camada de rocha, camada de neve no topo ou None)
MAPAS = {
    'ITM_Canyon':          (['Canyon03', 'Ridge02', 'Mountain06'], 55, 45, 110, 'rk_rocha', None),
    'ITM_Batalha':         (['Volcano01', 'Mountain04', 'Ridge02'], 70, 45, 110, 'rocha_vulcanica', None),
    'ITM_Natal':           (['Mountain01', 'Mountain04', 'Mountain06'], 80, 45, 110, 'gelo', 'neve'),
    'ITM_Espectro':        (['Volcano01', 'Ridge02', 'Mountain02'], 75, 45, 110, 'rocha_vulcanica', None),
    'ITM_ClubeLiteratura': (['Mountain01', 'Mountain06'], 70, 55, 130, 'rk_terra', None),
    'ITM_CavesGaia':       (['Mountain02', 'Ridge02'], 50, 45, 110, 'rk_terra', None),
    'ITM_Arena':           (['Mountain04', 'Mountain06'], 45, 50, 120, 'rk_betao', None),
}


def carimbo(nome, tam):
    I = Image.open(os.path.join(HM, nome + '.png')); a = np.array(I).astype(float)
    a = (a - a.min()) / max(1e-6, a.max() - a.min())
    a = zoom(a, tam / a.shape[0], order=1)[:tam, :tam]
    # bordas a zero (o carimbo não pode ter "paredes")
    y, x = np.mgrid[0:a.shape[0], 0:a.shape[1]]; c = (a.shape[0] - 1) / 2
    r = np.hypot(x - c, y - c) / c
    return a * np.clip((1 - r) / 0.35, 0, 1) ** 1.5


def fazer(nome, prev=False, seed=5):
    carimbos, amp, D0, D1, rocha, neve = MAPAS[nome]
    f = os.path.join(PASTA, nome + '.json'); d = json.load(open(f)); t = d['terreno']
    fa = os.path.join(PASTA, nome + '_altura.bytes'); fc = os.path.join(PASTA, nome + '_camadas.bytes')
    os.makedirs(ORIG, exist_ok=True)
    for src in (fa, fc):
        bk = os.path.join(ORIG, os.path.basename(src))
        if not os.path.exists(bk): shutil.copy(src, bk)
        else: shutil.copy(bk, src)   # volta ao original antes de carimbar outra vez
    if 'relevo_orig' in d: t['hmin'], t['hmax'] = d['relevo_orig']
    d['relevo_orig'] = [t['hmin'], t['hmax']]
    n = t['res']; H = np.frombuffer(open(fa, 'rb').read(), '<u2').reshape(n, n).astype(float) / 65535 * (t['hmax'] - t['hmin']) + t['hmin']
    C = np.frombuffer(open(fc, 'rb').read(), np.uint8).reshape(n, n, 4).astype(float)
    passo = t['tam'] / (n - 1)
    zz, xx = np.mgrid[0:n, 0:n]; X = t['x0'] + xx * passo; Z = t['z0'] + zz * passo
    A = np.array(d['amostras'], float).reshape(-1, 4)
    dd, ii = cKDTree(A[:, [0, 2]]).query(np.c_[X.ravel(), Z.ravel()]); dp = (dd - A[ii, 3]).reshape(n, n)
    obs = np.array([o['p'][::2] for o in d['objs'] if 'p' in o and o['t'] not in ('moeda', 'chevron', 'caixa')] or [[1e9, 1e9]])
    do, _ = cKDTree(obs).query(np.c_[X.ravel(), Z.ravel()]); do = do.reshape(n, n)
    agua = (json.loads(d['extra']) if isinstance(d.get('extra'), str) else (d.get('extra') or {})).get('agua', -999)
    ss = lambda v, a, b: np.clip((v - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((v - a) / (b - a), 0, 1))
    w = ss(dp, D0, D1) * ss(do, 6, 25) * (H > agua + 0.5)
    # campo de montanhas: carimbos espalhados na faixa de fora (onde w é forte)
    rnd = random.Random(seed); M = np.zeros((n, n))
    cand = np.argwhere(w > 0.9)
    if len(cand) == 0: print(nome, 'sem espaço para relevo'); return
    for k in range(9):
        cz, cx = cand[rnd.randrange(len(cand))]
        tam = int(n * rnd.uniform(0.45, 0.8)); s = carimbo(rnd.choice(carimbos), tam) * amp * rnd.uniform(0.55, 1.0)
        z0, x0 = cz - tam // 2, cx - tam // 2
        za, xa = max(0, z0), max(0, x0); zb, xb = min(n, z0 + tam), min(n, x0 + tam)
        M[za:zb, xa:xb] = np.maximum(M[za:zb, xa:xb], s[za - z0:zb - z0, xa - x0:xb - x0])
    M = gaussian_filter(M, 2.0)
    Hn = H + M * w
    # camadas: encostas íngremes -> rocha; picos -> neve (só nos sítios mexidos)
    cam = json.loads(d['extra'])['camadas'] if isinstance(d.get('extra'), str) else d['extra']['camadas']
    gz, gx = np.gradient(Hn, passo); dec = np.hypot(gx, gz)
    mex = (M * w) > 1.0
    def pintar(idx, mask):
        C[mask] = 0; C[mask, idx] = 255
    if rocha in cam: pintar(cam.index(rocha), mex & (dec > 0.55))
    if neve and neve in cam: pintar(cam.index(neve), mex & (Hn > H + amp * 0.45))
    hmax = max(t['hmax'], float(Hn.max()) + 1)
    t['hmax'] = round(hmax, 2)
    q = np.clip((Hn - t['hmin']) / (t['hmax'] - t['hmin']) * 65535, 0, 65535).astype('<u2')
    open(fa, 'wb').write(q.tobytes()); open(fc, 'wb').write(np.clip(C, 0, 255).astype(np.uint8).tobytes())
    json.dump(d, open(f, 'w'), ensure_ascii=False)
    # verificação: a pista não mexeu (nenhuma célula a menos de D0 m da berma)
    mexeu_pista = float(np.abs(Hn - H)[dp < D0].max()) if np.any(dp < D0) else 0.0
    print('%-20s montanhas até %.0f m · hmax %.0f · alteração junto à pista: %.3f m' % (nome, float((M * w).max()), hmax, mexeu_pista))
    if prev:
        ls = np.clip(0.6 + (gx * -0.7 + gz * 0.7) * 0.8, 0, 1)
        img = np.stack([ls * 200 + 30 * (dp < 0), ls * 200, ls * 200], -1)
        img[dp < 0] = [60, 60, 70]
        Image.fromarray(np.flipud(img.astype(np.uint8))).resize((600, 600)).save('/tmp/relevo_%s.png' % nome)


if __name__ == '__main__':
    prev = '--prev' in sys.argv
    alvo = [a for a in sys.argv[1:] if not a.startswith('--')] or list(MAPAS)
    for m in alvo: fazer(m, prev)

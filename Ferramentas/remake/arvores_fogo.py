"""22/12: (1) árvores feitas de bolas verdes num pau -> árvores a sério (as dos pacotes: 'arvore' / 'pinheiro'); (2) cones amarelos/laranja que
faziam de fogo -> 'g_fogo' (labaredas); (3) texturas da labareda. Corre por cima dos JSON; repetir não estraga."""
import json, glob, math, os, uuid, collections, random
import numpy as np, cv2
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../Assets/ITM_Jogo'); rgb = lambda c: ((c >> 16) & 255, (c >> 8) & 255, c & 255)
FOGO = {0xff7a1a, 0xffd23f, 0xff8a20, 0xff5a14}; FM = ('ITM_Autodestruicao', 'ITM_Batalha', 'ITM_Reentrada', 'ITM_RioLava')
def verde(o): r, g, b = rgb(o['c']); return g > r * 1.15 and g > b * 1.15
def castanho(o): r, g, b = rgb(o['c']); return r > b * 1.25 and r < 190
for f in sorted(glob.glob(R + '/Editor/Mapas/*.json')):
    n = os.path.basename(f)[:-5]; d = json.load(open(f)); O = d['objs']; rnd = random.Random(n); fora = set(); novos = []; nf = na = np_ = 0
    if n in FM:
        for o in O:
            if o['t'] in ('g_cone', 'g_pir') and o['c'] & 0x1000000 and (o['c'] & 0xffffff) in FOGO and o['s'][1] > 0: o['t'] = 'g_fogo'; o['s'] = [round(o['s'][0] * 1.15, 2), round(o['s'][1] * 1.2, 2), round(o['s'][2] * 1.15, 2)]; o['r'] = round(rnd.uniform(0, 360), 1); nf += 1
    V = [o for o in O if o['t'] == 'g_esf' and verde(o) and o['s'][0] > 1.8]; T = [o for o in O if o['t'] in ('g_cil', 'g_caixa') and castanho(o) and o['s'][1] > 1.2 and max(o['s'][0], o['s'][2]) < 2.6]
    G = collections.defaultdict(list); copa = collections.defaultdict(list)
    for t in T: G[(round(t['p'][0] / 4), round(t['p'][2] / 4))].append(t)
    for v in V:
        k = (round(v['p'][0] / 4), round(v['p'][2] / 4)); L = [(math.hypot(t['p'][0] - v['p'][0], t['p'][2] - v['p'][2]), id(t), t) for i in (-1, 0, 1) for j in (-1, 0, 1) for t in G.get((k[0] + i, k[1] + j), [])]
        L = [q for q in L if q[0] < max(1.2, v['s'][0] * .45)]
        if L: copa[min(L)[1]].append(v)
    for t in T:
        vs = copa.get(id(t))
        if not vs: continue
        alt = max(v['p'][1] + v['s'][1] for v in vs) - t['p'][1]; fora |= {id(t)} | {id(v) for v in vs}; p = t['p']; r = round(rnd.uniform(0, 360), 1)
        if alt > 15 and 'Rio' not in n: novos.append(dict(t='pinheiro', p=p, r=r, s=[round(alt * .4, 2), round(alt, 2), 1.0], c=0)); np_ += 1
        else: novos.append(dict(t='arvore', p=p, r=r, s=[1.0, round(min(2.6 if 'Rio' in n else 1.7, max(.55, alt / 7.2)), 3), 1.0], c=0)); na += 1
    if nf or novos:
        d['objs'] = [o for o in O if id(o) not in fora] + novos; json.dump(d, open(f, 'w'), ensure_ascii=False, separators=(',', ':')); print(n, 'labaredas', nf, '· árvores', na, '· pinheiros', np_)
T = R + '/Favela/Texturas/'; H, W = 256, 256; v = np.linspace(1, 0, H)[:, None]; u = np.arange(W)[None] / W   # v=0 na base
o = v + .07 * np.sin(u * 6 * 2 * np.pi + v * 9) + .04 * np.sin(u * 14 * 2 * np.pi - v * 15)
xs = [-.2, .12, .35, .62, .85, 1.2]; cs = np.array([[255, 246, 190], [255, 226, 90], [255, 160, 30], [246, 86, 16], [190, 30, 10], [120, 14, 8]], float)
im = np.dstack([np.interp(o, xs, cs[:, k]) for k in (2, 1, 0)]); cv2.imwrite(T + 'labareda.png', im.astype('u1')); m = T + 'labareda.png.meta'
if not os.path.exists(m): t = open(T + 'gelo.png.meta').read(); open(m, 'w').write(t.replace(t.split('guid: ')[1].split('\n')[0], uuid.uuid4().hex))

"""python3 pista_livre.py [--tira] ITM_X... : peças com colisor cuja caixa (até 3 m de altura) entra na estrada; --tira apaga-as do JSON"""
import sys, json, math, struct, numpy as np
from mapa56 import KR
from scipy.spatial import cKDTree
_V = {}
def verts(n):
    if n not in _V:
        b = open(KR + 'kr_' + n + '.bytes', 'rb').read(); nv = struct.unpack('<i', b[4:8])[0]; a = np.frombuffer(b, dtype=[('f', '<f4', 8), ('c', 'u1', 4)], count=nv, offset=12)['f'][:, :3]; _V[n] = np.unique(a.round(1), axis=0)
    return _V[n]
tira = '--tira' in sys.argv
for m in [a for a in sys.argv[1:] if a[0] != '-']:
    f = '../../../Assets/ITM_Jogo/Editor/Mapas/%s.json' % m; txt = open(f).read(); d = json.loads(txt); a = np.array(d['amostras'], float).reshape(len(d['amostras']) // 4 if not isinstance(d['amostras'][0], list) else len(d['amostras']), -1); T = cKDTree(a[:, [0, 2]]); mau = []
    for i, o in enumerate(d['objs']):
        if not o['t'].startswith('g_kr:') or not o.get('c'): continue
        try: v = verts(o['t'][5:])
        except FileNotFoundError: continue
        s = o['s']; r = math.radians(o['r']); x, y, z = v[:, 0] * s[0], v[:, 1] * s[0], v[:, 2] * s[0]; X = o['p'][0] + x * math.cos(r) + z * math.sin(r); Z = o['p'][2] - x * math.sin(r) + z * math.cos(r); Y = o['p'][1] + y; q, k = T.query(np.c_[X, Z]); dy = Y - a[k, 1]; bad = (q < a[k, 3] - .15) & (dy > .12) & (dy < 3)
        if bad.any(): j = np.argmin(np.where(bad, q, 99)); mau.append(i); print(m, o['t'][5:], 'amostra', k[j], 'a %.1f m do eixo (meia-largura %.1f)' % (q[j], a[k[j], 3]))
    print(m, len(mau), 'peças na estrada')
    if tira and mau: d['objs'] = [o for i, o in enumerate(d['objs']) if i not in set(mau)]; open(f, 'w').write(json.dumps(d, separators=(',', ':'), ensure_ascii=False))

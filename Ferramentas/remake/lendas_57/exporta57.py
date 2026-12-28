"""LENDAS 5.7 aprovadas pelo Augusto (28/12) -> jogo (só o nível 5). python3 exporta57.py [--so-ver] kart...
Verifica: peças soltas (tira-as e avisa) e volante livre (1 cm de folga a tudo). O vidro vai numa submalha própria, transparente."""
import sys, os, glob, importlib
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ)
from chapa import *
import exporta_k as E
from exporta_k import tira, pts, ligadas, PASTA, struct
for f in sorted(glob.glob(AQ + '/l57_*.py')): importlib.import_module(os.path.basename(f)[:-3])
APROVADOS = 'colegio trono treno motaneve vulcao fusca diligencia jdm nave coroa'.split()
for n in ('rodas', 'volante', 'habit', 'fundo', 'banco'):
    f = getattr(C, n)
    def g(s, *a, _f=f, _n=n, **k):
        ant = E.TAG[0]; E.TAG[0] = E.TAG[0] or _n; r = _f(s, *a, **k); E.TAG[0] = ant; return r
    setattr(C, n, g)
def grava2(nome, G):
    """G: [(material, [malhas])] -> uma submalha por material"""
    A = b''; nt = 0; subs = b''; k = 0
    for m, Q in G:
        Q = [q for q in Q if q]
        if not Q: continue
        V_, N, C_, U = (np.concatenate([q[i] for q in Q]) for i in range(4)); K_ = np.concatenate([V_.round(2), N.round(2), C_.round(2), U.round(2)], 1).astype('f4') + 0.; _, i1, inv = np.unique(K_.view(np.dtype((np.void, K_.dtype.itemsize * K_.shape[1]))).ravel(), return_index=True, return_inverse=True)
        a = np.zeros(len(i1), dtype=[('f', '<f4', 8), ('c', 'u1', 4)]); a['f'][:, :3] = V_[i1]; a['f'][:, 3:6] = N[i1]; a['f'][:, 6:] = U[i1]; a['c'][:, :3] = np.round(C_[i1] * 255); a['c'][:, 3] = 255; I = inv.ravel().reshape(-1, 3); I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]
        I = (I.ravel() + nt).astype('<i4'); A += a.tobytes(); nt += len(a); mb = m.encode(); subs += struct.pack('<i', len(mb)) + mb + struct.pack('<i', len(I)) + I.tobytes(); k += 1; print('  ', nome, m, len(I) // 3, 't')
    open(os.path.join(PASTA, nome + '.bytes'), 'wb').write(b'ITM1' + struct.pack('<ii', nt, k) + A + subs)
tr = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
def corta(O, lim, livre=90):
    """alvo de cada peça: as pequenas ficam inteiras, as grandes repartem o resto"""
    T = [tr(o) for o in O]; peq = sum(t for t in T if t <= livre); gr = sum(t for t in T if t > livre); q = min(1, (lim - peq) / max(1, gr)); return [t if t <= livre else max(livre, int(t * q)) for t in T]
def faz57(k, ver=False):
    tinta = dict(zip(('corpo', 'det', 'escuro', 'jante', 'neon'), KG.PINTURAS.get(k, KG.PINTURAS['itm']))); tinta.update(TINTA[k]); s = fazer(k); T = lambda o: o.get('tag', ''); mt = lambda o: o.data.materials[0].name.split('.')[0] if o.data.materials else ''
    rod = [o for o in s.pecas if T(o) == 'rodas']; res = [o for o in s.pecas if T(o) != 'rodas' and len(o.data.polygons)]
    base = [i for i, o in enumerate(res) if o is s.corpo or T(o) in ('habit', 'fundo')]; ok = ligadas(res, base, 1.3); solta = [o for i, o in enumerate(res) if i not in ok]
    if solta: print('  SOLTAS', k, len(solta), [(T(o), mt(o), pts(o).mean(0).round().tolist(), tr(o)) for o in solta][:14])
    # volante: distância do aro a tudo o resto
    vol = [o for o in res if T(o) == 'volante']
    if vol:
        P = pts(vol[0]); pior = {}
        for o in res:
            if T(o) == 'volante': continue
            q = pts(o)
            if (q.min(0) - 3 > P.max(0)).any() or (q.max(0) + 3 < P.min(0)).any(): continue
            mi = o.matrix_world.inverted(); d = 99
            for x in P[::2]:
                r, l, nn, _ = o.closest_point_on_mesh(mi @ V(x)); d = min(d, (o.matrix_world @ l - V(x)).length)
            if d < 1.0: pior[(T(o), mt(o), str(q.mean(0).round().tolist()))] = round(d, 2)
        print('  VOLANTE', 'TOCA EM ' + str(pior) if pior else 'livre')
    print('  total', sum(map(tr, res)), 'rodas', sum(map(tr, rod)))
    if ver: return
    cen = lambda o: (pts(o).min(0) + pts(o).max(0)) / 2
    for nm in 'ft':
        f_ = os.path.join(PASTA, f'roda_l5_{k}_{nm}.bytes')
        if rod: (y, z, R, W, x) = RF if nm == 'f' else RT; O = [o for o in rod if cen(o)[0] > 0 and (cen(o)[1] > 0) == (nm == 'f')]; E.grava(f'roda_l5_{k}_{nm}', [tira(o, tinta, alvo=a) for o, a in zip(O, corta(O, 3000, 60))], (x, z, y))
    fica = [o for i, o in enumerate(res) if i in ok]; vd = [o for o in fica if (mt(o) == 'vidro_claro' or k == 'nave' and mt(o) == 'vidro' and T(o) != 'volante' and abs(cen(o)[0]) < 5)]; op = [o for o in fica if o not in vd]
    grava2(f'kg_{k}_5', [('vivo', [tira(o, tinta, alvo=a) for o, a in zip(op, corta(op, 40000))]), ('vidro_claro', [tira(o, tinta) for o in vd])])
if __name__ == '__main__':
    ver = '--so-ver' in sys.argv
    for k in [a for a in sys.argv[1:] if a[0] != '-'] or APROVADOS:
        print(k, flush=True)
        try: faz57(k, ver)
        except Exception: import traceback; traceback.print_exc(); print('FALHOU', k)

# Abre um mapa JÁ FEITO (JSON + alturas) como se fosse um Mapa do mapas_base, para lhe acrescentar peças com o Kit
# sem o refazer de raiz (Porto e Pizzaria não têm gerador). As peças novas levam a marca "v07": correr outra vez
# tira as anteriores primeiro (não duplica).
import json, os
import numpy as np
from scipy.spatial import cKDTree
from mapas_base import PASTA, hexi

class PistaJSON:
    def __init__(s, d):
        A = np.array(d['amostras'], float).reshape(-1, 4)
        s.P = A[:, :3]; s.W = A[:, 3]; s.N = len(A)
        F = np.roll(s.P, -2, 0) - np.roll(s.P, 2, 0); F[:, 1] = 0
        s.F = F / np.linalg.norm(F, axis=1)[:, None]
        s.D = np.stack([s.F[:, 2], np.zeros(s.N), -s.F[:, 0]], 1)
        s.yaw = np.degrees(np.arctan2(s.F[:, 0], s.F[:, 2]))
        s.flags = np.array(d['flags'], int)
        s.arvore = cKDTree(s.P[:, [0, 2]])
    def ponto(s, i, lat=0.0, alto=0.0):
        i %= s.N
        p = s.P[i] + s.D[i] * lat
        return [float(p[0]), float(p[1] + alto), float(p[2])]

class MapaJSON:
    def __init__(s, nome, marca='v07'):
        s.nome = nome; s.marca = marca
        s.caminho = os.path.join(PASTA, nome + '.json')
        s.d = json.load(open(s.caminho))
        s.d['objs'] = [o for o in s.d['objs'] if not o.get(marca)]
        s.pista = PistaJSON(s.d)
        t = s.d['terreno']
        s.ter = t if t.get('res', 0) > 0 else None
        if s.ter:
            a = np.fromfile(os.path.join(PASTA, nome + '_altura.bytes'), dtype='<u2').astype(float) / 65535
            s.H = (a * (t['hmax'] - t['hmin']) + t['hmin']).reshape(t['res'], t['res'])
    def chao(s, x, z):
        if not s.ter: return 0.0
        t = s.ter; r = t['res']
        fx = (x - t['x0']) / t['tam'] * (r - 1); fz = (z - t['z0']) / t['tam'] * (r - 1)
        ix = int(np.clip(np.floor(fx), 0, r - 2)); iz = int(np.clip(np.floor(fz), 0, r - 2))
        tx = float(np.clip(fx - ix, 0, 1)); tz = float(np.clip(fz - iz, 0, 1))
        H = s.H
        return float((H[iz, ix] * (1 - tx) + H[iz, ix + 1] * tx) * (1 - tz) + (H[iz + 1, ix] * (1 - tx) + H[iz + 1, ix + 1] * tx) * tz)
    def add(s, t, p, r=0.0, sz=(1, 1, 1), c=0):
        s.d['objs'].append({'t': t, 'p': [round(float(v), 3) for v in p], 'r': round(float(r), 2), 's': [round(float(v), 3) for v in sz],
                            'c': int(c), s.marca: 1})
    def g(s, forma, x, y, z, sx, sy, sz, cor, r=0.0, flags=0, tex=None):
        c = (hexi(cor) if isinstance(cor, str) else cor) | flags
        s.add('g_' + forma + (':' + tex if tex else ''), (x, y, z), r, (sx, sy, sz), c)
    def gravar(s):
        json.dump(s.d, open(s.caminho, 'w'), ensure_ascii=False)
        print(s.nome, '·', sum(1 for o in s.d['objs'] if o.get(s.marca)), 'peças novas')

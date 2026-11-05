# Auditoria dos mapas (v0.7.1): peças DENTRO da pista e peças A VOAR (sem nada por baixo).
# Uso: python3 Ferramentas/auditar_mapas.py [ITM_Porto ...]   (sem argumentos: todos)   --corrigir  tira/assenta as peças
import json, math, os, sys
import numpy as np
from scipy.spatial import cKDTree

PASTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../Assets/ITM_Jogo/Editor/Mapas')
# peças que é suposto estarem na estrada ou por cima dela
NA_PISTA = {'moeda', 'caixa', 'chevron', 'rampa', 'arco', 'placa_turbo', 'bola_gigante', 'esmagador', 'bomba', 'comboio',
            'poste', 'atalho', 'atalho_pt', 'luz', 'dirigivel', 'mar', 'ponte', 'metro', 'campo', 'pista_vermelha', 'portal',
            'luz_teto', 'suporte', 'passagem', 'partida', 'grelha', 'meta', 'checkpoint', 'agua', 'lago', 'nuvem', 'piscina_bolas',
            'tunel', 'teto', 'cascata', 'teleferico', 'balao', 'aviao', 'nave', 'planeta', 'estrela', 'peixe', 'bolha', 'baleia',
            'tubarao', 'medusa_v', 'rede'}
# peças que têm de assentar no chão
NO_CHAO = {'casa_porto', 'casa', 'predio', 'arvore', 'palmeira', 'banco', 'candeeiro', 'rocha', 'casa_favela', 'barraca',
           'pinheiro', 'cacto', 'edificio', 'quiosque', 'carro'}

def terreno(nome, d):
    T = d.get('terreno') or {}
    if not T or T.get('res', 0) <= 0: return None
    n = T['res']
    hb = np.fromfile(os.path.join(PASTA, nome + '_altura.bytes'), dtype=np.uint16).reshape(n, n)
    H = T['hmin'] + hb / 65535.0 * (T['hmax'] - T['hmin'])
    def alt(x, z):
        fx = (x - T['x0']) / T['tam'] * (n - 1); fz = (z - T['z0']) / T['tam'] * (n - 1)
        if fx < 0 or fz < 0 or fx > n - 1 or fz > n - 1: return None
        i, j = int(fz), int(fx); i1, j1 = min(i + 1, n - 1), min(j + 1, n - 1); a, b = fz - i, fx - j
        return float(H[i, j] * (1 - a) * (1 - b) + H[i, j1] * (1 - a) * b + H[i1, j] * a * (1 - b) + H[i1, j1] * a * b)
    return alt

def caixa_pts(o):
    x, y, z = o['p']; s = o.get('s', [1, 1, 1]); r = math.radians(o.get('r', 0))
    sx, sz = abs(s[0]), abs(s[2])
    ex = (math.cos(r), -math.sin(r)); ez = (math.sin(r), math.cos(r))
    pts = []
    for a in (-0.5, -0.25, 0, 0.25, 0.5):
        for b in (-0.5, -0.25, 0, 0.25, 0.5):
            pts.append((x + ex[0] * a * sx + ez[0] * b * sz, z + ex[1] * a * sx + ez[1] * b * sz))
    return pts

def invade_pista(P, W, arv, o, y0, y1):
    for (qx, qz) in caixa_pts(o):
        dd, i = arv.query([qx, qz])
        if dd < W[i] + 0.8 and not (y1 < P[i, 1] - 0.2 or y0 > P[i, 1] + 4.5): return True
    return False

def tipo(o):
    t = o['t']
    if ':' in t: t = t.split(':')[0]
    return t

def auditar(nome, corrigir=False):
    f = os.path.join(PASTA, nome + '.json')
    d = json.load(open(f))
    A = np.array(d['amostras'], float).reshape(-1, 4); P, W = A[:, :3], A[:, 3]
    arv = cKDTree(P[:, [0, 2]])
    alt = terreno(nome, d)
    dentro, voar = [], []
    for k, o in enumerate(d['objs']):
        t = tipo(o)
        if t in NA_PISTA or o.get('atalho'): continue
        s = o.get('s', [1, 1, 1]); y0 = o['p'][1]
        if t.startswith('g_') and len(s) == 3 and abs(s[0]) < 0.05 and abs(s[2]) < 0.05: continue
        sy = abs(s[1]) if t.startswith('g_') or t == 'painel' else (6.0 if t in ('casa_porto', 'casa', 'predio', 'edificio') else 3.0)
        if t in ('arvore', 'palmeira', 'pinheiro'): sy = 6.0
        pts = caixa_pts(o)
        # (a) dentro da pista: algum ponto da base sobre a estrada e na altura do kart
        for (qx, qz) in pts:
            dd, i = arv.query([qx, qz])
            if dd < W[i] - 0.3 and not (y0 + sy < P[i, 1] - 0.2 or y0 > P[i, 1] + 4.5):
                dentro.append(k); break
        # (b) a voar: peças de chão com o chão muito mais abaixo
        if alt is not None and t in NO_CHAO:
            hs = [alt(qx, qz) for (qx, qz) in pts[::6]]
            hs = [h for h in hs if h is not None]
            if hs and y0 - min(hs) > 0.9:
                dd, i = arv.query([o['p'][0], o['p'][2]])
                if not (dd < W[i] + 3 and abs(y0 - P[i, 1]) < 1.0):     # em cima de uma ponte/passeio da pista: ok
                    voar.append((k, round(y0 - min(hs), 1)))
    print('%-15s %5d peças · dentro da pista: %3d · a voar: %3d' % (nome, len(d['objs']), len(dentro), len(voar)))
    from collections import Counter
    if dentro: print('   dentro:', Counter(tipo(d['objs'][k]) for k in dentro).most_common(8))
    if voar: print('   voar:  ', Counter(tipo(d['objs'][k]) for (k, _) in voar).most_common(8), 'máx %.1f m' % max(v for _, v in voar))
    if corrigir and (dentro or voar):
        # dentro da pista: só se tiram peças "soltas" (árvores, casas, bancos, painéis); lajes/tetos ficam
        tirar = set(k for k in dentro if tipo(d['objs'][k]) in NO_CHAO or tipo(d['objs'][k]) == 'painel')
        estendidas = baixadas = 0
        for (k, gap) in voar:
            o = d['objs'][k]; t = tipo(o)
            hs = [h for h in (alt(qx, qz) for (qx, qz) in caixa_pts(o)) if h is not None]
            novo_y = min(hs) - 0.2
            if t in ('casa', 'casa_porto', 'predio', 'edificio'):
                # a casa desce até ao chão (a parte de baixo fica escondida no morro / no terreno)
                s_ = list(o.get('s', [1, 1, 1]))
                if invade_pista(P, W, arv, o, novo_y, o['p'][1]): continue
                s_[1] = round(s_[1] + (o['p'][1] - novo_y), 3); o['s'] = s_
                estendidas += 1
            else:
                baixadas += 1
            o['p'][1] = round(novo_y, 3)
        d['objs'] = [o for k, o in enumerate(d['objs']) if k not in tirar]
        json.dump(d, open(f, 'w'), ensure_ascii=False)
        print('   corrigido: tiradas %d, casas até ao chão %d, peças assentadas %d' % (len(tirar), estendidas, baixadas))
    return d, dentro, voar

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    nomes = args or sorted(f[:-5] for f in os.listdir(PASTA) if f.endswith('.json'))
    for n in nomes: auditar(n, '--corrigir' in sys.argv)

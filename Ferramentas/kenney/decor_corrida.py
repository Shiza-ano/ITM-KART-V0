# v0.9t AMBIENTE DE CORRIDA com os props do Racing Kit do Kenney (CC0): pórtico de luzes na partida, bandeiras de xadrez,
# bancadas cobertas dos dois lados da reta, boxes com tendas, torres de faixas, outdoors do ITM KART, postes de luz.
# Corre POR CIMA dos JSON dos mapas (depois dos geradores) e pode correr-se outra vez: tira primeiro o que pôs (marca kn=1).
# Uso: python3 Ferramentas/kenney/decor_corrida.py
import json, math, os
import numpy as np
PASTA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../Assets/ITM_Jogo/Editor/Mapas')
COLIDE = 1 << 25
# nível: 3 = tudo (circuito), 2 = partida + faixas + tendas, 1 = só o pórtico e as bandeiras
CARROS = {'ITM_Monaco', 'ITM_Porto', 'ITM_Favela'}   # cidades: carros estacionados
MAPAS = {'ITM_Monaco': 3, 'ITM_Canyon': 1, 'ITM_Arena': 3, 'ITM_Natal': 2, 'ITM_CanyonAB': 1,   # v0.9u: o Canyon volta a ser faroeste (sem boxes nem torres)
         'ITM_MonacoAB': 2, 'ITM_Descida': 2,
         'ITM_Porto': 1, 'ITM_Favela': 1, 'ITM_RioAB': 1, 'ITM_PortoAB': 1}


def decorar(nome, nivel):
    f = os.path.join(PASTA, nome + '.json')
    d = json.load(open(f))
    d['objs'] = [o for o in d['objs'] if not o.get('kn')]
    A = np.array(d['amostras'], float).reshape(-1, 4)
    N = len(A)
    passo = float(np.median(np.linalg.norm(np.diff(A[:, [0, 2]], axis=0), axis=1)))
    def frente(i):
        a, b = A[max(0, i - 2) % N], A[min(N - 1, i + 2) % N]
        v = np.array([b[0] - a[0], b[2] - a[2]]); return v / (np.linalg.norm(v) + 1e-6)
    def em(m):   # índice da amostra a m metros da partida (negativo = antes)
        return int(round(m / passo)) % N
    novos = []
    # o que já lá está (prédios, casas, paredes...): os props não se metem dentro
    ocup = []
    for o in d['objs']:
        t = o['t'].split(':')[0]
        if t in ('g_caixa', 'g_cil', 'casa', 'g_pir', 'g_esf', 'carro') and o['s'][1] > 1.5:
            r = 0.5 * math.hypot(o['s'][0], o['s'][2])
            if 1.5 < r < 60: ocup.append((o['p'][0], o['p'][2], r))
    ocup = np.array(ocup) if ocup else np.zeros((0, 3))
    TAM = {'grandStand': 0.6, 'grandStandCovered': 0.6, 'pitsGarage': 0.6, 'pitsGarageClosed': 0.6, 'pitsOffice': 0.6, 'tent': 0.55, 'tentLong': 1.0,
           'billboard': 0.5, 'radarEquipment': 0.4, 'bannerTowerRed': 0.25, 'bannerTowerGreen': 0.25}
    def add(prop, x, y, z, yaw, esc, colide=True):
        r = TAM.get(prop, 0.15) * esc
        if len(ocup) and np.any(np.hypot(ocup[:, 0] - x, ocup[:, 1] - z) < ocup[:, 2] + r): return
        novos.append(dict(t='g_kr:' + prop, p=[round(x, 3), round(y, 3), round(z, 3)], r=round(yaw, 2), s=[esc, esc, esc], c=COLIDE if colide else 0, kn=1))
    def lado(i, lat):   # ponto ao lado da estrada (lat > 0 = direita) e yaw para ficar virado para a estrada
        fr = frente(i); dr = np.array([fr[1], -fr[0]])
        x, z = A[i, 0] + dr[0] * lat, A[i, 2] + dr[1] * lat
        vira = -dr if lat > 0 else dr
        return x, A[i, 1] - 0.25, z, math.degrees(math.atan2(vira[0], vira[1]))
    # pórtico de luzes por cima da partida (a frente olha para quem chega) e bandeiras de xadrez
    i0 = 0; fr = frente(i0); W = A[i0, 3]
    add('overheadLights', A[i0, 0], A[i0, 1] - 0.2, A[i0, 2], math.degrees(math.atan2(-fr[0], -fr[1])), round((2 * W + 5) / 1.26, 2), False)
    for s in (-1, 1):
        for m in (-3, 3):
            x, y, z, yaw = lado(em(m), s * (W + 2.2)); add('flagCheckers', x, y, z, yaw, 4.5, False)
    if nivel >= 2:   # torres de faixas e tendas
        for m in range(-100, 161, 26):
            if abs(m) < 10: continue
            for s in (-1, 1):
                i = em(m); x, y, z, yaw = lado(i, s * (A[i, 3] + 3.5))
                add('bannerTowerRed' if (m // 26 + (s > 0)) % 2 else 'bannerTowerGreen', x, y, z, yaw, 5.5)
        for k, m in enumerate((-40, -28, -16)):
            i = em(m); x, y, z, yaw = lado(i, -(A[i, 3] + 13)); add('tentLong' if k == 1 else 'tent', x, y, z, yaw, 7.0)
    if nivel >= 3:   # bancadas, boxes, outdoors, postes, radar e câmara
        for m in range(-48, 61, 12):
            i = em(m); x, y, z, yaw = lado(i, A[i, 3] + 12); add('grandStandCovered' if m % 24 == 0 else 'grandStand', x, y, z, yaw, 10.0)
        for m in range(70, 151, 11):
            i = em(m); x, y, z, yaw = lado(i, -(A[i, 3] + 11)); add('pitsGarage' if m % 22 else 'pitsGarageClosed', x, y, z, yaw, 10.5)
        i = em(160); x, y, z, yaw = lado(i, -(A[i, 3] + 12)); add('pitsOffice', x, y, z, yaw, 10.5)
        for m in range(-200, 260, 45):
            if -60 < m < 160: continue
            for s in (-1, 1):
                i = em(m); x, y, z, yaw = lado(i, s * (A[i, 3] + 7)); add('billboard', x, y, z, yaw, 7.0)
        for m in range(-60, 161, 30):
            i = em(m); x, y, z, yaw = lado(i, A[i, 3] + 4.5); add('lightPostLarge', x, y, z, yaw, 9.0)
        i = em(-55); x, y, z, yaw = lado(i, -(A[i, 3] + 16)); add('radarEquipment', x, y, z, yaw, 8.0)
        i = em(20); x, y, z, yaw = lado(i, -(A[i, 3] + 5)); add('camera_exclusive', x, y, z, yaw, 9.0)
    if nome in CARROS:   # filas de carros estacionados (Car Kit do Kenney) ao longo das ruas, fora da partida
        rng = np.random.RandomState(len(nome) * 7)
        m = 120.0
        while m < N * passo - 120:
            if rng.rand() < 0.35:
                s = rng.choice((-1, 1)); n = rng.randint(2, 5)
                for k in range(n):
                    i = em(m + k * 6.0); fr = frente(i)
                    x, y, z, _ = lado(i, s * (A[i, 3] + 3.2))
                    yaw = math.degrees(math.atan2(fr[0], fr[1])) + (180 if rng.rand() < 0.5 else 0)
                    r = 2.4
                    if len(ocup) and np.any(np.hypot(ocup[:, 0] - x, ocup[:, 1] - z) < ocup[:, 2] + r): continue
                    novos.append(dict(t='carro', p=[round(x, 3), round(A[i, 1] - 0.1, 3), round(z, 3)], r=round(yaw, 2), s=[1, 1, 1], c=int(rng.randint(0, 48)), kn=1))
                m += n * 6.0 + 30
            else:
                m += 40
    d['objs'] += novos
    json.dump(d, open(f, 'w'), separators=(',', ':'))
    print('%-14s nível %d: %d props' % (nome, nivel, len(novos)))


if __name__ == '__main__':
    for n, k in MAPAS.items():
        if os.path.exists(os.path.join(PASTA, n + '.json')): decorar(n, k)

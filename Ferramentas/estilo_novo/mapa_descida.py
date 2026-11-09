# DESCIDA DO TESTE (v0.9h, fase de teste): corrida de PONTO A a PONTO B ao estilo dos mapas do Angry Birds Go —
# ~3 km a descer uma montanha em ziguezague, por um desfiladeiro de terra rosada com paredes de rocha, estrada ENORME
# (24 m de largura, mais do triplo das outras), saltos de tábuas nas retas, linhas de moedas e caixas, vedações de
# madeira nas curvas, árvores fofas e a torre de vigia. Partida lá em cima, META lá em baixo (1 volta só).
# O traçado tem de ser fechado para o construtor: o regresso (estreito, por trás da serra) nunca se corre.
# Uso: python3 Ferramentas/estilo_novo/mapa_descida.py
import math, random, sys, os
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from mapas_base import Pista, Mapa, Terreno, ruido2, COLIDE

rng = random.Random(909)
W = 12.0          # meia-largura da descida
WR = 6.0          # meia-largura do regresso
DESCIDA = [       # x, y, z  (ziguezague para sul, a descer de 330 m até 10 m)
    (0, 330, 0), (0, 322, 90), (120, 308, 170), (300, 288, 185), (430, 268, 260),
    (440, 250, 390), (310, 232, 460), (70, 210, 450), (-180, 188, 470), (-360, 168, 530),
    (-385, 150, 660), (-255, 132, 730), (0, 112, 730), (250, 92, 750), (385, 76, 830),
    (385, 60, 960), (225, 46, 1030), (0, 32, 1040), (-200, 20, 1060), (-270, 12, 1160), (-210, 10, 1260),
]
REGRESSO = [(-430, 40, 1300), (-570, 110, 1020), (-600, 190, 620), (-540, 270, 260), (-370, 320, -70), (-170, 330, -150), (-60, 330, -100)]
PTS = [(x, y, z, W) for (x, y, z) in DESCIDA] + [(x, y, z, WR) for (x, y, z) in REGRESSO]
P = Pista(PTS, passo=2.0, suave_y=8)
N = P.N
# meta: a amostra mais perto do último ponto da descida
fim = int(np.argmin(np.hypot(P.P[:, 0] - DESCIDA[-1][0], P.P[:, 2] - DESCIDA[-1][2])))
FD = fim / N                                                  # fração da volta que é a descida
m = Mapa('ITM_Descida', 'descida', P, 909)
m.fim = fim
m.extra = dict(ceu='dia', camadas=['relva', 'terra', 'pedra_areia', 'areia_deserto'], muro='tabuas', estrada='terra', estradaCor='e8b4a6',
               sol='fff2d6', solInt=2.3, solAlt=55, solRumo=-30, ceuTopo='3f9cf0', ceuChao='dff0ff',
               nevoeiroCor='cfe6f6', nevIni=500, nevFim=1800)

# terreno: desfiladeiro a acompanhar a estrada — mínimo de (altura da estrada + parede) entre as amostras perto
# (contínuo mesmo entre as voltas do ziguezague), mais colinas e picos ao longe
from scipy.spatial import cKDTree
arv = cKDTree(P.P[:, [0, 2]])
def base(X, Z):
    # média das alturas da estrada pesada pela distância (contínua) + parede que sobe a partir da berma
    xs, zs = X.ravel(), Z.ravel(); num = np.zeros(xs.shape); den = np.zeros(xs.shape)
    for i in range(0, N, 3):
        d = np.hypot(xs - P.P[i, 0], zs - P.P[i, 2]); w_ = np.exp(-(d / 45.0) ** 2) + 1e-12
        num += w_ * P.P[i, 1]; den += w_
    dmin, idx = arv.query(np.stack([xs, zs], 1))
    t = np.clip((dmin - P.W[idx] - 6) / 70.0, 0, 1); t = t * t * (3 - 2 * t)
    H = num / den + 45 * t
    H = H.reshape(X.shape)
    return H + 3.0 * ruido2(X, Z, 60, 3) + np.clip(H - 300, 0, None) * 0.3
def cam(ter):
    C = np.zeros(ter.X.shape + (4,))
    k = ter.d - ter.w
    C[..., 2] = 1                                    # rocha nas paredes
    C[(k < 14)] = (0.4, 0.6, 0, 0)
    C[(k < 3)] = (0, 1, 0, 0)                        # terra junto à estrada
    C[(k > 40) & (ter.H > 200)] = (0.6, 0, 0.4, 0)   # relva lá em cima
    return C
Terreno(m, base, margem=160, res=513, faixa=3.0, rampa=12.0, camadas_fn=cam)

def peca(nome, x, z, yaw=0.0, esc=1.0, colide=True):
    d, i = P.arvore.query([x, z])
    if d < P.W[i] + 2.5: return False
    m.add('malha:' + nome, (x, m.chao(x, z) - 0.05, z), yaw, (esc, esc, esc), (COLIDE if colide else 0))
    return True
def lado(i, dist):
    return P.P[i] + P.D[i] * dist

# vedações de tábuas no exterior das curvas da descida
for i in range(0, fim, 3):
    if abs(P.curva[i]) < 0.35: continue
    s = -1 if P.curva[i] > 0 else 1
    q = lado(i, s * (P.W[i] + 2.6))
    peca('vedacao', q[0], q[2], float(P.yaw[i]) - 90, 1.0)
# fardos e pneus nas curvas, rochedos e árvores nas margens, torres de vigia
for i in range(40, fim, 70):
    s = -1 if P.curva[i] > 0 else 1
    for k in range(3):
        q = lado(i + k * 3, s * (P.W[i] + 5))
        peca('palha' if k % 2 == 0 else 'pneus', q[0], q[2], float(P.yaw[i]), 1.0)
for i in (int(fim * 0.18), int(fim * 0.52), int(fim * 0.86)):
    q = lado(i, -(P.W[i] + 14)); peca('torre', q[0], q[2], float(P.yaw[i]), 1.2)
for _ in range(900):
    i = rng.randrange(0, fim); s = rng.choice((-1, 1))
    q = lado(i, s * (P.W[i] + rng.uniform(6, 45)))
    r = rng.random()
    if r < 0.55: peca('arvore_toon' if rng.random() < 0.6 else 'arvore_toon2', q[0], q[2], rng.uniform(0, 360), rng.uniform(1.0, 1.8))
    elif r < 0.8: peca(rng.choice(('rocha_a', 'rocha_b')), q[0], q[2], rng.uniform(0, 360), rng.uniform(1.5, 3.2))
    else: peca('flores', q[0], q[2], rng.uniform(0, 360), rng.uniform(1, 1.6), False)
# acampamento na partida e na meta
for k, x in enumerate((-30, -20, -10)): peca('tenda', x, -40, 180, 1.2)
p = P.P[fim]; peca('tenda', p[0] - 30, p[2] + 10, 90, 1.2); peca('tenda', p[0] - 30, p[2] + 22, 90, 1.2)
m.add('arco', P.ponto(fim), float(P.yaw[fim]))                       # meta
m.add('malha:arco_partida', (P.P[4, 0], P.P[4, 1], P.P[4, 2]), float(P.yaw[4]), (2.4, 2.4, 2.4), 0)

# saltos nas retas e muitas linhas de moedas; SEM caixas (neste mapa cada piloto tem o seu poder, que recarrega)
retas = [f for f in np.linspace(0.06, 0.94, 30) if abs(P.curva[int(f * fim)]) < 0.15]
saltos = retas[::3]
m.corrida(rampas=(),   # v0.9l: sem saltos (eram pequenos e não faziam sentido)
          moedas=tuple(FD * f for f in np.linspace(0.03, 0.97, 16)),
          caixas=(), arco=True, dirigivel=False, chevrons=True)

# OBSTÁCULOS (v0.9i): muitos, para a descida não ser fácil — pedregulhos a rolar de lado a lado, chicanes de pneus,
# meteoros com contagem e esmagadores, alternados, de 130 em 130 m mais ou menos (longe dos saltos e da partida)
evitar = [int(f * fim) for f in saltos]
# v0.9l: MAIS DIFÍCIL — grupos em vez de peças soltas e mais juntos (~90 m): 2-3 pedregulhos desencontrados,
# chicanes de 10 pneus a ocupar 60 % da estrada, chuva de 3 meteoros, esmagadores duplos, e combinações
tipos = ['bolas', 'postes', 'meteoros', 'esmag', 'combo', 'bolas', 'postes', 'meteoros', 'combo']
def bola(i_, fase, vel):
    w_ = float(P.W[i_]); diam = 5.2
    m.objs.append(dict(t='bola_gigante', p=[round(float(v), 3) for v in P.P[i_]], r=round(float(P.yaw[i_]), 2),
                       s=[diam, round(w_ - diam * 0.5 - 0.3, 2), round(vel, 2)], c=7 | ((int(fase * 255) & 255) << 8)))
def postes(i_, n=10):
    # v0.9l: campo de pilares ESPALHADOS por toda a largura (aos ziguezagues e desencontrados), sempre com uma
    # passagem de ~5 m que muda de sítio de fila para fila: obriga a desviar em vez de passar a direito pelo meio
    for fila in range(n // 2):
        q = i_ + 1 + fila * 5
        w_ = float(P.W[q]); passagem = rng.uniform(-w_ * 0.6, w_ * 0.6)
        for lat in np.linspace(-w_ * 0.85, w_ * 0.85, 5) + rng.uniform(-1.2, 1.2):
            if abs(lat - passagem) < 2.6: continue
            qq = q + rng.choice((0, 1, 2))
            pos = P.P[qq] + P.D[qq] * lat
            m.objs.append(dict(t='poste', p=[round(float(v), 3) for v in pos], r=round(float(P.yaw[qq]), 2), s=[1.6, 0, 0], c=1))
def bomba(i_, fase):
    m.objs.append(dict(t='bomba', p=[round(float(v), 3) for v in P.P[i_]], r=round(float(P.yaw[i_]), 2), s=[round(float(P.W[i_]), 2), 4.0, round(fase, 2)], c=2))
def esmag(i_, fase):
    m.objs.append(dict(t='esmagador', p=[round(float(v), 3) for v in P.P[i_]], r=round(float(P.yaw[i_]), 2), s=[round(float(P.W[i_]), 2), 4.0, round(fase, 2)], c=0))
k = 0
i = 70
while i < fim - 60:
    if abs(P.curva[i]) > 0.6 or any(abs(i - e) < 14 for e in evitar): i += 5; continue
    t = tipos[k % len(tipos)]
    if t == 'bolas':
        for j, (fase, vel) in enumerate(((0.0, 3.0), (0.5, 3.6), (0.25, 4.2))): bola(i + j * 9, fase, vel)
    elif t == 'postes': postes(i, 10)
    elif t == 'meteoros':
        for j in range(3): bomba(i + j * 8, j * 0.33)
    elif t == 'esmag':
        esmag(i, 0.0); esmag(i + 10, 0.5)
    else:   # combo: chicane com uma bola a rolar no meio, depois um meteoro
        postes(i, 6); bola(i + 12, 0.3, 3.4); bomba(i + 28, 0.6)
    k += 1
    i += 45
print('obstáculos:', k)
m.gravar()
print('DESCIDA: %.0f m de descida (%d amostras, meta na %d), desnível %.0f m' % (fim * 2, N, fim, P.P[0, 1] - P.P[fim, 1]))

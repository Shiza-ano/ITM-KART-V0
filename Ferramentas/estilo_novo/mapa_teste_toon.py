# VALE DO TESTE (v0.8, só para testar o estilo novo — aparece com CTRL+SHIFT+ALT+G): um vale verde ao estilo
# Angry Birds Go — pista de terra batida com muros de tábuas, uma subida com salto, curvas em S entre rochedos,
# a torre de vigia vermelha, fardos de palha, pneus, barris, caixotes, tendas às riscas e árvores fofas.
# As peças são as do Blender (props_vale.py), em sombreado toon com contorno. Volta curta (~600 m).
# Uso: python3 Ferramentas/estilo_novo/mapa_teste_toon.py
import math, random, sys, os
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from mapas_base import Pista, Mapa, Terreno, ruido2, COLIDE
from mapa_kit import Kit

rng = random.Random(2026)
PTS = [
    (-60, 0, -40, 7.0), (-10, 0, -44, 7.0), (36, 0, -38, 7.0),          # reta da partida (para este)
    (66, 0.5, -14, 7.0), (72, 1.5, 22, 7.0),                            # curva larga a subir
    (56, 4, 52, 7.0), (24, 5.5, 64, 7.0),                               # topo da colina
    (-6, 4, 48, 7.0), (-22, 2, 26, 7.0), (-8, 1.2, 6, 7.0),             # S entre os rochedos (descida)
    (-20, 0.8, -10, 7.0), (-44, 0.5, -8, 7.0), (-68, 0.5, 6, 7.0),      # gancho
    (-92, 0.5, -8, 7.0), (-86, 0, -30, 7.0),
]
E_ = 1.25                                                                # escala do traçado (curvas com raio >= 12 m)
PTS = [(x * E_, y, z * E_, w) for (x, y, z, w) in PTS]
P = Pista(PTS, passo=2.0, suave_y=10)
N = P.N
m = Mapa('ITM_TesteToon', 'teste_toon', P, 2026)
m.extra = dict(ceu='dia', camadas=['relva', 'terra', 'pedra_areia', 'areia_deserto'], muro='tabuas', estrada='terra', estradaCor='e6c9a0',
               sol='fff2d6', solInt=2.3, solAlt=50, solRumo=-40, ceuTopo='4aa0f0', ceuChao='dff0ff',
               nevoeiroCor='cfe6f6', nevIni=260, nevFim=900)
K = Kit(m, rng)

def base(X, Z):
    h = 2.0 * ruido2(X, Z, 70, 3)
    colina = np.exp(-(((X - 37) / 56) ** 2 + ((Z - 62) / 38) ** 2)) * 6
    serra = np.clip((np.hypot(X + 6, Z - 12) - 150) / 30, 0, 1) * (18 + 10 * ruido2(X, Z, 60, 5))
    return h + colina + serra
def cam(ter):
    C = np.zeros(ter.X.shape + (4,))
    k = ter.d - ter.w
    C[..., 0] = 1
    C[(k < 4.5)] = (0.3, 0.7, 0, 0)
    C[(k < 2.0)] = (0, 1, 0, 0)
    C[ter.H > 14] = (0.2, 0, 0.8, 0)
    return C
Terreno(m, base, margem=110, res=257, faixa=3.0, rampa=10.0, camadas_fn=cam)

def malha(nome, x, z, yaw=0.0, esc=1.0, colide=False, tinta=None, sx=None, sz=None, y=None, alt=3.0):
    if K.invade(x, z, yaw, sx or 2 * esc, sz or 2 * esc, m.chao(x, z), m.chao(x, z) + alt * esc): return False
    c = (int(tinta, 16) if tinta else 0) | (COLIDE if colide else 0)
    m.add('malha:' + nome, (x, m.chao(x, z) - 0.05 if y is None else y, z), yaw, (esc, esc, esc), c)
    return True

# ------------------------------------------------------------------ arco da partida (por cima da pista)
p0 = P.ponto(4, 0)
m.add('malha:arco_partida', (p0[0], P.P[4, 1], p0[2]), float(P.yaw[4]), (1, 1, 1), 0)

# ------------------------------------------------------------------ vedações de tábuas nas retas (dos dois lados)
for ids in (K.faixa_idx(-70, -50, 38, -48), K.faixa_idx(-30, -11, -78, 6)):
    for i in K.ao_longo(ids, 4.2):
        for lado in (-1, 1):
            q = K.lado(i, lado * (P.W[i] + 2.6))
            malha('vedacao', q[0], q[2], float(P.yaw[i]) - 90, 1.0, True, sx=4.2, sz=0.4, alt=1.3)

# ------------------------------------------------------------------ torre de vigia junto à curva larga (como na imagem)
q = K.lado(K.idx(88, 12), -(P.W[K.idx(88, 12)] + 9))
malha('torre', q[0], q[2], 20, 1.0, True, sx=3.6, sz=3.6, alt=12)
# fardos de palha e pneus no exterior das curvas
for f in (0.2, 0.33, 0.62, 0.8, 0.9):
    i = int(N * f) % N
    lado = -1 if P.curva[i] > 0 else 1
    for k in range(3):
        q = K.lado((i + k * 3) % N, lado * (P.W[i] + 3.2))
        if k % 2 == 0: malha('palha', q[0], q[2], float(P.yaw[i]), 1.0, True, sx=1.6, sz=1.6, alt=1.5)
        else: malha('pneus', q[0], q[2], 0, 1.0, True, sx=1.2, sz=1.2, alt=1.3)
# rochedos nas curvas em S e à volta da colina
for (x, z, e, nome) in ((-44, 38, 1.4, 'rocha_b'), (14, 36, 1.2, 'rocha_b'), (-24, 66, 1.0, 'rocha_a'), (-58, 24, 1.3, 'rocha_a'),
                        (112, 0, 1.6, 'rocha_b'), (76, 100, 1.5, 'rocha_b'), (0, 100, 1.2, 'rocha_a'), (-124, 24, 1.8, 'rocha_b'),
                        (-130, -62, 1.3, 'rocha_a'), (62, -80, 1.4, 'rocha_b'), (16, -14, 1.0, 'rocha_a')):
    malha(nome, x, z, rng.uniform(0, 360), e, True, sx=4 * e, sz=3.4 * e, alt=2.5)
# acampamento junto à partida: tendas, barris, caixotes
for k, (x, z) in enumerate(((-36, -70), (-27, -70), (-18, -70))):
    malha('tenda', x, z, 180, 1.0, True, sx=3.4, sz=3, alt=3)
for (x, z) in ((-42, -68), (-43, -70.5), (-12, -69), (-10, -67.5)):
    malha('barril' if x < -25 else 'caixote', x, z, rng.uniform(0, 360), 1.0, True, sx=1.2, sz=1.2, alt=1.2)
# árvores fofas espalhadas (fora da pista) e flores
for _ in range(110):
    x, z = rng.uniform(-150, 140), rng.uniform(-120, 140)
    d, i = P.arvore.query([x, z])
    if d < P.W[i] + 7: continue
    if rng.random() < 0.6: malha('arvore_toon', x, z, rng.uniform(0, 360), rng.uniform(0.8, 1.3), True, sx=1.4, sz=1.4, alt=6)
    else: malha('arvore_toon2', x, z, rng.uniform(0, 360), rng.uniform(0.9, 1.3), True, sx=1.2, sz=1.2, alt=5)
for _ in range(60):
    x, z = rng.uniform(-120, 110), rng.uniform(-90, 110)
    d, i = P.arvore.query([x, z])
    if P.W[i] + 3 < d < P.W[i] + 25: malha('flores', x, z, rng.uniform(0, 360), rng.uniform(0.8, 1.4), False, sx=1.5, sz=1.5, alt=0.6)

# salto na subida, moedas, caixas e o resto da corrida (sem o arco normal: já há o de madeira)
m.corrida(rampas=((0.5, 6.0),), moedas=(0.08, 0.24, 0.4, 0.58, 0.74, 0.9), caixas=(0.15, 0.47, 0.8), arco=False, dirigivel=False, chevrons=True)
m.gravar()
print('VALE DO TESTE:', N * 2, 'm · peças tiradas:', len(K.tirados))

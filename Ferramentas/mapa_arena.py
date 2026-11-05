# NEO QUÍMICA ARENA (v0.7) — a corrida é TODA dentro do estádio (Itaquera, São Paulo), como pediu o grupo:
#   linha lateral ESTE (partida, debaixo do telão) -> atrás da baliza SUL -> linha lateral OESTE ->
#   TÚNEL DOS JOGADORES (a meio do lado oeste, como no estádio a sério) -> VESTIÁRIO (cacifos com camisolas, bancos,
#   quadro tático) -> BALNEÁRIO (chuveiros e banheiras de gelo) -> sala de AQUECIMENTO (manequins)
#   -> CORREDOR DOS ADEPTOS por fora da bancada (loja oficial, lanchonetes, casas de banho, Museu do Torcedor, portões)
#   a subir à volta do estádio de sul para norte -> VOMITÓRIO do canto nordeste a descer para o relvado.
# Referências: fotos do grupo (cobertura branca em consola com luzes LED, cadeiras cinzentas, mosaico "TU ÉS ORGULHO")
# e o percurso do tour "Casa do Povo" (átrio, vestiário, sala de imprensa, aquecimento, relvado).
# Sem emblemas nem marcas: preto e branco, letras e desenhos nossos.
# Uso: python3 Ferramentas/mapa_arena.py   (depois: obstaculos.py não mexe neste mapa; atalhos.py acrescenta a invasão de campo)
import math, random, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mapas_base import Pista, Mapa, Terreno, BRILHA, COLIDE, METAL
from mapa_kit import Kit

INTERIOR, INTERIOR2 = 64, 128
rng = random.Random(1910)

PTS = [
    # linha lateral ESTE (para sul) — partida no 1.º ponto, debaixo do telão
    (44, 0, 18, 6.5), (44, 0, -10, 6.5), (44, 0, -36, 6.5), (38.5, 0, -55, 6.5),
    # atrás da baliza SUL (para oeste)
    (22, 0, -64, 6.5), (0, 0, -65, 6.5), (-22, 0, -64, 6.5), (-38.5, 0, -55, 6.5),
    # linha lateral OESTE (para norte) até ao túnel
    (-44, 0, -36, 6.5), (-44, 0, -18, 6.5), (-46, -0.2, -5, 6.0),
    # TÚNEL DOS JOGADORES (para oeste, a descer para a cave do prédio oeste)
    (-56, -1.0, 1.5, 5.5), (-70, -2.0, 3, 5.5), (-84, -2.0, 3, 5.5),
    # VESTIÁRIO (S à volta do banco do meio)
    (-93, -2, 6, 6.0), (-104, -2, 11, 6.0), (-112, -2, 2, 6.0), (-108, -2, -10, 6.0),
    # BALNEÁRIO (para sul)
    (-100, -2, -24, 5.5),
    # AQUECIMENTO
    (-101, -2, -36, 6.0), (-106, -2, -47, 6.0), (-101, -2, -58, 6.0), (-92, -1.6, -69, 6.0),
    # CORREDOR DOS ADEPTOS (por fora da bancada, a subir de sul para norte pelo lado este)
    (-80, -1.0, -88, 6.5), (-60, 0.0, -106, 6.5), (-32, 1.0, -117, 6.5), (0, 2.0, -121, 6.5), (32, 3.0, -117, 6.5),
    (60, 4.0, -106, 6.5), (82, 5.0, -86, 6.5), (97, 5.6, -56, 6.5), (103, 6.0, -20, 6.5), (103, 6.4, 20, 6.5),
    (97, 6.8, 56, 6.5), (88, 7.0, 80, 6.5),
    # VOMITÓRIO do canto nordeste: vira para dentro e desce para o relvado
    (74, 6.4, 93, 6.0), (59, 4.4, 88, 6.0), (51, 2.0, 72, 6.0), (46, 0.2, 52, 6.5),
]

P = Pista(PTS, passo=2.0, suave_y=6)
N = P.N
m = Mapa('ITM_Arena', 'arena', P, 1910)
m.extra = dict(ceu='dia', camadas=['relva', 'betao', 'calcada_cinza', 'betao'], muro='muro_pb',
               sol='fff4e0', solInt=2.3, solAlt=58, solRumo=-40, ceuTopo='5a8fd6', ceuChao='e8eef4',
               nevoeiroCor='cfdeee', nevIni=300, nevFim=900, estradaInterior='piso_estadio', estradaInterior2='relva_estadio')
K = Kit(m, rng)
G, painel, luz = K.G, K.painel, K.luz

RELVADO = K.faixa_idx(46, 50, -46, -5)            # à volta do campo
TUNEL = K.faixa_idx(-56, 1.5, -84, 3)
VESTIARIO = K.faixa_idx(-86, 4, -108, -10)
BALNEARIO = K.faixa_idx(-102, -17, -100, -30)
AQUECIMENTO = K.faixa_idx(-100, -32, -96, -64)
ADEPTOS = K.faixa_idx(-90, -72, 88, 80)
VOMITORIO = K.faixa_idx(82, 88, 47, 54)
for k in range(N): P.flags[k] |= INTERIOR
for k in RELVADO:   # v0.7.1: o aquecimento fica com o piso do estádio (relva dentro de um corredor parecia erro)
    P.flags[k] = (P.flags[k] & ~INTERIOR) | INTERIOR2

# ------------------------------------------------------------------ terreno: plano (o estádio está todo à mesma cota)
def base(X, Z):
    # v0.7.1: debaixo do prédio oeste (salas a -2 m) o terreno fica abaixo do chão das salas — antes a relva do terreno
    # (a 0 m) aparecia dentro do vestiário e do aquecimento
    dx = np.clip((-52 - X) / 6.0, 0, 1) * np.clip((Z + 80) / 6.0, 0, 1) * np.clip((28 - Z) / 6.0, 0, 1)
    return -2.3 * dx
def cam(ter):
    C = np.zeros(ter.X.shape + (4,))
    dentro = ((np.abs(ter.X) < 50) & (np.abs(ter.Z) < 70))
    C[..., 1] = 1.0
    C[dentro] = (1, 0, 0, 0)
    return C
Terreno(m, base, margem=90, res=257, faixa=3.0, rampa=8.0, camadas_fn=cam)

# ================================================================== RELVADO
m.add('campo', (0, 0.03, 0), 90, (68, 1, 105))
for sz in (-1, 1):                                   # balizas com rede
    z = sz * 52.5
    G('caixa', 0, 2.44, z, 7.6, 0.14, 0.14, 'ffffff')
    for x in (-3.66, 3.66): G('cil', x, 0, z, 0.14, 2.44, 0.14, 'ffffff')
    G('caixa', 0, 0, z + sz * 1.6, 7.4, 2.4, 0.05, 'e8e8e8')
    for x in (-3.7, 3.7): G('caixa', x, 0, z + sz * 0.8, 0.05, 2.4, 1.6, 'e8e8e8')
    for x in (-34, 34):                              # bandeirolas de canto
        G('cil', x, 0, z, 0.05, 1.5, 0.05, 'ffffff'); G('caixa', x + 0.25, 1.15, z, 0.5, 0.35, 0.03, 'f2f2f2')
# placas LED à volta do campo (viradas para dentro e para fora)
for sx in (-1, 1):
    for k in range(-4, 5):
        if K.invade(sx * 36.2, k * 11.5, 0, 0.6, 11.4, 0, 1.0, folga=1.2): continue   # v0.7.1: nada de placas atravessadas na pista
        G('caixa', sx * 36.2, 0, k * 11.5, 0.25, 0.9, 11.2, '0a0a0e')
        painel('placas_led', sx * 36.2 - sx * 0.14, 0, k * 11.5, 11.2, 0.9, 90 * (-sx), 0.02, '0a0a0e', brilha=True)
for sz in (-1, 1):
    for k in range(-3, 4):
        if K.invade(k * 10.5, sz * 56.2, 0, 10.4, 0.6, 0, 1.0, folga=1.2): continue
        G('caixa', k * 10.5, 0, sz * 56.2, 10.2, 0.9, 0.25, '0a0a0e')
        painel('placas_led', k * 10.5, 0, sz * 56.2 - sz * 0.14, 10.2, 0.9, 0 if sz < 0 else 180, 0.02, '0a0a0e', brilha=True)
# lado norte (a pista não passa): fotógrafos, câmaras de TV e apanha-bolas
for k in range(8):
    x = -28 + k * 8
    G('caixa', x, 0, 60, 0.6, 0.5, 0.6, '2a2a2e'); G('cil', x, 0.5, 60, 0.4, 1.1, 0.4, 'e8e8e8')
    G('esf', x, 1.6, 60, 0.5, 0.55, 0.5, 'f0c8a0')
    if k % 3 == 0:
        G('cil', x + 1.2, 0, 61, 0.15, 1.6, 0.15, '1a1a1e', flags=METAL); G('caixa', x + 1.2, 1.6, 61, 0.6, 0.5, 0.9, '1a1a1e')
# bancos de suplentes (no lado norte, ao lado do relvado) com cobertura transparente
for sx in (-1, 1):
    x0 = sx * 14
    G('caixa', x0, 0, 66, 11, 0.5, 1.4, '1a1a1e'); G('caixa', x0, 0.5, 66.6, 11, 0.7, 0.3, '1a1a1e')
    G('caixa', x0, 2.3, 65.8, 11.4, 0.06, 2.4, 'a9d6f5')

# ================================================================== BANCADAS (anel em degraus) e COBERTURA
A0, B0, EXP = 52.0, 72.0, 6.0          # frente da bancada (meio-eixos) e "quadratura" dos cantos
def anel(off, n=900):
    th = np.linspace(0, 2 * np.pi, n, endpoint=False)
    c, s_ = np.cos(th), np.sin(th)
    x = (A0 + off) * np.sign(c) * np.abs(c) ** (2 / EXP)
    z = (B0 + off) * np.sign(s_) * np.abs(s_) ** (2 / EXP)
    return np.stack([x, z], 1)
def ao_longo_anel(off, passo):
    Q = anel(off)
    seg = np.linalg.norm(np.diff(np.vstack([Q, Q[:1]]), axis=0), axis=1)
    s_ = np.concatenate([[0], np.cumsum(seg)]); L = s_[-1]
    out = []
    for t in np.arange(0, L, passo):
        k = np.searchsorted(s_, t) % len(Q)
        a, b = Q[k - 1], Q[k]
        yaw = math.degrees(math.atan2(b[0] - a[0], b[1] - a[1]))
        out.append((float(a[0]), float(a[1]), yaw))
    return out

def perto_do_relvado(x, z):
    d, i = P.arvore.query([x, z])
    return d < P.W[i] + 4 and (P.flags[i] & INTERIOR2) != 0

# v0.7.1: no lado oeste a bancada assenta POR CIMA do prédio dos vestiários (como uma bancada principal):
# antes os degraus e a fachada atravessavam o chão do vestiário e do aquecimento
PREDIO = (-121, -50, -78, 28)
TOPO_PREDIO = -2.0 + 6.2 + 0.5
def no_predio(x, z, folga=4.0):
    return PREDIO[0] - folga < x < PREDIO[1] + folga and PREDIO[2] - folga < z < PREDIO[3] + folga
NIVEIS = 14
for k in range(NIVEIS):
    off = 1.4 + k * 2.8
    h = 1.3 + k * 1.55
    for (x, z, yaw) in ao_longo_anel(off, 6.0):
        if perto_do_relvado(x, z): continue
        if no_predio(x, z):
            if h < TOPO_PREDIO + 0.6: continue
            K.bloco(x, TOPO_PREDIO, z, 2.9, h - TOPO_PREDIO, 6.3, '64666c', yaw, COLIDE, 'bancada')
            continue
        K.bloco(x, 0, z, 2.9, h, 6.3, '64666c', yaw, COLIDE, 'bancada')
# parede de fundo (fachada interior, branca) e cobertura em consola com faixa de LED
for (x, z, yaw) in ao_longo_anel(41.5, 6.0):
    if no_predio(x, z): K.bloco(x, TOPO_PREDIO, z, 1.2, 38 - TOPO_PREDIO, 6.3, 'eef0f2', yaw, COLIDE); continue
    K.bloco(x, 0, z, 1.2, 38, 6.3, 'eef0f2', yaw, COLIDE, teto=5.6)
for (x, z, yaw) in ao_longo_anel(18, 6.0):
    m.g('caixa', x, 38, z, 48, 1.4, 6.4, 'f2f4f6', yaw)
for (x, z, yaw) in ao_longo_anel(-5.2, 6.0):
    m.g('caixa', x, 37.6, z, 1.2, 0.5, 6.4, 'eaf4ff', yaw, BRILHA)                 # luzes LED na ponta da cobertura
for (x, z, yaw) in ao_longo_anel(6, 12.0):
    m.g('caixa', x, 37.2, z, 2.2, 0.3, 1.0, 'fffbe8', yaw, BRILHA)
# mosaico da bancada norte (bandeirão) e os dois telões por cima das bancadas
painel('mosaico_orgulho', 0, 9, 104, 92, 23, 180, 0.2, '161618')
painel('telao', 0, 25, -108, 34, 17, 0, 0.6, '06080e', brilha=True)
painel('telao', 0, 25, 108.8, 34, 17, 180, 0.6, '06080e', brilha=True)
painel('placa_setor_leste', 92, 18, 0, 10, 2.5, 270, 0.1, '161618')

# ================================================================== TÚNEL DOS JOGADORES
K.corredor(TUNEL, 4.6, 'f2f2f0', 'tunel_jogadores', cor_teto='1a1a1e')
i_t = TUNEL[1]
q = K.lado(i_t, 0, 4.6 - 1.6 - 0.35)
painel('placa_acesso_campo', q[0], q[1], q[2], 7, 1.6, P.yaw[i_t] + 180, 0.08, 'ececE8'.lower())
# ================================================================== VESTIÁRIO (sala: x -88..-116, z -18..20, chão a -2)
VX0, VX1, VZ0, VZ1, VY = -117, -87, -19, 21, -2.0
K.parede(VX0, VZ0, VX0, VZ1, VY, 4.8, 0.5, '503c2e', 'cacifos_vestiario', passo=4)
K.parede(VX0, VZ1, VX1, VZ1, VY, 4.8, 0.5, '503c2e', 'cacifos_vestiario', passo=4)
K.parede(VX1, VZ1, VX1, 6.5, VY, 4.8, 0.5, '503c2e', 'cacifos_vestiario', passo=4)
K.parede(VX1, -0.5, VX1, VZ0, VY, 4.8, 0.5, '503c2e', 'cacifos_vestiario', passo=4)
K.parede(VX0, VZ0, -103.5, VZ0, VY, 4.8, 0.5, 'ecedf0', 'azulejo_balneario', passo=4)
K.parede(-96.5, VZ0, VX1, VZ0, VY, 4.8, 0.5, 'ecedf0', 'azulejo_balneario', passo=4)
for x in np.arange(VX0 + 2.5, VX1, 5):
    for z in np.arange(VZ0 + 2.5, VZ1, 5):
        m.g('caixa', x, VY + 4.8, z, 5.1, 0.3, 5.1, 'f4f4f0', 0, COLIDE)
        if (int(x) + int(z)) % 2 == 0: m.g('caixa', x, VY + 4.62, z, 2.6, 0.08, 1.0, 'fffbe8', 0, BRILHA)
luz(-100, VY + 3.8, 2, 22, 2.2); luz(-106, VY + 3.8, -10, 18, 1.8)
# banco do meio (ilha) e marquesa de massagens, quadro tático, bolas e garrafas
G('caixa', -103, VY, 3, 8, 0.5, 2.2, '8a5a2e', 0, COLIDE)
G('caixa', -103, VY + 0.5, 3, 7.6, 0.08, 1.8, '1a1a1e')
G('caixa', -96, VY, -6, 1.0, 0.9, 2.2, 'f2f2f2'); G('caixa', -96, VY + 0.9, -6, 1.0, 0.12, 2.2, '1a1a1e')
painel('quadro_tatico', -108, VY + 1.2, VZ1 - 0.4, 4, 2.4, 180, 0.08, 'e8eaee')
painel('placa_vestiario', -86.8, VY + 3.2, 16, 4, 1.0, 90, 0.06, '161618')
for k in range(6):
    G('esf', -114 + k * 1.1, VY, 18.6, 0.7, 0.7, 0.7, 'f2f2f2')
    G('cil', -100 + k * 0.6, VY, 19.4, 0.25, 0.7, 0.25, '1a1a1e')
# ================================================================== BALNEÁRIO (chuveiros e banheiras de gelo)
K.corredor(BALNEARIO, 4.4, 'ecedf0', 'azulejo_balneario', cor_teto='f4f4f0', cada_luz=2)
for i in K.ao_longo(BALNEARIO, 3.0):
    for sd in (-1, 1):
        q = K.lado(i, sd * (P.W[i] + 2.0), 2.4)
        G('cil', q[0], q[1], q[2], 0.35, 0.12, 0.35, 'c9ced6', flags=METAL)
        q2 = K.lado(i, sd * (P.W[i] + 1.4))
        if sd < 0: G('caixa', q2[0], q2[1], q2[2], 1.6, 0.8, 2.4, 'f7f7f4', P.yaw[i])
        if sd < 0: G('caixa', q2[0], q2[1] + 0.6, q2[2], 1.3, 0.12, 2.1, '7fd0ff', P.yaw[i])
# ================================================================== AQUECIMENTO
AX0, AX1, AZ0, AZ1 = -117, -86, -63, -28
K.parede(AX0, AZ1, AX0, AZ0, VY, 5.4, 0.5, 'f2f2f0', passo=4)
K.parede(AX1, AZ1, AX1, -60, VY, 5.4, 0.5, 'f2f2f0', passo=4)
K.parede(AX0, AZ0, -99, AZ0, VY, 5.4, 0.5, 'f2f2f0', passo=4)
for x in np.arange(AX0 + 2.5, AX1, 5):
    for z in np.arange(AZ0 + 2.5, AZ1, 5):
        m.g('caixa', x, VY + 5.4, z, 5.1, 0.3, 5.1, 'f4f4f0', 0, COLIDE)
        if (int(x) - int(z)) % 2 == 0: m.g('caixa', x, VY + 5.2, z, 2.6, 0.08, 1.0, 'fffbe8', 0, BRILHA)
luz(-102, VY + 4.4, -45, 24, 2.2)
painel('placa_aquecimento', -86.8, VY + 3.4, -40, 4, 1.0, 90, 0.06, '161618')
for k in range(8):                                   # cones e barreiras de treino (fora da pista)
    G('cone', -115 + k * 0.9, VY, -31, 0.5, 0.7, 0.5, 'ff7a1a')
    G('caixa', -88.5, VY, -34 - k * 2.6, 1.0, 0.5, 0.08, 'ffd23f')
# manequins de treino (obstáculos fixos) — chicane ao longo da sala
for j, (lat, f) in enumerate(((-0.42, 0.15), (0.42, 0.4), (-0.42, 0.65))):
    i = AQUECIMENTO[int(len(AQUECIMENTO) * f)]
    q = K.lado(i, lat * P.W[i])
    m.add('poste', [round(float(v), 3) for v in q], round(float(P.yaw[i]), 2), (1, 0, 0), 0)

# ================================================================== CASCA DO PRÉDIO OESTE (v0.7.1)
SX0, SX1, SZ0, SZ1, SH = -121, -55, -76, 26, 6.2
for x in np.arange(SX0 + 4, SX1, 8):
    for z in np.arange(SZ0 + 4, SZ1, 8):
        m.g('caixa', x, VY + SH, z, 8.1, 0.5, 8.1, 'b8bcc2', 0, COLIDE)
K.parede(SX0, SZ0, SX0, SZ1, VY - 0.3, SH + 0.6, 0.8, 'b8bcc2', passo=6)
K.parede(SX0, SZ1, SX1, SZ1, VY - 0.3, SH + 0.6, 0.8, 'b8bcc2', passo=6)
K.parede(SX1, SZ1, SX1, SZ0, VY - 0.3, SH + 0.6, 0.8, 'b8bcc2', passo=6)
K.parede(SX1, SZ0, SX0, SZ0, VY - 0.3, SH + 0.6, 0.8, 'b8bcc2', passo=6)
# fachada por fora (para quem está no relvado): cor do estádio
painel('placa_vestiario', SX1 + 0.5, 1.6, -20, 6, 1.4, 90, 0.06, '161618')

# ================================================================== CORREDOR DOS ADEPTOS
K.corredor(ADEPTOS, 5.6, 'dcdfe3', None, cor_teto='c9ccd0', folga_lado=2.6, cada_luz=3)
lojas = ['montra_loja', 'placa_lanchonete', 'placa_wc', 'museu_torcedor', 'placa_lanchonete', 'montra_loja', 'placa_wc',
         'placa_setor_sul', 'placa_lanchonete', 'placa_setor_leste', 'placa_wc', 'placa_lanchonete', 'placa_setor_norte']
for n_, i in enumerate(K.ao_longo(ADEPTOS, 26.0)):
    if n_ == 0: continue
    t = lojas[n_ % len(lojas)]
    q = K.lado(i, P.W[i] + 2.3, 1.2 if t.startswith('montra') or t.startswith('museu') else 3.2)
    alto = 3.0 if t.startswith('montra') or t.startswith('museu') else 0.9
    larg = 6.0 if alto > 2 else 3.6
    painel(t, q[0], q[1], q[2], larg, alto, P.yaw[i] - 90, 0.08, '161618', brilha=True)
    # balcão / mesas à frente das lanchonetes
    if t == 'placa_lanchonete':
        q2 = K.lado(i, P.W[i] + 1.6)
        G('caixa', q2[0], q2[1], q2[2], 0.8, 1.1, 4.0, 'c41e24', P.yaw[i])
    # entradas para a bancada do outro lado (escadas)
    q3 = K.lado(i, -(P.W[i] + 2.3), 0.0)
    G('caixa', q3[0], q3[1], q3[2], 0.2, 3.2, 3.0, '1a1a1e', P.yaw[i])
# carrinho de cachorro-quente que atravessa o corredor (obstáculo; período 11 s)
i_c = ADEPTOS[int(len(ADEPTOS) * 0.28)]
m.add('comboio', [round(float(v), 3) for v in P.P[i_c]], round(float(P.yaw[i_c]), 2), (round(float(P.W[i_c]), 2), 11.0, 0.3), 2)

# ================================================================== VOMITÓRIO
K.corredor(VOMITORIO[:-6], 5.0, 'dcdfe3', None, cor_teto='c9ccd0')
i_v = VOMITORIO[len(VOMITORIO) // 3]
q = K.lado(i_v, 0, 5.0 - 1.4 - 0.35)
painel('placa_setor_norte', q[0], q[1], q[2], 6, 1.4, P.yaw[i_v] + 180, 0.08, '161618', brilha=True)

# ================================================================== corrida
# bola de futebol gigante atrás da baliza sul
i_b = K.idx(0, -65)
m.add('bola_gigante', [round(float(v), 3) for v in P.P[i_b]], round(float(P.yaw[i_b]), 2), (4.0, round(float(P.W[i_b]) - 2.4, 2), 4.4), 0)
m.corrida(moedas=(0.04, 0.17, 0.33, 0.55, 0.72, 0.88), caixas=(0.1, 0.42, 0.8), candeeiros=0, dirigivel=False)
caminho = m.gravar()
print('cruzamentos:', len(P.auto_cruzamentos()), '· peças tiradas:', len(K.tirados))
for nome, ids in (('relvado', RELVADO), ('túnel', TUNEL), ('vestiário', VESTIARIO), ('aquecimento', AQUECIMENTO), ('adeptos', ADEPTOS), ('vomitório', VOMITORIO)):
    print('  %-11s amostras %4d..%4d (%d m)' % (nome, ids[0], ids[-1], len(ids) * 2))

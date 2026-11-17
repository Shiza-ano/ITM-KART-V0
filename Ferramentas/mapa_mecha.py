# BASE MECHA (v0.9q, refeito: "tá muito simples e tem muito potencial com o planeamento deles dois"):
# o quartel-general do MECHA PAULO e do MECHA DINO, onde planeiam a QUEDA do MAGMA e do ESPECTRO. Cada zona conta uma
# parte do plano:
#   PISTA DE DESCOLAGEM (partida, jatos e torre de controlo) -> gancho inclinado -> LINHA DE MONTAGEM coberta (as
#   armaduras gigantes do Mecha Paulo e do Mecha Dino em construção, braços robóticos, tapete com peças, faíscas) a subir
#   para o piso de cima -> PASSADIÇO por cima do FOSSO DOS REATORES -> curva inclinada a descer -> CAMPO DE TREINO em
#   ziguezague (bonecos-alvo do Magma e do Espectro, torretas a disparar lasers) -> SILOS DE MÍSSEIS (pintados para cada
#   alvo) -> partida.
#   No meio da volta, a SALA DE GUERRA: mesa holográfica gigante com o vulcão e o cristal em miniatura, setas do plano,
#   os ecrãs "ALVO: MAGMA", "ALVO: ESPECTRO", as 3 FASES e "OPERAÇÃO QUEDA"; o Mecha Paulo e o Mecha Dino gigantes à
#   volta, a olhar para os hologramas do Magma e do Espectro (ITMMundoEspectro, cena ITM_Mecha).
# Uso: python3 Ferramentas/mapa_mecha.py
import math, random, sys, os
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mapas_base import Pista, Mapa, Terreno, ruido2, BRILHA, COLIDE, METAL
from mapa_kit import Kit
from texturas_arena import placa, guardar, fonte, centro

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
CARTAS = os.path.join(RAIZ, 'Assets/ITM_Jogo/Resources/ITM_UI/Cartas')


def cartaz_alvo(nome, ficheiro, titulo, cor):
    """ecrã de alvo: fundo escuro com grelha, a CARTA da personagem com mira por cima e 'ALVO: X'"""
    W, H = 1024, 512
    im = Image.new('RGB', (W, H), (8, 16, 34)); d = ImageDraw.Draw(im)
    for x in range(0, W, 32): d.line([(x, 0), (x, H)], fill=(18, 40, 70))
    for y in range(0, H, 32): d.line([(0, y), (W, y)], fill=(18, 40, 70))
    d.rectangle([8, 8, W - 8, H - 8], outline=cor, width=8)
    try:
        c = Image.open(os.path.join(CARTAS, ficheiro)).convert('RGBA').resize((300, 366))
        im.paste(c, (60, 73), c)
    except Exception:
        pass
    cx, cy = 210, 256
    for r in (150, 110): d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 50, 60), width=6)
    d.line([(cx - 175, cy), (cx + 175, cy)], fill=(255, 50, 60), width=5); d.line([(cx, cy - 175), (cx, cy + 175)], fill=(255, 50, 60), width=5)
    centro(d, (690, 150), 'ALVO', fonte(110), (255, 60, 70))
    centro(d, (690, 270), titulo, fonte(96 if len(titulo) < 9 else 72), cor)
    centro(d, (690, 390), 'PRIORIDADE MÁXIMA', fonte(40), (200, 230, 255))
    guardar(nome, im)


def ecra_fases():
    W, H = 1024, 512
    im = Image.new('RGB', (W, H), (10, 20, 40)); d = ImageDraw.Draw(im)
    d.rectangle([8, 8, W - 8, H - 8], outline=(90, 230, 255), width=8)
    centro(d, (W // 2, 70), 'PLANO MECHA', fonte(80), (255, 210, 63))
    fases = [('FASE 1', 'ARREFECER O VULCÃO DO MAGMA', (255, 120, 40)), ('FASE 2', 'APAGAR A SOMBRA DO ESPECTRO', (190, 110, 255)),
             ('FASE 3', 'VITÓRIA DA EQUIPA MECHA', (90, 230, 255))]
    for k, (f, t, c) in enumerate(fases):
        y = 170 + k * 110
        d.rounded_rectangle([60, y - 40, W - 60, y + 40], 20, fill=(16, 34, 64), outline=c, width=5)
        d.text((90, y), f, font=fonte(52), fill=c, anchor='lm')
        d.text((330, y), t, font=fonte(40), fill=(230, 240, 255), anchor='lm')
    guardar("mecha_fases", im)


placa('placa_mecha_plano', 'OPERAÇÃO QUEDA', 'alvos: MAGMA · ESPECTRO', (10, 24, 48), (90, 230, 255))
placa('placa_mecha_hangar', 'LINHA DE MONTAGEM', 'armaduras: Mecha Paulo · Mecha Dino', (30, 34, 44), (255, 210, 63))
placa('placa_mecha_treino', 'CAMPO DE TREINO', 'acerta no Magma e no Espectro', (40, 14, 20), (255, 90, 90))
placa('placa_mecha_silos', 'SILOS DE MÍSSEIS', 'MG-1 · ES-2', (24, 24, 30), (255, 160, 60))
cartaz_alvo('mecha_alvo_magma', '13_Magma.png', 'MAGMA', (255, 120, 40))
cartaz_alvo('mecha_alvo_espectro', '21_Espectro.png', 'ESPECTRO', (190, 110, 255))
ecra_fases()

rng = random.Random(6262)
PTS = [
    # PISTA DE DESCOLAGEM (partida, para este)
    (-100, 0, -110, 8), (-40, 0, -116, 8), (10, 0, -112, 8),
    # gancho inclinado e LINHA DE MONTAGEM a subir para o piso de cima
    (50, 0, -96, 7.5), (72, 0, -66, 7), (76, 1, -30, 7), (70, 4, 0, 7), (60, 7, 26, 7),
    # PASSADIÇO sobre o FOSSO DOS REATORES
    (40, 8, 46, 6.5), (10, 8, 58, 6.5), (-22, 7, 58, 6.5),
    # curva inclinada a descer
    (-60, 4, 56, 7.5), (-100, 1, 44, 7.5), (-128, 0, 20, 7.5),
    # CAMPO DE TREINO em ziguezague
    (-116, 0, 0, 7.5), (-140, 0, -22, 7.5), (-118, 0, -44, 7.5), (-140, 0, -66, 7.5),
    # SILOS e regresso à pista de descolagem
    (-132, 0, -98, 8),
]
S = 1.55
PTS = [(x * S, y, z * S, w) for (x, y, z, w) in PTS]
P = Pista(PTS, passo=2.0, suave_y=12)
N = P.N
# curvas inclinadas (como nas descidas) no gancho e na curva a descer; nada no passadiço
c_ = np.radians(P.curva) * 40.0
b_ = -np.clip(c_ * 18 * 1.15, -18, 18)
for k in range(N):
    if P.P[k, 1] > 5.5: b_[k] = 0.0
P.incl = np.convolve(np.pad(b_, 15, mode='wrap'), np.ones(31) / 31, mode='valid')
m = Mapa('ITM_Mecha', 'mecha', P, 6262)
m.extra = dict(ceu='noite', camadas=['betao', 'calcada_cinza', 'betao', 'asfalto'], muro='muro_neon', muroCor='3ad8ff',
               estradaCor='4a5060', sol='9ab8ff', solInt=0.8, solAlt=40, solRumo=-60, ambiente='4e5e80', nevoeiroCor='101830',
               nevIni=160, nevFim=760, ceuTopo='081028', ceuChao='243a6a', ceuExposicao=0.38)
K = Kit(m, rng)
_idx, _faixa = K.idx, K.faixa_idx
K.idx = lambda x, z: _idx(x * S, z * S)
K.faixa_idx = lambda a, b, c, d: _faixa(a * S, b * S, c * S, d * S)
G, luz, painel = K.G, K.luz, K.painel
HX, HZ = -40 * S, -30 * S          # mesa holográfica (o ITMMundoEspectro usa o mesmo sítio)
FOSSO = (-30 * S, 34 * S, 50 * S, 76 * S)


def base(X, Z):
    h = -0.3 + 0.5 * ruido2(X, Z, 70, 41) + np.clip(np.hypot(X, Z) - 280, 0, 80) * 0.5
    dentro = (X > FOSSO[0]) & (X < FOSSO[2]) & (Z > FOSSO[1]) & (Z < FOSSO[3])
    return np.where(dentro, -10.0, h)


Terreno(m, base, margem=120, res=257, faixa=3.0, rampa=8.0)
NEON, NEON2, METALC, METALE, VERM, LAR, ROX = '3ad8ff', 'ffd23f', '8a94a6', '3a404c', 'ff3a4a', 'ff7a20', 'b050ff'


def chao(x, z): return m.chao(x, z)


# ================================================================== chão da base: linhas de néon e heliportos
for _ in range(220):
    x, z = rng.uniform(-300, 300), rng.uniform(-260, 260)
    d, i = P.arvore.query([x, z])
    if d < P.W[i] + 4 or d > 140: continue
    G('caixa', x, chao(x, z) + 0.02, z, rng.choice([0.4, 0.6]), 0.05, rng.uniform(10, 34), rng.choice([NEON, NEON, NEON2]), rng.choice([0, 90]), BRILHA)
for (x, z) in ((40 * S, -40 * S), (-10 * S, 10 * S)):   # heliportos com H
    y = chao(x, z)
    m.g('cil', x, y + 0.02, z, 22, 0.06, 22, '2a3040'); m.g('cil', x, y + 0.04, z, 20, 0.06, 20, NEON2, 0, BRILHA); m.g('cil', x, y + 0.06, z, 18, 0.06, 18, '2a3040')
    for dx in (-3, 3): m.g('caixa', x + dx, y + 0.08, z, 1.2, 0.05, 9, 'f2f2f2')
    m.g('caixa', x, y + 0.08, z, 6, 0.05, 1.2, 'f2f2f2')

# ================================================================== PISTA DE DESCOLAGEM (sul): pista, jatos e torre de controlo
PZ = -150 * S
m.g('caixa', -20 * S, chao(-20 * S, PZ) + 0.01, PZ, 260, 0.05, 26, '23262e')
for k in range(14): m.g('caixa', -20 * S - 120 + k * 18, chao(0, PZ) + 0.04, PZ, 8, 0.05, 1.2, 'f2f2f2')


def jato(x, z, yaw, cor):
    y = chao(x, z)
    G('caixa', x, y + 1.5, z, 3, 2.6, 16, cor, yaw, COLIDE, forcar=True)
    G('cone', x + math.sin(math.radians(yaw)) * 8, y + 1.6, z + math.cos(math.radians(yaw)) * 8, 2.6, 4, 2.6, cor, yaw, forcar=True)
    G('caixa', x, y + 2.2, z, 18, 0.4, 5, cor, yaw, forcar=True)
    G('caixa', x - math.sin(math.radians(yaw)) * 7, y + 4.4, z - math.cos(math.radians(yaw)) * 7, 0.4, 4, 3, cor, yaw, forcar=True)
    G('caixa', x + math.sin(math.radians(yaw)) * 5, y + 3.0, z + math.cos(math.radians(yaw)) * 5, 1.8, 0.9, 3, '66d8ff', yaw, BRILHA, forcar=True)


for k, x in enumerate((-90, -50, -10)):
    jato(x * S, PZ - 30, 90, 'c8ccd4' if k % 2 else '2f6bea')
TX, TZ = 60 * S, PZ - 30
ty = chao(TX, TZ)
G('cil', TX, ty, TZ, 5, 22, 5, 'c8ccd4', 0, COLIDE, forcar=True)
G('cil', TX, ty + 22, TZ, 11, 5, 11, '2a3040', forcar=True)
G('cil', TX, ty + 23, TZ, 11.4, 2.6, 11.4, '66d8ff', 0, BRILHA, forcar=True)
G('cil', TX, ty + 27, TZ, 1, 6, 1, METALE, forcar=True); G('esf', TX, ty + 33, TZ, 1.2, 1.2, 1.2, VERM, flags=BRILHA, forcar=True)
luz(TX, ty + 25, TZ, 40, 2.0, '9ad8ff')

# ================================================================== LINHA DE MONTAGEM coberta (a subir) com as armaduras gigantes
HG = K.faixa_idx(50, -96, 60, 26)
K.corredor(HG, 12.0, METALE, cor_teto='2a2e38', folga_lado=9.0, passo=4.0, cada_luz=3)
painel('placa_mecha_hangar', P.P[HG[2], 0] - 10, P.P[HG[2], 1] + 11.5, P.P[HG[2], 2], 14, 3.5, 90, 0.1, '1a1e26', brilha=True)


def armadura_paulo(x, z, yaw, k=1.0):
    """armadura do MECHA PAULO (branca e azul, visor, núcleo no peito, antenas) em construção"""
    y = chao(x, z); a = math.radians(yaw); fx, fz = math.sin(a), math.cos(a); rx, rz = math.cos(a), -math.sin(a)
    for l in (-1, 1):
        G('caixa', x + rx * l * 2.0 * k, y, z + rz * l * 2.0 * k, 2.2 * k, 7 * k, 2.6 * k, 'e8ecf4', yaw, COLIDE, forcar=True)
        G('caixa', x + rx * l * 2.0 * k + fx * 0.6 * k, y, z + rz * l * 2.0 * k + fz * 0.6 * k, 2.6 * k, 1.4 * k, 3.6 * k, '2f6bea', yaw, forcar=True)
        G('caixa', x + rx * l * 4.4 * k, y + 8 * k, z + rz * l * 4.4 * k, 1.8 * k, 6.5 * k, 1.8 * k, '2f6bea', yaw, forcar=True)
        G('esf', x + rx * l * 4.2 * k, y + 14.6 * k, z + rz * l * 4.2 * k, 3.4 * k, 3 * k, 3.4 * k, 'e8ecf4', forcar=True)
        G('cil', x + rx * l * 2.0 * k, y + 22 * k, z + rz * l * 2.0 * k, 0.3 * k, 4 * k, 0.3 * k, METALC, forcar=True)
    G('caixa', x, y + 7 * k, z, 6.4 * k, 8 * k, 4.2 * k, 'e8ecf4', yaw, forcar=True)
    G('cil', x + fx * 2.15 * k, y + 11 * k, z + fz * 2.15 * k, 2.4 * k, 0.3 * k, 2.4 * k, NEON, yaw, BRILHA, forcar=True)
    G('esf', x, y + 17.5 * k, z, 5 * k, 4.6 * k, 4.6 * k, 'e8ecf4', forcar=True)
    G('caixa', x + fx * 2.1 * k, y + 17.8 * k, z + fz * 2.1 * k, 3.8 * k, 1.1 * k, 0.4 * k, NEON, yaw, BRILHA, forcar=True)


def armadura_dino(x, z, yaw, k=1.0):
    """armadura do MECHA DINO (azul, focinho com dentes, espinhos amarelos, cauda) em construção"""
    y = chao(x, z); a = math.radians(yaw); fx, fz = math.sin(a), math.cos(a); rx, rz = math.cos(a), -math.sin(a)
    for l in (-1, 1):
        G('caixa', x + rx * l * 2.4 * k, y, z + rz * l * 2.4 * k, 2.8 * k, 6 * k, 3.2 * k, '2456c8', yaw, COLIDE, forcar=True)
        G('caixa', x + rx * l * 3.6 * k + fx * 1.5 * k, y + 9 * k, z + rz * l * 3.6 * k + fz * 1.5 * k, 1.2 * k, 3 * k, 1.2 * k, '2456c8', yaw, forcar=True)
    G('esf', x, y + 9 * k, z, 7 * k, 8 * k, 6 * k, '2f6bea', forcar=True)
    G('esf', x + fx * 1.6 * k, y + 8 * k, z + fz * 1.6 * k, 4.4 * k, 6 * k, 3 * k, '8ab8ff', forcar=True)
    G('caixa', x + fx * 2.6 * k, y + 15 * k, z + fz * 2.6 * k, 4.4 * k, 3.6 * k, 6.5 * k, '2f6bea', yaw, forcar=True)
    G('caixa', x + fx * 5.6 * k, y + 14 * k, z + fz * 5.6 * k, 3.6 * k, 0.5 * k, 0.6 * k, 'f2f2f2', yaw, forcar=True)
    G('caixa', x + fx * 3.6 * k, y + 16.3 * k, z + fz * 3.6 * k, 4.6 * k, 0.9 * k, 0.5 * k, 'ff5aa0', yaw, BRILHA, forcar=True)
    for j in range(4):
        G('cone', x - fx * (2.4 + j * 1.6) * k, y + (13 - j * 1.8) * k, z - fz * (2.4 + j * 1.6) * k, 1.2 * k, 2.4 * k, 1.2 * k, NEON2, yaw, forcar=True)
    G('cone', x - fx * 4 * k, y + 3 * k, z - fz * 4 * k, 2.6 * k, 9 * k, 2.6 * k, '2456c8', yaw + 180, forcar=True)


for k_, i in enumerate(K.ao_longo(HG, 16.0)):
    sd = 1 if k_ % 2 else -1
    q = K.lado(i, sd * (P.W[i] + 5.4))
    yaw = float(P.yaw[i]) - 90 * sd
    if k_ % 3 == 0: (armadura_paulo if k_ % 2 == 0 else armadura_dino)(q[0], q[2], yaw, 0.5)
    elif k_ % 3 == 1:
        G('caixa', q[0], P.P[i, 1], q[2], 1.6, 6, 1.6, '4a505c', 0, COLIDE, forcar=True)
        G('caixa', q[0] - sd * 1.6, P.P[i, 1] + 6, q[2], 4, 0.8, 0.8, NEON2, float(P.yaw[i]), forcar=True)
        G('esf', q[0] - sd * 3.6, P.P[i, 1] + 6, q[2], 0.7, 0.7, 0.7, 'fff2a0', flags=BRILHA, forcar=True)
    else:
        G('caixa', q[0], P.P[i, 1] + 1.0, q[2], 2.4, 0.3, 14, '1e2228', float(P.yaw[i]), forcar=True)
        for j in range(5):
            G('caixa', q[0], P.P[i, 1] + 1.3, q[2] + (j - 2) * 2.4, 1.0, 0.8, 1.0, rng.choice(['c8ccd4', '2f6bea', NEON2]), rng.uniform(0, 90), forcar=True)
luz(P.P[HG[len(HG) // 2], 0], P.P[HG[len(HG) // 2], 1] + 9, P.P[HG[len(HG) // 2], 2], 45, 2.2, '9ad8ff')

# ================================================================== FOSSO DOS REATORES (por baixo do passadiço)
cx, cz = (FOSSO[0] + FOSSO[2]) / 2, (FOSSO[1] + FOSSO[3]) / 2
for k in range(5):
    x = FOSSO[0] + 12 + k * (FOSSO[2] - FOSSO[0] - 24) / 4
    m.g('cil', x, -10, cz, 8, 6, 8, METALE, 0, METAL)
    m.g('cil', x, -4, cz, 6, 1.2, 6, NEON, 0, BRILHA)
    m.g('esf', x, -2.2, cz, 3.4, 3.4, 3.4, 'bff8ff', 0, BRILHA)
    for j in range(3): m.g('cil', x, -2 + j * 1.6, cz, 4.4 - j, 0.15, 4.4 - j, NEON, 0, BRILHA)
luz(cx, -3, cz, 60, 3.2, '6ae8ff')
PS = K.faixa_idx(40, 46, -22, 58)
for n_, i in enumerate(K.ao_longo(PS, 4.0)):
    for sd in (-1, 1):
        q = K.lado(i, sd * (P.W[i] + 0.7))
        m.g('caixa', q[0], P.P[i, 1] - 0.2, q[2], 0.3, 1.2, 4.2, NEON, P.yaw[i], COLIDE | BRILHA)
        if n_ % 3 == 0: m.g('cil', q[0], -10, q[2], 0.7, P.P[i, 1] + 10, 0.7, METALC, 0, METAL)

# ================================================================== SALA DE GUERRA (no meio): mesa holográfica e os ecrãs do plano
hy = chao(HX, HZ)
m.g('cil', HX, hy - 0.5, HZ, 34, 3.5, 34, METALE, 0, COLIDE | METAL)
m.g('cil', HX, hy + 3.0, HZ, 30, 0.2, 30, NEON, 0, BRILHA)
m.g('cil', HX, hy + 3.1, HZ, 26, 0.25, 26, '0a1830')
for k in range(16):
    t = (k - 7.5) * 1.6
    m.g('caixa', HX + t, hy + 3.4, HZ, 0.12, 0.05, 24, NEON, 0, BRILHA)
    m.g('caixa', HX, hy + 3.4, HZ + t, 24, 0.05, 0.12, NEON, 0, BRILHA)
VXm, VZm = HX - 7, HZ + 6          # o vulcão do Magma em miniatura
m.g('cone', VXm, hy + 3.4, VZm, 5, 3.5, 5, '6a3220'); m.g('cil', VXm, hy + 6.8, VZm, 1.4, 0.2, 1.4, LAR, 0, BRILHA)
CXm, CZm = HX + 7, HZ - 6          # o cristal do Espectro em miniatura
for j in range(4): m.g('cone', CXm + (j - 1.5) * 0.8, hy + 3.4, CZm + (j % 2) * 0.6, 1.0, 3 + j % 2 * 1.5, 1.0, ROX, j * 30, BRILHA)
for (tx, tz, c) in ((VXm, VZm, LAR), (CXm, CZm, ROX)):   # as setas do plano
    dx, dz = tx - HX, tz - HZ; L = math.hypot(dx, dz); yaw = math.degrees(math.atan2(dx, dz))
    m.g('caixa', HX + dx * 0.35, hy + 3.5, HZ + dz * 0.35, 0.6, 0.06, L * 0.55, VERM, yaw, BRILHA)
    m.g('cone', HX + dx * 0.68, hy + 3.5, HZ + dz * 0.68, 1.8, 0.06, 1.8, VERM, yaw, BRILHA)
    m.g('cil', tx, hy + 3.45, tz, 6, 0.05, 6, c, 0, BRILHA)
luz(HX, hy + 10, HZ, 55, 2.8, '5ae0ff')
ecras = [('mecha_alvo_magma', 0), ('mecha_fases', 60), ('mecha_alvo_espectro', 120), ('placa_mecha_plano', 200), ('mecha_fases', 270)]
for tex, ang in ecras:
    a = math.radians(ang); R = 27
    x, z = HX + math.sin(a) * R, HZ + math.cos(a) * R
    if K.invade(x, z, ang, 12, 2, hy, hy + 12): continue
    G('caixa', x, hy, z, 0.8, 7.5, 0.8, METALE, ang, COLIDE, forcar=True)
    painel(tex, x, hy + 10, z, 12, 6 if tex != 'placa_mecha_plano' else 3, ang + 180, 0.2, '0a1424', brilha=True)
for k in range(8):   # bandeiras da Equipa Mecha
    a = k * math.pi / 4; x, z = HX + math.sin(a) * 38, HZ + math.cos(a) * 38
    if K.invade(x, z, 0, 3, 3, hy, hy + 10): continue
    G('cil', x, hy, z, 0.4, 10, 0.4, 'd8d8dc', forcar=True)
    G('caixa', x + 2, hy + 8, z, 4, 2.4, 0.15, NEON if k % 2 else '2f6bea', forcar=True)


# ================================================================== CAMPO DE TREINO (ziguezague a oeste): bonecos-alvo e torretas
def alvo_magma(x, z, yaw):
    y = chao(x, z)
    G('esf', x, y + 1.6, z, 3, 3.2, 2.6, '5a2a18', yaw, COLIDE, forcar=True)
    G('esf', x, y + 4, z, 2, 1.9, 2, '5a2a18', forcar=True)
    G('caixa', x, y + 1.6, z, 0.3, 2, 2.7, LAR, yaw + 25, BRILHA, forcar=True)
    a = math.radians(yaw)
    for r_, c_ in ((1.4, 'f2f2f2'), (1.0, VERM), (0.55, 'f2f2f2'), (0.25, VERM)):
        G('cil', x + math.sin(a) * 1.35, y + 1.8, z + math.cos(a) * 1.35, r_ * 2, 0.06, r_ * 2, c_, yaw, forcar=True)


def alvo_espectro(x, z, yaw):
    y = chao(x, z)
    G('caixa', x, y, z, 2.2, 3.4, 1.6, '1a0f22', yaw, COLIDE, forcar=True)
    G('esf', x, y + 4.2, z, 2.2, 2.2, 2.2, '1a0f22', forcar=True)
    for l in (-1, 1): G('cone', x + l * 0.7, y + 5, z, 0.5, 2.2, 0.5, '0c0612', 0, forcar=True)
    G('esf', x, y + 4.3, z, 1.2, 0.4, 2.3, ROX, flags=BRILHA, forcar=True)
    a = math.radians(yaw)
    for r_, c_ in ((1.2, 'f2f2f2'), (0.85, VERM), (0.45, 'f2f2f2'), (0.2, VERM)):
        G('cil', x + math.sin(a) * 0.85, y + 1.8, z + math.cos(a) * 0.85, r_ * 2, 0.06, r_ * 2, c_, yaw, forcar=True)


TR = K.faixa_idx(-116, 0, -140, -66)
for k_, i in enumerate(K.ao_longo(TR, 9.0)):
    sd = 1 if k_ % 2 else -1
    q = K.lado(i, sd * (P.W[i] + 6))
    yaw = float(P.yaw[i]) + (90 if sd < 0 else -90)
    (alvo_magma if k_ % 2 == 0 else alvo_espectro)(q[0], q[2], yaw)
    t = K.lado(i, -sd * (P.W[i] + 6))            # torreta do outro lado a disparar um laser contra o alvo
    ty_ = chao(t[0], t[2])
    G('cil', t[0], ty_, t[2], 1.8, 2.2, 1.8, METALE, 0, COLIDE, forcar=True)
    G('caixa', t[0], ty_ + 2.6, t[2], 1.6, 1.2, 2.4, '2f6bea', yaw + 180, forcar=True)
    if k_ % 2 == 0:
        mx, mz = (q[0] + t[0]) / 2, (q[2] + t[2]) / 2
        L = math.hypot(q[0] - t[0], q[2] - t[2])
        m.g('caixa', mx, ty_ + 6.5, mz, 0.25, 0.25, L, VERM if k_ % 4 == 0 else ROX, math.degrees(math.atan2(q[0] - t[0], q[2] - t[2])), BRILHA)
painel('placa_mecha_treino', P.P[TR[0], 0] + 14, chao(P.P[TR[0], 0], P.P[TR[0], 2]) + 6, P.P[TR[0], 2], 12, 3, 90, 0.1, '200a10', brilha=True)

# ================================================================== SILOS DE MÍSSEIS (sudoeste): pintados para cada alvo
for k, (x, z) in enumerate(((-190 * S, -40 * S), (-200 * S, -70 * S), (-185 * S, -100 * S), (-205 * S, -10 * S))):
    y = chao(x, z)
    if K.invade(x, z, 0, 9, 9, y, y + 30): continue
    c = LAR if k % 2 == 0 else ROX
    G('cil', x, y, z, 8, 2, 8, METALE, 0, COLIDE, forcar=True)
    G('cil', x, y + 2, z, 2.8, 20, 2.8, 'f2f2f2', forcar=True)
    for j in range(3): G('cil', x, y + 6 + j * 5, z, 2.9, 0.8, 2.9, c, 0, BRILHA if j == 1 else 0, forcar=True)
    G('cone', x, y + 22, z, 2.8, 5, 2.8, c, forcar=True)
    for l in (-1, 1): G('cone', x + l * 1.7, y + 2, z, 1.4, 4, 0.4, c, forcar=True)
    G('caixa', x + 5, y, z, 1.2, 28, 1.2, NEON2, 0, forcar=True)
    luz(x, y + 6, z, 30, 1.6, 'ffb060')
painel('placa_mecha_silos', -170 * S, chao(-170 * S, -60 * S) + 7, -60 * S, 12, 3, 90, 0.1, '18181e', brilha=True)

# ================================================================== perímetro: muros com luzes, holofotes e radares
for k in range(36):
    a = k * math.pi * 2 / 36; R = 300
    x, z = math.cos(a) * R, math.sin(a) * R
    y = chao(x, z)
    m.g('caixa', x, y - 1, z, 3, 9, 54, METALE, math.degrees(-a), COLIDE)
    m.g('caixa', x, y + 7.8, z, 3.2, 0.4, 54, NEON, math.degrees(-a), BRILHA)
    if k % 6 == 0:
        m.g('cil', x, y, z, 5, 18, 5, '2a3040'); m.g('cone', x, y + 18, z, 6, 4, 6, '2f6bea'); m.g('cone', x, y + 22, z, 3, 26, 3, '9ad8ff', 0, BRILHA)
for (x, z) in ((-120 * S, 150 * S), (80 * S, 130 * S), (150 * S, -40 * S)):
    y = chao(x, z)
    if K.invade(x, z, 0, 10, 10, y, y + 20): continue
    G('cil', x, y, z, 1.6, 12, 1.6, METALC, forcar=True)
    G('esf', x, y + 13, z, 14, 4, 14, 'e8ecf4', 30, forcar=True)
    G('cil', x, y + 15, z, 0.4, 4, 0.4, METALE, forcar=True); G('esf', x, y + 19, z, 1, 1, 1, VERM, flags=BRILHA, forcar=True)
for _ in range(140):   # contentores e tanques de combustível
    x, z = rng.uniform(-280, 280), rng.uniform(-240, 240)
    d, i = P.arvore.query([x, z])
    if not (P.W[i] + 5 < d < 70): continue
    y = chao(x, z)
    if rng.random() < 0.6: G('caixa', x, y, z, 2.6, 2.6, 6, rng.choice(['2f6bea', 'c8ccd4', 'ffd23f', '3a404c']), rng.choice([0, 90]) + rng.uniform(-5, 5), COLIDE)
    else: G('cil', x, y, z, 4, 5, 4, 'd8dce4', 0, COLIDE | METAL)

m.corrida(rampas=((0.04, 10), (0.36, 9), (0.7, 10)), moedas=(0.05, 0.2, 0.36, 0.53, 0.7, 0.86), caixas=(0.13, 0.46, 0.79), candeeiros=8, dirigivel=False)
for f in (0.62, 0.68):   # prensas da fábrica no campo de treino
    i = int(N * f)
    m.add('esmagador', [round(float(v), 3) for v in P.P[i]], round(float(P.yaw[i]), 2), (round(float(P.W[i]), 2), 4.6, f), 1)
m.add('g_luz', (0, 40, 0), 0, (120, 0.8, 1), 0x7ab8ff)
m.gravar()
print('cruzamentos:', len(P.auto_cruzamentos()), '· peças tiradas:', len(K.tirados), '· inclinação máx %.0f°' % np.abs(P.incl).max())

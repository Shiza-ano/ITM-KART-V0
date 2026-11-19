# BASE MECHA (v0.9r, refeito: "o Mecha Paulo e o Mecha Dino quase n se notam; devia ser o INTERIOR da base: uma sala de
# planeamento deles; a pista tá muito redonda, falta formas e curvas"):
# o QUARTEL-GENERAL por dentro: um salão de 480 x 350 m e 95 m de pé direito. No centro, a MESA HOLOGRÁFICA com o vulcão
# e o cristal em miniatura e os HOLOGRAMAS do Magma e do Espectro; à volta dela, o MECHA PAULO e o MECHA DINO GIGANTES
# (35 m, ITMMundoEspectro) a planear a queda dos dois. A pista é angulosa: reta da partida junto às DOCAS das armaduras,
# gancho, CHICANE em S entre as consolas, gancho a subir para o PASSADIÇO que dá a volta à sala por cima (à altura do
# peito dos gigantes), gancho a descer, ZIGUEZAGUE de treino com prensas e regresso. Nas paredes, os ecrãs gigantes
# "ALVO: MAGMA", "ALVO: ESPECTRO", o PLANO em 3 fases e "OPERAÇÃO QUEDA"; janelão para a noite lá fora.
# Uso: python3 Ferramentas/mapa_mecha.py
import math, random, sys, os
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mapas_base import Pista, Mapa, Terreno, ruido2, BRILHA, COLIDE, METAL, PONTE, SEM_PILAR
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
placa('placa_mecha_hangar', 'DOCAS DAS ARMADURAS', 'Mecha Paulo · Mecha Dino', (30, 34, 44), (255, 210, 63))
placa('placa_mecha_treino', 'CAMPO DE TREINO', 'acerta no Magma e no Espectro', (40, 14, 20), (255, 90, 90))
placa('placa_mecha_silos', 'SALA DE PLANEAMENTO', 'Equipa Mecha · acesso restrito', (24, 24, 30), (90, 230, 255))
cartaz_alvo('mecha_alvo_magma', '13_Magma.png', 'MAGMA', (255, 120, 40))
cartaz_alvo('mecha_alvo_espectro', '21_Espectro.png', 'ESPECTRO', (190, 110, 255))
ecra_fases()

rng = random.Random(6262)
PTS = [
    # reta da partida junto às DOCAS (sul, para este)
    (-150, 0, -135, 8), (-70, 0, -138, 8), (10, 0, -135, 8), (70, 0, -140, 7.5),
    # gancho para norte e CHICANE em S entre as consolas
    (112, 0, -126, 7.5), (126, 0, -98, 7.5), (110, 0, -68, 7.5), (130, 0, -38, 7.5), (112, 0, -8, 7.5), (142, 1, 14, 7.5),
    # gancho a subir (este) para o PASSADIÇO
    (178, 3, 36, 7.5), (184, 6, 70, 7.5), (152, 9, 88, 7.5), (104, 12, 66, 7),
    # PASSADIÇO à volta da mesa, à altura do peito dos gigantes
    (52, 13, 54, 7), (0, 13, 60, 7), (-52, 13, 54, 7), (-104, 12, 66, 7),
    # gancho a descer (oeste)
    (-152, 9, 88, 7.5), (-182, 6, 64, 7.5), (-178, 2, 30, 7.5), (-146, 0, 6, 7.5),
    # ZIGUEZAGUE de treino e regresso
    (-164, 0, -24, 7.5), (-142, 0, -54, 7.5), (-166, 0, -84, 7.5), (-188, 0, -110, 8), (-178, 0, -133, 8),
]
P = Pista(PTS, passo=2.0, suave_y=10)
N = P.N
# inclinação só nos ganchos (os de este e oeste, a subir/descer); passadiço e chicanes planos
c_ = np.radians(P.curva) * 40.0
b_ = -np.clip(c_ * 18 * 1.15, -16, 16)
for k in range(N):
    if P.P[k, 1] > 11.5 or P.P[k, 1] < 0.5: b_[k] = 0.0
P.incl = np.convolve(np.pad(b_, 12, mode='wrap'), np.ones(25) / 25, mode='valid')
for k in range(N):
    if P.P[k, 1] > 2.5: P.flags[k] |= PONTE
m = Mapa('ITM_Mecha', 'mecha', P, 6262)
m.extra = dict(interior=True, ceu='noite', estradaCor='3a4050', muro='muro_neon', muroCor='3ad8ff',
               sol='bcd4ff', solInt=0.5, solAlt=70, solRumo=-40, ambiente='5a6a90', nevoeiroCor='0c1424',
               nevIni=260, nevFim=900, ceuTopo='0c1424', ceuChao='18243c', ceuExposicao=0.5)
K = Kit(m, rng)
G, luz, painel = K.G, K.luz, K.painel
NEON, NEON2, METALC, METALE, VERM, LAR, ROX = '3ad8ff', 'ffd23f', '8a94a6', '3a404c', 'ff3a4a', 'ff7a20', 'b050ff'
X0, X1, Z0, Z1, H = -245, 245, -178, 178, 95
TX, TZ = 0.0, 8.0                   # mesa holográfica (o ITMMundoEspectro usa o mesmo sítio)


def chao(x, z): return 0.0


# ================================================================== o salão: chão, paredes com nervuras e néon, teto com luzes
m.g('caixa', 0, -1, 0, X1 - X0, 1, Z1 - Z0, '2a3242', flags=COLIDE | METAL)
for x in range(X0 + 20, X1, 20): m.g('caixa', x, 0.01, 0, 0.25, 0.04, Z1 - Z0, '26303c')
for z in range(Z0 + 20, Z1, 20): m.g('caixa', 0, 0.01, z, X1 - X0, 0.04, 0.25, '26303c')
for (x, z, sx, sz, yaw) in ((0, Z0, X1 - X0, 4, 0), (0, Z1, X1 - X0, 4, 0), (X0, 0, 4, Z1 - Z0, 0), (X1, 0, 4, Z1 - Z0, 0)):
    m.g('caixa', x, -1, z, sx, H + 1, sz, '384152', flags=COLIDE)
    for y in (3, 30, 62): m.g('caixa', x, y, z, sx + 0.6 if sz < 5 else 0.6 + sx, 0.6, sz + 0.6 if sx < 5 else sz, NEON, 0, BRILHA)
for x in range(X0 + 30, X1, 40):    # nervuras das paredes norte e sul
    for z in (Z0 + 2.5, Z1 - 2.5): m.g('caixa', x, 0, z, 4, H, 3, '343c4a')
for z in range(Z0 + 30, Z1, 40):
    for x in (X0 + 2.5, X1 - 2.5): m.g('caixa', x, 0, z, 3, H, 4, '343c4a')
m.g('caixa', 0, H, 0, X1 - X0 + 8, 3, Z1 - Z0 + 8, '1a1e26')
for x in range(-200, 201, 50):
    for z in range(-140, 141, 56): m.g('caixa', x, H - 0.6, z, 30, 0.5, 6, 'e8f4ff', flags=BRILHA)
for x in (-160, 0, 160):
    for z in (-110, 110): m.add('g_luz', (x, H - 14, z), 0, (190, 1.2, 1), 0xd8e8ff)
# janelão para a noite (parede norte, por cima dos ecrãs): céu escuro com lua e estrelas
m.g('caixa', 0, 70, Z1 - 2.8, 300, 20, 0.5, '0a1638', flags=BRILHA)
m.g('cil', 90, 76, Z1 - 3.1, 9, 0.4, 9, 'f4f0d8', 90, BRILHA)
for _ in range(60): m.g('caixa', rng.uniform(-145, 145), rng.uniform(61, 79), Z1 - 3.2, 0.5, 0.5, 0.2, 'ffffff', 0, BRILHA)
for x in range(-150, 151, 30): m.g('caixa', x, 70, Z1 - 3.3, 1.2, 21, 1, '2a303c')

# ================================================================== ecrãs gigantes do plano nas paredes
for tex, x, z, yaw, w, h in (('mecha_alvo_magma', -75, Z1 - 3.5, 180, 64, 32), ('mecha_alvo_espectro', 75, Z1 - 3.5, 180, 64, 32),
                             ('mecha_fases', X1 - 3.5, 20, 270, 70, 35), ('placa_mecha_plano', X0 + 3.5, 20, 90, 80, 20),
                             ('placa_mecha_silos', 0, Z0 + 3.5, 0, 70, 17)):
    painel(tex, x, 42 if h > 20 else 38, z, w, h, yaw, 0.3, '0a1424', brilha=True)
    luz(x + (0 if abs(z) < 100 else 0), 42, z + (-20 if z > 100 else (20 if z < -100 else 0)) , 60, 1.4, '7ad8ff')

# ================================================================== a MESA HOLOGRÁFICA no centro
m.g('cil', TX, -0.5, TZ, 46, 1.2, 46, '2a3040', 0, COLIDE)                                     # estrado
for r_ in (60, 70, 80): m.g('cil', TX, 0.02, TZ, r_, 0.05, r_, NEON if r_ != 70 else NEON2, 0, BRILHA)
for r_ in (58, 68, 78): m.g('cil', TX, 0.03, TZ, r_, 0.05, r_, '1c222c')
m.g('cil', TX, 0, TZ, 34, 5, 34, METALE, 0, COLIDE | METAL)
m.g('cil', TX, 5.0, TZ, 31, 0.2, 31, NEON, 0, BRILHA)
m.g('cil', TX, 5.1, TZ, 28, 0.25, 28, '0a1830')
for k in range(15):
    t = (k - 7) * 1.8
    m.g('caixa', TX + t, 5.4, TZ, 0.12, 0.05, 26, NEON, 0, BRILHA)
    m.g('caixa', TX, 5.4, TZ + t, 26, 0.05, 0.12, NEON, 0, BRILHA)
VXm, VZm = TX - 8, TZ + 7          # o vulcão do Magma e o cristal do Espectro em miniatura
m.g('cone', VXm, 5.4, VZm, 6, 4, 6, '6a3220'); m.g('cil', VXm, 9.3, VZm, 1.6, 0.2, 1.6, LAR, 0, BRILHA)
CXm, CZm = TX + 8, TZ - 7
for j in range(5): m.g('cone', CXm + (j - 2) * 0.9, 5.4, CZm + (j % 2) * 0.7, 1.1, 3 + j % 2 * 2, 1.1, ROX, j * 30, BRILHA)
for (tx, tz, c) in ((VXm, VZm, LAR), (CXm, CZm, ROX)):
    dx, dz = tx - TX, tz - TZ; L = math.hypot(dx, dz); yaw = math.degrees(math.atan2(dx, dz))
    m.g('caixa', TX + dx * 0.35, 5.5, TZ + dz * 0.35, 0.7, 0.06, L * 0.55, VERM, yaw, BRILHA)
    m.g('cone', TX + dx * 0.68, 5.5, TZ + dz * 0.68, 2, 0.06, 2, VERM, yaw, BRILHA)
    m.g('cil', tx, 5.45, tz, 7, 0.05, 7, c, 0, BRILHA)
for k in range(24):                 # feixe do projetor (anel de luz no teto e cone de luz por cima da mesa)
    a = k * math.pi / 12
    m.g('caixa', TX + math.cos(a) * 30, H - 6, TZ + math.sin(a) * 30, 2, 1, 8, NEON, math.degrees(-a), BRILHA)
m.g('cil', TX, H - 8, TZ, 20, 4, 20, '2a3040')
m.g('cone', TX, 6, TZ, 15, 26, 15, '7ae8ff', 0, BRILHA)
luz(TX, 18, TZ, 80, 3.2, '5ae0ff')
luz(TX - 32, 30, TZ, 60, 1.6, 'cfe8ff'); luz(TX + 32, 30, TZ, 60, 1.6, 'cfe8ff')   # holofotes nos gigantes

# consolas de comando à volta (pequeninas ao pé dos gigantes = dá a escala)
def consola(x, z, yaw):
    if K.invade(x, z, yaw, 6, 3, 0, 3): return
    G('caixa', x, 0, z, 5.4, 1.1, 2.4, METALE, yaw, COLIDE, forcar=True)
    G('caixa', x, 1.1, z, 5.0, 1.6, 0.3, '0a1830', yaw, forcar=True)
    G('caixa', x, 1.25, z, 4.6, 1.3, 0.35, rng.choice([NEON, NEON2, '7affb0']), yaw, BRILHA, forcar=True)
    a = math.radians(yaw)
    G('cil', x - math.sin(a) * 2.2, 0, z - math.cos(a) * 2.2, 0.8, 1.2, 0.8, '2f6bea', forcar=True)
for k in range(16):
    a = k * math.pi * 2 / 16 + 0.2
    if 0.6 < (a % math.pi) < 2.5: continue               # deixa livres os lados (onde estão os gigantes)
    consola(TX + math.sin(a) * 40, TZ + math.cos(a) * 40, math.degrees(a) + 180)
for x in range(60, 101, 14):                             # filas de consolas na chicane
    for z in (-110, -84, -60, -36):
        consola(x + rng.uniform(-2, 2), z, 90)

# ================================================================== DOCAS das armaduras (atrás da reta da partida) e as armaduras
def armadura_paulo(x, z, yaw, k=1.0):
    y = 0.0; a = math.radians(yaw); fx, fz = math.sin(a), math.cos(a); rx, rz = math.cos(a), -math.sin(a)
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
    y = 0.0; a = math.radians(yaw); fx, fz = math.sin(a), math.cos(a); rx, rz = math.cos(a), -math.sin(a)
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


for j, x in enumerate(range(-200, 201, 50)):
    z = Z0 + 18
    m.g('caixa', x, 0, z, 30, 0.6, 22, '2a303c', 0, COLIDE)                                   # plataforma da doca
    for l in (-1, 1): m.g('caixa', x + l * 14, 0, z - 4, 1.6, 34, 1.6, '4a505c', 0, COLIDE)   # pórtico
    m.g('caixa', x, 34, z - 4, 30, 1.6, 1.6, '4a505c'); m.g('caixa', x, 32.6, z - 4.9, 28, 0.6, 0.2, NEON2, 0, BRILHA)
    (armadura_paulo if j % 2 == 0 else armadura_dino)(x, z, 0, 1.25)
    luz(x, 30, z + 8, 40, 1.2, 'ffe8b0')
painel('placa_mecha_hangar', -110, 40, Z0 + 3.6, 40, 10, 0, 0.3, '1a1e26', brilha=True)

# ================================================================== pilares e guardas do PASSADIÇO e dos ganchos
for n_, i in enumerate(K.ao_longo(list(range(N)), 6.0)):
    if P.P[i, 1] < 2.5: continue
    for sd in (-1, 1):
        q = K.lado(i, sd * (P.W[i] + 0.7))
        m.g('caixa', q[0], q[1] - 0.2, q[2], 0.3, 1.2, 6.2, NEON, P.yaw[i], COLIDE | BRILHA)

# ================================================================== ZIGUEZAGUE de treino: alvos do Magma e do Espectro e torretas
def alvo_magma(x, z, yaw):
    if K.invade(x, z, yaw, 4, 4, 0, 6): return
    G('esf', x, 1.6, z, 3, 3.2, 2.6, '5a2a18', yaw, COLIDE, forcar=True)
    G('esf', x, 4, z, 2, 1.9, 2, '5a2a18', forcar=True)
    G('caixa', x, 1.6, z, 0.3, 2, 2.7, LAR, yaw + 25, BRILHA, forcar=True)


def alvo_espectro(x, z, yaw):
    if K.invade(x, z, yaw, 4, 4, 0, 6): return
    G('caixa', x, 0, z, 2.2, 3.4, 1.6, '1a0f22', yaw, COLIDE, forcar=True)
    G('esf', x, 4.2, z, 2.2, 2.2, 2.2, '1a0f22', forcar=True)
    for l in (-1, 1): G('cone', x + l * 0.7, 5, z, 0.5, 2.2, 0.5, '0c0612', 0, forcar=True)
    G('esf', x, 4.3, z, 1.2, 0.4, 2.3, ROX, flags=BRILHA, forcar=True)


TR = K.faixa_idx(-146, 6, -188, -110)
for k_, i in enumerate(K.ao_longo(TR, 10.0)):
    sd = 1 if k_ % 2 else -1
    q = K.lado(i, sd * (P.W[i] + 6))
    yaw = float(P.yaw[i]) + (90 if sd < 0 else -90)
    (alvo_magma if k_ % 2 == 0 else alvo_espectro)(q[0], q[2], yaw)
    t = K.lado(i, -sd * (P.W[i] + 6))
    if not K.invade(t[0], t[2], 0, 3, 3, 0, 4):
        G('cil', t[0], 0, t[2], 1.8, 2.2, 1.8, METALE, 0, COLIDE, forcar=True)
        G('caixa', t[0], 2.6, t[2], 1.6, 1.2, 2.4, '2f6bea', yaw + 180, forcar=True)
    if k_ % 2 == 0:
        mx, mz = (q[0] + t[0]) / 2, (q[2] + t[2]) / 2
        L = math.hypot(q[0] - t[0], q[2] - t[2])
        m.g('caixa', mx, 6.5, mz, 0.25, 0.25, L, VERM if k_ % 4 == 0 else ROX, math.degrees(math.atan2(q[0] - t[0], q[2] - t[2])), BRILHA)
painel('placa_mecha_treino', X0 + 3.6, 14, -60, 30, 7.5, 90, 0.2, '200a10', brilha=True)

# ================================================================== caixotes, tanques e robôs de manutenção espalhados
for _ in range(160):
    x, z = rng.uniform(X0 + 10, X1 - 10), rng.uniform(Z0 + 40, Z1 - 10)
    if math.hypot(x - TX, z - TZ) < 62: continue
    d, i = P.arvore.query([x, z])
    if not (P.W[i] + 5 < d < 60): continue
    r_ = rng.random()
    if r_ < 0.5: G('caixa', x, 0, z, 2.6, 2.6, 6, rng.choice(['2f6bea', 'c8ccd4', 'ffd23f', '3a404c']), rng.choice([0, 90]) + rng.uniform(-5, 5), COLIDE)
    elif r_ < 0.75: G('cil', x, 0, z, 4, 5, 4, 'd8dce4', 0, COLIDE | METAL)
    else:   # robô de manutenção (cabeça com olho azul)
        G('cil', x, 0, z, 1.6, 2.2, 1.6, 'c8ccd4', 0, COLIDE)
        G('esf', x, 2.6, z, 1.4, 1.2, 1.4, '2f6bea'); G('esf', x, 2.7, z + 0.6, 0.5, 0.5, 0.3, NEON, 0, BRILHA)

m.corrida(rampas=((0.05, 10),), moedas=(0.05, 0.2, 0.36, 0.53, 0.7, 0.86), caixas=(0.13, 0.46, 0.79), candeeiros=0, dirigivel=False)
for f in (0.86, 0.91):   # prensas no ziguezague de treino
    i = int(N * f)
    m.add('esmagador', [round(float(v), 3) for v in P.P[i]], round(float(P.yaw[i]), 2), (round(float(P.W[i]), 2), 4.6, f), 6)
m.gravar()
print(P.info())
print('cruzamentos:', len(P.auto_cruzamentos()), '· peças tiradas:', len(K.tirados), '· inclinação máx %.0f°' % np.abs(P.incl).max())

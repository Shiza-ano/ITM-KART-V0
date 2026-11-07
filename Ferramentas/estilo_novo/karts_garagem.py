# OS 12 KARTS DA GARAGEM DE TESTE (v0.8c), no estilo novo, cada um em 5 NÍVEIS (o de base + 4 melhorias):
#   L1 SUCATA    feito de tábuas, cartão, cordas e latas, com rodas velhas de madeira
#   L2 REMENDOS  a forma do kart já em chapa, com remendos da cor dele, para-choques de tábua, rodas médias
#   L3 PINTADO   o kart a sério: pintado, com os detalhes dele (≈ o kart que há no jogo), pneus gordos
#   L4 TURBO     + escapes cromados, farolins, para-choques em tubo e um extra próprio de cada kart
#   L5 LENDA     uma versão especial: garrafas de nitro, néon por baixo e um extra "lendário" de cada kart
# Exporta Assets/ITM_Jogo/Resources/ITM_Teste/kg_<kart>_<nível>.bytes e as rodas roda_<velha|media|gorda>_<f|t>.
# Mesmo referencial dos karts ITM (cm; Blender X direita, Y frente, Z cima). As cores das submalhas "corpo", "det",
# "escuro", "jante", "neon" e "emblema" vêm da pintura de cada kart (ITMGaragemTeste.cs); as outras são fixas.
# Uso: python3 Ferramentas/estilo_novo/karts_garagem.py [kart ...] [--prev pasta]
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blender_comum import *
from mathutils import Euler

KARTS = ['itm', 'coroa', 'furia', 'tacho', 'foguete', 'jdm', 'hotdog', 'fusca', 'bolha', 'chuveiro', 'tanque', 'pesadelo']
# pinturas (corpo, det, escuro, jante, néon, emblema) — as mesmas de ITMGaragemTeste.cs; aqui só para as pré-visualizações
PINTURAS = dict(itm=('2b2f8f', 'ffc93c', '12164a', 'ffc93c', '40e0ff'), coroa=('121214', 'ffc93c', '1c1c20', 'e8b43a', 'ffc93c'),
    furia=('ff8a1f', '16161a', '2a2a30', '2b2e36', 'ffb040'), tacho=('2b6fd8', 'ffc93c', '2a2c33', 'd8dde5', '7fff5a'),
    foguete=('2340d8', 'ffc93c', '141a4a', 'd8dde5', '40e0ff'), jdm=('d8202a', 'f2f2f2', '2a0e10', 'd8dde5', 'ff3060'),
    hotdog=('d81e1e', 'ffd21f', '5a2a10', 'ffd21f', 'ffb040'), fusca=('5aa8f0', 'ffffff', '1f4a8a', 'd8dde5', '80e0ff'),
    bolha=('7fd8ff', 'ff7ad0', '2a2c33', 'd8dde5', 'bff4ff'), chuveiro=('2b6fd8', 'ffc93c', '2a2c33', 'e8b43a', '40e0ff'),
    tanque=('5a7a3a', 'ffc93c', '2e3e22', '5a5f66', '7fff5a'), pesadelo=('18181c', 'ff2020', '0a0a0c', '2b2e36', 'ff2020'))
RODAS = (('f', 58.6, 13.75, 21.6, 40.4, 13.35), ('t', -68.1, 16.3, 27.5, 40.35, 15.9))   # lado, y, raio, largura, x, z

def materiais():
    return dict(
        CORPO=mat('corpo', hexc('2b2f8f'), 0.1, 0.35), DET=mat('det', hexc('ffc93c'), 0.2, 0.35), ESC=mat('escuro', hexc('12164a'), 0.1, 0.5),
        PRETO=mat('preto', hexc('17181d'), 0.0, 0.6), METAL=mat('metal', hexc('c9ced6'), 0.9, 0.25), BANCO=mat('banco', hexc('25272e'), 0.0, 0.7),
        LUZ=mat('luz', hexc('fff4d6'), 0.0, 0.2, emis=3), FAROLIN=mat('farolin', hexc('ff3030'), 0.0, 0.2, emis=3), EMB=mat('emblema', hexc('ffffff')),
        PNEU=mat('pneu', hexc('202024'), 0.0, 0.9), JANTE=mat('jante', hexc('d8dde5'), 0.8, 0.3),
        MAD=mat('madeira', hexc('b8763c')), MADE=mat('madeira_esc', hexc('7a4a26')), CORDA=mat('corda', hexc('c9a46a')),
        CHAPA=mat('chapa', hexc('8e959e'), 0.6, 0.5), FERR=mat('ferrugem', hexc('9a5a32'), 0.2, 0.8), NEON=mat('neon', hexc('40e0ff'), 0, 0.2, emis=4),
        CART=mat('cartao', hexc('c8a06a')), FITA=mat('fita', hexc('d9d2bf')), PAO=mat('pao', hexc('e0a050')), PAOV=mat('pao_velho', hexc('a8783c')),
        SALS=mat('salsicha', hexc('c8452c')), MOST=mat('mostarda', hexc('ffd21f')), KET=mat('ketchup', hexc('d81e1e')), ALF=mat('alface', hexc('6cc23a')),
        CALDO=mat('caldo', hexc('7fc23a')), INOX=mat('inox', hexc('b9c2cc'), 0.9, 0.2), LOUCA=mat('louca', hexc('f4f6f8')), AGUA=mat('agua', hexc('7fd8ff'), emis=0.3),
        PATO=mat('pato', hexc('ffd21f')), BICO=mat('bico', hexc('ff8a1f')), BOLHA=mat('bolha', hexc('bff4ff'), emis=0.5), VIDRO=mat('vidro', hexc('22324a'), 0.3, 0.1),
        CHAMA=mat('chama', hexc('ff7a1f'), emis=4), CHAMA2=mat('chama2', hexc('ffe14a'), emis=4), OURO=mat('ouro', hexc('f0b93a'), 1, 0.3),
        VEL=mat('veludo', hexc('a0142a')), BRANCO=mat('branco', hexc('f4f4f2')), COBRE=mat('cobre', hexc('d0703a'), 1, 0.3),
        CAMO=mat('camo', hexc('3c5a2a')), OLHO=mat('olho_neon', hexc('ff2020'), emis=5),
        LACA=mat('laca', hexc('121214'), 0.3, 0.15), CARB=mat('carbono', hexc('26272d'), 0.2, 0.4))

# ------------------------------------------------------------------ ajudas
def tabua(a, b, larg, esp, m):
    a, b = Vector(a), Vector(b); d = b - a
    o = cubo((a + b) / 2, (larg, d.length, esp)); o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector((0, 1, 0)).rotation_difference(d.normalized())
    ativo(o); bpy.ops.object.transform_apply(rotation=True, location=False, scale=False)
    bevel(o, min(larg, esp) * 0.25, 2); dar(o, m); suave(o, 40); return o

def caixa(loc, tam, r, rot=(0, 0, 0), seg=4, nome='cx'):
    o = cubo(loc, tam, rot, nome); bevel(o, r, seg); return o

def arcos(o, folga=3.0, larg=34):
    """corta as cavas das rodas"""
    for (lado, y, R, W, x, z) in RODAS:
        for s in (1, -1):
            c = cil((s * x, y, z), R + folga, larg, rot=(0, 90, 0), v=40); boole(o, c, 'DIFFERENCE')
    return o

def emblema(M, P, loc, incl, larg=22, alt=15, aro=True):
    """crachá no capô com o decalque (lê-se de FRENTE: u cresce para -X)"""
    x, y, z = loc
    pl = esfera((x, y, z - 2.6), (larg * 0.68, alt * 0.77, 2.6), 32, 12, rot=(incl, 0, 0)); P(pl, M['ESC'])
    if aro:
        a = toro((x, y, z - 2.4), larg * 0.665, 0.9, rot=(incl, 0, 0), seg=40, mseg=8); a.scale = (1, alt * 0.77 / (larg * 0.665), 1); P(a, M['DET'])
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y + 0.5 * math.sin(math.radians(-incl)), z + 0.05), rotation=(math.radians(incl), 0, 0))
    dec = bpy.context.object; dec.scale = (larg, alt, 1); ativo(dec); bpy.ops.object.transform_apply(scale=True, rotation=False, location=False)
    dec.data.uv_layers.new(); c = math.cos(math.radians(incl))
    for poly in dec.data.polygons:
        for li in poly.loop_indices:
            v = dec.data.vertices[dec.data.loops[li].vertex_index].co
            dec.data.uv_layers.active.data[li].uv = (0.5 - v.x / larg, 0.5 - (v.y / c) / alt)
    P(dec, M['EMB'])

def decal_lado(M, P, x, y, z, larg=18, alt=12, s=1):
    """decalque na ilharga (lê-se de fora)"""
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y, z), rotation=(math.radians(90), 0, math.radians(90 * s)))
    dec = bpy.context.object; dec.scale = (larg, alt, 1); ativo(dec); bpy.ops.object.transform_apply(scale=True, rotation=False, location=False)
    dec.data.uv_layers.new()
    for poly in dec.data.polygons:
        for li in poly.loop_indices:
            v = dec.data.vertices[dec.data.loops[li].vertex_index].co
            dec.data.uv_layers.active.data[li].uv = (0.5 + s * v.y / larg, 0.5 + v.z / alt)
    P(dec, M['EMB'])

def coroa(M, P, loc, r, h, m=None, pontas=5, rot=(0, 0, 0)):
    m = m or M['OURO']; x, y, z = loc
    b = cil((x, y, z), r, h * 0.45, v=40, rot=rot); P(b, m, 30)
    for k in range(pontas):
        a = 2 * math.pi * k / pontas
        px, py = x + math.cos(a) * r * 0.86, y + math.sin(a) * r * 0.86
        P(cil((px, py, z + h * 0.45), r * 0.3, h * 0.6, v=4, r2=0.1), m, 20)
        P(esfera((px, py, z + h * 0.8), (r * 0.12,) * 3, 12, 8), M['DET'] if m != M['DET'] else M['FAROLIN'])
    P(toro((x, y, z - h * 0.2), r * 1.02, r * 0.08, seg=40, mseg=8), m)

def chama(M, P, loc, comp, raio, dirv=(0, -1, 0)):
    d = Vector(dirv).normalized(); p = Vector(loc)
    q = Vector((0, 0, 1)).rotation_difference(d)   # a ponta do cone (+Z) vai para longe
    for (k, mm, rr, cc) in ((0, M['CHAMA'], raio, comp), (1, M['CHAMA2'], raio * 0.55, comp * 0.6)):
        o = cil(p + d * cc / 2, rr, cc, v=16, r2=0.2); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q
        P(o, mm, 30)

def banco(M, P, y=-36, z=21.5, m=None, abas=True, larg=40):
    m = m or M['BANCO']
    P(caixa((0, y, z), (larg, 34, 7), 3), m)
    P(caixa((0, y - 19, z + 22.5), (larg + 2, 8, 42), 3.5, rot=(-12, 0, 0)), m)
    if abas:
        for s in (1, -1): P(caixa((s * larg * 0.52, y - 12, z + 18.5), (6, 26, 30), 2.5, rot=(-12, s * -14, 0)), m)
    P(caixa((0, y - 18.2, z + 24.5), (6, 8.6, 34), 1, rot=(-12, 0, 0)), M['DET'])

def volante(M, P, y=17, z=55, m=None):
    m = m or M['PRETO']
    P(cil((0, y + 5, z - 6), 2.2, 18, rot=(60, 0, 0), v=16), M['PRETO'])
    P(toro((0, y, z), 11, 2.0, rot=(60, 0, 0), seg=40, mseg=12), m)
    P(cil((0, y + 0.2, z + 0.3), 4, 2.4, rot=(60, 0, 0), v=24), M['ESC'])

def tabuas_base(M, P, comp=200):
    for x in (-22, 0, 22):
        P(tabua((x, -comp / 2, 9), (x, comp / 2, 9), 20, 3.2, M['MAD'] if x else M['MADE']), M['MAD'] if x else M['MADE'])
    for y in (-80, -20, 50, 92):
        P(tabua((-34, y, 12), (34, y, 12), 8, 3, M['MADE']), M['MADE'])
    for y in (-80, 50):
        for s in (1, -1): P(toro((s * 33, y, 11), 3.6, 0.7, rot=(0, 90, 0), seg=16, mseg=6), M['CORDA'])

def sucata_comum(M, P, banco_y=-44, farol=True, motor=True):
    """caixote como banco, volante de madeira num pau, lata como farol, lata como motor"""
    P(caixa((0, banco_y, 24), (38, 32, 26), 1.2, seg=2), M['MAD'])
    for s in (1, -1): P(tabua((s * 19.4, banco_y - 15, 12), (s * 19.4, banco_y + 15, 36), 4, 1.6, M['MADE']), M['MADE'])
    P(cubo((0, banco_y, 38), (34, 28, 4)), M['BANCO'])
    P(cil((0, 22, 30), 1.8, 40, rot=(55, 0, 0), v=10), M['MADE'])
    P(toro((0, 10, 46), 10, 1.8, rot=(55, 0, 0), seg=24, mseg=8), M['MAD'])
    if farol:
        P(cil((0, 101, 22), 6, 9, rot=(90, 0, 0), v=20), M['CHAPA']); P(cil((0, 105.6, 22), 5, 0.6, rot=(90, 0, 0), v=20), M['LUZ'])
    if motor:
        P(cil((0, -86, 18), 9, 14, v=20), M['FERR']); P(tubo([(4, -90, 24), (8, -102, 26), (10, -108, 36)], 1.6, 'tubo'), M['FERR'])

def chassis_preto(M, P, comp=196):
    P(caixa((0, -4, 7.5), (62, comp, 5), 2.4, seg=3), M['PRETO'])

def remendos(M, P, lista):
    for r in lista:
        x, y, z, sx, sy = r[:5]; rx = r[5] if len(r) > 5 else 0; ry = r[6] if len(r) > 6 else 0
        o = cubo((x, y, z), (sx, sy, 1.2), rot=(rx, ry, 0)); bevel(o, 0.6, 2); P(o, M['CORPO'])
        for (dx, dy) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            off = Vector((dx * (sx / 2 - 1.2), dy * (sy / 2 - 1.2), 0.9))
            off.rotate(Euler((math.radians(rx), math.radians(ry), 0)))
            P(esfera(Vector((x, y, z)) + off, (0.8, 0.8, 0.8), 8, 6), M['METAL'])

def pc_tabua(M, P, yF=108, yT=-112, zF=12, zT=14, larg=44):
    P(tabua((-larg, yF, zF), (larg, yF, zF), 8, 4, M['MAD']), M['MAD'])
    P(tabua((-larg, yT, zT), (larg, yT, zT), 8, 4, M['MAD']), M['MAD'])

def pc_tubo(M, P, y, z, larg=46, s=1, m=None):
    m = m or M['PRETO']
    P(tubo([(-larg, y - s * 12, z), (-larg + 12, y + s * 5, z), (0, y + s * 8, z), (larg - 12, y + s * 5, z), (larg, y - s * 12, z)], 3.2, 'pc'), m)
    for k in (1, -1): P(cil((k * 24, y, z - 1), 1.8, 12, rot=(90, 0, 0), v=16), M['METAL'])

def farois(M, P, y, z, dx=19, r=6.5):
    for s in (1, -1):
        P(esfera((s * dx, y, z), (r, r * 0.5, r), 32, 16), M['LUZ'])
        P(toro((s * dx, y - 0.9, z), r * 1.02, r * 0.18, rot=(90, 0, 0), seg=32, mseg=10), M['METAL'])

def farolins(M, P, y, z, dx=30):
    for s in (1, -1): P(caixa((s * dx, y, z), (12, 2, 5), 1.2, seg=2), M['FAROLIN'])

def escapes(M, P, y0=-92, z0=27, dx=9, saida=(16, -114, 47), m=None):
    m = m or M['METAL']
    for s in (1, -1):
        P(tubo([(s * dx, y0, z0), (s * (dx + 3), y0 - 12, z0), (s * (saida[0] - 1), saida[1] + 2, saida[2] - 14), (s * saida[0], saida[1], saida[2])], 2.6, 'esc'), m)
        P(cil((s * saida[0], saida[1], saida[2] + 3), 3.0, 6, v=24, r2=4.2), m); P(cil((s * saida[0], saida[1], saida[2] + 6.1), 3.2, 0.4, v=24), M['PRETO'])

def escapes_tras(M, P, y=-112, z=16, dx=14, r=3.4, m=None):
    """escapes horizontais a sair para trás"""
    m = m or M['METAL']
    for s in (1, -1):
        P(cil((s * dx, y, z), r, 14, rot=(90, 0, 0), v=24), m); P(cil((s * dx, y - 7, z), r * 0.75, 0.6, rot=(90, 0, 0), v=24), M['PRETO'])

def guarda_lamas(M, P, m=None):
    m = m or M['PRETO']
    for s in (1, -1):
        ext = cil((s * 40.4, 58.6, 15), 20.5, 21, rot=(0, 90, 0), v=48); inn = cil((s * 40.4, 58.6, 15), 17.6, 24, rot=(0, 90, 0), v=48)
        boole(ext, inn, 'DIFFERENCE'); corte = cubo((s * 40.4, 60, 31), (30, 50, 30)); boole(ext, corte, 'INTERSECT')
        bevel(ext, 0.8, 2, 40); P(ext, m, 35)

def nitro(M, P, x=46, y=-14, z=24, comp=34):
    for s in (1, -1):
        P(cil((s * x, y, z), 4.2, comp, rot=(90, 0, 0), v=20), M['NEON'])
        for yy in (y - comp * 0.4, y + comp * 0.4): P(toro((s * x, yy, z), 4.4, 0.7, rot=(90, 0, 0), seg=20, mseg=6), M['METAL'])
        P(cil((s * x, y - comp / 2 - 1.5, z), 2.2, 3, rot=(90, 0, 0), v=12), M['METAL'])

def neon_baixo(M, P, x=30, comp=150, y=-6):
    for s in (1, -1): P(cubo((s * x, y, 4.5), (3, comp, 1.2)), M['NEON'])

def asa(M, P, y=-110, z=63, larg=70, m=None, apoio=None, inc=-8):
    m = m or M['CORPO']
    P(caixa((0, y, z), (larg, 16, 2.6), 1.2, rot=(inc, 0, 0), seg=3), m)
    for s in (1, -1): P(caixa((s * (larg / 2 + 0.5), y, z - 3), (2, 18, 10), 0.8, seg=2), M['DET'])
    for s in (1, -1): P(tabua((s * larg * 0.37, y + 10, z - 30), (s * larg * 0.37, y + 2, z - 1), 3, 6, apoio or M['METAL']), apoio or M['METAL'])

def chamas_laterais(M, P, x, y, z, s, n=3, m=None):
    for k in range(n):
        P(esfera((s * x, y - k * 9, z), (0.8, 9 - k * 2, 3.2 - k * 0.6), 12, 8), m or M['DET'])

def estrela(M, P, loc, r, m, rot=(0, 0, 0)):
    pts = []
    for k in range(10):
        a = math.pi / 2 + k * math.pi / 5; rr = r if k % 2 == 0 else r * 0.45
        pts.append((math.cos(a) * rr, math.sin(a) * rr))
    me = bpy.data.meshes.new('estrela'); vs = [(p[0], p[1], 0) for p in pts]
    me.from_pydata(vs, [], [list(range(10))]); o = bpy.data.objects.new('estrela', me); bpy.context.collection.objects.link(o)
    md = o.modifiers.new('sol', 'SOLIDIFY'); md.thickness = r * 0.25; aplicar(o)
    o.rotation_euler = [math.radians(a) for a in rot]; o.location = loc
    ativo(o); bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    P(o, m, 20)

# ================================================================== 1-2. KART ITM (e a versão COROA)
def k_itm(N, M, P, coroa_=False):
    if coroa_ and N == 5: return k_coroa_lenda(M, P)
    if N == 1:
        tabuas_base(M, P)
        P(caixa((0, 86, 20), (46, 26, 18), 1.5, seg=2), M['MAD'])
        for k in range(3): P(tabua((-23.5, 74 + k * 8, 14), (-23.5, 74 + k * 8, 26), 2, 6, M['MADE']), M['MADE'])
        sucata_comum(M, P)
        if coroa_: coroa(M, P, (0, -44, 41), 9, 9, M['CART'])       # coroa de cartão em cima do caixote
        return 'velha'
    pele = M['CHAPA'] if N == 2 else M['CORPO']
    casco = caixa((0, 4, 20), (54, 150, 22), 10, seg=6, nome='casco'); aplicar(casco)
    boole(casco, esfera((0, 80, 22), (33, 31, 17), 36, 18), 'UNION')
    for s in (1, -1):
        boole(casco, esfera((s * 37, -8, 18), (14, 46, 12.5), 32, 16), 'UNION')
        if N >= 3: boole(casco, esfera((s * 37, 38, 19), (8, 6, 6), 24, 12), 'DIFFERENCE')
    cava = caixa((0, -14, 36), (40, 92, 30), 9, seg=5); aplicar(cava); boole(casco, cava, 'DIFFERENCE')
    P(casco, pele, 50)
    chassis_preto(M, P)
    if N == 2:
        remendos(M, P, ((-24, 60, 33, 16, 14, -14), (30, -10, 29, 10, 22), (-38, -30, 27, 8, 16), (14, 88, 32, 12, 9, -30)))
        pc_tabua(M, P)
        P(caixa((0, -36, 21.5), (38, 32, 6), 2, seg=3), M['BANCO']); P(caixa((0, -54, 40), (38, 7, 34), 2.5, rot=(-12, 0, 0), seg=3), M['BANCO'])
        P(cil((0, 22, 49), 2, 18, rot=(60, 0, 0), v=12), M['PRETO']); P(toro((0, 17, 55), 10, 1.8, rot=(60, 0, 0), seg=28, mseg=8), M['PRETO'])
        P(cil((0, -84, 24), 10, 18, v=20), M['CHAPA']); P(tubo([(6, -90, 28), (10, -104, 30), (12, -110, 40)], 2, 'esc'), M['FERR'])
        P(cil((0, 101, 23), 5.5, 6, rot=(90, 0, 0), v=20), M['CHAPA']); P(cil((0, 104.2, 23), 4.6, 0.6, rot=(90, 0, 0), v=20), M['LUZ'])
        if coroa_: coroa(M, P, (0, 86, 36), 7, 7, M['DET'])
        return 'media'
    for s in (1, -1): P(esfera((s * 37, -8, 29.6), (3.2, 38, 1.6), 24, 8), M['DET'])
    emblema(M, P, (0, 86.5, 41.8), -24)
    farois(M, P, 104.5, 23)
    pc_tubo(M, P, 108, 12)
    banco(M, P, m=M['VEL'] if coroa_ and N == 5 else None)
    volante(M, P, m=M['DET'] if coroa_ else None)
    P(caixa((0, -82, 29), (32, 22, 18), 3), M['METAL']); P(caixa((0, -83, 39.5), (26, 18, 3), 1.4, seg=3), M['DET'])
    if coroa_:                                   # frisos dourados à volta da cava
        P(tubo([(-21, 32, 33), (-22, -30, 33), (-17, -58, 33), (0, -60, 33), (17, -58, 33), (22, -30, 33), (21, 32, 33), (0, 33, 33), (-21, 32, 33)], 1.0, 'friso'), M['DET'])
    if N == 3: return 'gorda'
    pc_tubo(M, P, -110, 15, 48, s=-1)
    farolins(M, P, -116.6, 16)
    guarda_lamas(M, P)
    for s in (1, -1):
        for k in range(7): P(esfera((s * 50.2, -40 + k * 10, 16.5), (1.1, 1.1, 1.1), 12, 8), M['METAL'])
    escapes(M, P)
    for k in range(5): P(caixa((0, -74 - k * 4, 38.5), (34, 1.2, 5), 0.5, seg=2), M['METAL'])
    P(cil((19, -78, 36), 6, 7, rot=(0, 90, 0), v=32), M['DET']); P(cil((23.2, -78, 36), 6.4, 1.2, rot=(0, 90, 0), v=32), M['METAL'])
    P(caixa((0, 30, 38), (36, 10, 9), 3, rot=(-24, 0, 0)), M['ESC'])
    for s in (-1, 1):
        P(cil((s * 8, 26.5, 41.5), 3.4, 1.6, rot=(66, 0, 0), v=24), M['METAL']); P(cil((s * 8, 26.0, 41.9), 2.6, 1.6, rot=(66, 0, 0), v=24), M['LUZ'])
    if coroa_:
        for s in (1, -1): coroa(M, P, (s * 16, -114, 54), 3.6, 3.4, M['DET'], pontas=4)   # pontas dos escapes em coroa
    if N == 4: return 'gorda'
    nitro(M, P); neon_baixo(M, P)
    for s in (1, -1): chamas_laterais(M, P, 50.4, 30, 19, s)
    asa(M, P, m=M['DET'] if coroa_ else M['CORPO'])
    P(tubo([(-24, -60, 22), (-22, -64, 60), (0, -66, 66), (22, -64, 60), (24, -60, 22)], 2.2, 'santo'), M['METAL'] if not coroa_ else M['DET'])
    if coroa_:
        coroa(M, P, (0, -110, 70), 13, 13, M['DET'], pontas=7)                       # a grande coroa na asa
        P(caixa((0, -64, 30), (44, 2, 26), 1, rot=(-8, 0, 0)), M['VEL'])            # capa de veludo nas costas
    return 'gorda'

# ================================================================== 2b. KART ITM COROA · LENDA "ULTRA" (v0.8f)
# A versão máxima do preto e dourado: laca preta com reflexo, frisos de ouro a contornar tudo, "cara" de rei zangado
# (faróis com pálpebras e grelha dourada em sorriso), compressor cromado com cornetas, 4 escapes laterais com chamas,
# banco de veludo acolchoado com botões de ouro, capa de veludo, asa em pescoço de cisne com coroas nas pontas.
def k_coroa_lenda(M, P):
    L, D, O = M['LACA'], M['DET'], M['OURO']
    casco = caixa((0, 4, 20), (54, 150, 22), 10, seg=6, nome='casco'); aplicar(casco)
    boole(casco, esfera((0, 80, 22), (33, 31, 17), 36, 18), 'UNION')
    for s in (1, -1):
        boole(casco, esfera((s * 37, -8, 18), (14, 46, 12.5), 32, 16), 'UNION')
        boole(casco, esfera((s * 37, 38, 19), (8, 6, 6), 24, 12), 'DIFFERENCE')
    cava = caixa((0, -14, 36), (40, 92, 30), 9, seg=5); aplicar(cava); boole(casco, cava, 'DIFFERENCE')
    P(casco, L, 50)
    chassis_preto(M, P)
    P(caixa((0, -4, 4.6), (64, 198, 1.2), 0.5, seg=2), M['NEON'])                       # néon dourado por baixo
    # frisos de ouro: cava, pontões e nariz
    P(tubo([(-21, 32, 33), (-22, -30, 33), (-17, -58, 33), (0, -60, 33), (17, -58, 33), (22, -30, 33), (21, 32, 33), (0, 33, 33), (-21, 32, 33)], 1.1, 'friso'), D)
    for s in (1, -1):
        P(tubo([(s * 37, 34, 29.5), (s * 45, 10, 29.8), (s * 47, -20, 29.6), (s * 44, -46, 28.5), (s * 36, -54, 26)], 0.9, 'frisoPontao'), D)
        P(tubo([(s * 49.5, 26, 16), (s * 51.4, -8, 17), (s * 49.5, -44, 16)], 0.8, 'frisoLado'), D)
        decal_lado(M, P, s * 51.4, -6, 22, 14, 9.5, s)                                     # coroa nos pontões
    P(tubo([(-30, 92, 22), (-18, 106, 26), (0, 110, 27), (18, 106, 26), (30, 92, 22)], 1.0, 'frisoNariz'), D)
    emblema(M, P, (0, 84.5, 42.6), -24, 20, 14)
    coroa(M, P, (0, 96, 37.5), 5.2, 6, O, pontas=5, rot=(-24, 0, 0))                       # coroa no bico
    # cara: faróis com pálpebras zangadas e grelha dourada em sorriso
    farois(M, P, 104.5, 23)
    for s in (1, -1):
        p_ = esfera((s * 19, 104.6, 27), (7.6, 4.2, 4.4), 24, 12, rot=(0, 0, s * -16)); boole(p_, cubo((s * 19, 104.6, 21), (20, 12, 10), rot=(0, 0, s * -16)), 'DIFFERENCE'); P(p_, L, 30)
        P(cubo((s * 19, 107.6, 27.6), (13, 1.2, 1.4), rot=(0, 0, s * -16)), D)
    P(caixa((0, 108.6, 14.5), (26, 3, 7), 2.5, seg=3), M['PRETO'])
    for k in range(7): P(caixa((-10.5 + k * 3.5, 110.2, 14.5 - abs(k - 3) * 0.5), (1.4, 1.4, 5 - abs(k - 3) * 0.6), 0.5, seg=2), O)
    # splitter de carbono com lábio de ouro e para-choques
    P(caixa((0, 112, 8), (74, 10, 2.2), 1, seg=2), M['CARB'])
    P(tubo([(-37, 116.5, 8), (0, 118.2, 8), (37, 116.5, 8)], 0.8, 'labio'), D)
    for s in (1, -1): P(caixa((s * 38, 108, 11), (2, 12, 8), 0.6, seg=2), D)
    # guarda-lamas da frente em laca com aro de ouro
    for s in (1, -1):
        ext = cil((s * 40.4, 58.6, 15), 20.5, 22, rot=(0, 90, 0), v=48); inn = cil((s * 40.4, 58.6, 15), 17.6, 26, rot=(0, 90, 0), v=48)
        boole(ext, inn, 'DIFFERENCE'); boole(ext, cubo((s * 40.4, 60, 31), (30, 50, 30)), 'INTERSECT'); bevel(ext, 0.8, 2, 40); P(ext, L, 35)
    # banco de veludo acolchoado com botões de ouro e coroa no encosto; volante de ouro
    banco(M, P, m=M['VEL'])
    for i in range(3):
        for j in range(4):
            P(esfera(((i - 1) * 11, -59.6 - j * 0.85 * 0.21, 30 + j * 8.2), (1.1, 1.1, 1.1), 10, 6), O)
    coroa(M, P, (0, -63.5, 68), 6, 6, O, pontas=5)
    volante(M, P, m=O)
    P(caixa((0, 30, 38), (36, 10, 9), 3, rot=(-24, 0, 0)), M['CARB'])
    for s in (-1, 1):
        P(cil((s * 8, 26.5, 41.5), 3.4, 1.6, rot=(66, 0, 0), v=24), O); P(cil((s * 8, 26.0, 41.9), 2.6, 1.6, rot=(66, 0, 0), v=24), M['LUZ'])
    # compressor cromado com tampa de ouro e 2 cornetas a sair por cima
    P(caixa((0, -84, 30), (34, 26, 18), 3), M['METAL'])
    for k in range(4): P(caixa((0, -73 - k * 6, 30), (36, 1.2, 14), 0.4, seg=2), O)
    P(caixa((0, -84, 42), (24, 16, 6), 2), M['METAL'])
    P(caixa((0, -84, 45.6), (25, 17, 1.6), 0.6, seg=2), O)
    for x in (-6.5, 6.5):
        P(cil((x, -84, 52), 4.0, 10, v=24, r2=5.2), M['METAL']); P(toro((x, -84, 57), 5.2, 0.7, seg=24, mseg=6), O)
        P(cil((x, -84, 56.8), 4.2, 0.4, v=24), M['PRETO'])
    # 4 escapes laterais cromados com chamas
    for s in (1, -1):
        for k in range(2):
            y = -92 - k * 7
            P(tubo([(s * 18, y, 26 - k * 3), (s * 34, y - 2, 24 - k * 3), (s * 50, y - 4, 22 - k * 3)], 2.2, 'escape'), M['METAL'])
            P(cil((s * 52, y - 4, 22 - k * 3), 2.9, 4, rot=(0, 90, 0), v=20), O)
            chama(M, P, (s * 54, y - 4, 22 - k * 3), 13, 2.6, (s, -0.2, 0.1))
    farolins(M, P, -116.6, 16)
    pc_tubo(M, P, -110, 15, 48, s=-1, m=O)
    # nitro dourado, chamas nos pontões
    nitro(M, P, 46, -14, 24, 34)
    for s in (1, -1): chamas_laterais(M, P, 50.6, 30, 19, s, 3, O)
    # capa de veludo a cair pelas costas
    P(caixa((0, -66, 40), (46, 2, 22), 1, rot=(-25, 0, 0), seg=2), M['VEL'])
    P(caixa((0, -74, 27), (50, 2, 12), 1, rot=(-60, 0, 0), seg=2), M['VEL'])
    P(tubo([(-24, -66, 51), (0, -66.6, 52), (24, -66, 51)], 0.9, 'fecho'), O)
    # asa em pescoço de cisne: laca preta, borda de ouro, coroas nas pontas e a coroa grande no meio
    P(caixa((0, -112, 72), (80, 18, 2.8), 1.2, rot=(-8, 0, 0), seg=3), L)
    P(tubo([(-40, -103.5, 72.8), (0, -103.2, 73.2), (40, -103.5, 72.8)], 0.8, 'bordaAsa'), D)
    for s in (1, -1):
        P(caixa((s * 40.5, -112, 68), (2.2, 22, 14), 0.8, seg=2), L)
        coroa(M, P, (s * 40.5, -112, 76.5), 4.2, 4.2, O, pontas=4)
        P(tubo([(s * 14, -96, 34), (s * 14, -104, 54), (s * 14, -110, 70.5)], 1.6, 'pescoco'), O)
    coroa(M, P, (0, -112, 75.5), 10, 10, O, pontas=7)
    P(tubo([(-24, -60, 22), (-22, -64, 60), (0, -66, 66), (22, -64, 60), (24, -60, 22)], 2.2, 'santo'), O)
    return 'gorda'

# ================================================================== 3. FÚRIA (superdesportivo em cunha)
def furia_casco(M, P, pele, N):
    casco = caixa((0, 0, 21), (80, 206, 24), 9, seg=5, nome='casco'); aplicar(casco)
    corte = cubo((0, 72, 43.5), (140, 130, 40), rot=(-12.9, 0, 0)); boole(casco, corte, 'DIFFERENCE')     # capô em cunha
    tras = cubo((0, -128, 40), (140, 60, 30), rot=(10, 0, 0)); boole(casco, tras, 'DIFFERENCE')
    cava = caixa((0, -20, 38), (46, 74, 30), 8, seg=4); aplicar(cava); boole(casco, cava, 'DIFFERENCE')
    if N >= 3:
        for s in (1, -1):
            ent = esfera((s * 42, -22, 23), (8, 22, 7), 24, 12); boole(casco, ent, 'DIFFERENCE')
    arcos(casco)
    P(casco, pele, 40)

def k_furia(N, M, P):
    if N == 1:
        tabuas_base(M, P)
        cunha = cubo((0, 80, 20), (52, 40, 22)); corte = cubo((0, 100, 38), (80, 70, 30), rot=(-25, 0, 0)); boole(cunha, corte, 'DIFFERENCE')
        bevel(cunha, 1, 2); P(cunha, M['CART'])
        for k in range(3): P(cubo((-10 + k * 10, 84 - k, 30.5 - k * 2), (24, 4, 0.4), rot=(-25, 0, 0)), M['FITA'])
        P(cubo((0, -100, 40), (60, 8, 2)), M['CART'])                                   # "asa" de cartão
        for s in (1, -1): P(cil((s * 18, -96, 26), 1.2, 28, v=8), M['MADE'])
        sucata_comum(M, P, farol=False)
        for s in (1, -1): P(cil((s * 14, 101, 18), 4, 6, rot=(90, 0, 0), v=16), M['CHAPA']); P(cil((s * 14, 104, 18), 3.3, 0.5, rot=(90, 0, 0), v=16), M['LUZ'])
        return 'velha'
    furia_casco(M, P, M['CHAPA'] if N == 2 else M['CORPO'], N)
    chassis_preto(M, P, 200)
    if N == 2:
        remendos(M, P, ((-22, 60, 31.2, 18, 14, -12.9), (28, 30, 32.6, 12, 18), (-30, -70, 30.5, 14, 12), (20, 88, 25.5, 12, 10, -12.9)))
        pc_tabua(M, P, 110, -112)
        P(caixa((0, -36, 21.5), (38, 32, 6), 2, seg=3), M['BANCO']); P(caixa((0, -54, 40), (38, 7, 34), 2.5, rot=(-12, 0, 0), seg=3), M['BANCO'])
        volante(M, P, 12, 45)
        for s in (1, -1): P(cil((s * 22, 102, 20), 5, 5, rot=(90, 0, 0), v=20), M['CHAPA'])
        return 'media'
    # PINTADO: faróis em fenda, grelha, risca preta, ponteira, asa baixa
    for s in (1, -1):
        P(caixa((s * 22, 99, 21.5), (18, 6, 3), 1.2, rot=(-12.9, 0, s * 8), seg=2), M['LUZ'])
        P(esfera((s * 42.5, -22, 23), (3, 20, 5.5), 20, 10), M['PRETO'])
    P(caixa((0, 104, 9), (76, 14, 3), 1.2, seg=2), M['PRETO'])                          # splitter
    P(caixa((0, 103.5, 15), (34, 3, 6), 1.2, seg=2), M['PRETO'])
    for s in (1, -1): P(cubo((s * 7, 40, 33.2), (5, 120, 0.6), rot=(-6, 0, 0)), M['DET'])
    emblema(M, P, (0, 72, 26.8), -12.9, 18, 12)
    banco(M, P, -40, 18)
    volante(M, P, 6, 46)
    P(caixa((0, -100, 37), (70, 12, 2.4), 1, rot=(6, 0, 0), seg=2), M['CORPO'])        # ducktail
    for s in (1, -1): P(tubo([(s * 20, -56, 30), (s * 20, -60, 52), (0, -62, 56), (-s * 20, -60, 52)], 2, 'arco'), M['PRETO'])
    if N == 3: return 'gorda'
    farolins(M, P, -103, 26, 28)
    escapes_tras(M, P, -103, 14, 10, 3.2)
    asa(M, P, -104, 58, 82, M['PRETO'])
    for s in (1, -1): P(caixa((s * 42, 70, 12), (4, 30, 8), 1.5, seg=2), M['PRETO'])     # canards
    P(caixa((0, -10, 41), (14, 40, 10), 4, rot=(4, 0, 0)), M['PRETO'])                  # tomada de ar no tejadilho
    if N == 4: return 'gorda'
    nitro(M, P, 49, -40, 30, 26); neon_baixo(M, P, 32)
    asa(M, P, -110, 70, 90, M['DET'], M['PRETO'])
    P(caixa((0, -48, 52), (3, 36, 18), 1.2, rot=(-25, 0, 0), seg=2), M['CORPO'])       # barbatana de tubarão
    for s in (1, -1): chamas_laterais(M, P, 42, 70, 22, s, 3)
    estrela(M, P, (0, 52, 30.6), 8, M['DET'], rot=(-12.9, 0, 0))
    return 'gorda'

# ================================================================== 4. TACHO (panela com caldo verde)
def panela(M, P, pele, y=-6, r=30, h=34, z0=10, caldo=True, amolgado=False):
    ext = cil((0, y, z0 + h / 2), r, h, v=48); inn = cil((0, y, z0 + h / 2 + 3), r - 2.4, h, v=48); boole(ext, inn, 'DIFFERENCE')
    if amolgado:
        for (a, k) in ((0.7, 7), (2.6, 5), (4.2, 6)):
            boole(ext, esfera((math.cos(a) * (r + k * 0.7), y + math.sin(a) * (r + k * 0.7), z0 + h * 0.55), (k, k, k), 16, 8), 'DIFFERENCE')
    bevel(ext, 0.8, 2, 40); P(ext, pele, 35)
    P(toro((0, y, z0 + h), r - 1.2, 1.6, seg=48, mseg=10), pele)
    if caldo:
        P(cil((0, y, z0 + h - 6), r - 2.5, 1, v=48), M['CALDO'])
        for (dx, dy, rr) in ((-10, 8, 4), (8, -6, 3), (12, 12, 2.5), (-4, -14, 3.5)): P(esfera((dx, y + dy, z0 + h - 5.6), (rr, rr, rr * 0.6), 16, 8), M['CALDO'])
    return z0 + h

def k_tacho(N, M, P):
    if N == 1:
        tabuas_base(M, P)
        top = panela(M, P, M['FERR'], -10, 28, 30, 11, caldo=False, amolgado=True)
        for s in (1, -1): P(tabua((s * 26, -10, top - 6), (s * 36, -10, top - 6), 4, 3, M['MADE']), M['MADE'])
        P(cil((0, 22, 30), 1.8, 40, rot=(55, 0, 0), v=10), M['MADE']); P(esfera((0, 10, 46), (7, 5, 2.6), 16, 8, rot=(55, 0, 0)), M['MAD'])   # colher de pau
        P(cil((0, 98, 18), 5, 50, rot=(0, 90, 0), v=16), M['MAD'])                          # rolo da massa como para-choques
        for s in (1, -1): P(cil((s * 29, 98, 18), 2, 10, rot=(0, 90, 0), v=10), M['MADE'])
        return 'velha'
    pele = M['CHAPA'] if N == 2 else (M['COBRE'] if N == 5 else M['INOX'])
    chassis_preto(M, P)
    top = panela(M, P, pele, -6, 30, 34, 10)
    for s in (1, -1):                                                                        # pegas
        P(toro((s * 33, -6, top - 6), 6, 1.8, rot=(0, 0, 0), seg=24, mseg=8), M['PRETO'] if N < 5 else M['OURO'])
    P(cil((0, 92, 18), 5, 54, rot=(0, 90, 0), v=20), M['MAD'])                              # rolo da massa
    for s in (1, -1): P(cil((s * 31, 92, 18), 2, 10, rot=(0, 90, 0), v=10), M['MADE'])
    P(caixa((0, 66, 16), (30, 40, 8), 3), M['PRETO'] if N > 2 else M['CHAPA'])
    if N == 2:
        remendos(M, P, ((30.2, 6, 26, 10, 12, 0, 90), (-30.2, -16, 30, 12, 10, 0, 90), (0, 24.3, 22, 12, 9, 90)))
        pc_tabua(M, P, 112, -96)
        P(cil((0, 30, 44), 1.8, 22, rot=(55, 0, 0), v=12), M['MADE']); P(esfera((0, 22, 52), (7, 5, 2.6), 16, 8, rot=(55, 0, 0)), M['MAD'])
        return 'media'
    # PINTADO: concha como volante, bandeira, tampa no espeto, faróis
    P(tubo([(0, 30, 30), (0, 28, 46), (0, 22, 54)], 1.4, 'concha'), M['INOX']); P(esfera((0, 20, 56), (6, 6, 3.5), 16, 8), M['INOX'])
    P(cil((16, -26, 60), 0.8, 48, v=8), M['METAL']); P(cubo((24, -26, 78), (16, 0.6, 10)), M['CORPO'])
    farois(M, P, 86.5, 20, 10, 4.5)
    decal_lado(M, P, 30.3, -6, 24, 16, 11, 1); decal_lado(M, P, -30.3, -6, 24, 16, 11, -1)
    if N == 3: return 'gorda'
    escapes(M, P, -30, 20, 8, (20, -46, 52))
    farolins(M, P, -37, 16, 20)
    P(cil((0, -60, 62), 26, 2.4, v=48, rot=(-14, 0, 0)), pele); P(esfera((0, -60, 64.5), (4, 4, 3), 16, 8), M['PRETO'])      # tampa como asa
    for s in (1, -1): P(tabua((s * 16, -50, 40), (s * 16, -58, 61), 3, 4, M['METAL']), M['METAL'])
    P(caixa((0, -42, 12), (40, 20, 6), 2), M['PRETO'])
    if N == 4: return 'gorda'
    nitro(M, P, 44, -40, 22, 24); neon_baixo(M, P, 26)
    for (dx, dy, dz, rr) in ((-6, -2, 50, 9), (6, -10, 58, 11), (-2, -4, 70, 8), (10, 2, 66, 6)): P(esfera((dx, dy, dz), (rr, rr, rr * 0.8), 20, 10), M['BRANCO'])   # vapor
    coroa(M, P, (0, -60, 66), 8, 8, M['OURO'])
    return 'gorda'

# ================================================================== 5. FOGUETE (o descapotável azul com tubeira de foguete atrás)
# Segue o Foguete do jogo: carroçaria larga e baixa com nariz redondo e para-choques de borracha preta, riscas amarelas
# e entradas de ar no capô, risca amarela de lado, santo-antónio quadrado, asa preta com pontas amarelas e, na traseira
# preta, a TUBEIRA (aro cromado com o brilho amarelo) entre os farolins vermelhos.
def foguete_casco(M, P, pele, N):
    c = caixa((0, -4, 23), (84, 200, 24), 10, seg=5, nome='casco'); aplicar(c)
    boole(c, esfera((0, 66, 21), (42, 40, 15), 40, 18), 'UNION')                     # nariz redondo
    for (y, R) in ((58.6, 16), (-68.1, 18.5)):                                         # guarda-lamas abaulados
        for s_ in (1, -1): boole(c, esfera((s_ * 36, y, 24), (10, R * 1.5, 13), 28, 14), 'UNION')
    boole(c, caixa((0, -26, 40), (54, 74, 30), 9, seg=4), 'DIFFERENCE')              # habitáculo aberto
    arcos(c, 3)
    P(c, pele, 40)

def k_foguete(N, M, P):
    if N == 1:
        tabuas_base(M, P)
        cx = caixa((0, 40, 24), (66, 70, 18), 1.5, seg=2); P(cx, M['CART'])           # capô de cartão com riscas de fita
        for s_ in (1, -1): P(cubo((s_ * 9, 46, 33.2), (6, 50, 0.4)), M['FITA'])
        P(caixa((0, -86, 26), (60, 34, 20), 1.5, seg=2), M['CART'])
        P(cil((0, -104, 28), 9, 12, rot=(90, 0, 0), v=20), M['FERR']); P(cil((0, -110.2, 28), 7.5, 0.6, rot=(90, 0, 0), v=20), M['MOST'])   # lata = tubeira
        for s_ in (1, -1): P(tabua((s_ * 20, -62, 12), (s_ * 20, -62, 58), 3, 3, M['MADE']), M['MADE'])
        P(tabua((-20, -62, 58), (20, -62, 58), 3, 3, M['MADE']), M['MADE'])
        P(cubo((0, -96, 46), (56, 10, 1.2)), M['CART'])                                 # asa de cartão
        sucata_comum(M, P, banco_y=-30, farol=False, motor=False)
        for s_ in (1, -1): P(cil((s_ * 18, 76, 26), 4, 5, rot=(90, 0, 0), v=16), M['CHAPA']); P(cil((s_ * 18, 78.6, 26), 3.3, 0.5, rot=(90, 0, 0), v=16), M['LUZ'])
        return 'velha'
    pele = M['CHAPA'] if N == 2 else M['CORPO']
    foguete_casco(M, P, pele, N)
    chassis_preto(M, P, 200)
    # traseira preta com a tubeira
    P(caixa((0, -103, 24), (80, 4, 22), 1.5, seg=2), M['PRETO'] if N > 2 else M['FERR'])
    P(toro((0, -106, 24), 9, 2.6, rot=(90, 0, 0), seg=40, mseg=12), M['METAL'] if N > 2 else M['FERR'])
    P(esfera((0, -107, 24), (8, 5, 8), 24, 12), M['MOST'] if N > 2 else M['FERR'])
    # santo-antónio quadrado
    arco = M['PRETO']
    for s_ in (1, -1): P(tabua((s_ * 22, -64, 30), (s_ * 22, -64, 64), 3.4, 3.4, arco), arco)
    P(tabua((-22, -64, 64), (22, -64, 64), 3.4, 3.4, arco), arco)
    if N == 2:
        remendos(M, P, ((22, 50, 35.6, 16, 18), (-26, -60, 35.2, 12, 14), (42.4, -10, 24, 18, 10, 0, 90)))
        pc_tabua(M, P, 106, -112)
        P(caixa((0, -36, 21.5), (38, 32, 6), 2, seg=3), M['BANCO']); P(caixa((0, -54, 40), (38, 7, 34), 2.5, rot=(-12, 0, 0), seg=3), M['BANCO'])
        volante(M, P, 6, 46)
        for s_ in (1, -1): P(cil((s_ * 22, 98, 24), 4.6, 5, rot=(90, 0, 0), v=20), M['CHAPA'])
        return 'media'
    # PINTADO
    P(esfera((0, 102, 11), (40, 7, 6.5), 32, 12), M['PRETO'])                         # para-choques de borracha
    for s_ in (1, -1):
        P(esfera((s_ * 25, 98, 26), (3.6, 2, 2.6), 16, 8), M['LUZ'])                  # faróis
        P(cubo((s_ * 9, 44, 35.4), (5, 54, 0.6), rot=(-3, 0, s_ * -6)), M['DET'])     # riscas do capô
        P(caixa((s_ * 22, 36, 35.2), (12, 10, 1.6), 0.6, seg=2), M['PRETO'])          # entradas de ar
        P(caixa((s_ * 44.2, -6, 21), (1.4, 92, 3.2), 0.5, seg=2), M['DET'])           # risca de lado
        P(caixa((s_ * 26, -104.6, 28), (12, 1.6, 3.6), 0.6, seg=2), M['FAROLIN'])
        decal_lado(M, P, s_ * 44.3, -16, 28, 16, 11, s_)
    banco(M, P, -40, 20)
    volante(M, P, 4, 47)
    asa(M, P, -92, 52, 74, M['PRETO'], M['PRETO'], -4)
    if N == 3: return 'gorda'
    # TURBO: chama na tubeira, escapes, splitter e tomadas de ar laterais
    chama(M, P, (0, -110, 24), 26, 7.5)
    escapes_tras(M, P, -106, 12, 30, 3)
    P(caixa((0, 104, 6), (76, 10, 2.4), 1, seg=2), M['PRETO'])
    for s_ in (1, -1): P(caixa((s_ * 43, -48, 28), (4, 18, 8), 2, rot=(0, 0, s_ * 10)), M['PRETO'])
    P(caixa((0, 58, 36), (16, 22, 6), 3, rot=(-4, 0, 0)), M['PRETO'])                  # tomada de ar no capô
    if N == 4: return 'gorda'
    # LENDA: foguetes laterais com chamas, riscas douradas, nitro, néon e asa maior
    for s_ in (1, -1):
        P(cil((s_ * 48, -60, 34), 6, 40, rot=(90, 0, 0), v=24), M['CORPO'])
        P(cil((s_ * 48, -34, 34), 6, 12, rot=(-90, 0, 0), v=24, r2=0.4), M['DET'])
        P(cil((s_ * 48, -84, 34), 4.5, 7, rot=(90, 0, 0), v=20, r2=6.2), M['METAL'])
        P(caixa((s_ * 44, -60, 30), (6, 12, 4), 1.5), M['PRETO'])
        chama(M, P, (s_ * 48, -88, 34), 16, 4.6)
        chamas_laterais(M, P, 44.6, 50, 26, s_, 3)
    neon_baixo(M, P, 32)
    asa(M, P, -100, 66, 86, M['DET'], M['PRETO'], -6)
    estrela(M, P, (0, 76, 33.4), 7, M['DET'], rot=(-8, 0, 0))
    return 'gorda'

# ================================================================== 6. JDM 09 (sedan rebaixado)
def jdm_casco(M, P, pele, N, baixo=0):
    z = 25 - baixo
    c = caixa((0, 0, z), (86, 208, 26), 6, seg=4, nome='casco'); aplicar(c)
    boole(c, cubo((0, 118, z + 18), (140, 40, 30), rot=(-30, 0, 0)), 'DIFFERENCE')
    arcos(c, 2.5)
    P(c, pele, 35)
    cab = caixa((0, -14, z + 26), (72, 92, 28), 7, seg=4); aplicar(cab)
    boole(cab, cubo((0, 46, z + 44), (120, 40, 40), rot=(-38, 0, 0)), 'DIFFERENCE')
    boole(cab, cubo((0, -76, z + 44), (120, 40, 40), rot=(32, 0, 0)), 'DIFFERENCE')
    P(cab, M['VIDRO'], 35)
    tej = caixa((0, -16, z + 40.6), (70, 60, 2.6), 1.2, seg=2); P(tej, pele)
    for s in (1, -1):
        P(tabua((s * 35.6, 28, z + 13), (s * 35.6, 15, z + 40), 3, 3, pele), pele)
        P(tabua((s * 35.6, -58, z + 13), (s * 35.6, -46, z + 40), 3, 3, pele), pele)
        P(cubo((s * 35.8, -15, z + 26), (1.4, 3, 26)), pele)
    return z

def k_jdm(N, M, P):
    if N == 1:
        tabuas_base(M, P)
        cx = caixa((0, -6, 34), (70, 150, 34), 1.5, seg=2); P(cx, M['CART'])              # caixa de cartão com janelas desenhadas
        for s in (1, -1):
            for y in (10, -30): P(cubo((s * 35.2, y, 40), (0.4, 30, 14)), M['ESC'])
        P(cubo((0, 69.2, 40), (56, 0.4, 14)), M['ESC'])
        for k in range(2): P(cubo((0, -6 + k * 40, 51.2), (72, 6, 0.4)), M['FITA'])
        for s in (1, -1): P(cil((s * 20, 101, 18), 4, 6, rot=(90, 0, 0), v=16), M['CHAPA']); P(cil((s * 20, 104, 18), 3.3, 0.5, rot=(90, 0, 0), v=16), M['LUZ'])
        P(cil((0, -86, 18), 7, 12, v=20), M['FERR'])
        return 'velha'
    pele = M['CHAPA'] if N == 2 else M['CORPO']
    z = jdm_casco(M, P, pele, N, 4 if N >= 4 else 0)
    chassis_preto(M, P, 200)
    if N == 2:
        remendos(M, P, ((-43.4, 30, z + 2, 14, 12, 0, 90), (43.4, -40, z + 4, 18, 10, 0, 90), (20, 70, z + 13.6, 16, 14), (-14, -90, z + 13.6, 14, 10)))
        pc_tabua(M, P, 108, -110, 14, 16, 46)
        for s in (1, -1): P(cil((s * 26, 100, z + 2), 5, 5, rot=(90, 0, 0), v=20), M['CHAPA'])
        return 'media'
    for s in (1, -1):
        P(caixa((s * 27, 101.5, z + 4), (20, 5, 6), 1.5, rot=(0, 0, s * -6), seg=2), M['LUZ'])
        P(caixa((s * 30, -104.4, z + 6), (20, 2, 6), 1.2, seg=2), M['FAROLIN'])
        P(caixa((s * 43.6, -14, z - 2), (1.4, 120, 2), 0.5, seg=2), M['DET'])
    P(caixa((0, 104, z - 5), (40, 3, 8), 1, seg=2), M['PRETO'])
    emblema(M, P, (0, 88, z + 13.2), -8, 16, 11)
    if N == 3: return 'gorda'
    P(caixa((0, -98, z + 16), (70, 10, 2.6), 1, rot=(-10, 0, 0), seg=2), M['PRETO'])          # aileron de mala
    for s in (1, -1): P(caixa((s * 44, -8, 10), (4, 110, 6), 2, seg=2), M['PRETO'])             # embaladeiras
    escapes_tras(M, P, -106, 12, 26, 4)
    P(caixa((0, 106, 9), (80, 8, 3), 1, seg=2), M['PRETO'])
    if N == 4: return 'gorda'
    asa(M, P, -96, z + 46, 92, M['PRETO'], M['PRETO'], -6)
    neon_baixo(M, P, 34, 170)
    for s in (1, -1):
        P(caixa((s * 46, 96, z - 2), (6, 10, 3), 1, rot=(0, 0, s * 20), seg=2), M['PRETO'])      # canards
        chamas_laterais(M, P, 43.8, 70, z + 4, s, 3)
    P(caixa((0, 30, z + 15), (30, 30, 5), 3, rot=(-8, 0, 0)), M['PRETO'])                     # tomada de ar no capô
    estrela(M, P, (0, -16, z + 42.5), 9, M['DET'])
    return 'gorda'

# ================================================================== 7. CACHORRO-QUENTE
def k_hotdog(N, M, P):
    if N == 1:
        tabuas_base(M, P)
        P(esfera((0, -6, 26), (28, 92, 15), 36, 18), M['PAOV'])                                 # pão duro
        for k in range(4): P(esfera((0, 50 - k * 34, 39.5), (14, 5, 2), 16, 8, rot=(0, 0, 20)), M['PAO'])
        sucata_comum(M, P, banco_y=-30, motor=False)
        return 'velha'
    chassis_preto(M, P)
    if N == 2:
        P(caixa((0, -4, 13), (64, 196, 4), 1.5, seg=2), M['CHAPA'])                             # tabuleiro de chapa
        remendos(M, P, ((22, 60, 15.6, 14, 18), (-24, -60, 15.6, 12, 16)))
    for s in (1, -1): P(esfera((s * 17, -6, 26), (17, 96, 14), 40, 18), M['PAO'] if N > 1 else M['PAOV'])
    P(esfera((0, -6, 33), (11.5, 108, 11.5), 32, 16), M['SALS'])
    if N == 2:
        pc_tabua(M, P, 108, -116)
        P(caixa((0, -40, 41), (24, 20, 4), 1.5), M['BANCO'])
        P(toro((0, 30, 50), 8, 1.6, rot=(60, 0, 0), seg=24, mseg=8), M['PRETO']); P(cil((0, 34, 44), 1.8, 12, rot=(60, 0, 0), v=12), M['PRETO'])
        return 'media'
    zig = [(math.sin(k * 1.1) * 7, 80 - k * 7.5, 44.4 + math.cos(k * 0.4)) for k in range(22)]
    P(tubo(zig, 1.6, 'mostarda'), M['MOST'])
    P(tubo([(math.sin(k * 0.9 + 1) * 4, 70 - k * 9, 44.6) for k in range(16)], 1.3, 'ketchup'), M['KET'])
    for s in (1, -1): P(tubo([(s * 22, 60 - k * 12, 31 + math.sin(k * 1.7) * 1.4) for k in range(11)], 2.2, 'alface'), M['ALF'])
    P(caixa((0, -40, 42), (26, 22, 5), 2), M['BANCO']); P(caixa((0, -54, 54), (26, 5, 22), 2, rot=(-12, 0, 0)), M['BANCO'])
    volante(M, P, 24, 56)
    farois(M, P, 92, 20, 18, 4.5)
    if N == 3: return 'gorda'
    for (s, mm) in ((1, M['KET']), (-1, M['MOST'])):                                          # bisnagas como escapes
        P(cil((s * 14, -98, 30), 6, 26, rot=(-70, 0, 0), v=24), mm)
        P(cil((s * 14, -111, 34.5), 2.6, 10, rot=(-70, 0, 0), v=16, r2=0.8), mm)
    farolins(M, P, -103, 18, 24)
    pc_tubo(M, P, -108, 14, 44, s=-1)
    if N == 4: return 'gorda'
    nitro(M, P, 46, -40, 22, 26); neon_baixo(M, P, 28)
    for k in range(6): P(esfera((math.sin(k) * 6, 50 - k * 20, 45.6), (4, 6, 1.2), 12, 8), M['MOST'])                 # queijo derretido
    P(cil((0, 70, 60), 0.9, 40, v=8), M['MAD']); P(cubo((7, 70, 74), (14, 0.6, 9)), M['CORPO'])                       # palito com bandeira
    coroa(M, P, (0, 60, 46), 7, 7, M['OURO'])
    return 'gorda'

# ================================================================== 8. FUSCA AZUL
def fusca_corpo(M, P, pele, N):
    c = esfera((0, -10, 24), (38, 100, 34), 48, 24, nome='fusca'); boole(c, cubo((0, 0, -10), (100, 260, 40)), 'DIFFERENCE')
    arcos(c, 3.5)
    P(c, pele, 40)
    for (y, R) in ((58.6, 16), (-68.1, 18.5)):
        for s in (1, -1):
            g = esfera((s * 40, y, 18), (13, R * 1.35, R * 1.05), 32, 16); boole(g, cubo((s * 40, y, -2), (40, 80, 30)), 'DIFFERENCE')
            boole(g, cil((s * 40, y, 15), R + 1.5, 40, rot=(0, 90, 0), v=40), 'DIFFERENCE'); P(g, pele, 40)
    return c

def k_fusca(N, M, P):
    if N == 1:
        tabuas_base(M, P)
        e = esfera((0, -10, 26), (30, 70, 26), 24, 12); boole(e, cubo((0, 0, -4), (100, 200, 40)), 'DIFFERENCE')
        md = e.modifiers.new('dec', 'DECIMATE'); md.decimate_type = 'UNSUBDIV'; md.iterations = 1; P(e, M['MAD'], 10)  # carapaça de ripas
        for k in range(-3, 4): P(tubo([(k * 8, 58, 28), (k * 8.5, 10, 50), (k * 8.5, -40, 48), (k * 8, -78, 28)], 0.8, 'ripa'), M['MADE'])
        sucata_comum(M, P, banco_y=-20, motor=False)
        return 'velha'
    pele = M['CHAPA'] if N == 2 else M['CORPO']
    chassis_preto(M, P)
    fusca_corpo(M, P, pele, N)
    for s in (1, -1):
        P(esfera((s * 24, 18, 46), (8, 18, 9), 20, 10, rot=(0, s * -30, 0)), M['VIDRO'])
        P(esfera((s * 26, -36, 48), (7, 20, 9), 20, 10, rot=(0, s * -34, 0)), M['VIDRO'])
    P(esfera((0, 34, 46), (24, 7, 10), 24, 12, rot=(-35, 0, 0)), M['VIDRO'])
    if N == 2:
        remendos(M, P, ((18, 50, 44, 14, 12, -40), (-24, -50, 46, 12, 14, 30), (30, -10, 46, 10, 16, 0, 50)))
        pc_tabua(M, P, 104, -118)
        for s in (1, -1): P(cil((s * 40, 82, 26), 5, 5, rot=(90, 0, 0), v=20), M['CHAPA'])
        return 'media'
    for s in (1, -1):
        P(esfera((s * 40, 82, 26), (5.5, 3, 5.5), 24, 12), M['LUZ']); P(toro((s * 40, 81, 26), 5.6, 1, rot=(90, 0, 0), seg=24, mseg=8), M['METAL'])
        P(caixa((s * 41, -6, 9), (10, 70, 2.5), 1, seg=2), M['PRETO'])                         # estribos
        P(esfera((s * 40, -92, 24), (3.5, 2, 6), 16, 8), M['FAROLIN'])
    P(cil((0, 86, 36), 7, 1.4, rot=(-55, 0, 0), v=32), M['METAL'])
    emblema(M, P, (0, 76, 40), -55, 12, 10, aro=False)
    for k in range(5): P(cubo((0, -100 + k * 0.5, 38 + k * 3), (24, 0.8, 1.2), rot=(40, 0, 0)), M['ESC'])    # grelha do motor atrás
    pc_tubo(M, P, 102, 14, 42, m=M['METAL'])
    if N == 3: return 'gorda'
    pc_tubo(M, P, -116, 16, 42, s=-1, m=M['METAL'])
    for s in (1, -1): P(tabua((s * 26, 14, 59), (s * 26, -44, 59), 2.4, 2.4, M['METAL']), M['METAL'])          # porta-bagagens
    for y in (6, -14, -34): P(cil((0, y, 59.5), 1.2, 54, rot=(0, 90, 0), v=10), M['METAL'])
    P(caixa((0, -14, 66), (30, 22, 12), 2.5), M['MADE']); P(cubo((0, -14, 66), (31, 3, 12.4)), M['CORDA'])
    escapes_tras(M, P, -112, 12, 14, 3)
    if N == 4: return 'gorda'
    nitro(M, P, 47, -14, 30, 26); neon_baixo(M, P, 32)
    pr = esfera((0, -14, 74), (14, 56, 2.4), 24, 8); P(pr, M['DET'])                             # prancha de surf
    P(esfera((0, -14, 76.2), (3, 50, 0.6), 12, 6), M['CORPO'])
    for (x, y, z, a) in ((30, 30, 40, 30), (-31, -20, 42, -20), (25, -60, 40, 50), (-26, 40, 38, -40)):    # flores
        for k in range(5):
            aa = k * 1.256
            P(esfera((x, y + math.cos(aa) * 3.6, z + math.sin(aa) * 3.6), (1.2, 2.6, 2.6), 10, 6), M['BRANCO'])
        P(esfera((x * 1.02, y, z), (1.6, 2, 2), 10, 6), M['MOST'])
    return 'gorda'

# ================================================================== 9. BOLHA
def k_bolha(N, M, P):
    if N == 1:
        tabuas_base(M, P)
        sucata_comum(M, P)
        P(cil((20, -80, 30), 7, 24, v=20), M['AGUA']); P(cil((20, -80, 44), 3, 5, v=16), M['BRANCO'])         # frasco de sabão
        P(cil((-22, 40, 40), 0.8, 50, v=8, rot=(0, -20, 0)), M['MADE']); P(toro((-30, 40, 64), 7, 1, rot=(0, 70, 0), seg=24, mseg=6), M['MADE'])  # varinha
        P(toro((-36, 40, 66), 6.2, 0.4, rot=(0, 70, 0), seg=24, mseg=6), M['BOLHA'])
        return 'velha'
    chassis_preto(M, P, 180)
    P(caixa((0, 0, 14), (50, 140, 8), 3), M['CHAPA'] if N == 2 else M['PRETO'])
    if N == 2:
        pc_tabua(M, P, 96, -98, 12, 14, 40)
        P(caixa((0, -20, 22), (34, 30, 6), 2, seg=3), M['BANCO']); P(caixa((0, -36, 38), (34, 6, 28), 2, rot=(-12, 0, 0), seg=3), M['BANCO'])
        volante(M, P, 30, 44)
        for a in (0, 90): P(toro((0, -6, 42), 60, 1.2, rot=(0, a, 90), seg=64, mseg=8), M['METAL'])           # aro de arame
        remendos(M, P, ((0, 40, 18.6, 20, 20),))
        return 'media'
    banco(M, P, -20, 18, larg=34)
    volante(M, P, 32, 44)
    P(caixa((0, 50, 22), (30, 30, 10), 4), M['CORPO'])
    farois(M, P, 66, 22, 10, 4)
    # a bolha: arcos (só se vê o contorno) e brilhos
    for (a, b) in ((0, 0), (90, 0), (0, 90), (45, 90), (-45, 90)):
        P(toro((0, -6, 42), 62, 0.9, rot=(a, b, 0), seg=72, mseg=8), M['BOLHA'])
    P(toro((0, -6, 42), 62.4, 1.6, rot=(90, 0, 0), seg=72, mseg=8), M['NEON'] if N == 5 else M['BOLHA'])
    for (x, y, z, r) in ((-30, 30, 80, 6), (-36, 22, 72, 2.6)): P(esfera((x, y, z), (r, r, r * 0.5), 16, 8, rot=(30, -30, 0)), M['BRANCO'])
    if N == 3: return 'gorda'
    escapes_tras(M, P, -80, 16, 10, 3)
    for (x, y, z, r) in ((14, -96, 24, 6), (-10, -104, 34, 4.5), (4, -112, 44, 3.4), (-16, -118, 22, 3)):   # bolhinhas a sair
        P(toro((x, y, z), r, 0.5, rot=(90, 0, 0), seg=24, mseg=6), M['BOLHA']); P(esfera((x - r * 0.3, y, z + r * 0.4), (r * 0.2,) * 3, 8, 6), M['BRANCO'])
    farolins(M, P, -70, 16, 18)
    if N == 4: return 'gorda'
    nitro(M, P, 32, -30, 22, 24); neon_baixo(M, P, 22, 130)
    cores = ['CORPO', 'DET', 'NEON', 'FAROLIN', 'MOST']
    for k, c in enumerate(cores): P(toro((0, -6, 42), 64.5 + k * 1.6, 0.7, rot=(70, 0, 0), seg=72, mseg=6), M[c])   # arco-íris
    for k in range(7):
        a = k * 0.9; P(esfera((math.cos(a) * 72, -6 + math.sin(a) * 72, 42 + math.sin(a * 2) * 20), (5, 5, 5), 16, 8), M['BOLHA'])
    return 'gorda'

# ================================================================== 10. CHUVEIRO (banheira)
def banheira(M, P, pele, z0=16, borda=True):
    ext = caixa((0, -6, z0 + 14), (60, 150, 28), 13, seg=6); aplicar(ext)
    inn = caixa((0, -6, z0 + 22), (52, 142, 28), 11, seg=6); aplicar(inn); boole(ext, inn, 'DIFFERENCE')
    P(ext, pele, 40)
    P(caixa((0, -6, z0 + 22), (52, 140, 1), 10, seg=4), M['AGUA'])
    return z0 + 28

def pato(M, P, loc, esc=1.0, m=None):
    x, y, z = loc; k = esc
    P(esfera((x, y, z + 4 * k), (5 * k, 6.5 * k, 4.2 * k), 20, 10), m or M['PATO'])
    P(esfera((x, y + 3.5 * k, z + 10 * k), (3.6 * k,) * 3, 20, 10), m or M['PATO'])
    P(esfera((x, y + 6.8 * k, z + 9.5 * k), (1.8 * k, 2 * k, 0.9 * k), 12, 6), M['BICO'])
    for s in (1, -1): P(esfera((x + s * 1.8 * k, y + 6.2 * k, z + 11.2 * k), (0.6 * k,) * 3, 8, 6), M['PRETO'])

def k_chuveiro(N, M, P):
    if N == 1:
        tabuas_base(M, P)
        ext = cil((0, -10, 26), 32, 26, v=32); inn = cil((0, -10, 32), 29, 26, v=32); boole(ext, inn, 'DIFFERENCE'); P(ext, M['MAD'], 10)  # selha de madeira
        for z in (16, 34): P(toro((0, -10, z), 32.2, 1, seg=32, mseg=6), M['FERR'])
        P(cil((0, -10, 33), 29, 1, v=32), M['AGUA'])
        P(cil((0, -50, 52), 0.9, 60, v=8), M['MADE']); P(cil((0, -50, 82), 6, 4, v=16, r2=3), M['FERR'])      # regador pendurado
        pato(M, P, (18, 8, 39), 1.0)
        P(cil((0, 98, 18), 4, 6, rot=(90, 0, 0), v=16), M['CHAPA']); P(cil((0, 101, 18), 3.3, 0.5, rot=(90, 0, 0), v=16), M['LUZ'])
        return 'velha'
    pele = M['CHAPA'] if N == 2 else (M['OURO'] if N == 5 else M['LOUCA'])
    chassis_preto(M, P)
    top = banheira(M, P, pele)
    for (x, y) in ((22, 50), (-22, 50), (22, -62), (-22, -62)): P(esfera((x, y, 13), (5, 5, 5), 16, 8), M['OURO'] if N > 2 else M['METAL'])  # pés
    P(tubo([(0, -76, 30), (0, -80, 70), (0, -78, 84), (0, -60, 90), (0, -50, 86)], 1.6, 'chuveiro'), M['METAL'])
    P(cil((0, -50, 84), 7, 3, v=24, r2=5), M['METAL'])
    if N == 2:
        remendos(M, P, ((30.2, 0, 30, 14, 12, 0, 90), (-30.2, -40, 28, 12, 12, 0, 90)))
        pc_tabua(M, P, 102, -110)
        pato(M, P, (18, 30, top - 6), 1.0)
        return 'media'
    for k in range(6): P(cil((-12 + (k % 3) * 12, -50 + (k // 3) * 6, 70 - k * 6), 0.5, 6, v=6), M['AGUA'])      # gotas
    for (x, y, r) in ((-14, -30, 5), (-6, -36, 4), (12, 40, 4.5), (18, 30, 3.5), (-18, 20, 3.2)): P(esfera((x, y, top - 5), (r, r, r * 0.7), 16, 8), M['BRANCO'])  # espuma
    pato(M, P, (16, 52, top - 5), 1.2, M['OURO'] if N == 5 else None)
    for s in (1, -1): P(tubo([(s * 8, -74, top - 2), (s * 8, -72, top + 6), (s * 8, -66, top + 6)], 1.2, 'torneira'), M['OURO'] if N > 2 else M['METAL'])
    farois(M, P, 70, 22, 14, 4.5)
    P(caixa((0, 62, 15), (30, 20, 8), 3), M['PRETO'])
    if N == 3: return 'gorda'
    escapes_tras(M, P, -84, 18, 16, 3.2)
    farolins(M, P, -81.6, 24, 20)
    pc_tubo(M, P, 82, 14, 40, m=M['METAL'])
    P(caixa((0, -86, 52), (40, 4, 3), 1.2, seg=2), M['METAL'])                                # toalheiro
    P(cubo((0, -86.5, 44), (26, 1.4, 16)), M['DET'])
    if N == 4: return 'gorda'
    nitro(M, P, 40, -20, 22, 24); neon_baixo(M, P, 26)
    coroa(M, P, (16, 55.5, top + 9.5), 2.6, 2.6, M['DET'], pontas=4)
    for k in range(9): P(cil((-14 + (k % 3) * 14, -52 + (k // 3) * 6, 66 - (k % 4) * 8), 0.8, 10, v=6), M['NEON'])
    return 'gorda'

# ================================================================== 11. TANQUE
def lagartas(M, P, pele):
    for s in (1, -1):
        P(caixa((s * 40, -4, 15), (20, 196, 26), 11, seg=6), M['PNEU'])
        for k in range(6): P(cil((s * 50.4, -70 + k * 28, 14), 8, 3, rot=(0, 90, 0), v=24), M['METAL'])
        for y in (86, -94): P(cil((s * 50.6, y, 18), 6, 3.4, rot=(0, 90, 0), v=16), pele)
        P(caixa((s * 40, -4, 29.5), (24, 200, 3), 1, seg=2), pele)                               # guarda-lamas das lagartas

def k_tanque(N, M, P):
    if N == 1:
        tabuas_base(M, P)
        P(caixa((0, -8, 26), (60, 150, 22), 1.5, seg=2), M['CART'])
        P(cil((0, -14, 44), 20, 14, v=24), M['CART']); P(cil((0, 30, 46), 4.5, 70, rot=(-90, 0, 0), v=16), M['FITA'])   # rolo de papel como canhão
        for y in (10, -40): P(cubo((0, y, 37.2), (62, 5, 0.4)), M['FITA'])
        estrela(M, P, (0, 30, 37.4), 7, M['CORPO'])
        return 'velha'
    pele = M['CHAPA'] if N == 2 else M['CORPO']
    chassis_preto(M, P, 190)
    lagartas(M, P, pele)
    c = caixa((0, -6, 28), (62, 186, 20), 4, seg=3); aplicar(c)
    boole(c, cubo((0, 104, 44), (100, 50, 40), rot=(-28, 0, 0)), 'DIFFERENCE'); P(c, pele, 35)
    t = cil((0, -14, 46), 24, 16, v=40); bevel(t, 3, 3, 40); P(t, pele, 35)
    P(cil((0, -14, 55), 12, 3, v=32), M['ESC'])
    cano = cil((0, 40, 46), 4.5, 90, rot=(-90, 0, 0), v=24); P(cano, pele)
    P(cil((0, 84, 46), 6, 10, rot=(-90, 0, 0), v=24), M['ESC'])
    if N == 2:
        remendos(M, P, ((18, 40, 38.4, 16, 14), (-20, -60, 38.6, 14, 18), (24.2, -14, 46, 10, 8, 0, 90)))
        pc_tabua(M, P, 104, -104, 14, 16, 30)
        return ''
    for (x, y, r) in ((14, 40, 8), (-20, 10, 10), (18, -50, 9), (-14, -80, 7), (0, 70, 6)):
        P(esfera((x, y, 38.6), (r, r * 1.4, 0.8), 16, 6), M['CAMO'])
    estrela(M, P, (0, 30, 38.8), 8, M['DET'])
    decal_lado(M, P, 24.4, -14, 46, 14, 9.5, 1); decal_lado(M, P, -24.4, -14, 46, 14, 9.5, -1)
    farois(M, P, 98, 32, 22, 4)
    P(caixa((0, -14, 57.5), (10, 10, 2), 1), M['ESC'])
    if N == 3: return ''
    for s in (1, -1):
        P(caixa((s * 51.5, -4, 22), (3, 150, 12), 1, seg=2), pele)                              # saias
        for k in range(3): P(cil((s * 22, -26 + k * 6, 54), 2, 8, rot=(-30, s * 50, 0), v=12), M['ESC'])   # lança-fumos
    P(cil((-16, -30, 80), 0.6, 50, v=6), M['METAL']); P(cubo((-10, -30, 100), (12, 0.6, 8)), M['DET'])       # antena com bandeira
    farolins(M, P, -99, 30, 22)
    escapes_tras(M, P, -100, 30, 12, 3)
    if N == 4: return ''
    nitro(M, P, 32, -70, 44, 22); neon_baixo(M, P, 30)
    P(cil((10, 40, 50), 3.5, 80, rot=(-90, 0, 0), v=20), M['OURO']); P(cil((-10, 40, 50), 3.5, 80, rot=(-90, 0, 0), v=20), M['OURO'])
    estrela(M, P, (0, -14, 60), 10, M['OURO'])
    coroa(M, P, (0, -14, 63), 6, 6, M['OURO'])
    return ''

# ================================================================== 12. PESADELO
def k_pesadelo(N, M, P):
    if N == 1:
        tabuas_base(M, P)
        for s in (1, -1): P(cubo((s * 26, -84, 50), (2, 30, 60), rot=(-25, 0, 0)), M['CART'])               # asas de cartão
        P(cil((0, 92, 22), 14, 20, rot=(90, 0, 0), v=24), M['FERR'])                                         # balde como turbina
        sucata_comum(M, P, farol=False)
        for s in (1, -1): P(esfera((s * 9, 102.6, 26), (2.6, 1, 2.6), 12, 6), M['FAROLIN'])
        return 'velha'
    pele = M['CHAPA'] if N == 2 else M['CORPO']
    chassis_preto(M, P)
    c = esfera((0, -4, 20), (36, 104, 18), 40, 18); boole(c, cubo((0, 0, -8), (100, 260, 30)), 'DIFFERENCE')
    boole(c, caixa((0, -30, 40), (36, 56, 30), 8), 'DIFFERENCE'); arcos(c, 3); P(c, pele, 40)
    tb = cil((0, 92, 24), 17, 26, rot=(90, 0, 0), v=40); inn = cil((0, 92, 24), 14, 30, rot=(90, 0, 0), v=40); boole(tb, inn, 'DIFFERENCE'); P(tb, pele, 35)
    P(cil((0, 88, 24), 4, 18, rot=(90, 0, 0), v=20), M['METAL'])
    for k in range(8):
        a = k * math.pi / 4; P(cubo((math.cos(a) * 7, 90, 24 + math.sin(a) * 7), (3, 1, 12), rot=(30, math.degrees(a), 0)), M['METAL'])
    for s in (1, -1):
        w = cubo((s * 26, -84, 52), (3, 36, 64), rot=(-28, s * 8, 0)); boole(w, cubo((s * 26, -66, 86), (20, 40, 50), rot=(40, 0, 0)), 'DIFFERENCE'); bevel(w, 0.8, 2); P(w, pele, 30)
    if N == 2:
        remendos(M, P, ((20, 40, 34, 14, 14, -10), (-18, -70, 36, 12, 12, 10)))
        pc_tabua(M, P, 116, -112)
        P(caixa((0, -36, 21.5), (34, 30, 6), 2, seg=3), M['BANCO']); P(caixa((0, -52, 38), (34, 6, 30), 2.5, rot=(-12, 0, 0), seg=3), M['BANCO'])
        volante(M, P, 10, 44)
        return 'media'
    for s in (1, -1):
        P(tubo([(s * 30, 70, 22), (s * 37, 20, 27), (s * 36, -40, 27), (s * 30, -90, 22)], 0.7, 'neon'), M['NEON'])
        P(caixa((s * 18, 101, 26), (8, 2, 3), 0.8, rot=(0, 0, s * 25), seg=2), M['NEON'])       # olhos
    P(toro((0, 105.2, 24), 15.5, 1.2, rot=(90, 0, 0), seg=40, mseg=8), M['NEON'])
    banco(M, P, -36, 18, larg=34)
    volante(M, P, 10, 44)
    P(caixa((0, -6, 34), (30, 18, 8), 3, rot=(-30, 0, 0)), M['VIDRO'])
    if N == 3: return 'gorda'
    escapes_tras(M, P, -106, 16, 12, 3.6)
    for s in (1, -1): chama(M, P, (s * 12, -113, 16), 18, 3.6)
    for k in range(5): P(cil((0, 60 - k * 22, 38 - abs(k - 2) * 1.5), 2.6, 9, v=4, r2=0.1), M['NEON'])    # espinhos
    farolins(M, P, -106, 22, 22)
    if N == 4: return 'gorda'
    nitro(M, P, 46, -10, 22, 28); neon_baixo(M, P, 30)
    for s in (1, -1):
        w = cubo((s * 46, -60, 56), (3, 60, 70), rot=(-35, s * 25, 0)); boole(w, cubo((s * 46, -30, 100), (40, 60, 60), rot=(45, 0, 0)), 'DIFFERENCE'); P(w, pele, 30)
        P(tubo([(s * 36, -40, 30), (s * 52, -70, 70), (s * 58, -96, 92)], 0.9, 'aresta'), M['NEON'])
        P(cil((s * 12, 72, 36), 3, 18, v=12, rot=(-20, s * 25, 0), r2=0.2), M['DET'])          # cornos
        P(esfera((s * 9, 106, 31), (3, 1.2, 3), 12, 6), M['OLHO'])
    return 'gorda'

CONSTR = dict(itm=lambda N, M, P: k_itm(N, M, P), coroa=lambda N, M, P: k_itm(N, M, P, True), furia=k_furia, tacho=k_tacho,
              foguete=k_foguete, jdm=k_jdm, hotdog=k_hotdog, fusca=k_fusca, bolha=k_bolha, chuveiro=k_chuveiro, tanque=k_tanque, pesadelo=k_pesadelo)

def construir(kart, N):
    limpar(); M = materiais(); pecas = []
    def P(o, m, ang=45):
        if o is None: return None
        dar(o, m); suave(o, ang)
        if o not in pecas: pecas.append(o)
        return o
    roda = CONSTR[kart](N, M, P)
    return pecas, roda

# ------------------------------------------------------------------ rodas (velha, média, gorda; partilhadas por todos os karts)
def roda(nome, R, W, estilo):
    M = materiais(); os_ = []
    if estilo == 'velha':
        pn = cil((0, 0, 0), R * 0.86, W * 0.55, rot=(0, 90, 0), v=28); bevel(pn, W * 0.12, 3, 30); dar(pn, M['PNEU']); suave(pn); os_.append(pn)
        jt = cil((W * 0.05, 0, 0), R * 0.58, W * 0.58, rot=(0, 90, 0), v=24); dar(jt, M['MAD']); suave(jt); os_.append(jt)
        for k in range(4):
            b = cubo((W * 0.32, 0, 0), (1.2, R * 1.1, R * 0.12), rot=(45 * k, 0, 0)); dar(b, M['MADE']); os_.append(b)
        os_.append(dar(cil((W * 0.36, 0, 0), R * 0.14, 2, rot=(0, 90, 0), v=12), M['FERR']))
    elif estilo == 'media':
        pn = cil((0, 0, 0), R * 0.9, W * 0.8, rot=(0, 90, 0), v=32); bevel(pn, W * 0.2, 4, 30); dar(pn, M['PNEU']); suave(pn); os_.append(pn)
        jt = cil((W * 0.06, 0, 0), R * 0.55, W * 0.8, rot=(0, 90, 0), v=28); bevel(jt, 0.6, 2); dar(jt, M['CHAPA']); suave(jt); os_.append(jt)
        for k in range(4):
            a = 2 * math.pi * k / 4
            os_.append(dar(cil((W * 0.47, math.cos(a) * R * 0.3, math.sin(a) * R * 0.3), 1.2, 1.4, rot=(0, 90, 0), v=10), M['METAL']))
        os_.append(dar(cil((W * 0.48, 0, 0), R * 0.16, 1.6, rot=(0, 90, 0), v=16), M['PRETO']))
    else:
        pn = cil((0, 0, 0), R * 0.93, W, rot=(0, 90, 0), v=36); bevel(pn, W * 0.3, 5, 30); dar(pn, M['PNEU']); suave(pn, 40); os_.append(pn)
        for k in range(16):
            a = 2 * math.pi * k / 16
            for lado in (-1, 1):
                b = cubo((lado * W * 0.17, math.cos(a) * R * 0.93, math.sin(a) * R * 0.93), (W * 0.30, R * 0.1, R * 0.16), rot=(math.degrees(a), 0, lado * 22))
                bevel(b, R * 0.025, 2); dar(b, M['PNEU']); suave(b, 40); os_.append(b)
        jt = cil((W * 0.08, 0, 0), R * 0.6, W * 0.9, rot=(0, 90, 0), v=40); bevel(jt, 0.8, 3); dar(jt, M['JANTE']); suave(jt); os_.append(jt)
        os_.append(dar(cil((W * 0.52, 0, 0), R * 0.48, 0.8, rot=(0, 90, 0), v=40), M['PRETO']))
        for k in range(6):
            a = 2 * math.pi * k / 6
            rr = cubo((W * 0.55, math.cos(a) * R * 0.27, math.sin(a) * R * 0.27), (1.4, R * 0.42, R * 0.12), rot=(math.degrees(a), 0, 0))
            bevel(rr, 0.4, 2); dar(rr, M['JANTE']); suave(rr); os_.append(rr)
        cub = cil((W * 0.6, 0, 0), R * 0.18, 2.6, rot=(0, 90, 0), v=24); bevel(cub, 0.8, 3); dar(cub, M['DET']); suave(cub); os_.append(cub)
        for k in range(5):
            a = 2 * math.pi * k / 5
            os_.append(dar(cil((W * 0.62 + 1.3, math.cos(a) * R * 0.1, math.sin(a) * R * 0.1), 0.6, 1.2, rot=(0, 90, 0), v=8), M['METAL']))
    if nome: exportar(os_, nome)
    return os_

def prever(pasta, kart, N, tipo):
    if tipo:
        for (lado, z, R, W, x, y) in RODAS:
            for o in roda(None, R, W, tipo):
                o.location = Vector(o.location) + Vector((x, z, y))
                c = o.copy(); c.data = o.data.copy(); bpy.context.collection.objects.link(c); c.location.x = -c.location.x; c.scale.x = -1
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_WORKBENCH'
    sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_object_outline = True; sh.show_shadows = True
    sc.render.resolution_x, sc.render.resolution_y = 520, 360
    w = bpy.data.worlds.new('w'); sc.world = w
    bpy.ops.object.camera_add(location=tuple(float(v) for v in os.environ.get('KG_CAM', '-300,300,180').split(','))); c = bpy.context.object; sc.camera = c; c.data.lens = 72
    d = Vector((0, -6, 30)) - Vector(c.location); c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    pt = dict(zip(('corpo', 'det', 'escuro', 'jante', 'neon'), PINTURAS[kart]))
    for m in bpy.data.materials:
        if m.name in pt: m.diffuse_color = (*hexc(pt[m.name]), 1)
        elif m.use_nodes:
            b = m.node_tree.nodes.get('Principled BSDF')
            if b: m.diffuse_color = b.inputs['Base Color'].default_value
    w.color = (0.75, 0.8, 0.86)
    sc.render.filepath = os.path.join(pasta, '%s_%d.png' % (kart, N)); bpy.ops.render.render(write_still=True)

if __name__ == '__main__':
    args = sys.argv[1:]; pasta = None
    if '--prev' in args:
        i = args.index('--prev'); pasta = args[i + 1]; args = args[:i] + args[i + 2:]
    lista = args or KARTS
    tipos = {}
    for k in lista:
        for N in range(1, 6):
            pecas, tipo = construir(k, N)
            exportar(pecas, 'kg_%s_%d' % (k, N))
            tipos[(k, N)] = tipo
            if pasta: prever(pasta, k, N, tipo)
    print('RODAS', {k: [tipos[(k, n)] for n in range(1, 6)] for k in lista})
    if not args:
        for estilo in ('velha', 'media', 'gorda'):
            for (lado, z, R, W, x, y) in RODAS:
                limpar(); roda('roda_%s_%s' % (estilo, lado), R, W, estilo)

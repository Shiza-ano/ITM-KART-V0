# KART ITM em 5 NÍVEIS (teste da GARAGEM, v0.8): o kart começa feito de SUCATA (tábuas, caixote, rodas velhas) e,
# cada vez que uma coluna de melhoria chega ao fim, sobe de nível até ao kart de LENDA:
#   L1 SUCATA     tábuas, caixote como banco, volante de madeira, lata como farol, rodas finas com jantes de madeira
#   L2 REMENDOS   carroçaria de chapa com remendos da cor do kart, banco-concha simples, para-choques de tábua, rodas médias
#   L3 PINTADO    carroçaria pintada com riscas e emblema, faróis, para-choques em tubo, motor, pneus gordos
#   L4 TURBO      escapes cromados, guarda-lamas, rebites, filtro de ar, painel com mostradores, farolins
#   L5 LENDA      asa traseira, santo-antónio cromado, garrafas de nitro, néon por baixo e frisos dourados
# Exporta Resources/ITM_Teste/kart_L1..L5 e as rodas (velha, média, gorda). Mesmo referencial (cm) dos karts ITM.
# É uma criação nossa: só a IDEIA de "kart de sucata que vai sendo melhorado" vem dos jogos de karts.
# Uso: python3 Ferramentas/estilo_novo/kart_niveis.py [pasta para pré-visualizações]
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blender_comum import *

def materiais():
    return dict(
        CORPO=mat('corpo', hexc('2b2f8f'), 0.1, 0.35), DET=mat('det', hexc('ffc93c'), 0.2, 0.35), ESC=mat('escuro', hexc('12164a'), 0.1, 0.5),
        PRETO=mat('preto', hexc('17181d'), 0.0, 0.6), METAL=mat('metal', hexc('c9ced6'), 0.9, 0.25), BANCO=mat('banco', hexc('25272e'), 0.0, 0.7),
        LUZ=mat('luz', hexc('fff4d6'), 0.0, 0.2, emis=3), FAROLIN=mat('farolin', hexc('ff3030'), 0.0, 0.2, emis=3), EMB=mat('emblema', hexc('ffffff')),
        PNEU=mat('pneu', hexc('202024'), 0.0, 0.9), JANTE=mat('jante', hexc('d8dde5'), 0.8, 0.3),
        MAD=mat('madeira', hexc('b8763c')), MADE=mat('madeira_esc', hexc('7a4a26')), CORDA=mat('corda', hexc('c9a46a')),
        CHAPA=mat('chapa', hexc('8e959e'), 0.6, 0.5), FERR=mat('ferrugem', hexc('9a5a32'), 0.2, 0.8), NEON=mat('neon', hexc('40e0ff'), 0, 0.2, emis=4))

def tabua(a, b, larg, esp, m):
    a, b = Vector(a), Vector(b); d = b - a
    o = cubo((a + b) / 2, (larg, d.length, esp)); o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector((0, 1, 0)).rotation_difference(d.normalized())
    ativo(o); bpy.ops.object.transform_apply(rotation=True, location=False, scale=False)
    bevel(o, min(larg, esp) * 0.25, 2); dar(o, m); suave(o, 40); return o

def construir(N):
    limpar(); M = materiais(); pecas = []
    def P(o, m, ang=45):
        dar(o, m); suave(o, ang); pecas.append(o); return o

    if N == 1:
        # ------------------------------------------------ SUCATA
        for x in (-22, 0, 22):
            pecas.append(tabua((x, -100, 9), (x, 100, 9), 20, 3.2, M['MAD'] if x else M['MADE']))
        for y in (-80, -20, 50, 92):
            pecas.append(tabua((-34, y, 12), (34, y, 12), 8, 3, M['MADE']))
        # caixote como banco, almofada velha
        cx = cubo((0, -44, 24), (38, 32, 26)); bevel(cx, 1.2, 2); P(cx, M['MAD'])
        for s in (1, -1):
            pecas.append(tabua((s * 19.4, -59, 12), (s * 19.4, -29, 36), 4, 1.6, M['MADE']))
        P(cubo((0, -44, 38), (34, 28, 4)), M['BANCO'])
        # nariz: caixa de fruta com uma lata como farol
        nz = cubo((0, 86, 20), (46, 26, 18)); bevel(nz, 1.5, 2); P(nz, M['MAD'])
        for k in range(3): pecas.append(tabua((-23.5, 74 + k * 8, 14), (-23.5, 74 + k * 8, 26), 2, 6, M['MADE']))
        P(cil((0, 101, 22), 6, 9, rot=(90, 0, 0), v=20), M['CHAPA']); P(cil((0, 105.6, 22), 5, 0.6, rot=(90, 0, 0), v=20), M['LUZ'])
        # volante de madeira num pau, e cordas a segurar tudo
        P(cil((0, 22, 30), 1.8, 40, rot=(55, 0, 0), v=10), M['MADE'])
        P(toro((0, 10, 46), 10, 1.8, rot=(55, 0, 0), seg=24, mseg=8), M['MAD'])
        for y in (-80, 50):
            for s in (1, -1): P(toro((s * 33, y, 11), 3.6, 0.7, rot=(0, 90, 0), seg=16, mseg=6), M['CORDA'])
        # "motor": uma lata com um tubo torto
        P(cil((0, -86, 18), 9, 14, v=20), M['FERR']); P(tubo([(4, -90, 24), (8, -102, 26), (10, -108, 36)], 1.6, 'tubo'), M['FERR'])
        return pecas, 'velha'

    # ------------------------------------------------ L2+: carroçaria (chapa no L2, pintada do L3 em diante)
    pele = M['CHAPA'] if N == 2 else M['CORPO']
    casco = cubo((0, 4, 20), (54, 150, 22), nome='casco'); bevel(casco, 10, 6); aplicar(casco)
    nariz = esfera((0, 80, 22), (33, 31, 17), 36, 18, nome='nariz'); boole(casco, nariz, 'UNION')
    for s in (1, -1):
        pod = esfera((s * 37, -8, 18), (14, 46, 12.5), 32, 16, nome='pod'); boole(casco, pod, 'UNION')
        if N >= 3:
            ent = esfera((s * 37, 38, 19), (8, 6, 6), 24, 12, nome='ent'); boole(casco, ent, 'DIFFERENCE')
    cava = cubo((0, -14, 36), (40, 92, 30), nome='cava'); bevel(cava, 9, 5); aplicar(cava); boole(casco, cava, 'DIFFERENCE')
    P(casco, pele, 50)
    ch = cubo((0, -4, 7.5), (62, 196, 5), nome='chassis'); bevel(ch, 2.4, 3); P(ch, M['PRETO'])

    if N == 2:
        # remendos da cor do kart, presos com rebites, e para-choques de tábua
        for (x, y, z, sx, sy, rx) in ((-24, 60, 33, 16, 14, -14), (30, -10, 29, 10, 22, 0), (-38, -30, 27, 8, 16, 0), (14, 88, 32, 12, 9, -30)):
            r = cubo((x, y, z), (sx, sy, 1.2), rot=(rx, 0, 0)); bevel(r, 0.6, 2); P(r, M['CORPO'])
            for (dx, dy) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                P(esfera((x + dx * (sx / 2 - 1.2), y + dy * (sy / 2 - 1.2), z + 0.9), (0.8, 0.8, 0.8), 8, 6), M['METAL'])
        pecas.append(tabua((-44, 108, 12), (44, 108, 12), 8, 4, M['MAD']))
        pecas.append(tabua((-44, -112, 14), (44, -112, 14), 8, 4, M['MAD']))
        a = cubo((0, -36, 21.5), (38, 32, 6)); bevel(a, 2, 3); P(a, M['BANCO'])
        c = cubo((0, -54, 40), (38, 7, 34), rot=(-12, 0, 0)); bevel(c, 2.5, 3); P(c, M['BANCO'])
        P(cil((0, 22, 49), 2, 18, rot=(60, 0, 0), v=12), M['PRETO']); P(toro((0, 17, 55), 10, 1.8, rot=(60, 0, 0), seg=28, mseg=8), M['PRETO'])
        P(cil((0, -84, 24), 10, 18, v=20), M['CHAPA']); P(tubo([(6, -90, 28), (10, -104, 30), (12, -110, 40)], 2, 'esc'), M['FERR'])
        P(cil((0, 101, 23), 5.5, 6, rot=(90, 0, 0), v=20), M['CHAPA']); P(cil((0, 104.2, 23), 4.6, 0.6, rot=(90, 0, 0), v=20), M['LUZ'])
        return pecas, 'media'

    # ------------------------------------------------ L3 PINTADO
    for s in (1, -1):
        P(esfera((s * 37, -8, 29.6), (3.2, 38, 1.6), 24, 8, nome='risca'), M['DET'])
    pl = esfera((0, 86, 39.2), (15, 11.5, 2.6), 32, 12, rot=(-24, 0, 0), nome='placa'); P(pl, M['ESC'])
    aro = toro((0, 86, 39.4), 14.6, 0.9, rot=(-24, 0, 0), seg=40, mseg=8); aro.scale = (1, 11.5 / 14.6, 1); P(aro, M['DET'])
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 86.5, 41.85), rotation=(math.radians(-24), 0, 0))
    dec = bpy.context.object; dec.scale = (22, 15, 1); ativo(dec); bpy.ops.object.transform_apply(scale=True, rotation=False, location=False)
    dec.data.uv_layers.new()
    for poly in dec.data.polygons:
        for li in poly.loop_indices:
            v = dec.data.vertices[dec.data.loops[li].vertex_index].co
            dec.data.uv_layers.active.data[li].uv = (v.x / 22 + 0.5, 0.5 - (v.y / math.cos(math.radians(24))) / 15)
    dar(dec, M['EMB']); pecas.append(dec)
    for s in (1, -1):
        P(esfera((s * 19, 104.5, 23), (6.5, 3.2, 6.5), 32, 16), M['LUZ'])
        P(toro((s * 19, 103.6, 23), 6.6, 1.2, rot=(90, 0, 0), seg=32, mseg=10), M['METAL'])
    P(tubo([(-46, 96, 12), (-34, 113, 12), (0, 116, 12), (34, 113, 12), (46, 96, 12)], 3.2, 'pcF'), M['PRETO'])
    for s in (1, -1): P(cil((s * 24, 108, 11), 1.8, 12, rot=(90, 0, 0), v=16), M['METAL'])
    a = cubo((0, -36, 21.5), (40, 34, 7)); bevel(a, 3, 4); P(a, M['BANCO'])
    c = cubo((0, -55, 44), (42, 8, 42), rot=(-12, 0, 0)); bevel(c, 3.5, 4); P(c, M['BANCO'])
    for s in (1, -1):
        ab = cubo((s * 21, -48, 40), (6, 26, 30), rot=(-12, s * -14, 0)); bevel(ab, 2.5, 3); P(ab, M['BANCO'])
    rb = cubo((0, -54.2, 46), (6, 8.6, 34), rot=(-12, 0, 0)); bevel(rb, 1, 2); P(rb, M['DET'])
    P(cil((0, 22, 49), 2.2, 18, rot=(60, 0, 0), v=16), M['PRETO'])
    P(toro((0, 17, 55), 11, 2.0, rot=(60, 0, 0), seg=40, mseg=12), M['PRETO'])
    P(cil((0, 17.2, 55.3), 4, 2.4, rot=(60, 0, 0), v=24), M['ESC'])
    bl = cubo((0, -82, 29), (32, 22, 18)); bevel(bl, 3, 4); P(bl, M['METAL'])
    tp = cubo((0, -83, 39.5), (26, 18, 3)); bevel(tp, 1.4, 3); P(tp, M['DET'])
    if N == 3: return pecas, 'gorda'

    # ------------------------------------------------ L4 TURBO
    P(tubo([(-48, -98, 15), (-38, -114, 15), (0, -117, 15), (38, -114, 15), (48, -98, 15)], 3.6, 'pcT'), M['PRETO'])
    for s in (1, -1):
        P(cil((s * 24, -108, 13), 1.8, 14, rot=(90, 0, 0), v=16), M['METAL'])
        fl = cubo((s * 30, -116.6, 16), (12, 2, 5)); bevel(fl, 1.2, 2); P(fl, M['FAROLIN'])
        ext = cil((s * 40.4, 58.6, 15), 20.5, 21, rot=(0, 90, 0), v=48); inn = cil((s * 40.4, 58.6, 15), 17.6, 24, rot=(0, 90, 0), v=48)
        boole(ext, inn, 'DIFFERENCE'); corte = cubo((s * 40.4, 60, 31), (30, 50, 30)); boole(ext, corte, 'INTERSECT')
        bevel(ext, 0.8, 2, 40); P(ext, M['PRETO'], 35)
        for k in range(7): P(esfera((s * 50.2, -40 + k * 10, 16.5), (1.1, 1.1, 1.1), 12, 8), M['METAL'])
        t = tubo([(s * 9, -92, 27), (s * 12, -104, 27), (s * 15, -112, 33), (s * 16, -114, 47)], 2.6, 'escape'); P(t, M['METAL'])
        P(cil((s * 16, -114, 50), 3.0, 6, v=24, r2=4.2), M['METAL']); P(cil((s * 16, -114, 53.1), 3.2, 0.4, v=24), M['PRETO'])
    for k in range(5):
        al = cubo((0, -74 - k * 4, 38.5), (34, 1.2, 5)); bevel(al, 0.5, 2); P(al, M['METAL'])
    P(cil((19, -78, 36), 6, 7, rot=(0, 90, 0), v=32), M['DET']); P(cil((23.2, -78, 36), 6.4, 1.2, rot=(0, 90, 0), v=32), M['METAL'])
    pn = cubo((0, 30, 38), (36, 10, 9), rot=(-24, 0, 0)); bevel(pn, 3, 4); P(pn, M['ESC'])
    for s in (-1, 1):
        P(cil((s * 8, 26.5, 41.5), 3.4, 1.6, rot=(66, 0, 0), v=24), M['METAL']); P(cil((s * 8, 26.0, 41.9), 2.6, 1.6, rot=(66, 0, 0), v=24), M['LUZ'])
    if N == 4: return pecas, 'gorda'

    # ------------------------------------------------ L5 LENDA
    for s in (1, -1):
        pecas.append(tabua((s * 26, -100, 34), (s * 26, -108, 62), 3, 6, M['METAL']))
        P(cil((s * 46, -14, 24), 4.2, 34, rot=(90, 0, 0), v=20), M['NEON'])                 # garrafas de nitro
        for y in (-28, 0): P(toro((s * 46, y, 24), 4.4, 0.7, rot=(90, 0, 0), seg=20, mseg=6), M['METAL'])
        P(cubo((s * 30, -6, 4.5), (3, 150, 1.2)), M['NEON'])                               # néon por baixo
        for k in range(3):                                                                   # "chamas" douradas nos pontões
            ch_ = esfera((s * 50.4, 30 - k * 9, 19), (0.8, 9 - k * 2, 3.2 - k * 0.6), 12, 8); P(ch_, M['DET'])
    asa = cubo((0, -110, 63), (70, 16, 2.6), rot=(-8, 0, 0)); bevel(asa, 1.2, 3); P(asa, M['CORPO'])
    for s in (1, -1):
        e_ = cubo((s * 35.5, -110, 60), (2, 18, 10)); bevel(e_, 0.8, 2); P(e_, M['DET'])
    P(tubo([(-24, -60, 22), (-22, -64, 60), (0, -66, 66), (22, -64, 60), (24, -60, 22)], 2.2, 'santoAntonio'), M['METAL'])
    return pecas, 'gorda'

def roda(nome, R, W, estilo):
    M = materiais(); os_ = []
    if estilo == 'velha':
        pn = cil((0, 0, 0), R * 0.86, W * 0.55, rot=(0, 90, 0), v=28); bevel(pn, W * 0.12, 3, 30); dar(pn, M['PNEU']); suave(pn); os_.append(pn)
        jt = cil((W * 0.05, 0, 0), R * 0.58, W * 0.58, rot=(0, 90, 0), v=24); dar(jt, M['MAD']); suave(jt); os_.append(jt)
        for k in range(4):
            a = math.pi * k / 4
            b = cubo((W * 0.32, 0, 0), (1.2, R * 1.1, R * 0.12), rot=(math.degrees(a), 0, 0)); dar(b, M['MADE']); os_.append(b)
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
    exportar(os_, nome)
    return os_

RODAS = (('f', 58.6, 13.75, 21.6, 40.4, 13.35), ('t', -68.1, 16.3, 27.5, 40.35, 15.9))
pasta = sys.argv[1] if len(sys.argv) > 1 else None
for N in range(1, 6):
    pecas, tipo = construir(N)
    exportar(pecas, 'kart_L%d' % N)
    if pasta:
        rr = []
        for (lado, z, R, W, x, y) in RODAS:
            for o in roda('_prev', R, W, tipo):
                o.location = Vector(o.location) + Vector((x, z, y)); rr.append(o)
                c = o.copy(); c.data = o.data.copy(); bpy.context.collection.objects.link(c); c.location.x = -c.location.x; c.scale.x = -1
        render(os.path.join(pasta, 'L%d.png' % N), alvo=(0, 0, 25), cam=(300, 280, 170), lente=55, res=(700, 460))
# rodas finais (uma vez cada estilo)
for estilo in ('velha', 'media', 'gorda'):
    for (lado, z, R, W, x, y) in RODAS:
        limpar(); roda('roda_%s_%s' % (estilo, lado), R, W, estilo)
for f in os.listdir(PASTA):
    if f.startswith('_prev'): os.remove(os.path.join(PASTA, f))

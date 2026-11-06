# KART ITM no estilo novo (teste v0.8): carroçaria única e arredondada, tipo Angry Birds Go — "banheira" com nariz
# bojudo, pontões gordos com rebites, banco-concha, motor à mostra com escapes cromados, para-choques em tubo,
# guarda-lamas em arco, e pneus gordos com piso em V e jantes de 6 raios.
# Mesmo referencial (cm) dos karts ITM atuais, para encaixar no chassis e nos pivôs das rodas.
# Uso: python3 Ferramentas/estilo_novo/kart_itm.py [pré-visualização.png]
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blender_comum import *

limpar()
CORPO = mat('corpo', hexc('2b2f8f'), 0.1, 0.35)
DET = mat('det', hexc('ffc93c'), 0.2, 0.35)
ESC = mat('escuro', hexc('12164a'), 0.1, 0.5)
PRETO = mat('preto', hexc('17181d'), 0.0, 0.6)
METAL = mat('metal', hexc('c9ced6'), 0.9, 0.25)
BANCO = mat('banco', hexc('25272e'), 0.0, 0.7)
LUZ = mat('luz', hexc('fff4d6'), 0.0, 0.2, emis=3)
FAROLIN = mat('farolin', hexc('ff3030'), 0.0, 0.2, emis=3)
EMB = mat('emblema', hexc('ffffff'))
PNEU = mat('pneu', hexc('202024'), 0.0, 0.9)
JANTE = mat('jante', hexc('d8dde5'), 0.8, 0.3)

pecas = []
def P(o, m, ang=45):
    dar(o, m); suave(o, ang); pecas.append(o); return o

# ---------------------------------------------------------------- carroçaria (uma só peça)
casco = cubo((0, 4, 20), (54, 150, 22), nome='casco'); bevel(casco, 10, 6); aplicar(casco)
nariz = esfera((0, 80, 22), (33, 31, 17), 36, 18, nome='nariz')
boole(casco, nariz, 'UNION')
for s in (1, -1):
    pod = esfera((s * 37, -8, 18), (14, 46, 12.5), 32, 16, nome='pod')
    boole(casco, pod, 'UNION')
    # entrada de ar à frente de cada pontão
    ent = esfera((s * 37, 38, 19), (8, 6, 6), 24, 12, nome='ent')
    boole(casco, ent, 'DIFFERENCE')
# habitáculo (cava para o banco e as pernas)
cava = cubo((0, -14, 36), (40, 92, 30), nome='cava'); bevel(cava, 9, 5); aplicar(cava)
boole(casco, cava, 'DIFFERENCE')
P(casco, CORPO, 50)

# riscas nos pontões e no nariz
for s in (1, -1):
    r = esfera((s * 37, -8, 29.6), (3.2, 38, 1.6), 24, 8, nome='risca'); P(r, DET)

# chão / chassis
ch = cubo((0, -4, 7.5), (62, 196, 5), nome='chassis'); bevel(ch, 2.4, 3); P(ch, PRETO)

# emblema no nariz: crachá abaulado deitado no nariz + decalque (v0.8c: lê-se de FRENTE; antes ficava espelhado)
pl = esfera((0, 86, 39.2), (15, 11.5, 2.6), 32, 12, rot=(-24, 0, 0), nome='placa'); P(pl, ESC)
aro = toro((0, 86, 39.4), 14.6, 0.9, rot=(-24, 0, 0), seg=40, mseg=8, nome='aroPlaca'); aro.scale = (1, 11.5 / 14.6, 1); P(aro, DET)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 86.5, 41.85), rotation=(math.radians(-24), 0, 0))
dec = bpy.context.object; dec.scale = (22, 15, 1); ativo(dec); bpy.ops.object.transform_apply(scale=True, rotation=False, location=False)
dec.data.uv_layers.new()
for poly in dec.data.polygons:
    for li in poly.loop_indices:
        v = dec.data.vertices[dec.data.loops[li].vertex_index].co
        dec.data.uv_layers.active.data[li].uv = (0.5 - v.x / 22, 0.5 - (v.y / math.cos(math.radians(24))) / 15)
dar(dec, EMB); pecas.append(dec)

# faróis com aro cromado
for s in (1, -1):
    f = esfera((s * 19, 104.5, 23), (6.5, 3.2, 6.5), 32, 16, nome='farol'); P(f, LUZ)
    a = toro((s * 19, 103.6, 23), 6.6, 1.2, rot=(90, 0, 0), seg=32, mseg=10, nome='aro'); P(a, METAL)

# para-choques em tubo (frente e trás) com apoios
P(tubo([(-46, 96, 12), (-34, 113, 12), (0, 116, 12), (34, 113, 12), (46, 96, 12)], 3.2, 'pcF'), PRETO)
P(tubo([(-48, -98, 15), (-38, -114, 15), (0, -117, 15), (38, -114, 15), (48, -98, 15)], 3.6, 'pcT'), PRETO)
for s in (1, -1):
    P(cil((s * 24, 108, 11), 1.8, 12, rot=(90, 0, 0), v=16), METAL)
    P(cil((s * 24, -108, 13), 1.8, 14, rot=(90, 0, 0), v=16), METAL)
    fl = cubo((s * 30, -116.6, 16), (12, 2, 5), nome='farolin'); bevel(fl, 1.2, 2); P(fl, FAROLIN)

# guarda-lamas em arco por cima das rodas da frente
for s in (1, -1):
    ext = cil((s * 40.4, 58.6, 15), 20.5, 21, rot=(0, 90, 0), v=48)
    inn = cil((s * 40.4, 58.6, 15), 17.6, 24, rot=(0, 90, 0), v=48)
    boole(ext, inn, 'DIFFERENCE')
    corte = cubo((s * 40.4, 60, 31), (30, 50, 30), rot=(0, 0, 0))
    boole(ext, corte, 'INTERSECT')
    bevel(ext, 0.8, 2, 40); P(ext, PRETO, 35)

# rebites ao longo dos pontões (estilo AB Go)
for s in (1, -1):
    for k in range(7):
        y = -40 + k * 10
        P(esfera((s * 50.2, y, 16.5), (1.1, 1.1, 1.1), 12, 8, nome='rebite'), METAL)

# banco-concha e painel
assento = cubo((0, -36, 21.5), (40, 34, 7), nome='assento'); bevel(assento, 3, 4); P(assento, BANCO)
costas = cubo((0, -55, 44), (42, 8, 42), rot=(-12, 0, 0), nome='costas'); bevel(costas, 3.5, 4); P(costas, BANCO)
for s in (1, -1):
    ab = cubo((s * 21, -48, 40), (6, 26, 30), rot=(-12, s * -14, 0), nome='aba'); bevel(ab, 2.5, 3); P(ab, BANCO)
cost = cubo((0, -54.2, 46), (6, 8.6, 34), rot=(-12, 0, 0), nome='riscaBanco'); bevel(cost, 1, 2); P(cost, DET)
painel = cubo((0, 30, 38), (36, 10, 9), rot=(-24, 0, 0), nome='painel'); bevel(painel, 3, 4); P(painel, ESC)
for s in (-1, 1):
    P(cil((s * 8, 26.5, 41.5), 3.4, 1.6, rot=(66, 0, 0), v=24), METAL)
    P(cil((s * 8, 26.0, 41.9), 2.6, 1.6, rot=(66, 0, 0), v=24), LUZ)

# volante
P(cil((0, 22, 49), 2.2, 18, rot=(60, 0, 0), v=16), PRETO)
P(toro((0, 17, 55), 11, 2.0, rot=(60, 0, 0), seg=40, mseg=12, nome='volante'), PRETO)
P(cil((0, 17.2, 55.3), 4, 2.4, rot=(60, 0, 0), v=24), ESC)
for a in (90, 210, 330):
    rr = math.radians(a)
    raio = cubo((math.cos(rr) * 5.5, 17 + math.sin(rr) * 5.5 * 0.5, 55 + math.sin(rr) * 5.5 * 0.866), (11, 1.4, 2.2), rot=(60, 0, a), nome='raio')
    bevel(raio, 0.5, 2); P(raio, PRETO)

# motor à mostra com aletas, filtro de ar e escapes cromados
bloco = cubo((0, -82, 29), (32, 22, 18), nome='motor'); bevel(bloco, 3, 4); P(bloco, METAL)
for k in range(5):
    al = cubo((0, -74 - k * 4, 38.5), (34, 1.2, 5), nome='aleta'); bevel(al, 0.5, 2); P(al, METAL)
tampa = cubo((0, -83, 42.5), (26, 18, 3), nome='tampa'); bevel(tampa, 1.4, 3); P(tampa, DET)
P(cil((19, -78, 36), 6, 7, rot=(0, 90, 0), v=32), DET)
P(cil((23.2, -78, 36), 6.4, 1.2, rot=(0, 90, 0), v=32), METAL)
cor_ = cubo((-18, -82, 30), (6, 18, 14), nome='correia'); bevel(cor_, 2, 3); P(cor_, ESC)
for s in (1, -1):
    t = tubo([(s * 9, -92, 27), (s * 12, -104, 27), (s * 15, -112, 33), (s * 16, -114, 47)], 2.6, 'escape'); P(t, METAL)
    P(cil((s * 16, -114, 50), 3.0, 6, v=24, r2=4.2), METAL)
    P(cil((s * 16, -114, 53.1), 3.2, 0.4, v=24), PRETO)

# ---------------------------------------------------------------- exportar carroçaria
exportar(pecas, 'kart_itm')

# ---------------------------------------------------------------- pneus gordos com piso em V e jante de 6 raios
def roda(nome, R, W):
    os_ = []
    pn = cil((0, 0, 0), R * 0.93, W, rot=(0, 90, 0), v=36); bevel(pn, W * 0.3, 5, 30); dar(pn, PNEU); suave(pn, 40); os_.append(pn)
    n = 16
    for k in range(n):
        a = 2 * math.pi * k / n
        for lado in (-1, 1):
            x = lado * W * 0.17
            ang = math.degrees(a)
            b = cubo((x, math.cos(a) * R * 0.93, math.sin(a) * R * 0.93), (W * 0.30, R * 0.1, R * 0.16), rot=(ang, 0, lado * 22), nome='piso')
            bevel(b, R * 0.025, 2); dar(b, PNEU); suave(b, 40); os_.append(b)
    jt = cil((W * 0.08, 0, 0), R * 0.6, W * 0.9, rot=(0, 90, 0), v=40); bevel(jt, 0.8, 3); dar(jt, JANTE); suave(jt); os_.append(jt)
    prato = cil((W * 0.52, 0, 0), R * 0.48, 0.8, rot=(0, 90, 0), v=40); dar(prato, PRETO); os_.append(prato)
    for k in range(6):
        a = 2 * math.pi * k / 6
        rr = cubo((W * 0.55, math.cos(a) * R * 0.27, math.sin(a) * R * 0.27), (1.4, R * 0.42, R * 0.12), rot=(math.degrees(a), 0, 0), nome='raio')
        bevel(rr, 0.4, 2); dar(rr, JANTE); suave(rr); os_.append(rr)
    cub = cil((W * 0.6, 0, 0), R * 0.18, 2.6, rot=(0, 90, 0), v=24); bevel(cub, 0.8, 3); dar(cub, DET); suave(cub); os_.append(cub)
    for k in range(5):
        a = 2 * math.pi * k / 5
        os_.append(dar(cil((W * 0.62 + 1.3, math.cos(a) * R * 0.1, math.sin(a) * R * 0.1), 0.6, 1.2, rot=(0, 90, 0), v=8), METAL))
    exportar(os_, nome)
    return os_

# frente: z 58.6, raio 13.75, largura 21.6 · trás: z -68.1, raio 16.3, largura 27.5
rf = roda('kart_itm_roda_f', 13.75, 21.6)
for o in rf: o.location.y += 58.6; o.location.x += 40.4; o.location.z += 13.35
rt = roda('kart_itm_roda_t', 16.3, 27.5)
for o in rt: o.location.y -= 68.1; o.location.x += 40.35; o.location.z += 15.9

if len(sys.argv) > 1:
    # espelho das rodas para o outro lado (só na pré-visualização)
    for o in rf + rt:
        c = o.copy(); c.data = o.data.copy(); bpy.context.collection.objects.link(c)
        c.location.x = -o.location.x; c.scale.x = -1
    render(sys.argv[1], alvo=(0, 0, 28), cam=(330, 300, 190), lente=55)

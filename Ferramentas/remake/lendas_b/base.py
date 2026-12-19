"""Comum às comparações dos karts LENDA: constrói o original do jogo (construir(k, 5)) e faz as 4 fotos.
NÃO exporta nada para o jogo."""
import math, os, sys
sys.path.insert(0, '/home/claude/itm-kart-v0/Ferramentas/estilo_novo')
import bpy
from mathutils import Vector
import karts_garagem as KG
from blender_comum import *
from karts_garagem import caixa, coroa, estrela, materiais

OUT = '/tmp/comparar/karts'
os.makedirs(OUT, exist_ok=True)
ANG = dict(frente=(250, 300, 150), lado=(400, -6, 70), tras=(-250, -330, 170), cima=(150, -6, 470))
KARTS = ['colegio', 'rabelo', 'eletrico', 'trono', 'chuveiro', 'treno', 'vulcao', 'tanque', 'banana', 'taco', 'fusca', 'kombi',
         'broca', 'diligencia', 'trex', 'dragao', 'jdm', 'formula', 'nave', 'ninja', 'pizza', 'abobora', 'pesadelo', 'coroa']


def pintar(kart):
    pt = dict(zip(('corpo', 'det', 'escuro', 'jante', 'neon'), KG.PINTURAS.get(kart, KG.PINTURAS['itm'])))
    for m in bpy.data.materials:
        n = m.name.split('.')[0]
        if n in pt: m.diffuse_color = (*hexc(pt[n]), 1)
        elif m.use_nodes:
            b = m.node_tree.nodes.get('Principled BSDF')
            if b: m.diffuse_color = b.inputs['Base Color'].default_value


def rodas_originais(tipo):
    if not tipo: return
    for (lado, z, R, W, x, y) in KG.RODAS:
        for o in KG.roda(None, R, W, tipo):
            o.location = Vector(o.location) + Vector((x, z, y))
            c = o.copy(); c.data = o.data.copy(); bpy.context.collection.objects.link(c); c.location.x = -c.location.x; c.scale.x = -1


def fotos(prefixo, kart):
    pintar(kart)
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_WORKBENCH'
    sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_object_outline = True; sh.show_shadows = True
    sh.show_cavity = True; sh.cavity_type = 'BOTH'
    sc.render.resolution_x, sc.render.resolution_y = 640, 440
    w = bpy.data.worlds.new('w'); sc.world = w; w.color = (0.75, 0.8, 0.86)
    # enquadramento automático (câmara ortográfica do tamanho do kart), para nada ficar cortado
    pts = [o.matrix_world @ Vector(v) for o in bpy.data.objects if o.type == 'MESH' for v in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))); hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    cen = (lo + hi) / 2; tam = (hi - lo).length
    bpy.ops.object.camera_add(location=(0, 0, 0)); c = bpy.context.object; sc.camera = c; c.data.type = 'ORTHO'; c.data.ortho_scale = tam * 0.95
    c.data.clip_end = 5000
    for nome, p in ANG.items():
        d = Vector(p).normalized(); c.location = cen + d * 1200
        c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(OUT, '%s_%s_%s.png' % (kart, prefixo, nome)); bpy.ops.render.render(write_still=True)


def original(kart):
    pecas, tipo = KG.construir(kart, 5)
    rodas_originais(tipo)
    fotos('original', kart)
    return tipo


if __name__ == '__main__':
    ks = sys.argv[1].split(',') if len(sys.argv) > 1 else KARTS
    for k in ks:
        try: print('ORIGINAL', k, original(k), flush=True)
        except Exception as e: print('FALHOU', k, e, flush=True)

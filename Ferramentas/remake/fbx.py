import bpy, glob, os, re, json
OUT = '/home/claude/itm-kart-v0/Assets/Models'
MODELOS = ['barrel_03', 'boulder_01', 'cheiridopsis_succulent', 'dead_quiver_trunk', 'dead_tree_trunk_02', 'rock_09', 'shrub_03', 'wild_rooibos_bush']
res = {}
for m in MODELOS:
    b = glob.glob('/tmp/rec/x/%s/*.blend' % m)[0]
    bpy.ops.wm.open_mainfile(filepath=b)
    def mostrar(lc):
        lc.exclude = False; lc.hide_viewport = False
        for c in lc.children: mostrar(c)
    mostrar(bpy.context.view_layer.layer_collection)
    objs = [o for o in bpy.data.objects if o.type == 'MESH']
    for o in objs:
        if o.name not in bpy.context.view_layer.objects: bpy.context.scene.collection.objects.link(o)
        o.hide_set(False); o.hide_viewport = False; o.hide_select = False
    grupos = {}
    for o in objs:
        base = re.sub(r'_LOD\d+$', '', o.name)
        grupos.setdefault(base, []).append(o)
    os.makedirs(os.path.join(OUT, m), exist_ok=True)
    res[m] = {}
    for base, lst in sorted(grupos.items()):
        bpy.ops.object.select_all(action='DESELECT')
        for o in lst: o.select_set(True)
        # cada variante fica centrada na origem (as variantes estão espalhadas no .blend)
        mins = [min(o.matrix_world.translation[i] for o in lst) for i in range(3)]
        loc0 = lst[0].matrix_world.translation.copy()
        guard = {o.name: o.location.copy() for o in lst}
        for o in lst: o.location.x -= loc0.x; o.location.y -= loc0.y
        f = os.path.join(OUT, m, base + '.fbx')
        bpy.ops.export_scene.fbx(filepath=f, use_selection=True, object_types={'MESH'}, apply_scale_options='FBX_SCALE_UNITS',
                                 axis_forward='-Z', axis_up='Y', bake_space_transform=True, use_mesh_modifiers=True,
                                 mesh_smooth_type='FACE', add_leaf_bones=False, bake_anim=False, path_mode='STRIP')
        for o in lst: o.location = guard[o.name]
        tris = {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in lst}
        mats = sorted({s.material.name for o in lst for s in o.material_slots if s.material})
        res[m][base] = dict(lods=sorted(tris.items()), mats=mats, dims=[round(x, 2) for x in lst[0].dimensions])
json.dump(res, open('/tmp/rec/modelos.json', 'w'), indent=1)
print('FIM')

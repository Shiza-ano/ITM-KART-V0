import bpy, os, glob, math, json
bpy.ops.wm.read_factory_settings(use_empty=True)
P='/home/claude/itm-kart-v0/Assets'
info=json.load(open('/tmp/rec/info.json'))
sc=bpy.context.scene
def mat(d, tile=1.0):
    m=bpy.data.materials.new('M_'+d); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    T=os.path.join(P,'Textures',d)
    co=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(tile,tile,1)
    nt.links.new(co.outputs['UV'],mp.inputs['Vector'])
    def img(f,col):
        n=nt.nodes.new('ShaderNodeTexImage'); n.image=bpy.data.images.load(f); n.image.colorspace_settings.name='sRGB' if col else 'Non-Color'; nt.links.new(mp.outputs['Vector'],n.inputs['Vector']); return n
    c=img([x for x in glob.glob(T+'/*_Color.*') if not x.endswith('.meta')][0],True); nt.links.new(c.outputs['Color'],b.inputs['Base Color'])
    if info[d]['alfa']: nt.links.new(c.outputs['Alpha'],b.inputs['Alpha'])
    ms=img(T+'/%s_MetalSmooth.png'%d,False); inv=nt.nodes.new('ShaderNodeMath'); inv.operation='SUBTRACT'; inv.inputs[0].default_value=1
    nt.links.new(ms.outputs['Alpha'],inv.inputs[1]); nt.links.new(inv.outputs[0],b.inputs['Roughness'])
    sep=nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(ms.outputs['Color'],sep.inputs[0]); nt.links.new(sep.outputs[0],b.inputs['Metallic'])
    nm=img(T+'/%s_Normal.png'%d,False); nmap=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(nm.outputs['Color'],nmap.inputs['Color']); nt.links.new(nmap.outputs['Normal'],b.inputs['Normal'])
    return m
chaos=[d for d in sorted(info) if info[d]['tamanho_m']]
for i,d in enumerate(chaos):
    bpy.ops.mesh.primitive_plane_add(size=12, location=((i%4)*12.5+6,(i//4)*12.5+6,0))
    o=bpy.context.object; o.data.materials.append(mat(d, 12/info[d]['tamanho_m']))
    # UV 0..1 no plano de 12 m -> escala 12/tamanho = mesmo resultado que UV em metros com tiling 1/tamanho
k=0
for f in sorted(glob.glob(P+'/Models/*/*.fbx')):
    nome=os.path.basename(f)[:-4]; pasta=os.path.basename(os.path.dirname(f))
    if pasta in ('cheiridopsis_succulent','shrub_03','wild_rooibos_bush') and not nome.endswith(('_a','_b','_d')): continue
    bpy.ops.import_scene.fbx(filepath=f)
    objs=[o for o in bpy.context.selected_objects]
    m=mat(pasta)
    for o in objs:
        if not o.name.split('.')[0].endswith('_LOD0'): bpy.data.objects.remove(o); continue
        o.data.materials.clear(); o.data.materials.append(m)
        o.location=(3+(k%8)*5.5, 3+(k//8)*8-1, 0)
        if pasta=='rock_09': o.scale=(6,6,6)
        if pasta in ('cheiridopsis_succulent','shrub_03','wild_rooibos_bush'): o.scale=(3,3,3)
    k+=1
w=sc.world=bpy.data.worlds.new('W'); w.use_nodes=True
env=w.node_tree.nodes.new('ShaderNodeTexEnvironment'); env.image=bpy.data.images.load(P+'/Textures/Ceus/kloofendal_48d_partly_cloudy_2k.exr')
w.node_tree.links.new(env.outputs['Color'], w.node_tree.nodes['Background'].inputs['Color'])
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam
cam.location=(24,-16,11); cam.rotation_euler=(math.radians(64),0,math.radians(8)); cam.data.lens=24
sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=True; sc.cycles.device='CPU'
sc.render.resolution_x=1280; sc.render.resolution_y=720; sc.view_settings.view_transform='AgX'
sc.render.filepath='/tmp/rec/preview.png'; bpy.ops.render.render(write_still=True); print('FIM')

import bpy,struct,numpy as np,sys,math
def le(f):
    b=open(f,'rb').read(); n,s=struct.unpack_from('<ii',b,4); a=np.frombuffer(b,np.dtype([('p','<f4',3),('n','<f4',3),('u','<f4',2),('c','u1',4)]),n,12); o=12+36*n; S=[]
    for _ in range(s):
        l,=struct.unpack_from('<i',b,o); k=b[o+4:o+4+l].decode(); o+=4+l; c,=struct.unpack_from('<i',b,o); S.append((k,np.frombuffer(b,'<i4',c,o+4))); o+=4+4*c
    return a,S
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; M={}
def mat(k):
    if k in M: return M[k]
    m=bpy.data.materials.new(k); m.use_nodes=True; nt=m.node_tree; p=nt.nodes['Principled BSDF']; p.inputs['Roughness'].default_value=.9
    t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load('/home/claude/pk/out/kr_'+k+'.png'); nt.links.new(t.outputs[0],p.inputs['Base Color'])
    if k.startswith('ta_'):
        g=nt.nodes.new('ShaderNodeMath'); g.operation='GREATER_THAN'; g.inputs[1].default_value=.4; nt.links.new(t.outputs[1],g.inputs[0]); nt.links.new(g.outputs[0],p.inputs['Alpha'])
    M[k]=m; return m
x=0
for n in sys.argv[sys.argv.index('--')+2:]:
    a,S=le(f'/home/claude/pk/out/kr_{n}.bytes'); F=np.concatenate([s.reshape(-1,3) for _,s in S]); P=a['p'][:,[0,2,1]]; w=np.ptp(P[:,0]); x+=w/2
    me=bpy.data.meshes.new(n); me.from_pydata((P+[x,0,0]).tolist(),[],F[:,::1].tolist()); uv=me.uv_layers.new(); uv.data.foreach_set('uv',a['u'][F.ravel()].ravel())
    i=0
    for j,(k,s) in enumerate(S):
        me.materials.append(mat(k))
        for f in range(len(s)//3): me.polygons[i].material_index=j; i+=1
    ob=bpy.data.objects.new(n,me); sc.collection.objects.link(ob); x+=w/2+.8
bpy.ops.mesh.primitive_plane_add(size=300)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; cam.type='ORTHO'; cam.ortho_scale=x+2; co.location=(x/2,-60,x*.22+3); co.rotation_euler=(math.radians(84),0,0)
l=bpy.data.lights.new('s','SUN'); l.energy=4; lo=bpy.data.objects.new('s',l); lo.rotation_euler=(.7,.3,0); sc.collection.objects.link(lo)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.75,1,1)
sc.render.engine='CYCLES'; sc.cycles.samples=12; sc.cycles.use_denoising=False; sc.cycles.transparent_max_bounces=12; sc.view_settings.view_transform='Standard'; sc.render.resolution_x=1700; sc.render.resolution_y=560; sc.render.filepath=sys.argv[sys.argv.index('--')+1]; bpy.ops.render.render(write_still=True)

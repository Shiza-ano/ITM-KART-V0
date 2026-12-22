"""Modelos GLB do Augusto (22/12) -> kr_g_<nome>.bytes + texturas kr_t_g_*.jpg->png. Ver CREDITOS.md. python3 glb56.py [nomes]"""
import bpy,sys,os,glob,math,struct,re,numpy as np
from mathutils import Matrix,Vector
sys.argv=[a for a in sys.argv]; from k56 import Mod,PASTA
from PIL import Image
U='/mnt/user-data/uploads/'
#  nome: (ficheiro, medida final (m), eixo da medida ('a' altura, 'c' maior lado no chão), triângulos, rotação y, px textura)
D=dict(cristo=('*cristo_redentor',34,'a',16000,0,512),barco_vapor=('*ramona_steam',30,'c',9000,0,512),barco_romano=('*herculaneum',11,'c',9000,0,512),barco_remos=('*old_wooden_boat',5.2,'c',2600,0,512),iate=('*low_poly_boat',26,'c',9000,0,512),
 oliveira=('*olive_tree',7.5,'a',9000,0,512),vila1=('*village_house_1',11,'c',2500,0,512),vila2=('*village_house_2',11,'c',3300,0,512),vila3=('*village_house_3',11,'c',2500,0,512),armazem=('*portuguese_warehouse',16,'c',2100,0,512),
 enseada=('portuguese_cove',60,'c',14000,0,1024),mao=('*hand_monster',14,'a',9000,0,512),robo=('*combat_robot',11,'a',11000,0,1024),kuma=('*kuma_heavy',12,'a',11000,0,512),mecha=('*mecha_low_poly',13,'a',8100,0,1024),
 nave_a=('*0cfc6598-space_ship',26,'c',7600,0,512),nave_b=('*space_ship_1',30,'c',1800,0,512),nave_c=('*space_ship_2',34,'c',9000,0,512),nave_d=('*4b6ec8a5-spaceship',40,'c',10000,0,512),capsula=('*personal_space_pod',9,'c',8000,0,512),estacao=('*space_station',90,'c',15300,0,512))
so=sys.argv[1:] 
for nome,(pad,med,eixo,tri,ry,px) in D.items():
    if so and nome not in so: continue
    f=[x for x in glob.glob(U+pad+'*.glb')][0]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f); bpy.context.view_layer.update()
    obs=[o for o in bpy.data.objects if o.type=='MESH' and len(o.data.polygons)]
    if nome=='barco_romano': obs=[o for o in obs if max(o.dimensions)<30]
    if nome=='capsula': pass
    tot=sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in obs); 
    def cor(m):
        if m is None: return 'c_c8c8c8'
        b=next((n for n in (m.node_tree.nodes if m.use_nodes else []) if n.type=='BSDF_PRINCIPLED'),None); img=None;col=(.7,.7,.7);em=0
        if b:
            i=b.inputs['Base Color']; col=tuple(i.default_value)[:3]
            n=i.links[0].from_node if i.is_linked else None
            for _ in range(6):
                if n is None or n.type=='TEX_IMAGE': break
                l=[x for x in n.inputs if x.is_linked]; col=next((tuple(x.default_value)[:3] for x in n.inputs if x.type=='RGBA' and not x.is_linked),col); n=l[0].links[0].from_node if l else None
            img=n.image if n is not None and n.type=='TEX_IMAGE' else None; em=b.inputs['Emission Strength'].default_value if max(tuple(b.inputs['Emission Color'].default_value)[:3])>.2 or b.inputs['Emission Color'].is_linked else 0
        if img is None and m.use_nodes: img=next((n.image for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image and re.search('diff|color|albedo|base',n.image.name.lower())),None)
        h='%02x%02x%02x'%tuple(int(max(0,min(1,(c*12.92 if c<.0031 else 1.055*c**(1/2.4)-.055)))*255) for c in col)
        if nome=='cristo': return 'f_betao@e6e2d6'
        if img is None: return('e_' if em>.5 else 'c_')+h
        t=re.sub('[^a-z0-9]+','_',('g_'+nome+'_'+m.name).lower()).strip('_')[:40]; alfa=m.blend_method in('BLEND','CLIP','HASHED') if hasattr(m,'blend_method') else False; al=b is not None and b.inputs['Alpha'].is_linked
        d=os.path.join(PASTA,'kr_'+('ta_' if al else 't_')+t+'.png')
        a=np.empty(img.size[0]*img.size[1]*4,'f4'); img.pixels.foreach_get(a); a=(a.reshape(img.size[1],img.size[0],4)[::-1]*255).clip(0,255).astype('u1'); I=Image.fromarray(a,'RGBA'); I=I if al else I.convert('RGB'); I.thumbnail((px,px),Image.LANCZOS); I.save(d); return('ta_' if al else 't_')+t
    K=Mod(1); mm={}; P=[]
    for o in obs:
        import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=max(o.data.vertices[0].co.length*0+max((max(v.co[i] for v in o.data.vertices)-min(v.co[i] for v in o.data.vertices)) for i in range(3))*2e-5,1e-7)); bm.to_mesh(o.data); bm.free(); o.data.attributes.remove(o.data.attributes['custom_normal']) if 'custom_normal' in o.data.attributes else None
        if tri<tot*.98:
            md=o.modifiers.new('d','DECIMATE'); md.ratio=1.0 if nome=='oliveira' and any('leaf' in (x.material.name.lower() if x.material else '') for x in o.material_slots) else max(.004,(3500 if nome=='oliveira' else tri)/tot)
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); DD=[]
    for o in obs:
        e=o.evaluated_get(dg); me=e.to_mesh(); me.calc_loop_triangles(); n=len(me.loop_triangles)
        if not n: continue
        W=np.array(o.matrix_world); co=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)@W[:3,:3].T+W[:3,3]
        tv=np.empty(n*3,'i4'); me.loop_triangles.foreach_get('vertices',tv); tl=np.empty(n*3,'i4'); me.loop_triangles.foreach_get('loops',tl); mi=np.empty(n,'i4'); me.loop_triangles.foreach_get('material_index',mi); cn=np.empty(len(me.loops)*3); me.corner_normals.foreach_get('vector',cn); cn=cn.reshape(-1,3)@np.linalg.inv(W[:3,:3])
        uv=np.zeros((len(me.loops),2)); 
        if me.uv_layers.active: u=np.empty(len(me.loops)*2); me.uv_layers.active.data.foreach_get('uv',u); uv=u.reshape(-1,2)
        V=co[tv].reshape(-1,3,3);N=cn[tl].reshape(-1,3,3);UV=uv[tl].reshape(-1,3,2)
        if np.linalg.det(W[:3,:3])<0: V,N,UV=V[:,::-1],N[:,::-1],UV[:,::-1]
        DD.append((V,N,UV,mi,[s.material for s in o.material_slots]))
    allv=np.concatenate([d[0].reshape(-1,3) for d in DD]); lo,hi=allv.min(0),allv.max(0); s=med/((hi-lo)[2] if eixo=='a' else max((hi-lo)[:2])); c=(lo+hi)/2; c[2]=lo[2]
    conv=lambda v:np.stack([-v[...,0],v[...,2],v[...,1]],-1)   # Blender -> Unity sem espelhar (a frente do glTF, -Y do Blender, fica em -Z: roda 180)
    from k56 import R
    Q=R(0,180+ry,0)
    if nome=='kuma': Q=R(180,0,0)
    for V,N,UV,mi,ms in DD:
        V=conv((V-c)*s)@Q.T+([0,med,0] if nome=='kuma' else 0); N=conv(N)@Q.T
        for k in set(mi.tolist()):
            m=ms[k] if k<len(ms) else None; key=m.name if m else '-'
            if key not in mm: mm[key]=cor(m)
            q=mi==k; v,n_,u=V[q],N[q],UV[q]
            if nome=='oliveira' and mm[key].startswith('ta_'):   # folhas: 1 em cada 3 cartões, 1,9x maiores (sem as deitar fora na redução)
                h=len(v)//2; a=np.arange(h)[::3]; ix=np.stack([a*2,a*2+1],1).ravel(); v,n_,u=v[ix],n_[ix],u[ix]; ce=np.repeat(v.reshape(-1,6,3).mean(1),2,0)[:,None]; v=ce+(v-ce)*1.9
            if nome=='iate':
                y=v[...,1].mean(1); mb=np.abs(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])[:,1])/(np.linalg.norm(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),axis=1)+1e-9)
                for cc,w in(('c_8c2a2a',y<.9),('c_1f3a5f',(y>=.9)&(y<3.1)&(mb<.7)),('f_tabuas@c89a6a',(y>=2.2)&(y<4.4)&(mb>=.85)),('c_f4f4f0',~((y<.9)|((y<3.1)&(mb<.7))|((y>=2.2)&(y<4.4)&(mb>=.85))))): K.tri(cc,v[w],n_[w],None)
                continue
            K.tri(mm[key],v,n_,u)
    print(nome,K.gravar('g_'+nome),sorted(mm.values()),flush=True)

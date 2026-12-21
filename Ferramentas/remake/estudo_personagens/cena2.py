import bpy, math, re, pickle, sys, os
import numpy as np
from mathutils import Matrix, Vector, Euler
R='/home/claude/itm-kart-v0/'; D='/home/claude/paulo56/'
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
hx=lambda h:np.array([int(h.lstrip('#')[i:i+2],16)/255 for i in (0,2,4)])
def material(nome,liso,metal=0,sss=0,emi=0,coat=0):
    m=bpy.data.materials.get(nome)
    if m: return m
    m=bpy.data.materials.new(nome); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; a=nt.nodes.new('ShaderNodeVertexColor'); a.layer_name='Col'
    nt.links.new(a.outputs['Color'],b.inputs['Base Color']); b.inputs['Roughness'].default_value=1-liso; b.inputs['Metallic'].default_value=metal
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.03,.012,.006); b.inputs['Subsurface Scale'].default_value=1
    if emi: nt.links.new(a.outputs['Color'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emi
    if coat: b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.05
    return m
def objeto(nome,V,F,C,mat,pai,smooth=True,tris=None,corrigir=True):
    me=bpy.data.meshes.new(nome); me.from_pydata(np.asarray(V)[:,[0,2,1]].tolist(),[],F.tolist() if isinstance(F,np.ndarray) else F); me.update()
    ca=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); C=np.asarray(C)
    ca.data.foreach_set('color',np.c_[lin(C),np.ones(len(C))].astype('f4').ravel())
    o=bpy.data.objects.new(nome,me); sc.collection.objects.link(o); o.parent=pai; me.materials.append(mat)
    if corrigir:
        import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    if tris and len(F)>tris:
        md=o.modifiers.new('d','DECIMATE'); md.ratio=tris/len(F); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
        nm=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=nm; me=nm
    me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons)); return o
def decal(pai,V,F,UV):
    me=bpy.data.meshes.new('Estampa'); me.from_pydata(np.asarray(V)[:,[0,2,1]].tolist(),[],F); uv=me.uv_layers.new()
    for p in me.polygons:
        p.use_smooth=True
        for li in p.loop_indices: uv.data[li].uv=UV[me.loops[li].vertex_index]
    m=bpy.data.materials.new('estampa'); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(D+'baiano.png',check_existing=True)
    nt.links.new(t.outputs['Color'],b.inputs['Base Color']); nt.links.new(t.outputs['Alpha'],b.inputs['Alpha']); b.inputs['Roughness'].default_value=.7
    me.materials.append(m); o=bpy.data.objects.new('Estampa',me); sc.collection.objects.link(o); o.parent=pai; o.visible_shadow=False
# ---------------------------------------------------------------- ATUAL (lido do ITMElencoHD.cs, peça a peça)
def grelha(nu,nv,f):
    V=[f(-math.pi/2+math.pi*j/nv,2*math.pi*i/nu) for j in range(nv+1) for i in range(nu)]
    F=[(j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i) for j in range(nv) for i in range(nu)]; return np.array(V),F
sg=lambda x,p:0 if abs(x)<1e-9 else math.copysign(abs(x)**p,x)
TRI={'Esfera':768,'Cubo':12,'Cilindro':80,'Capsula':832,'CaixaRedonda':1280,'MeioDisco':68,'Quad':2}
def forma(n,e):
    c,s=math.cos,math.sin
    if n=='Esfera': V,F=grelha(24,16,lambda a,u:(.5*c(a)*c(u),.5*s(a),.5*c(a)*s(u))); return V,F,V[:,1]+.5,1
    if n=='Capsula': V,F=grelha(32,24,lambda a,u:(.5*c(a)*c(u),.5*s(a)+(.5 if a>0 else -.5),.5*c(a)*s(u))); return V,F,(V[:,1]+1)/2,1
    if n=='CaixaRedonda': V,F=grelha(32,20,lambda a,u:(.5*sg(c(a),e)*sg(c(u),e),.5*sg(s(a),e),.5*sg(c(a),e)*sg(s(u),e))); return V,F,V[:,1]+.5,1
    if n=='Cubo':
        V=np.array([(x,y,z) for x in(-.5,.5) for y in(-.5,.5) for z in(-.5,.5)]); return V,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],V[:,1]+.5,0
    if n=='Cilindro':
        V=np.array([(.5*c(2*math.pi*i/20),y,.5*s(2*math.pi*i/20)) for y in(-1,1) for i in range(20)]); return V,[(i,(i+1)%20,20+(i+1)%20,20+i) for i in range(20)]+[tuple(range(20)),tuple(range(20,40))],(V[:,1]+1)/2,0
    if n=='MeioDisco':
        P=[(.5*c(math.pi+math.pi*i/16),.5*s(math.pi+math.pi*i/16)) for i in range(17)]; V=np.array([(x,y,z) for z in(.5,-.5) for x,y in P]); return V,[(i,i+1,18+i,17+i) for i in range(16)]+[(16,0,17,33),tuple(range(17)),tuple(range(17,34))],V[:,1]*0+1,0
def eul(rx,ry,rz):
    rx,ry,rz=map(math.radians,(rx,ry,rz)); X=np.array([[1,0,0],[0,math.cos(rx),-math.sin(rx)],[0,math.sin(rx),math.cos(rx)]]); Y=np.array([[math.cos(ry),0,math.sin(ry)],[0,1,0],[-math.sin(ry),0,math.cos(ry)]]); Z=np.array([[math.cos(rz),-math.sin(rz),0],[math.sin(rz),math.cos(rz),0],[0,0,1]]); return Y@X@Z
CARA=re.compile(r'^(Orelha|Olho|Brilho|HD_Brilho|Sobrancelha|Sorriso|Dentes|RK_Bigode|RK_Cavanhaque|RK_Mosca)')
FORA={'Dentes','Lingua','Olho','Brilho','Palpebra','Sobrancelha','Barba'}
def atual(pai,so=None):
    defs={}
    for f in ('ITMMateriais.cs','ITMMateriaisExtra.cs','ITMMateriaisHD.cs'):
        p=R+'Assets/ITM_Personagens/Scripts/'+f
        if os.path.exists(p):
            for m in re.finditer(r'\{ "(\w+)", new DefMaterial\("(#\w+)", ([\d.]+)f, ([\d.]+)f, (null|"[^"]*"), ([\d.]+)f, (null|"[^"]*")',open(p).read()): defs.setdefault(m[1],(m[2],float(m[3]),float(m[4]),m[5],float(m[6]),m[7].strip('"')))
    src=open(R+'Assets/ITM_Personagens/Scripts/ITMElencoHD.cs').read(); src=src[src.index('ITMKit.Raiz("Paulo")'):]; src=src[:src.index('return')]
    G={'raiz':(np.eye(3),np.zeros(3))}; n=t=0; falta=set()
    for l in src.split('\n'):
        m=re.search(r'var (\w+) = ITMKit.Grupo\((\w+), "\w+", (.*)\);',l)
        if m:
            a=[float(x.strip().rstrip('f')) for x in m[3].split(',')]; Rp,Tp=G[m[2]]; G[m[1]]=(Rp@eul(*a[3:]),Tp+Rp@np.array(a[:3])); continue
        m=re.search(r'ITMKit.Parte\((\w+), "(\w+)", Forma.(\w+), (.*), "(\w+)", ([\d.]+)f?\)',l)
        if not m or (so and not so.match(m[2])): continue
        a=[float(x.strip().rstrip('f')) for x in m[4].split(',')]; Rp,Tp=G[m[1]]; Rl=Rp@eul(*a[3:6]); T0=Tp+Rp@np.array(a[:3]); n+=1; t+=TRI[m[3]]
        if so and m[2]=='RK_Bigode': T0=T0+np.array([0,0,.009])
        pos=lambda V:(np.asarray(V)*np.array(a[6:]))@Rl.T+T0
        if m[3]=='Quad': decal(pai,pos([(.5,-.5,0),(-.5,-.5,0),(-.5,.5,0),(.5,.5,0)]),[(0,1,2,3)],[(0,0),(1,0),(1,1),(0,1)]); continue
        V,F,h,sm=forma(m[3],float(m[6])); d=defs.get(m[5])
        if d is None: falta.add(m[5]); d=('#ff00ff',.3,0,'null',0,'null')
        C=np.tile(hx(d[0]),(len(V),1))
        if d[5].startswith('grad:'):
            g=d[5].split(':'); ini=float(g[2]) if len(g)>2 else 0; k=np.clip((h-ini)/max(.05,1-ini),0,1); k=k*k*(3-2*k); C=hx(g[1])+(C-hx(g[1]))*k[:,None]
        objeto(m[2],pos(V),F,C,material('A_'+m[5],d[1],d[2],emi=d[4]),pai,bool(sm))
    print('ORIGINAIS pecas',n,'tris',t,'faltam',falta)
MATS=dict(pele=dict(liso=.5,sss=.12),dente=dict(liso=.75),olho=dict(liso=.9,coat=1),luz=dict(liso=.9,emi=.7),pelo=dict(liso=.35),cabelo=dict(liso=.48),tecido=dict(liso=.18),ganga=dict(liso=.14),borracha=dict(liso=.4),couro=dict(liso=.5),metal=dict(liso=.82,metal=1),ecra=dict(liso=.9,emi=.7))
def novo(pai):
    t=n=0; tee=None
    for p in pickle.load(open(D+'junto.pkl','rb')):
        if p['nome'] in FORA: continue
        o=objeto(p['nome'],p['v'],p['t'],p['c'],material('N_'+p['mat'],**MATS[p['mat']]),pai,tris=p['tris']); n+=1; k=sum(len(q.vertices)-2 for q in o.data.polygons); t+=k
        if p['nome']=='Tshirt': tee=p
    # estampa colada à superfície (acompanha as dobras)
    from scipy.spatial import cKDTree
    v=tee['v']; f=v[v[:,2]>.03]; tr=cKDTree(f[:,:2]); N=40; V=[];UV=[];F=[]
    for j in range(N+1):
        for i in range(N+1):
            x,y=.15-.30*i/N,.625+.30*j/N; dd,ii=tr.query((x,y),k=6); V.append((x,y,f[ii,2].max()+.0035)); UV.append((i/N,j/N))
    for j in range(N):
        for i in range(N): a=j*(N+1)+i; F.append((a,a+1,a+N+2,a+N+1))
    decal(pai,V,F,UV); print('CORPO+CABELO NOVOS malhas',n+1,'tris',t+2*N*N,'materiais',len({p['mat'] for p in pickle.load(open(D+'novo.pkl','rb'))})+1)
EA=bpy.data.objects.new('ATUAL',None); EN=bpy.data.objects.new('NOVO',None); sc.collection.objects.link(EA); sc.collection.objects.link(EN)
atual(EA); novo(EN); atual(EN,CARA)
# ---------------------------------------------------------------- estúdio
def area(loc,alvo,tam,e,cor):
    l=bpy.data.lights.new('l','AREA'); l.size=tam; l.energy=e; l.color=cor; o=bpy.data.objects.new('l',l); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(alvo)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area((-2.2,3.2,3.4),(0,0,1),1.6,190,(1,.95,.88)); area((3.2,2.2,1.6),(0,0,1),2.4,55,(.8,.88,1)); area((1.6,-3,3),(0,0,1.2),1.4,190,(.75,.87,1)); area((-2.4,-2.4,2),(0,0,1.2),1.2,70,(1,.85,.7))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.62,.75,1); w.node_tree.nodes['Background'].inputs[1].default_value=.45
s=100; ch=bpy.data.meshes.new('chao'); P=[(-6,y,z) for y,z in [(6,0),(-1.6,0)]+[(-1.6-1.2*math.sin(a),1.2-1.2*math.cos(a)) for a in np.linspace(.15,math.pi/2,14)]+[(-2.8,6)]]; n=len(P)
ch.from_pydata(P+[(6,y,z) for _,y,z in P],[],[(i,i+1,n+i+1,n+i) for i in range(n-1)]); [setattr(q,'use_smooth',True) for q in ch.polygons]
mc=bpy.data.materials.new('chao'); mc.use_nodes=True; mc.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*lin(hx('#3b4a78')),1); mc.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.8
ch.materials.append(mc); sc.collection.objects.link(bpy.data.objects.new('chao',ch))
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=int(os.environ.get('SPP','40')); sc.cycles.use_denoising=True; sc.view_settings.view_transform='Standard'; sc.render.image_settings.file_format='PNG'; sc.render.film_transparent=False; sc.cycles.max_bounces=5
VISTAS={'frente':(-28,1.5,.90,3.75,60,720,1080),'costas':(152,1.5,.90,3.75,60,720,1080),'pes':(-40,1.5,.12,2.3,60,900,700),'reto':(0,1.5,1.37,2.6,62,900,900),'cara':(-24,1.5,1.37,2.6,62,900,900)}
esc=float(os.environ.get('ESC','1'))
for q in (sys.argv[1].split(',') if len(sys.argv)>1 else VISTAS):
    ang,h,alvo,dist,lente,rx,ry=VISTAS[q]; cam.lens=lente; sc.render.resolution_x=int(rx*esc); sc.render.resolution_y=int(ry*esc); loc=Vector((0,dist,alvo+.25*dist/5)); co.location=loc; co.rotation_euler=(Vector((0,0,alvo))-loc).to_track_quat('-Z','Y').to_euler()
    for nome,E,O in (('atual',EA,EN),('novo',EN,EA)):
        for o in E.children: o.hide_render=False
        for o in O.children: o.hide_render=True
        E.rotation_euler=(0,0,math.radians(ang)); sc.render.filepath=D+f'{q}_{nome}2.png'; bpy.ops.render.render(write_still=True)


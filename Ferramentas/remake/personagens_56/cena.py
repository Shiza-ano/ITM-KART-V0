import warnings; warnings.filterwarnings('ignore')
import bpy, math, re, pickle, sys, os
import numpy as np
from mathutils import Matrix, Vector, Euler
R='/home/claude/itm-kart-v0/'; D='/home/claude/chars/'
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

sys.path.insert(0,D); import refaz
TEX={os.path.splitext(f)[0]:os.path.join(r,f) for r,_,fs in os.walk(R+'Assets') for f in fs if f.endswith('.png')}
def quad(pai,p,V,F,UV,z=.0025):
    d=refaz.DEF.get(p['m'],{}); tx=TEX.get(d.get('tex','').split('/')[-1]); me=bpy.data.meshes.new('q'); me.from_pydata(np.asarray(V)[:,[0,2,1]].tolist(),[],F); uv=me.uv_layers.new()
    for q in me.polygons:
        q.use_smooth=True
        for li in q.loop_indices: uv.data[li].uv=UV[me.loops[li].vertex_index]
    m=bpy.data.materials.new('dq'); m.use_nodes=True; nt=m.node_tree; bs=nt.nodes['Principled BSDF']; bs.inputs['Roughness'].default_value=.6
    if tx: t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(tx,check_existing=True); nt.links.new(t.outputs['Color'],bs.inputs['Base Color']); nt.links.new(t.outputs['Alpha'],bs.inputs['Alpha'])
    else: bs.inputs['Base Color'].default_value=(*lin(refaz.cor(p['m'])),1)
    me.materials.append(m); o=bpy.data.objects.new('q',me); sc.collection.objects.link(o); o.parent=pai; o.visible_shadow=False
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

def forma2(n,e):
    if n=='Cone':
        c,s=math.cos,math.sin; V=np.array([(.5*c(2*math.pi*i/20),0,.5*s(2*math.pi*i/20)) for i in range(20)]+[(0,1,0)]); return V,[(i,(i+1)%20,20) for i in range(20)]+[tuple(range(20))],V[:,1],1
    return forma(n,e)
def pecas(pai,ps,sup=None):
    for p in ps:
        pos=lambda V:(np.asarray(V)*p['s'])@p['R'].T+p['T']
        if p['f']=='Quad':
            if sup is None or p['g']=='Cabeca': quad(pai,p,pos([(.5,-.5,0),(-.5,-.5,0),(-.5,.5,0),(.5,.5,0)]),[(0,1,2,3)],[(0,0),(1,0),(1,1),(0,1)]); continue
            fr=1 if p['T'][2]>0 else -1; f=sup[sup[:,2]*fr>.02]; f=f[f[:,1]<1.04]; 
            if not len(f): continue
            from scipy.spatial import cKDTree
            tr=cKDTree(f[:,:2]); N=26; V=[];UV=[];F=[]
            for j in range(N+1):
                for i in range(N+1): w=pos([(.5-i/N,-.5+j/N,0)])[0]; dd,ii=tr.query(w[:2],k=5); zo=max([q['T'][2]*fr+q['s'][2]/2+.004 for q in FR if q['T'][2]*fr>0 and abs(w[0]-q['T'][0])<q['s'][0]/2 and abs(w[1]-q['T'][1])<q['s'][1]/2],default=-9); V.append((w[0],w[1],max(zo,(f[ii,2]*fr).max())*fr+fr*(.0045+max([q[5]+.012 for q in PAN if q[4]==fr and abs(w[0]-q[0])<q[2]/2+.02 and abs(w[1]-q[1])<q[3]/2+.02],default=0)))); UV.append((i/N,j/N))
            for j in range(N):
                for i in range(N): a=j*(N+1)+i; F.append((a,a+1,a+N+2,a+N+1))
            quad(pai,p,V,F,UV); continue
        V,F,h,sm=forma2(p['f'],p['e']); d=refaz.DEF.get(p['m'],dict(liso=.3,metal=0,emi=0,tex='')); c1=refaz.cor(p['m']); C=np.tile(c1,(len(V),1))
        if d['tex'].startswith('grad:'): g=d['tex'].split(':'); ini=float(g[2]) if len(g)>2 else 0; k=np.clip((h-ini)/max(.05,1-ini),0,1); k=k*k*(3-2*k); C=hx(g[1])+(C-hx(g[1]))*k[:,None]
        objeto(p['n'],pos(V),F,C,material('A_'+p['m'],d['liso'],d['metal'],emi=d['emi']),pai,bool(sm))
MATS=dict(pele=dict(liso=.5,sss=.12),luz=dict(liso=.8,emi=1.2),liso=dict(liso=.7),cabelo=dict(liso=.48),tecido=dict(liso=.18),borracha=dict(liso=.4),couro=dict(liso=.5),metal=dict(liso=.75,metal=1),ganga=dict(liso=.14),pelo=dict(liso=.35),ecra=dict(liso=.9,emi=.7))
# ---------------------------------------------------------------- estúdio
def area(loc,alvo,tam,e,cor):
    l=bpy.data.lights.new('l','AREA'); l.size=tam; l.energy=e; l.color=cor; o=bpy.data.objects.new('l',l); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(alvo)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area((-2.2,3.2,3.4),(0,0,1),1.6,190,(1,.95,.88)); area((3.2,2.2,1.6),(0,0,1),2.4,55,(.8,.88,1)); area((1.6,-3,3),(0,0,1.2),1.4,190,(.75,.87,1)); area((-2.4,-2.4,2),(0,0,1.2),1.2,70,(1,.85,.7))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.62,.75,1); w.node_tree.nodes['Background'].inputs[1].default_value=.45
s=100; ch=bpy.data.meshes.new('chao'); P=[(-6,y,z) for y,z in [(6,0),(-1.6,0)]+[(-1.6-1.2*math.sin(a),1.2-1.2*math.cos(a)) for a in np.linspace(.15,math.pi/2,14)]+[(-2.8,6)]]; n=len(P)
ch.from_pydata(P+[(6,y,z) for _,y,z in P],[],[(i,i+1,n+i+1,n+i) for i in range(n-1)]); [setattr(q,'use_smooth',True) for q in ch.polygons]
mc=bpy.data.materials.new('chao'); mc.use_nodes=True; mc.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*lin(hx('#3b4a78')),1); mc.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.8
ch.materials.append(mc); sc.collection.objects.link(bpy.data.objects.new('chao',ch))

for l in bpy.data.lights: l.energy*=1.25
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; cam.lens=60
sc.render.engine='CYCLES'; sc.cycles.samples=int(os.environ.get('SPP','20')); sc.cycles.use_denoising=True; sc.view_settings.view_transform='Standard'; sc.render.image_settings.file_format='PNG'; sc.cycles.max_bounces=4
esc=float(os.environ.get('ESC','.62')); sc.render.resolution_x=int(720*esc); sc.render.resolution_y=int(1080*esc)
loc=Vector((0,4.35,1.02)); co.location=loc; co.rotation_euler=(Vector((0,0,.90))-loc).to_track_quat('-Z','Y').to_euler()
from PIL import Image,ImageDraw,ImageFont
ft=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
import refaz as _rf
for id in map(int,sys.argv[1:]):
    _n,_P,_G=_rf.le(id); _rf.prep(id,_P,_G); DEF.update({k:v for k,v in _rf.DEF.items() if k not in DEF}) if 'DEF' in globals() else None
    d=pickle.load(open(D+f'{id}.pkl','rb')); EA=bpy.data.objects.new('A',None); EN=bpy.data.objects.new('N',None); sc.collection.objects.link(EA); sc.collection.objects.link(EN)
    FR=[p for p in d['orig'] if p['f']!='Quad' and p['g'].startswith('Tronco') and p['s'][0]*p['s'][1]>.004]; PAN=[p['pan'] for p in d['todas'] if 'pan' in p]; pecas(EA,d['todas']); tris=0
    for m in d['malhas']: o=objeto(m['nome'],m['v'],m['t'],m['c'],material('N_'+m['mat'],**MATS[m['mat']]),EN,tris=m['tris']); tris+=sum(len(q.vertices)-2 for q in o.data.polygons)
    sup=next((m['v'] for m in d['malhas'] if m['nome']=='Tronco'),None); pecas(EN,d['orig'],sup); I=[]
    for E,O in((EA,EN),(EN,EA)):
        for ang in(-28,152):
            for o in E.children: o.hide_render=False
            for o in O.children: o.hide_render=True
            E.rotation_euler=(0,0,math.radians(ang)); sc.render.filepath='/tmp/r.png'; bpy.ops.render.render(write_still=True); I.append(Image.open('/tmp/r.png').convert('RGB'))
    w,h=I[0].size; W=Image.new('RGB',(w*4+50,h+90),(17,21,42)); dr=ImageDraw.Draw(W)
    for k,i in enumerate(I): W.paste(i,(10+k*(w+10),80))
    dr.text((10+w,14),'5.5',font=ft(34),fill=(150,160,190),anchor='ma'); dr.text((30+3*w,14),'5.6',font=ft(34),fill=(255,211,63),anchor='ma'); dr.text((25+2*w,20),d['nome'],font=ft(24),fill=(255,255,255),anchor='ma')
    W.save(D+f'img_{id}.jpg',quality=90); print('IMG',id,d['nome'],'tris',tris,flush=True)
    for E in(EA,EN):
        for o in list(E.children): bpy.data.objects.remove(o)
        bpy.data.objects.remove(E)

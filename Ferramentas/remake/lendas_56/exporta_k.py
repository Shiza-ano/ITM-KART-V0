"""LENDAS 5.6 e níveis 1-4 -> jogo. python3 exporta_k.py [--prev pasta] kart...   (22/12)
Cada kart fica numa malha só com a cor em cada vértice (material "vivo"); as rodas vão à parte (roda_l5_<kart>_f/_t).
L1 sucata: chassis de madeira, caixote, volante e um bocado do LENDA em cartão · L2 a carroçaria em chapa por pintar · L3 pintada ·
L4 com poucas peças · L5 tudo (o salto grande é do 4 para o 5)."""
import sys,os,math,struct,random; AQ=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,AQ)
from nucleo import *; import lendas56c, lendas56d as L; import carnaval
from scipy.spatial import cKDTree
import fast_simplification as fs
L.F['fusca']=carnaval.k_fusca; L.TINTA['fusca']=carnaval.TINTA_FUSCA
NOVOS='jdm formula pesadelo nave trex banana taco pizza tanque kombi eletrico rabelo diligencia treno chuveiro colegio broca fusca coroa mecha senna motaneve limpaneves maca sombras'.split()
TAG=[None]
def marca(nome):
    f=getattr(K,nome)
    def g(s,*a,**k):
        ant=TAG[0]; TAG[0]=TAG[0] or nome; r=f(s,*a,**k); TAG[0]=ant; return r
    setattr(K,nome,g)
_p=K.p
def p2(s,o,m=None,ang=40):
    r=_p(s,o,m,ang); r['tag']=TAG[0] or ''; return r
K.p=p2
for n in('banco','volante','chassis','rodas','cockpit','lagartas','broca','asa','escape','retrovisores','motor','chama'): marca(n) if hasattr(K,n) else None
def gaiola_antiga(s):
    s.pecas=[o for o in s.pecas if not((pts(o)[:,2].max()>76 and pts(o)[:,2].min()>=30) and o.data.materials and o.data.materials[0].name.split('.')[0] in('det','preto','luz','bico','laranja'))]
    s.tubo([(-24,-66,36),(-24,-64,82),(-20,-56,90),(20,-56,90),(24,-64,82),(24,-66,36)],2.6,'ROSA'); [s.tubo([(q*23,-58,86),(q*22,-10,66),(q*22,8,38)],2.0,'ROSA') for q in(1,-1)]
    for q in(1,-1): s.farol(q*12,-46,93,5.2,aro='PRETO',fundo=7)
def xerife(s):
    """a diligência leva mais: toldo de lona em arcos, estrela grande atrás, selim no capô e cano duplo dourado"""
    s.M['LONA']=s.cor('lona','f2e6c8',0,.7); s.M['BORD']=s.cor('bordeaux','7a1a1c',.05,.35)
    s.pinta(s.corpo,lambda x,y,z:'BORD' if abs(x)>30 and 24<z<62 and -94<y<30 else None)
    for y,h in((-58,94),(-82,97),(-104,92)): s.tubo([(q*40*math.copysign(1,1)*1.0 if False else 41*math.cos(rd(a)),y,66+(h-66)*math.sin(rd(a))**.8) for q in(1,) for a in range(0,181,15)],1.5,'MADE',res=3)
    n=18; ys=np.linspace(-56,-106,9); VV=[(41.6*math.cos(math.pi*i/n),y,66.4+(29+2.4*abs(math.cos((y+56)/50*math.pi*2)))*max(0,math.sin(math.pi*i/n))**.8) for y in ys for i in range(n+1)]; FF=[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(8) for i in range(n)]
    o=s.malha(VV,FF,'LONA',70,add=False); md=o.modifiers.new('s','SOLIDIFY'); md.thickness=1.2; aplicar(o); s.p(o,None,70)
    s.torno([(13,0),(13,1.4),(11.6,1.8),(0,1.2)],'OURO',(0,-99,46),(90,0,0),32); s.estrela((0,-101.6,46),11,'BORD',(90,0,0),1.6,6); s.esf((0,-102.6,46),3,'OURO',14,10)
EXTRA=dict(broca=gaiola_antiga,diligencia=xerife)
def constroi(k):
    s=K(k); 
    if k=='broca': L.F[k](s,gira=False)
    else: L.F[k](s)
    if k in EXTRA: EXTRA[k](s)
    return s
def cor_mat(m,tinta):
    n=m.name.split('.')[0]; b=m.node_tree.nodes['Principled BSDF']; c=hexc(tinta[n])[:3] if n in tinta else b.inputs['Base Color'].default_value[:3]; em=b.inputs['Emission Strength'].default_value if sum(b.inputs['Emission Color'].default_value[:3])>0 else 0
    c=[1.055*max(0,x)**(1/2.4)-.055 if x>.0031308 else x*12.92 for x in c]; met=float(b.inputs['Metallic'].default_value); ru=float(b.inputs['Roughness'].default_value)
    if em>.4: return c,.8,2.0        # luz própria
    if n=='corpo': met,ru=max(met,.12),.16
    return c,1-ru,min(met,.95)
def tira(o,tinta,muda=None,alvo=None):
    """objeto -> (V,N,C,UV) por canto de triângulo, em coordenadas do Unity"""
    dg=bpy.context.evaluated_depsgraph_get(); me=o.data
    if alvo and sum(len(p.vertices)-2 for p in me.polygons)>alvo:
        md=o.modifiers.new('d','DECIMATE'); md.ratio=alvo/sum(len(p.vertices)-2 for p in me.polygons); aplicar(o); dg=bpy.context.evaluated_depsgraph_get()
    oe=o.evaluated_get(dg); me=oe.to_mesh(); me.calc_loop_triangles(); mw=np.array(o.matrix_world); nt=len(me.loop_triangles)
    if not nt: return None
    lt=np.empty(nt*3,'i4'); me.loop_triangles.foreach_get('loops',lt); vt=np.empty(nt*3,'i4'); me.loop_triangles.foreach_get('vertices',vt); mi=np.empty(nt,'i4'); me.loop_triangles.foreach_get('material_index',mi)
    co=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)@mw[:3,:3].T+mw[:3,3]; cn=np.empty(len(me.loops)*3,'f4'); me.corner_normals.foreach_get('vector',cn); cn=cn.reshape(-1,3)@np.linalg.inv(mw[:3,:3]); cn/=np.linalg.norm(cn,axis=1,keepdims=True)+1e-9
    ed=np.empty(len(me.edges)*2,'i4'); me.edges.foreach_get('vertices',ed); ed=ed.reshape(-1,2); vn=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('normal',vn); vn=vn.reshape(-1,3)@np.linalg.inv(mw[:3,:3]); vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-9
    d=co[ed[:,1]]-co[ed[:,0]]; d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9; so=np.zeros(len(co)); ct=np.zeros(len(co)); np.add.at(so,ed[:,0],np.maximum(0,(vn[ed[:,0]]*d).sum(1))); np.add.at(so,ed[:,1],np.maximum(0,-(vn[ed[:,1]]*d).sum(1))); np.add.at(ct,ed.ravel(),1); ao=1-np.minimum(.32,so/np.maximum(ct,1)*.55)
    ms=[(muda or cor_mat)(q.material,tinta) for q in o.material_slots] or [([.8]*3,.5,0)]
    C=np.array([m[0] for m in ms])[mi].repeat(3,0)*ao[vt][:,None]; U=np.array([(m[1],m[2]) for m in ms])[mi].repeat(3,0); V=co[vt]; N=cn[lt]; r=lambda a:a.reshape(-1,3,a.shape[1])[:,::-1].reshape(-1,a.shape[1]); oe.to_mesh_clear()
    return r(V)[:,[0,2,1]],r(N)[:,[0,2,1]],np.clip(r(C),0,1),r(U)
def grava(nome,Q,desl=(0,0,0)):
    Q=[q for q in Q if q]; V,N,C,U=(np.concatenate([q[i] for q in Q]) for i in range(4)); V=V-np.array(desl); K_=np.concatenate([V.round(2),N.round(2),C.round(2),U.round(2)],1).astype('f4')+0.; _,i1,inv=np.unique(K_.view(np.dtype((np.void,K_.dtype.itemsize*K_.shape[1]))).ravel(),return_index=True,return_inverse=True); a=np.zeros(len(i1),dtype=[('f','<f4',8),('c','u1',4)]); a['f'][:,:3]=V[i1]; a['f'][:,3:6]=N[i1]; a['f'][:,6:]=U[i1]; a['c'][:,:3]=np.round(C[i1]*255); a['c'][:,3]=255; I=inv.ravel().astype('<i4')
    f=os.path.join(PASTA,nome+'.bytes'); open(f,'wb').write(b'ITM1'+struct.pack('<ii',len(a),1)+a.tobytes()+struct.pack('<i',4)+b'vivo'+struct.pack('<i',len(I))+I.tobytes()); print('  ',nome,len(a),'v',len(I)//3,'t'); return len(I)//3
def pts(o): return np.array([o.matrix_world@v.co for v in o.data.vertices]) if len(o.data.vertices) else np.zeros((1,3))
def ligadas(pecas,sem,lim=3.2):
    """índices das peças que tocam (direta ou indiretamente) nas de 'sem'"""
    P=[pts(o) for o in pecas]; A=[cKDTree(p if len(p)<900 else p[::len(p)//900+1]) for p in P]; B=[(p.min(0)-lim,p.max(0)+lim) for p in P]; ok=set(sem); fila=list(sem)
    while fila:
        i=fila.pop()
        for j in range(len(pecas)):
            if j in ok or (B[i][0]>B[j][1]).any() or (B[j][0]>B[i][1]).any(): continue
            # distância às faces da outra peça (não só aos vértices)
            q=P[j] if len(P[j])<160 else P[j][::len(P[j])//160+1]; mi=pecas[i].matrix_world.inverted(); d=1e9
            for x in q:
                r,loc,_,_=pecas[i].closest_point_on_mesh(mi@V(x)); d=min(d,(pecas[i].matrix_world@loc-V(x)).length) if r else d
                if d<lim: break
            if d>=lim:
                q=P[i] if len(P[i])<160 else P[i][::len(P[i])//160+1]; mj=pecas[j].matrix_world.inverted()
                for x in q:
                    r,loc,_,_=pecas[j].closest_point_on_mesh(mj@V(x)); d=min(d,(pecas[j].matrix_world@loc-V(x)).length) if r else d
                    if d<lim: break
            if d<lim: ok.add(j); fila.append(j)
    return ok
def faz(k,prev=None):
    tinta=dict(zip(('corpo','det','escuro','jante','neon'),KG.PINTURAS.get(k,KG.PINTURAS['itm']))); tinta.update(L.TINTA.get(k,{})); s=constroi(k); T=lambda o:o.get('tag','')
    rod=[o for o in s.pecas if T(o)=='rodas']; res=[o for o in s.pecas if T(o)!='rodas']; tot=lambda O:sum(len(p.vertices)-2 for o in O for p in o.data.polygons)
    # rodas: uma da frente e uma de trás (lado direito), centradas no eixo
    if rod:
        cen=lambda o:(pts(o).min(0)+pts(o).max(0))/2; f=[o for o in rod if cen(o)[0]>0 and cen(o)[1]>0]; t=[o for o in rod if cen(o)[0]>0 and cen(o)[1]<0]
        for O,nm,(y,z,R,W,x) in((f,'f',RF),(t,'t',RT)): kr=min(1,1700/tot(O)); grava(f'roda_l5_{k}_{nm}',[tira(o,tinta,alvo=max(20,int(tot([o])*kr))) for o in O],(x,z,y))
    base=[i for i,o in enumerate(res) if o is s.corpo or T(o) in('chassis','cockpit','lagartas')] or [int(np.argmax([np.prod(np.ptp(pts(o),0)+1) for o in res]))]
    ok=ligadas(res,base,10.) | {i for i,o in enumerate(res) if T(o) in('banco','volante','cockpit','chama','asa','motor','escape')}; ok=ligadas(res,sorted(ok),10.); solta=[o for i,o in enumerate(res) if i not in ok]; 
    if solta: print('  SOLTAS',k,len(solta),[(T(o),o.data.materials[0].name if o.data.materials else '',pts(o).mean(0).round().tolist()) for o in solta][:12])
    fica=[o for i,o in enumerate(res) if i in ok or T(o)=='chama']; n=tot(fica); kr=min(1,24000/n); vol=lambda o:float(np.prod(np.sort(np.ptp(pts(o),0))[1:]+.5)); dados={}
    BR=lambda m:m.name.split('.')[0]
    def lata(m,t): c,l,me=cor_mat(m,t); n_=BR(m); g=.5+.25*(sum(c)/3-.5); return ([g*.98,g,g*1.03],.42,.55) if me<1.5 else ([.55,.55,.5],.3,0)
    def cartao(m,t): c,l,me=cor_mat(m,t); g=.72+.35*(sum(c)/3-.4); return ([.80*g,.62*g,.40*g],.08,0)
    def velho(m,t): c,l,me=cor_mat(m,t); g=sum(c)/3; return ([.50*g+.22,.36*g+.14,.24*g+.09],.12,0)
    def gasto(m,t): c,l,me=cor_mat(m,t); g=sum(c)/3; return ([x*.62+g*.22+.05 for x in c],min(l,.3),me*.3 if me<1.5 else 0)
    ex=sorted([o for o in fica if o is not s.corpo and T(o) not in('chassis','cockpit','lagartas','banco','volante','chama')],key=vol,reverse=True); MB=lambda o:k in('tanque','broca') and abs(pts(o)[:,0].mean())>28 and pts(o)[:,2].max()<44; mec=[o for o in fica if T(o) in('chassis','cockpit','lagartas') or(o is not s.corpo and MB(o))]; ex=[o for o in ex if not MB(o)]; bv=[o for o in fica if T(o) in('banco','volante')]; corpo=[s.corpo] if s.corpo else []
    zt=float(np.percentile(pts(s.corpo)[:,2],99))+13 if corpo else 60
    simples=[o for o in ex if pts(o)[:,2].max()<zt]   # as peças que dão nas vistas (plumas, velas, chifres, asas) só no LENDA
    def cheia(o):   # volume da peça / volume da caixa: as armações de tubo ficam abaixo de 0,1
        import bmesh; b=bmesh.new(); b.from_mesh(o.data); v=abs(b.calc_volume()); b.free(); return v/(np.prod(np.ptp(np.array([x.co for x in o.data.vertices]),0))+1e-6)
    macicas=[o for o in simples if np.ptp(pts(o),0).min()>3.2 and cheia(o)>.1]
    def escolhe(n_,lim,de=None): 
        cand=(simples if de is None else de)[:lim]; ids=[res.index(o) for o in corpo+mec+bv+cand]; sub=[res[i] for i in ids]; q=ligadas(sub,list(range(len(corpo+mec)))) if corpo+mec else set(range(len(sub))); return [sub[i] for i in range(len(corpo+mec+bv),len(sub)) if i in q][:n_]
    e3=escolhe(max(2,len(ex)//14),max(6,len(ex)//8)); e4=escolhe(max(5,int(len(simples)*.22)),int(len(simples)*.34)+4); e1=[] if k in('kombi','eletrico','coroa','nave','trex','colegio','limpaneves','sombras') else escolhe(2,10,macicas) if corpo else (macicas or ex)[:3]
    def monta(itens,limite):
        Q=[]; tt=sum(tot(O) for O,_ in itens) or 1; q=min(1,limite/tt); 
        for O,mu in itens:
            for o in O: c=o.copy(); c.data=o.data.copy(); bpy.context.collection.objects.link(c); bpy.context.view_layer.update(); Q.append(tira(c,tinta,mu,max(12,int(tot([o])*q)))); bpy.data.objects.remove(c,do_unlink=True)
        return Q
    # sucata do nível 1: estrado de tábuas, caixote-banco e motor velho
    a0=len(s.pecas); s.caixa((0,0,9),(46,164,4),.8,'MAD'); [s.caixa(((i-2)*9.4,0,12),(8.6,158,1.8),.5,'MADE' if i%2 else 'MAD') for i in range(5)]; s.caixa((0,-70,26),(30,24,22),2,'FERR'); s.caixa((0,-70,38),(22,16,3),1,'CHAPA'); [s.cil(((q*8),-70,43),3,10,'FERR') for q in(1,-1)]; s.tubo([(0,20,12),(0,14,30),(0,6,42)],1.8,'FERR'); [s.cil((0,y,z),2,66,'FERR',rot=(0,90,0)) for y,z in((58.6,13.35),(-68.1,15.9))]; s.tubo([(-24,84,16),(0,88,17),(24,84,16)],2.2,'FERR'); suc=s.pecas[a0:]
    # remendos do nível 2: chapas rebitadas
    a0=len(s.pecas); R_=random.Random(3)
    if corpo:
        for j in range(5):
            q=R_.choice((-1,1)); y=R_.uniform(-80,70); r,nn=s.raio(s.corpo,(q*300,y,28),(-q,0,0))
            if r: o=cubo(tuple(r+nn*.3),(18,13,1)); o.rotation_euler=nn.to_track_quat('Z','Y').to_euler(); s.p(o,'FERR' if j%2 else 'CHAPA')
    rem=s.pecas[a0:]
    N1=[(suc,None),(bv,velho),(e1,cartao)]; 
    if not corpo or k in('tanque','broca','motaneve'): N1=[(suc,None),(bv,velho),(mec,velho),(e1,cartao)]
    N={1:N1,2:[(corpo,lata),(mec,velho),(bv,velho),(rem,None),(e3[:1],lata)],3:[(corpo,gasto),(mec,None),(bv,None),(e3,gasto)],4:[(corpo,None),(mec,None),(bv,None),(e4,None)],5:[(fica,None)]}
    if k in ANT14: N={5:N[5]}
    for nv,it in N.items(): grava(f'kg_{k}_{nv}',monta(it,{1:6000,2:9000,3:11000,4:14000,5:26000}[nv]))
    if k=='broca':
        s2=K(k); s2.broca(); O=s2.pecas; m=np.concatenate([pts(o) for o in O]); d=[tira(o,tinta) for o in O]; print('   broca y0',m.min(0).round(1).tolist(),m.max(0).round(1).tolist()); grava('kg_broca_5_broca',d,(0,29,84))
ANT14={'banana'}   # 28/12: só o LENDA
def prev_folha(out,ks):
    import cv2; limpar(); sc=bpy.context.scene; ims=[]
    def le(n):
        b=open(os.path.join(PASTA,n+'.bytes'),'rb').read(); nv,ns=struct.unpack('<ii',b[4:12]); a=np.frombuffer(b,dtype=[('f','<f4',8),('c','u1',4)],count=nv,offset=12); o=12+36*nv; T=[]
        for _ in range(ns): l=struct.unpack('<i',b[o:o+4])[0]; o+=4+l; q=struct.unpack('<i',b[o:o+4])[0]; T.append(np.frombuffer(b,'<i4',q,o+4).reshape(-1,3)); o+=4+4*q
        return a,np.concatenate(T)
    m=bpy.data.materials.new('v'); m.use_nodes=True; nt=m.node_tree; bs=nt.nodes['Principled BSDF']; at=nt.nodes.new('ShaderNodeVertexColor'); at.layer_name='Col'; nt.links.new(at.outputs[0],bs.inputs['Base Color']); uv=nt.nodes.new('ShaderNodeUVMap'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(uv.outputs[0],sp.inputs[0]); iv=nt.nodes.new('ShaderNodeMath'); iv.operation='SUBTRACT'; iv.inputs[0].default_value=1; nt.links.new(sp.outputs[0],iv.inputs[1]); nt.links.new(iv.outputs[0],bs.inputs['Roughness'])
    g=nt.nodes.new('ShaderNodeMath'); g.operation='GREATER_THAN'; g.inputs[1].default_value=1.5; nt.links.new(sp.outputs[1],g.inputs[0]); nt.links.new(g.outputs[0],bs.inputs['Emission Strength']); nt.links.new(at.outputs[0],bs.inputs['Emission Color']); w2=nt.nodes.new('ShaderNodeMath'); w2.operation='SUBTRACT'; w2.use_clamp=True; mm=nt.nodes.new('ShaderNodeMath'); mm.operation='MULTIPLY'; mm.inputs[1].default_value=2; nt.links.new(g.outputs[0],mm.inputs[0]); nt.links.new(sp.outputs[1],w2.inputs[0]); nt.links.new(mm.outputs[0],w2.inputs[1]); nt.links.new(w2.outputs[0],bs.inputs['Metallic'])
    def poe(n,p=(0,0,0),sx=1):
        if not os.path.exists(os.path.join(PASTA,n+'.bytes')): return
        a,t=le(n); v=a['f'][:,[0,2,1]]*[sx,1,1]+[p[0],p[2],p[1]]; me=bpy.data.meshes.new(n); me.from_pydata(v.tolist(),[],(t[:,::-1] if sx>0 else t).tolist()); ca=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); c=a['c'][:,:3]/255.; ca.data.foreach_set('color',np.c_[np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4),np.ones(len(c))].astype('f4').ravel()); u=me.uv_layers.new(); li=np.empty(len(me.loops),'i4'); me.loops.foreach_get('vertex_index',li); u.data.foreach_set('uv',a['f'][li,6:].ravel().astype('f4')); me.materials.append(m); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.normals_split_custom_set_from_vertices((a['f'][:,[3,5,4]]*[sx,1,1]).tolist()); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); return o
    bpy.ops.mesh.primitive_plane_add(size=6000); ch=bpy.context.object; dar(ch,mat('chao',hexc('5c6ea8'),0,.55)); w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.3,.36,.5,1)
    for l,t,e in(((300,260,330),160,190),((-320,120,200),220,70),((-160,-330,300),160,150)): bpy.ops.object.light_add(type='AREA',location=l); q=bpy.context.object; q.data.size=t; q.data.energy=e*1e4; q.rotation_euler=(V((0,0,20))-V(l)).to_track_quat('-Z','Y').to_euler()
    sc.render.engine='CYCLES'; sc.cycles.samples=10; sc.cycles.use_denoising=True; sc.view_settings.view_transform='Standard'; sc.render.resolution_x,sc.render.resolution_y=360,270; sc.render.image_settings.file_format='JPEG'; bpy.ops.object.camera_add(); c=bpy.context.object; sc.camera=c; c.data.lens=70; c.data.clip_end=9000
    for k in ks:
        for n in(1,2,3,4,5):
            O=[poe(f'kg_{k}_{n}')]; 
            for e,(y,z,R,W,x) in(('f',RF),('t',RT)):
                for q in(1,-1): O.append(poe(f'roda_l5_{k}_{e}',(q*x,z,y),q)) if n==5 else None
            if k=='broca' and n==5: O.append(poe('kg_broca_5_broca',(0,29,84)))
            d=V((.72,.78,.42)).normalized(); c.location=V((0,0,34))+d*640; c.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); sc.render.filepath='/tmp/_k.jpg'; bpy.ops.render.render(write_still=True); ims.append(cv2.imread('/tmp/_k.jpg')); [bpy.data.objects.remove(o,do_unlink=True) for o in O if o]
    cv2.imwrite(out,np.vstack([np.hstack(ims[i:i+5]) for i in range(0,len(ims),5)]))
if __name__=='__main__':
    if sys.argv[1:2]==['--prev']:   # folha com os 5 níveis: python3 exporta_k.py --prev saida.jpg kart...
        sys.path.insert(0,os.path.join(AQ,'../kit56')); prev_folha(sys.argv[2],sys.argv[3:]); sys.exit()
    for k in(sys.argv[1:] or NOVOS):
        print(k,flush=True)
        try: faz(k)
        except Exception as e: import traceback; traceback.print_exc(); print('FALHOU',k,e)

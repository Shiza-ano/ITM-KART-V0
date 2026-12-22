"""Pré-visualização (Cycles): python3 prev56.py modelos a,b,c saida.jpg | python3 prev56.py mapa ITM_X 10,120,300 saida.jpg [alt]   (LUZ=dia|noite|roxo|int)"""
import bpy,sys,os,struct,json,math,numpy as np
AQ=os.path.dirname(os.path.abspath(__file__)); RZ=AQ+'/../../../Assets/ITM_Jogo/'; TX=RZ+'Favela/Texturas/'; KR=RZ+'Resources/ITM_Teste/'
hx=lambda h:[(lambda x:((x+.055)/1.055)**2.4 if x>.04045 else x/12.92)(int(h[i:i+2],16)/255) for i in(0,2,4)]
def limpa(): bpy.ops.wm.read_factory_settings(use_empty=True)
MT={}
def material(n):
    if n in MT: return MT[n]
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.75; p,r=n.split('_',1) if '_' in n else('c','cccccc')
    if p in('c','e','m','v','a'):
        c=hx(r[:6].ljust(6,'0')); b.inputs['Base Color'].default_value=(*c,1)
        if p=='e': b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=2.2
        if p=='m': b.inputs['Metallic'].default_value=.8; b.inputs['Roughness'].default_value=.35
        if p=='v': b.inputs['Roughness'].default_value=.12
    else:
        t,_,c=r.partition('@'); f={'f':TX+t+'.png','t':KR+'kr_t_'+t+'.png','ta':KR+'kr_ta_'+t+'.png'}.get(p)
        if f and os.path.exists(f):
            i=nt.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(f,check_existing=True); out=i.outputs['Color']
            if c: x=nt.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; nt.links.new(out,x.inputs[6]); x.inputs[7].default_value=(*hx(c),1); out=x.outputs[2]
            nt.links.new(out,b.inputs['Base Color'])
            if p=='ta': nt.links.new(i.outputs['Alpha'],b.inputs['Alpha'])
    MT[n]=m; return m
ML={}
B=lambda v:np.stack([-v[:,0],v[:,2],v[:,1]],1)
def malha(n,pre='kr_'):
    if n in ML: return ML[n]
    f=KR+pre+n+'.bytes'
    if not os.path.exists(f): print('FALTA',n); ML[n]=None; return None
    b=open(f,'rb').read(); nv,ns=struct.unpack('<ii',b[4:12]); a=np.frombuffer(b,dtype=[('f','<f4',8),('c','u1',4)],count=nv,offset=12); o=12+36*nv; T=[];mi=[];ms=[]
    for s in range(ns):
        l=struct.unpack('<i',b[o:o+4])[0]; ms.append(b[o+4:o+4+l].decode()); o+=4+l; k=struct.unpack('<i',b[o:o+4])[0]; t=np.frombuffer(b,'<i4',k,o+4).reshape(-1,3); o+=4+4*k; T.append(t); mi+=[s]*len(t)
    T=np.concatenate(T).copy(); me=bpy.data.meshes.new(n); me.vertices.add(nv); me.vertices.foreach_set('co',B(a['f'][:,:3]).ravel()); me.loops.add(len(T)*3); me.loops.foreach_set('vertex_index',T.ravel()); me.polygons.add(len(T)); me.polygons.foreach_set('loop_start',np.arange(len(T))*3); me.polygons.foreach_set('loop_total',np.full(len(T),3)); me.polygons.foreach_set('material_index',mi)
    for x in ms: me.materials.append(material(x))
    uv=me.uv_layers.new(); uv.data.foreach_set('uv',a['f'][:,6:][T.ravel()].ravel()); me.update(); me.normals_split_custom_set_from_vertices(B(a['f'][:,3:6]).tolist()); ML[n]=me; return me
def poe(me,p,ry=0,e=1,cor=None):
    o=bpy.data.objects.new('o',me); bpy.context.scene.collection.objects.link(o); o.location=(-p[0],p[2],p[1]); o.rotation_euler=(0,0,math.radians(ry)); o.scale=(e,)*3 if np.isscalar(e) else (e[0],e[2],e[1]); return o
def luz(modo):
    sc=bpy.context.scene; s=bpy.data.lights.new('s','SUN'); so=bpy.data.objects.new('s',s); sc.collection.objects.link(so); so.rotation_euler=(math.radians(48),0,math.radians(150)); s.angle=.02
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']
    s.energy,s.color,c,k={'dia':(3.6,(1,.95,.86),(.42,.62,.95,1),.8),'noite':(.5,(.6,.7,1),(.03,.04,.12,1),1),'roxo':(1.2,(.8,.6,1),(.16,.06,.3,1),1),'int':(1.6,(1,.95,.85),(.75,.72,.7,1),.8),'lava':(1.6,(1,.6,.35),(.35,.13,.08,1),1)}[modo]; bg.inputs[0].default_value=c; bg.inputs[1].default_value=k
    sc.render.engine='CYCLES'; sc.cycles.samples=int(os.environ.get('SPP','16')); sc.cycles.use_denoising=True; sc.view_settings.view_transform='Standard'; sc.render.image_settings.file_format='JPEG'; sc.cycles.max_bounces=3
def camara(p,a,lente=24):
    from mathutils import Vector as V
    sc=bpy.context.scene; c=bpy.data.cameras.new('c'); c.lens=lente; c.clip_end=6000; o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); P,Q=(V((-q[0],q[2],q[1])) for q in(p,a)); o.location=P; o.rotation_euler=(Q-P).to_track_quat('-Z','Y').to_euler(); sc.camera=o
def modelos(ns,out,cols=4,W=480,H=400):
    import cv2; ims=[]
    for n in ns:
        limpa(); MT.clear(); ML.clear(); me=malha(n)
        if me is None: continue
        poe(me,(0,0,0)); V=np.array([v.co for v in me.vertices]); lo,hi=V.min(0),V.max(0); c=(lo+hi)/2; r=np.linalg.norm(hi-lo)/2
        g=bpy.data.meshes.new('g'); g.from_pydata([(-99*r,-99*r,lo[2]-.01),(99*r,-99*r,lo[2]-.01),(99*r,99*r,lo[2]-.01),(-99*r,99*r,lo[2]-.01)],[],[(0,1,2,3)]); g.materials.append(material('c_8c9099')); bpy.context.scene.collection.objects.link(bpy.data.objects.new('g',g)); luz(os.environ.get('LUZ','dia'))
        d=np.array([.62,.42,1.0]); d/=np.linalg.norm(d); cc=np.array([-c[0],c[2],c[1]]); camara(cc+d*r*float(os.environ.get('Z','2.5')),cc,38); sc=bpy.context.scene; sc.render.resolution_x=W; sc.render.resolution_y=H; sc.render.filepath='/tmp/_m.jpg'; bpy.ops.render.render(write_still=True); im=cv2.flip(cv2.imread('/tmp/_m.jpg'),1); cv2.putText(im,n,(6,18),0,.55,(0,0,0),3); cv2.putText(im,n,(6,18),0,.55,(255,255,255),1); ims.append(im)
    while len(ims)%cols: ims.append(np.zeros_like(ims[0]))
    cv2.imwrite(out,np.vstack([np.hstack(ims[i:i+cols]) for i in range(0,len(ims),cols)]),[1,88])
def mapa(nome,idx,out,alt=5.0):
    import cv2; sys.path.insert(0,AQ+'/..'); import prev_mapa_blender as P
    d=json.load(open(RZ+'Editor/Mapas/'+nome+'.json')); ex=json.loads(d['extra']) if isinstance(d['extra'],str) else d['extra']; Q=np.array(d['amostras'],float).reshape(-1,4); N=len(Q); limpa(); P._mats.clear(); L=P.Lote(); t=d['terreno']; import random; rnd=random.Random(4); raio=float(os.environ.get('RAIO','330'))
    if t['tam']>0:
        n=t['res']; H=np.frombuffer(open(RZ+'Editor/Mapas/'+nome+'_altura.bytes','rb').read(),'<u2').reshape(n,n)/65535*(t['hmax']-t['hmin'])+t['hmin']; C=np.frombuffer(open(RZ+'Editor/Mapas/'+nome+'_camadas.bytes','rb').read(),'u1').reshape(n,n,4); xs=t['x0']+np.arange(n)*t['tam']/(n-1); zs=t['z0']+np.arange(n)*t['tam']/(n-1); X,Z=np.meshgrid(xs,zs); V=np.stack([X,H-.05,Z],-1).reshape(-1,3); me=bpy.data.meshes.new('t'); i=np.arange(n*n).reshape(n,n); F=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); 
        me.vertices.add(n*n); me.vertices.foreach_set('co',B(V).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(len(F))*4); me.polygons.foreach_set('loop_total',np.full(len(F),4)); cams=ex.get('camadas') or['relva','terra','betao','areia']
        me.polygons.foreach_set('material_index',C[:-1,:-1].reshape(-1,4).argmax(1)); [me.materials.append(material('f_'+c)) for c in cams]; uv=me.uv_layers.new(); uv.data.foreach_set('uv',(V[F.ravel()][:,[0,2]]/5).ravel()); me.update(); me.shade_smooth(); bpy.context.scene.collection.objects.link(bpy.data.objects.new('t',me))
    vs=[];us=[];fs=[]; fim=d.get('fim',-1); M_=N if fim<=0 else N
    for i in range(N):
        q=Q[i,:3]; f=Q[(i+1)%N,:3]-Q[i-1,:3]; f[1]=0; f/=np.linalg.norm(f)+1e-9; nr=np.array([f[2],0,-f[0]]); w=Q[i,3]
        vs+=[q+nr*w+[0,.06,0],q-nr*w+[0,.06,0]]; us+=[(w*2/6,i/3),(0,i/3)]
        if i<N-1 or fim<=0: j=(i+1)%N; fs.append([2*i,2*i+1,2*j+1,2*j])
    me=bpy.data.meshes.new('e'); me.from_pydata(B(np.array(vs)).tolist(),[],fs); u=me.uv_layers.new(); [setattr(u.data[l],'uv',us[me.loops[l].vertex_index]) for l in range(len(me.loops))]; me.materials.append(material('f_'+ex.get('estrada','asfalto'))); bpy.context.scene.collection.objects.link(bpy.data.objects.new('e',me))
    W=np.array(vs); 
    for sd in(0,1):   # muros
        a=W[sd::2]; f=[];v=np.concatenate([a,a+[0,.9,0]]); f=[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N if fim<=0 else N-1)]; me=bpy.data.meshes.new('mu'); me.from_pydata(B(v).tolist(),[],f); me.materials.append(material('c_c83a3a' if sd else 'c_e8e8e8')); bpy.context.scene.collection.objects.link(bpy.data.objects.new('mu',me))
    perto=lambda p:min(np.hypot(p[0]-Q[i%N,0],p[2]-Q[i%N,2]) for i in idx)<raio
    for o in d['objs']:
        tt=o['t']; big=max(abs(v) for v in o['s'])>25
        if tt.startswith('g_kr:'):
            m=malha(tt[5:]); 
            if m is not None and(perto(o['p']) or max(m.vertices[0].co)>0 and o['s'][0]>3 or max(o_ for o_ in m.vertices[-1].co)>30): poe(m,o['p'],o['r'],o['s'][0])
        elif not perto(o['p']) and not big: continue
        elif tt=='g_luz': 
            l=bpy.data.lights.new('l','POINT'); l.energy=o['s'][1]*o['s'][0]**2*.6; l.color=hx('%06x'%(o['c']&0xffffff)); x=bpy.data.objects.new('l',l); x.location=(-o['p'][0],o['p'][2],o['p'][1]); bpy.context.scene.collection.objects.link(x)
        elif tt.startswith('g_') and not tt.startswith('g_predio'): P.generico(L,o)
        elif tt=='casa': P.casa(L,o,rnd)
        elif tt=='palmeira': P.palmeira(L,o,rnd)
        elif tt in('arvore','pinheiro'): P.arvore(L,o)
    L.criar(lambda nm:P.material(nm,*P.MATDEF[nm][:2],**P.MATDEF[nm][2])); luz(os.environ.get('LUZ','dia')); ims=[]; sc=bpy.context.scene; sc.render.resolution_x=800; sc.render.resolution_y=450; sc.render.use_persistent_data=True
    for k in idx:
        p=Q[k%N,:3]; a=Q[(k+9)%N,:3]; b=Q[(k-4)%N,:3]
        if os.environ.get('CIMA'): h=float(os.environ['CIMA']); c0=Q[:,:3].mean(0); camara(c0+[0,h,-h*.55],c0,28)
        else: camara(b+[0,alt,0],a+[0,2.2,0],19)
        sc.render.filepath='/tmp/_p.jpg'; bpy.ops.render.render(write_still=True); im=cv2.flip(cv2.imread('/tmp/_p.jpg'),1); cv2.putText(im,str(k),(8,28),0,.9,(0,255,255),2); ims.append(im)
        if os.environ.get('CIMA'): break
    c=2 if len(ims)>1 else 1
    while len(ims)%c: ims.append(np.zeros_like(ims[0]))
    cv2.imwrite(out,np.vstack([np.hstack(ims[i:i+c]) for i in range(0,len(ims),c)]),[1,86])
if __name__=='__main__':
    if sys.argv[1]=='modelos': modelos(sys.argv[2].split(','),sys.argv[3],int(os.environ.get('COLS','4')))
    else: mapa(sys.argv[2],[int(v) for v in sys.argv[3].split(',')],sys.argv[4],float(sys.argv[5]) if len(sys.argv)>5 else 5.0)

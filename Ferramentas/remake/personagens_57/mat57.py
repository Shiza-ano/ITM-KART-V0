"""PROPOSTA 28/12/2026 (NÃO está no jogo): materiais com textura a sério para karts e personagens. Só imagens; não escreve nada em Assets/."""
import bpy, math, os, numpy as np
T='/home/claude/tx/t/'
def _img(n,cor=False):
    f=T+n; k=bpy.data.images.get(n) or bpy.data.images.load(f); k.name=n; k.colorspace_settings.name='sRGB' if cor else 'Non-Color'; return k
class N:
    """pequena ajuda para montar nós: cada função devolve um socket"""
    def __init__(s,m,esc=1.):
        s.m=m; s.nt=m.node_tree; s.b=next(n for n in s.nt.nodes if n.type=='BSDF_PRINCIPLED'); s.esc=esc; g=s.nt.nodes.new('ShaderNodeNewGeometry'); s.g=g; s.P=g.outputs['Position']; tc=s.nt.nodes.new('ShaderNodeTexCoord'); s.P=tc.outputs['Object'] if m.get('obj') else s.P
        i=s.b.inputs['Base Color']; s.cor=i.links[0].from_socket if i.links else s.rgb(i.default_value[:]); s.H=[]
    def n(s,t,**k):
        x=s.nt.nodes.new('ShaderNode'+t); [setattr(x,a,v) for a,v in k.items()]; return x
    def l(s,a,b): s.nt.links.new(a,b) if hasattr(a,'links') else setattr(b,'default_value',a)
    def rgb(s,c): x=s.n('RGB'); x.outputs[0].default_value=c; return x.outputs[0]
    def hexa(s,h): c=[int(h[i:i+2],16)/255 for i in(0,2,4)]; return s.rgb((*[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in c],1))
    def mt(s,op,a,b=0.,c=0.,cl=False):
        x=s.n('Math',operation=op,use_clamp=cl); s.l(a,x.inputs[0]); s.l(b,x.inputs[1]); s.l(c,x.inputs[2]); return x.outputs[0]
    def passo(s,v,a,b,lo=0.,hi=1.): x=s.n('MapRange',interpolation_type='SMOOTHSTEP'); s.l(v,x.inputs[0]); [s.l(q,x.inputs[i]) for i,q in enumerate((a,b,lo,hi),1)]; return x.outputs[0]
    def mix(s,f,a,b,modo='MIX'):
        x=s.n('Mix',data_type='RGBA',blend_type=modo); s.l(f,x.inputs[0]); s.l(a,x.inputs[6]); s.l(b,x.inputs[7]); return x.outputs[2]
    def vet(s,esc=1.,rot=(0,0,0),nu=(1,1,1),v=None):
        x=s.n('Mapping'); s.l(v or s.P,x.inputs[0]); x.inputs[3].default_value=[esc*s.esc*q for q in nu]; x.inputs[2].default_value=[math.radians(q) for q in rot]; return x.outputs[0]
    def ruido(s,esc,det=3,nu=(1,1,1),rug=.55,dist=0.): x=s.n('TexNoise'); s.l(s.vet(esc,nu=nu),x.inputs['Vector']); x.inputs['Scale'].default_value=1; x.inputs['Detail'].default_value=det; x.inputs['Roughness'].default_value=rug; x.inputs['Distortion'].default_value=dist; return x.outputs[0]
    def voro(s,esc,saida='Distance',feat='F1',nu=(1,1,1),al=1.): x=s.n('TexVoronoi',feature=feat); s.l(s.vet(esc,nu=nu),x.inputs['Vector']); x.inputs['Scale'].default_value=1; x.inputs['Randomness'].default_value=al; return x.outputs[saida]
    def tex(s,n,esc,cor=False,rot=(0,0,0)): x=s.n('TexImage',projection='BOX',projection_blend=.25); x.image=_img(n,cor); s.l(s.vet(esc,rot),x.inputs[0]); return x.outputs[0]
    def satur(s): x=s.n('SeparateColor',mode='HSV'); s.l(s.cor,x.inputs[0]); return x.outputs[1]
    def bw(s,c): x=s.n('RGBToBW'); s.l(c,x.inputs[0]); return x.outputs[0]
    def ao(s,d,som=12): x=s.n('AmbientOcclusion',samples=som,only_local=False); x.inputs['Distance'].default_value=d/s.esc; return x.outputs['AO']
    def aresta(s,r):
        """máscara dos cantos vivos: compara a normal com a normal boleada"""
        x=s.n('Bevel',samples=6); x.inputs[0].default_value=r/s.esc; d=s.n('VectorMath',operation='DOT_PRODUCT'); s.l(x.outputs[0],d.inputs[0]); s.l(s.g.outputs['Normal'],d.inputs[1]); return s.passo(s.mt('SUBTRACT',1.,d.outputs['Value']),.03,.14)
    def zz(s): x=s.n('SeparateXYZ'); s.l(s.g.outputs['Position'],x.inputs[0]); return x.outputs[2]
    def nz(s): x=s.n('SeparateXYZ'); s.l(s.g.outputs['Normal'],x.inputs[0]); return x.outputs[2]
    def rel(s,h,forca,dist): s.H.append((h,forca,dist))
    def fim(s,cor=None,rug=None,metal=None,coat=None):
        if cor is not None: s.l(cor,s.b.inputs['Base Color'])
        if rug is not None: s.l(rug,s.b.inputs['Roughness'])
        if metal is not None: s.l(metal,s.b.inputs['Metallic'])
        if coat is not None: s.l(coat,s.b.inputs['Coat Weight'])
        ant=None
        for h,f,d in s.H:
            x=s.n('Bump'); s.l(f,x.inputs['Strength']); x.inputs['Distance'].default_value=d/s.esc; s.l(h,x.inputs['Height']); 
            if ant: s.nt.links.new(ant,x.inputs['Normal'])
            ant=x.outputs[0]
        if ant: s.nt.links.new(ant,s.b.inputs['Normal'])
        return s
    def det(s,c,n,esc,f=1.,rot=(0,0,0)):
        """multiplica a cor pelo desenho da textura (cinzento a 0,5 = não mexe)"""
        d=s.tex(n+'_d.png',esc,rot=rot); g=s.mt('MULTIPLY',s.bw(d),2.); g=s.mt('POWER',s.mt('MAXIMUM',g,.02),f); x=s.n('CombineColor'); [s.l(g,x.inputs[i]) for i in range(3)]; return s.mix(1.,c,x.outputs[0],'MULTIPLY')
    def varia(s,c,esc,q=.12,sat=.12):
        """manchas largas de valor e saturação: tira o ar de cor lisa"""
        r=s.ruido(esc,3); x=s.n('HueSaturation'); s.l(c,x.inputs['Color']); s.l(s.passo(r,.3,.7,1-sat,1+sat),x.inputs['Saturation']); s.l(s.passo(s.ruido(esc*1.7,2),.3,.7,1-q,1+q),x.inputs['Value']); return x.outputs[0]
    def sujo(s,c,cor,f): return s.mix(f,c,s.hexa(cor) if isinstance(cor,str) else cor)

def pano(m,tx,esc,S,forca=.6,rel=.25,f=1.,sheen=.25,cre=.5,rot=(0,0,0),q=.12,rugb=.86):
    s=N(m,S); c=s.varia(s.det(s.cor,tx,esc,f,rot),.05,q); c=s.mix(s.mt('MULTIPLY',s.mt('MULTIPLY',s.passo(s.bw(s.cor),.55,.86),s.passo(s.satur(),.30,.12)),.88),c,s.rgb((1,1,1,1))); a=s.passo(s.ao(5),.35,.95); c=s.mix(s.mt('MULTIPLY',s.mt('SUBTRACT',1.,a),cre),c,s.mix(1.,c,s.mix(.6,s.cor,s.hexa('8a7f90')),'MULTIPLY'))
    s.rel(s.tex(tx+'_h.png',esc,rot=rot),forca,rel); s.b.inputs['Sheen Weight'].default_value=sheen*.6; s.l(s.mix(.35,s.cor,s.rgb((1,1,1,1))),s.b.inputs['Sheen Tint']); s.b.inputs['Sheen Roughness'].default_value=.45; s.b.inputs['Coat Weight'].default_value=0; s.b.inputs['Specular IOR Level'].default_value=.3; return s.fim(c,rugb,0.)
def couro(m,S,tx='fabric_leather_02',esc=.045,forca=.55,rel=.35,gasto='',f=.8,rug=(.34,.62),q=.14):
    s=N(m,S); c=s.varia(s.det(s.cor,tx,esc,f),.05,q); e=s.aresta(1.1); r=s.ruido(.25,4); g=s.mt('MULTIPLY',e,s.passo(r,.35,.62)); claro=s.hexa(gasto) if gasto else s.mix(.45,s.cor,s.hexa('d8b48c')); c=s.mix(s.mt('MULTIPLY',g,.55),c,claro); a=s.passo(s.ao(4),.3,.95); c=s.mix(s.mt('MULTIPLY',s.mt('SUBTRACT',1.,a),.6),c,s.hexa('120a08'))
    s.rel(s.tex(tx+'_h.png',esc),forca,rel); s.b.inputs['Coat Weight'].default_value=0; return s.fim(c,s.passo(s.mt('ADD',s.bw(s.tex(tx+'_r.png',esc)),s.mt('MULTIPLY',r,.3)),.4,1.,*rug),0.)
def tinta(m,S,uso=.5,floco=.5,metal=.0,po='8c7a5e',primario='b9bec8',riscos=1.,sujid=1.,grafico=''):
    """pintura de carro: flocos metálicos + verniz com casca de laranja + riscos finos + cantos gastos + pó em baixo e nas juntas"""
    s=N(m,S); c=s.varia(s.cor,.018,.05,.06)
    if grafico:   # retícula de pontos que cresce para trás
        x=s.n('SeparateXYZ'); s.l(s.g.outputs['Position'],x.inputs[0]); d=s.voro(.36,al=0.,nu=(1,1,1)); tm=s.passo(x.outputs[1],16,-92); c=s.mix(s.passo(d,s.mt('ADD',s.mt('MULTIPLY',tm,.95),.03),s.mt('SUBTRACT',s.mt('MULTIPLY',tm,.95),.05)),c,s.hexa(grafico))
    fl=s.voro(7.5,'Color'); fb=s.bw(fl); c=s.mix(s.mt('MULTIPLY',s.passo(fb,.62,1.),floco*.16),c,s.mix(.5,s.cor,s.rgb((1,1,1,1))))
    d=s.bw(s.tex('blue_metal_plate_d.png',.011,rot=(0,0,12))); ris=s.passo(d,.56,.66); e=s.aresta(.8); r=s.ruido(.16,5); g=s.mt('MULTIPLY',e,s.passo(r,.60-.14*uso,.68-.10*uso)); g=s.mt('MULTIPLY',g,min(1,.4+uso))
    a=s.passo(s.ao(7),.25,.95); z=s.zz(); baixo=s.passo(z,30/S,2/S); pm=s.mt('MULTIPLY',baixo,s.passo(s.ruido(.09,5),.42,.72)); canto=s.mt('MULTIPLY',s.mt('SUBTRACT',1.,a),s.passo(s.ruido(.2,4),.3,.6)); suj=s.mt('MULTIPLY',s.mt('MAXIMUM',pm,s.mt('MULTIPLY',canto,.75)),.62*sujid,cl=True)
    c=s.mix(s.mt('MULTIPLY',ris,.16*riscos),c,s.rgb((1,1,1,1))); c=s.mix(suj,c,s.hexa(po)); c=s.mix(g,c,s.hexa(primario))
    s.rel(fb,.04*floco,.02); s.rel(s.ruido(.5,2),.10,.25); s.rel(d,.12*riscos,.12)
    rg=s.mt('ADD',s.mt('ADD',.27,s.mt('MULTIPLY',ris,.2*riscos)),s.mt('MULTIPLY',suj,.55)); s.b.inputs['Coat Roughness'].default_value=.05; s.l(s.mt('ADD',.04,s.mt('MULTIPLY',ris,.25)),s.b.inputs['Coat Roughness'])
    return s.fim(c,rg,s.mt('MAXIMUM',s.mt('MULTIPLY',g,.8),metal),s.mt('SUBTRACT',.95,s.mt('ADD',suj,g),cl=True))
def carbono(m,S,esc=.24):
    """sarja 2x2 de fibra de carbono, feita com contas (sem imagem), com verniz"""
    s=N(m,S); x=s.n('TexImage',projection='BOX',projection_blend=.1); k=bpy.data.images.get('carb')
    if not k:
        n=128; y_,x_=np.mgrid[0:n,0:n]; u=x_*8//n; v=y_*8//n; h=((u+v)%4<2); fx=np.abs(((x_*8/n)%1)-.5)*2; fy=np.abs(((y_*8/n)%1)-.5)*2; alt=np.where(h,1-fx**2,1-fy**2); val=np.where(h,.62,.30)*(.55+.45*alt)*(1+.06*np.where(h,np.sin(y_*2.4),np.sin(x_*2.4))); k=bpy.data.images.new('carb',n,n); a=np.ones((n,n,4),'f4'); a[...,0]=val; a[...,1]=alt; a[...,2]=h; k.colorspace_settings.name='Non-Color'; k.pixels.foreach_set(a.ravel()); k.update(); k.pack()
    x.image=k; s.l(s.vet(esc/8*2),x.inputs[0]); q=s.n('SeparateColor'); s.l(x.outputs[0],q.inputs[0]); c=s.mix(q.outputs[0],s.hexa('050608'),s.hexa('626a78')); s.rel(q.outputs[1],.25,.12); s.b.inputs['Coat Roughness'].default_value=.06; return s.fim(c,.42,.35,1.)
def borracha(m,S,po=.5,rodas=None):
    s=N(m,S); r=s.ruido(.35,5); po_=s.mt('MULTIPLY',s.passo(s.ruido(.07,5),.4,.7),po)
    if rodas:   # piso com blocos e parede com aros, à volta do eixo de cada roda
        x=s.n('SeparateXYZ'); s.l(s.g.outputs['Position'],x.inputs[0]); X,Y,Z=x.outputs; (y0,z0,R0),(y1,z1,R1)=rodas; f=s.mt('GREATER_THAN',Y,0.); e=lambda a,b:s.mt('ADD',s.mt('MULTIPLY',f,a),s.mt('MULTIPLY',s.mt('SUBTRACT',1.,f),b)); dy=s.mt('SUBTRACT',Y,e(y0,y1)); dz=s.mt('SUBTRACT',Z,e(z0,z1)); an=s.mt('ARCTAN2',dz,dy); ra=s.mt('DIVIDE',s.mt('SQRT',s.mt('ADD',s.mt('MULTIPLY',dy,dy),s.mt('MULTIPLY',dz,dz))),e(R0,R1)); ax=s.mt('ABSOLUTE',X)
        pis=s.passo(ra,.935,.965); zig=s.mt('PINGPONG',ax,2.4); blo=s.passo(s.mt('SINE',s.mt('ADD',s.mt('MULTIPLY',an,34.),s.mt('MULTIPLY',zig,1.5))),-.75,-.45); par=s.passo(s.mt('SINE',s.mt('MULTIPLY',ra,95.)),-.2,.5); par=s.mt('MULTIPLY',par,s.passo(ra,.90,.86)); den=s.mt('MULTIPLY',s.passo(s.mt('SINE',s.mt('MULTIPLY',an,60.)),-.1,.3),s.mt('MULTIPLY',s.passo(ra,.88,.90),s.passo(ra,.95,.93)))
        h=s.mt('ADD',s.mt('MULTIPLY',pis,blo),s.mt('MULTIPLY',s.mt('ADD',s.mt('MULTIPLY',par,.35),s.mt('MULTIPLY',den,.5)),s.mt('SUBTRACT',1.,pis))); s.rel(h,1.,1.3); po_=s.mt('MAXIMUM',po_,s.mt('MULTIPLY',s.mt('MULTIPLY',pis,s.mt('SUBTRACT',1.,blo)),.55))
    c=s.mix(po_,s.hexa('17171a'),s.hexa('5d554a')); s.rel(s.ruido(3.2,4),.35,.12); s.rel(r,.2,.3); return s.fim(c,s.passo(r,.3,.7,.68,.92),0.)
def escovado(m,S,rug=.28,suj=.4,cor2='3a3028',nu=(14,.5,14),rel=.10):
    s=N(m,S); r=s.ruido(.55,4,nu=nu,rug=.7); g=s.ruido(.12,5); a=s.passo(s.ao(4),.3,.95); c=s.varia(s.cor,.05,.08,.05); k=s.mt('MULTIPLY',s.mt('MAXIMUM',s.mt('SUBTRACT',1.,a),s.mt('MULTIPLY',s.passo(g,.55,.75),.35)),suj,cl=True); c=s.mix(k,c,s.hexa(cor2)); s.rel(r,rel,.08); s.b.inputs['Coat Weight'].default_value=0
    return s.fim(c,s.mt('ADD',s.mt('ADD',rug-.08,s.mt('MULTIPLY',r,.18)),s.mt('ADD',s.mt('MULTIPLY',k,.4),s.mt('MULTIPLY',s.passo(g,.4,.75),.14))),s.mt('SUBTRACT',1.,s.mt('MULTIPLY',k,.7)))
def madeira(m,S,esc=.02,rot=(0,0,0),verniz=.4,tom=.5,rel=.5):
    s=N(m,S); t=s.tex('brown_planks_03_c.jpg',esc,True,rot); c=s.mix(tom,s.mix(1.,s.cor,t,'OVERLAY'),s.mix(1.,s.mix(.5,s.cor,s.rgb((1,1,1,1))),t,'MULTIPLY')); c=s.mix(.25,c,s.det(s.cor,'brown_planks_03',esc,1.,rot)); c=s.varia(c,.04,.14); e=s.aresta(1.); r=s.ruido(.2,5); c=s.mix(s.mt('MULTIPLY',s.mt('MULTIPLY',e,s.passo(r,.4,.6)),.5),c,s.hexa('d9b98c')); a=s.passo(s.ao(5),.3,.95); c=s.mix(s.mt('MULTIPLY',s.mt('SUBTRACT',1.,a),.7),c,s.hexa('140b06')); s.rel(s.tex('brown_planks_03_h.png',esc,rot=rot),.6,rel); s.b.inputs['Coat Roughness'].default_value=.22; return s.fim(c,s.passo(s.bw(s.tex('brown_planks_03_r.png',esc,rot=rot)),.2,.9,.34,.72),0.,verniz)
def veludo(m,S,esc=.03):
    s=N(m,S); c=s.varia(s.det(s.cor,'velour_velvet',esc,1.2),.06,.22,.1); lw=s.n('LayerWeight'); lw.inputs[0].default_value=.4; c=s.mix(s.mt('MULTIPLY',lw.outputs['Facing'],.35),s.mix(1.,c,s.rgb((.62,.62,.62,1)),'MULTIPLY'),s.mix(.12,s.cor,s.rgb((1,1,1,1)))); s.rel(s.tex('velour_velvet_h.png',esc),.5,.3); s.b.inputs['Sheen Weight'].default_value=.55; s.b.inputs['Sheen Roughness'].default_value=.3; s.l(s.mix(.25,s.cor,s.rgb((1,1,1,1))),s.b.inputs['Sheen Tint']); s.b.inputs['Specular IOR Level'].default_value=.15; s.b.inputs['Coat Weight'].default_value=0; return s.fim(c,.95,0.)
def rocha(m,S,tx='rock_boulder_cracked',esc=.018,lava=0.,cor=None,f=1.6,rel=1.6,corl=('ff3a00','ffc23a'),cel=.075,larg=.10,emi=7.,pcor=.35):
    """rocha com a foto por cima; lava=1 abre fendas acesas (Voronoi com ruído) que queimam a pedra à volta"""
    s=N(m,S); b=s.hexa(cor) if cor else s.cor; ph=s.tex(tx+'_c.jpg',esc,True); c=s.mix(pcor,s.det(b,tx,esc,f),s.mix(1.,s.mix(.35,b,s.rgb((1,1,1,1))),ph,'MULTIPLY')); c=s.varia(c,.045,.22); a=s.passo(s.ao(6),.3,.95); c=s.mix(s.mt('MULTIPLY',s.mt('SUBTRACT',1.,a),.8),c,s.rgb((.01,.008,.008,1))); s.rel(s.tex(tx+'_h.png',esc),.9,rel); e=s.aresta(1.2); c=s.mix(s.mt('MULTIPLY',e,.35),c,s.mix(.4,b,s.rgb((1,1,1,1))))
    if lava:
        x=s.n('TexVoronoi',feature='DISTANCE_TO_EDGE'); w=s.n('TexNoise'); s.l(s.vet(.12),w.inputs['Vector']); w.inputs['Scale'].default_value=1; w.inputs['Detail'].default_value=2.2; add=s.n('VectorMath',operation='ADD'); k=s.n('VectorMath',operation='SCALE'); sb=s.n('VectorMath',operation='SUBTRACT'); s.l(w.outputs['Color'],sb.inputs[0]); sb.inputs[1].default_value=(.5,.5,.5); s.l(sb.outputs[0],k.inputs[0]); k.inputs['Scale'].default_value=1.0; s.l(s.vet(cel),add.inputs[0]); s.l(k.outputs[0],add.inputs[1]); s.l(add.outputs[0],x.inputs['Vector']); x.inputs['Scale'].default_value=1; d=x.outputs[0]
        lg=s.mt('MULTIPLY',s.passo(s.ruido(.05,3),.36,.60),larg*lava); d2=s.mt('DIVIDE',d,s.mt('MAXIMUM',lg,.004)); fe=s.passo(d2,1.,.35); nuc=s.passo(d2,.6,.0); q=s.passo(d,.0,larg*3.2); c=s.mix(s.mt('MULTIPLY',s.mt('SUBTRACT',1.,q),.75),c,s.rgb((.012,.007,.006,1))); s.rel(s.passo(d,0.,larg*1.3),1.,2.2); cl=s.mix(nuc,s.hexa(corl[0]),s.hexa(corl[1])); hl=s.passo(d2,2.6,.6); s.l(s.mix(hl,s.hexa('8a1400'),cl),s.b.inputs['Emission Color']); s.l(s.mt('ADD',s.mt('MULTIPLY',fe,emi*.5),s.mt('MULTIPLY',s.mt('MULTIPLY',hl,hl),.5)),s.b.inputs['Emission Strength'])
    s.b.inputs['Coat Weight'].default_value=0; return s.fim(c,s.passo(s.bw(s.tex(tx+'_r.png',esc)),.3,1.,.55,.95),0.)
def lavaviva(m,S,esc=.10,emi=4.,c0='7a1200',c1='ff4a00',c2='ffd24a'):
    s=N(m,S); r=s.ruido(esc,6,dist=1.6); c=s.mix(s.passo(r,.36,.52),s.hexa(c0),s.hexa(c1)); c=s.mix(s.passo(r,.52,.68),c,s.hexa(c2)); s.l(c,s.b.inputs['Emission Color']); s.b.inputs['Emission Strength'].default_value=emi; s.rel(r,.5,1.2); return s.fim(c,.5,0.)
def ferrugem(m,S,esc=.03,q=.5,rug=.45):
    s=N(m,S); t=s.tex('rusty_metal_02_c.jpg',esc,True); r=s.ruido(.09,6); a=s.passo(s.ao(5),.35,.95); k=s.mt('MAXIMUM',s.passo(r,.62-.22*q,.74-.18*q),s.mt('MULTIPLY',s.mt('SUBTRACT',1.,a),.9)); c=s.mix(k,s.varia(s.cor,.08,.12),s.mix(1.,t,s.hexa('d8a07a'),'MULTIPLY')); s.rel(s.tex('rusty_metal_02_h.png',esc),s.mt('MULTIPLY',k,.7),.6); s.b.inputs['Coat Weight'].default_value=0; return s.fim(c,s.mt('ADD',rug-.1,s.mt('MULTIPLY',k,.45)),s.mt('SUBTRACT',1.,k))
def plastico(m,S,rug=.42,rel=.2,q=.08):
    s=N(m,S); c=s.varia(s.cor,.06,q); a=s.passo(s.ao(4),.3,.95); c=s.mix(s.mt('MULTIPLY',s.mt('SUBTRACT',1.,a),.55),c,s.hexa('16110e')); s.rel(s.ruido(2.2,3),rel,.10); r=s.ruido(.2,4); return s.fim(c,s.passo(r,.3,.7,rug-.08,rug+.12))
def palha(m,S):
    s=N(m,S); r=s.ruido(1.,4,nu=(.3,2.4,2.4),rug=.7); c=s.mix(s.passo(r,.3,.7),s.mix(1.,s.cor,s.rgb((.35,.3,.25,1)),'MULTIPLY'),s.mix(.3,s.cor,s.rgb((1,1,1,1)))); s.rel(r,.9,.9); return s.fim(c,.85,0.)

def osso(m,S):
    s=N(m,S); r=s.ruido(.5,5,nu=(.6,.6,2.)); c=s.mix(s.passo(r,.35,.7),s.hexa('f0e2c4'),s.hexa('b99a6c')); a=s.passo(s.ao(6),.3,.95); c=s.mix(s.mt('MULTIPLY',s.mt('SUBTRACT',1.,a),.8),c,s.hexa('4a3018')); s.rel(s.voro(.35,feat='DISTANCE_TO_EDGE'),.25,.5); s.rel(r,.6,.7); s.b.inputs['Coat Weight'].default_value=0; return s.fim(c,.62,0.)

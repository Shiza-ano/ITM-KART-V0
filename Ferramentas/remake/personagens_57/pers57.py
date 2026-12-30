"""PROPOSTA 5.7 (28/12/2026) — NÃO está no jogo. python3 pers57.py <id>... -> /home/claude/tx/out/p<id>_{antes,depois}_{f,t,p}.png
"antes" = a personagem 5.6 como está; "depois" = roupa em camadas (peças separadas, espessura, bainhas, costuras, dobras), cabelo madeixa a madeixa e texturas por material."""
import sys,os,pickle,re,math; IDS=[int(a) for a in sys.argv[1:]]; sys.argv=['x']; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../personagens_56']
import numpy as np, refaz, cena, bpy
from mathutils import Vector
from geo57 import *; import mat57 as M57
from refaz import smin,smax,cap,ell,rbox,hx,malha as _malha
OUT='/home/claude/tx/out/'; SP=60.; q_=os.environ; lin=cena.lin
def livres(f):
    R={}
    for n,c in zip(f.__code__.co_freevars,f.__closure__ or ()):
        try: R[n]=c.cell_contents
        except ValueError: pass
    return R
def congela(f,vistos=None):
    """copia a função com as variáveis de fora como estão AGORA (no refaz.faz() mudam a cada volta dos ciclos)"""
    import types; vistos={} if vistos is None else vistos
    if id_(f) in vistos: return vistos[id_(f)]
    cels=[types.CellType() for _ in(f.__closure__ or ())]; g=types.FunctionType(f.__code__,f.__globals__,f.__name__,f.__defaults__,tuple(cels)); vistos[id_(f)]=g
    for a,b in zip(cels,f.__closure__ or ()):
        try: v=b.cell_contents
        except ValueError: continue
        a.cell_contents=congela(v,vistos) if isinstance(v,types.FunctionType) else v
    return g
id_=id
# ---------------------------------------------------------------- dobras de tecido (deslocamento do SDF)
def crista(x): return (1-np.abs(np.sin(x)))**1.6
def dobra_torso(q,amp=.010,yb=.5,sem=0.):
    x,y,z=q[...,0],q[...,1],q[...,2]; fr=np.sign(z+1e-6); w=.35*np.sin(x*11+y*7+sem)+.3*np.sin(y*15-x*9+z*8+sem*2)
    d=0
    for s in(-1,1):   # das axilas para o meio
        dx,dy=(x-s*.25),(y-.90); r=np.hypot(dx,dy); a=np.arctan2(dy,-s*dx); d=d+crista(a*6.5+w+s*.4+fr*.5)*ss(.03,.09,r)*ss(.30,.12,r)*ss(-1.5,-1.0,a)*ss(.4,.0,a)
        dx,dy=(x-s*.24),(y-yb-.02); r=np.hypot(dx,dy); a=np.arctan2(dy,-s*dx); d=d+.8*crista(a*5.5+w*1.2+fr)*ss(.02,.08,r)*ss(.24,.08,r)*ss(-.1,.2,a)*ss(1.5,1.1,a)
    d=d+.55*crista(y*38+3.0*np.sin(x*6+fr)+w*1.5)*ss(yb+.13,yb+.05,y)*ss(yb,yb+.03,y)*(.4+.6*np.sin(x*9+sem)**2)
    return amp*d
def dobra_calca(q,s_,amp=.011):
    x,y,z=q[...,0],q[...,1],q[...,2]; th=np.arctan2(z,(x-s_*.114)*s_); w=.5*np.sin(th*2+y*20)+.4*np.sin(th*3-y*33)
    return amp*(crista(y*46+w*1.6+np.cos(th)*1.2)*ss(.24,.16,y)*ss(.05,.09,y)*(.55+.45*np.sin(th*1.0+y*25))+.7*crista(y*40+w*2+1.2*np.sin(th))*ss(.25,.29,y)*ss(.38,.33,y)*ss(.2,-.6,np.sin(th))+.7*crista(np.arctan2(y-.47,x*s_+.01)*7+w)*ss(.36,.41,y)*ss(.52,.47,y)*ss(.0,.07,z))
def dobra_manga(p,q,amp,longa):
    x,y,z=q[...,0],q[...,1],q[...,2]; th=np.arctan2(z,x); w=.6*np.sin(th*2+1)+.4*np.sin(th*3+y*20)
    if longa: return amp*(crista(y*52+w*1.5)*ss(-.10,-.15,y)*ss(-.25,-.20,y)*(.5+.5*np.cos(th*1.0+.5))+.9*crista(y*60+w*1.8+1)*ss(-.24,-.28,y)*ss(-.335,-.30,y))
    return amp*crista(th*3.2+y*14+w)*ss(-.19,-.13,y)*ss(.0,-.06,y)*.9
class Persona:
    """junta as malhas novas; cada uma com o material (tipo) que leva textura"""
    def __init__(s,id): s.id=id; s.L=[]; s.S={}; s.nova=[]
    def sdf(s,nome,f,lo,hi,vox,corf,tipo):
        refaz.SAI=[]; _malha(nome,f,lo,hi,vox,corf,'tecido'); 
        if refaz.SAI: m=refaz.SAI[0]; s.L.append(dict(nome=nome,v=m['v'],t=m['t'],c=m['c'],tipo=tipo,uv=None)); return m
    def geo(s,nome,M,tipo,liso=True):
        if M.n: V,F,C,U=M.dados(); s.L.append(dict(nome=nome,v=V,t=F,c=C,tipo=tipo,uv=U,liso=liso))
def intercepta(id,regra):
    """corre o refaz.faz() mas devolve as funções (SDF) de cada peça, para as refazer com mais detalhe"""
    FN={}; seq=[]
    def esp(nome,f,lo,hi,vox,corf,mat,tris=None): seq.append(dict(nome=nome,f=congela(f),lo=np.array(lo,float),hi=np.array(hi,float),vox=vox,corf=congela(corf),mat=mat)); return _malha(nome,f,lo,hi,max(vox,.016),corf,mat,tris) if not regra(nome) else _malha(nome,f,lo,hi,max(vox,.02),corf,mat,tris)
    refaz.malha=esp
    try: refaz.faz(id)
    finally: refaz.malha=_malha
    d=pickle.load(open(f'/home/claude/chars/{id}.pkl','rb')); return seq,d
# ---------------------------------------------------------------- texturas por tipo
def tipo_mat(o,tipo):
    m=o.data.materials[0]; k=f'{tipo}|{m.name}'; e=bpy.data.materials.get(k[:60])
    if e: o.data.materials[0]=e; return
    m=m.copy(); m.name=k[:60]; o.data.materials[0]=m; S=SP; T,*a=tipo.split(':')
    if T=='malha': M57.pano(m,'cotton_jersey',.085,S,.9,.30,4.,.28,.65)
    elif T=='branca': M57.pano(m,'cotton_jersey',.085,S,.35,.10,1.2,.10,.30,q=.03); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Subsurface Weight'].default_value=.12; b.inputs['Subsurface Scale'].default_value=.02
    elif T=='canelado': canelado(m,S)
    elif T=='felpa': M57.pano(m,'jogging_melange',.075,S,.9,.40,2.2,.45,.65)
    elif T=='ganga': ganga(m,S)
    elif T=='calca': M57.pano(m,'poly_wool_herringbone',.09,S,.8,.35,1.3,.15,.6)
    elif T=='couro': (M57.couro(m,S,'leather_red_03',.075,.6,.30,f=.6,rug=(.20,.40)),m.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].__setattr__('default_value',.22))
    elif T=='couroc': M57.couro(m,S,'brown_leather',.06,.7,.40,f=.9,rug=(.35,.65))
    elif T=='camurca': M57.pano(m,'scuba_suede',.085,S,.8,.32,1.8,.3,.6)
    elif T=='borracha': M57.plastico(m,S,.62,.5,.10)
    elif T=='pele': pele(m,S)
    elif T=='cabelo0': M57.plastico(m,S,.7,.3)
    elif T=='rapado': rapado(m,S)
    elif T=='cabelo': cabelo(m,S)
    elif T=='olho': olho(m)
    elif T=='metal': M57.escovado(m,S,.24,.6,nu=(3,3,3),rel=.1)
    elif T=='ferro': M57.ferrugem(m,S,.05,float(a[0]) if a else .5)
    elif T=='linha': M57.pano(m,'cotton_jersey',.3,S,.5,.1,1.,.1,.2)
    elif T=='pelo': M57.pano(m,'curly_teddy_natural',.16,S,.7,.5,1.6,.5,.7)
    elif T=='tufo': tufo(m,S)
    elif T=='sujo': M57.pano(m,'dirty_carpet',.05,S,1.,1.1,.75,.4,.8)
    elif T=='pedra': M57.rocha(m,S,esc=.035,lava=float(a[0]) if a else 0.,cor=a[1] if len(a)>1 else None,f=2.,rel=1.5,cel=.085,larg=.075,emi=5.,pcor=.55)
    elif T=='pedra2': M57.rocha(m,S,'rock_boulder_dry',.03,f=2.2,rel=1.3)
    elif T=='lava': M57.lavaviva(m,S,.16,1.5,'8a1000','ff3c00','ffc020')
    elif T=='escama': escama(m,S,a[0] if a else 'g')
    elif T=='brilho': b=m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(1,1,1,1); b.inputs['Emission Strength'].default_value=.9
    elif T in('dentes','lingua'): b=m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.22; b.inputs['Coat Weight'].default_value=.5; b.inputs['Subsurface Weight'].default_value=.1; b.inputs['Subsurface Scale'].default_value=.02
    elif T=='cabelom': massa_mat(m,S)
    elif T=='liso': M57.plastico(m,S,.30,.05,.02)
    elif T=='gota': b=m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.05; b.inputs['Coat Weight'].default_value=1; b.inputs['Emission Color'].default_value=(.1,.35,.8,1); b.inputs['Emission Strength'].default_value=.35
    elif T=='lava2': M57.lavaviva(m,S,.07,1.6,'ff3000','ff6a00','ffd040')
    elif T=='pedra3': pedra3(m,S)
    elif T=='osso': osso2(m,S)
    elif T=='veludo': M57.veludo(m,S,.06)
    elif T=='kimono': M57.pano(m,'poly_wool_herringbone',.10,S,.5,.18,.45,.2,.2,q=.04)
    elif T=='bone': M57.pano(m,'denim_fabric_03',.10,S,.7,.3,.8,.2,.5)
    elif T=='latex': latex(m,S)
    elif T=='barriga': escama(m,S,'b')
    elif T=='chifre': chifre(m,S)
    elif T=='obsid': M57.plastico(m,S,.16,.5,.25)
    elif T=='plast': M57.plastico(m,S,.36,.25)
    elif T=='lente': M57.plastico(m,S,.1,.03)
    elif T=='luz': b=m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Strength'].default_value=max(1.4,b.inputs['Emission Strength'].default_value); b.inputs['Emission Color'].default_value=b.inputs['Base Color'].default_value if not b.inputs['Base Color'].is_linked else (1,1,1,1); b.inputs['Base Color'].is_linked and m.node_tree.links.new(b.inputs['Base Color'].links[0].from_socket,b.inputs['Emission Color'])
    elif T=='canelado0': M57.pano(m,'cotton_jersey',.05,S,.8,.45,1.6,.25,.65)
    elif T=='cetim': cetim(m,S)
    elif T=='nylon': M57.pano(m,'cotton_jersey',.03,S,.35,.12,1.,.05,.35,rugb=.42)
    elif T=='macacao': M57.pano(m,'scuba_suede',.05,S,.7,.35,1.4,.12,.55,rugb=.62)
    elif T=='trico': trico(m,S)
    elif T=='trapo': M57.pano(m,'dirty_carpet',.07,S,.9,.7,.9,.2,.7)
    elif T=='latex2': M57.plastico(m,S,.34,.12,.05)
    elif T=='madeira': M57.madeira(m,S)
    elif T=='esmalte': esmalte(m,S)
    elif T in('pao','crosta','carne','choco','queijo','molho','guard'): comida(m,S,T)
    elif T=='pena': pena(m,S)
    elif T in('gelo','cristal'): gelo(m,S,T)
    elif T=='lantejoula': lantejoula(m,S)
def cetim(m,S): M57.pano(m,'cotton_jersey',.02,S,.25,.08,1.,.35,.4,rugb=.34); m.node_tree.nodes['Principled BSDF'].inputs['Anisotropic'].default_value=.4
def osso2(m,S):
    s=M57.N(m,S); r=s.ruido(.18,4); f=s.voro(.20,feat='DISTANCE_TO_EDGE'); on=s.passo(s.ruido(.09,3),.52,.62); l=s.mt('MULTIPLY',s.passo(f,.022,.004),on); c=s.mix(s.passo(r,.4,.75,0.,.55),s.mix(.20,s.cor,s.rgb((1,.97,.88,1))),s.mix(1.,s.cor,s.rgb((.78,.62,.42,1)),'MULTIPLY')); c=s.mix(l,c,s.hexa('5a4226')); a=s.passo(s.ao(6),.3,.95); c=s.mix(s.mt('MULTIPLY',s.mt('SUBTRACT',1.,a),.75),c,s.hexa('4a3018')); s.rel(s.mt('SUBTRACT',1.,l),.7,.4); s.rel(s.ruido(.7,4),.25,.3); s.fim(c,.55,0.)
def trico(m,S):
    s=M57.N(m,S); x=s.n('SeparateXYZ'); s.l(s.n('TexCoord').outputs['Object'],x.inputs[0]); X,Y,Z=x.outputs; a=s.mt('SUBTRACT',s.mt('MULTIPLY',X,2.),0.); w=s.mt('ABSOLUTE',s.mt('SINE',s.mt('MULTIPLY',X,150.))); v=s.mt('ABSOLUTE',s.mt('SINE',s.mt('ADD',s.mt('MULTIPLY',Z,210.),s.mt('MULTIPLY',w,1.6)))); h=s.mt('MULTIPLY',s.passo(w,.05,.6),s.passo(v,.05,.7)); c=s.mix(h,s.mix(1.,s.cor,s.rgb((.45,.42,.45,1)),'MULTIPLY'),s.cor); s.rel(h,.9,.5); s.b.inputs['Sheen Weight'].default_value=.35; s.fim(c,.9,0.)
def esmalte(m,S):
    s=M57.N(m,S); e=s.aresta(.8); ri=s.passo(s.ruido(.30,5),.52,.62); g=s.mt('MULTIPLY',s.passo(e,.25,.6),ri); a=s.passo(s.ao(4),.3,.95); c=s.varia(s.cor,.10,.06,.06); c=s.mix(g,c,s.hexa('9aa3b2')); c=s.mix(s.mt('MULTIPLY',s.mt('SUBTRACT',1.,a),.65),c,s.hexa('12141a')); s.rel(s.ruido(1.4,3),.08,.10); s.b.inputs['Coat Weight'].default_value=.45; s.b.inputs['Coat Roughness'].default_value=.12; s.fim(c,.34,s.mt('MULTIPLY',g,.8))
def comida(m,S,T):
    s=M57.N(m,S); a=s.passo(s.ao(4),.3,.95); b=s.b
    if T=='pao': r=s.ruido(.16,5); po=s.voro(.9); c=s.mix(s.passo(r,.38,.68),s.mix(.25,s.cor,s.rgb((1,.86,.55,1))),s.mix(1.,s.cor,s.rgb((.62,.40,.22,1)),'MULTIPLY')); c=s.mix(s.passo(po,.16,.05),c,s.mix(1.,c,s.rgb((.5,.32,.18,1)),'MULTIPLY')); s.rel(po,.55,.45); s.rel(s.ruido(.5,5),.45,.5); ru=.72
    elif T=='crosta': v=s.voro(.55); c=s.mix(s.passo(v,.15,.55),s.mix(.08,s.cor,s.rgb((1,.80,.42,1))),s.mix(1.,s.cor,s.rgb((.72,.52,.34,1)),'MULTIPLY')); c=s.mix(s.passo(s.ruido(.10,4),.5,.72,0.,.5),c,s.mix(1.,s.cor,s.rgb((.50,.28,.12,1)),'MULTIPLY')); s.rel(s.mt('SUBTRACT',1.,v),.9,1.0); s.rel(s.ruido(.25,5),.4,.4); b.inputs['Coat Weight'].default_value=.18; ru=.55
    elif T=='carne': r=s.ruido(.14,5,nu=(1,1,2.5)); c=s.mix(s.passo(r,.38,.66),s.cor,s.mix(1.,s.cor,s.rgb((.42,.28,.24,1)),'MULTIPLY')); s.rel(s.voro(.5),.5,.6); b.inputs['Coat Weight'].default_value=.35; b.inputs['Coat Roughness'].default_value=.25; ru=.48
    elif T=='choco': c=s.varia(s.cor,.12,.10,.05); s.rel(s.ruido(.30,3),.25,.4); b.inputs['Coat Weight'].default_value=.55; b.inputs['Coat Roughness'].default_value=.18; ru=.38
    elif T=='queijo': c=s.varia(s.cor,.10,.08,.08); s.rel(s.ruido(.35,3),.25,.4); b.inputs['Subsurface Weight'].default_value=.3; b.inputs['Subsurface Scale'].default_value=.04; b.inputs['Coat Weight'].default_value=.35; ru=.36
    elif T=='molho': c=s.varia(s.cor,.08,.10,.10); s.rel(s.ruido(.5,3),.15,.3); b.inputs['Coat Weight'].default_value=1.; b.inputs['Coat Roughness'].default_value=.05; b.inputs['Subsurface Weight'].default_value=.15; b.inputs['Subsurface Scale'].default_value=.03; ru=.18
    else: v=s.voro(1.1); c=s.cor; s.rel(v,.5,.3); s.rel(s.ruido(.35,4),.4,.5); ru=.92
    c=s.mix(s.mt('MULTIPLY',s.mt('SUBTRACT',1.,a),.55),c,s.mix(1.,s.cor,s.rgb((.30,.16,.10,1)),'MULTIPLY')); s.fim(c,ru,0.)
def pena(m,S):
    s=M57.N(m,S); v=s.voro(.55,'Distance',nu=(1.,1.,.55),al=.6); q=s.bw(s.voro(.55,'Color',nu=(1.,1.,.55),al=.6)); f=s.ruido(.8,3,nu=(3.,3.,.35)); c=s.mix(s.passo(v,.25,.6),s.mix(.12,s.cor,s.rgb((1,1,1,1))),s.mix(1.,s.cor,s.rgb((.42,.36,.34,1)),'MULTIPLY')); c=s.mix(s.mt('MULTIPLY',s.passo(q,.3,.7),.3),c,s.mix(1.,c,s.rgb((.62,.55,.5,1)),'MULTIPLY')); s.rel(s.mt('SUBTRACT',1.,v),.8,.8); s.rel(f,.5,.25); s.b.inputs['Sheen Weight'].default_value=.3; s.fim(c,.75,0.)
def gelo(m,S,T):
    if T=='cristal':
        s=M57.N(m,S); v=s.voro(.115); q=s.bw(s.voro(.115,'Color')); q2=s.passo(q,.3,.75); c=s.mix(q2,s.rgb((.42,.52,.95,1)),s.rgb((.98,.97,1.,1))); c=s.mix(s.passo(s.aresta(1.2),.2,.8),c,s.rgb((1,1,1,1))); s.rel(s.mt('SUBTRACT',1.,v),1.,3.4); b=s.b; b.inputs['Coat Weight'].default_value=1.; b.inputs['Coat Roughness'].default_value=.02; s.fim(c,.07,.35); return
    s=M57.N(m,S); cr=s.passo(s.voro(.16,feat='DISTANCE_TO_EDGE'),.03,.0); n=s.ruido(.22,5); c=s.mix(s.passo(n,.35,.7),s.cor,s.mix(.55,s.cor,s.rgb((1,1,1,1)))); c=s.mix(s.mt('MULTIPLY',cr,.55),c,s.rgb((1,1,1,1))); e=s.aresta(1.2); c=s.mix(s.mt('MULTIPLY',e,.7),c,s.rgb((1,1,1,1))); b=s.b; b.inputs['Coat Weight'].default_value=1.; b.inputs['Coat Roughness'].default_value=.04; b.inputs['Subsurface Weight'].default_value=.35; b.inputs['Subsurface Radius'].default_value=(.02,.04,.07); b.inputs['Subsurface Scale'].default_value=1.; s.rel(s.ruido(.4,4),.18,.3); s.fim(s.mix(.35,c,s.rgb((.72,.80,1.,1))) if T=='cristal' else c,.08 if T=='cristal' else .24,.25 if T=='cristal' else 0.)
def lantejoula(m,S):
    s=M57.N(m,S); v=s.voro(.55,'Distance',al=.12); q=s.bw(s.voro(.55,'Color',al=.12)); c=s.mix(s.passo(v,.42,.50),s.mix(s.mt('MULTIPLY',q,.6),s.cor,s.rgb((1,1,.8,1))),s.mix(1.,s.cor,s.rgb((.25,.15,.1,1)),'MULTIPLY')); s.rel(s.mt('MULTIPLY',v,q),.9,.8); s.fim(c,.2,.9)
def ganga(m,S):
    s=M57.N(m,S); esc=.085; d=s.bw(s.tex('denim_fabric_03_d.png',esc)); c=s.varia(s.det(s.cor,'denim_fabric_03',esc,1.5),.06,.16,.16); lav=s.passo(s.ruido(.045,3),.42,.68); e=s.aresta(.9); g=s.mt('MULTIPLY',e,s.passo(s.ruido(.5,4),.3,.6)); c=s.mix(s.mt('MULTIPLY',lav,.38),c,s.mix(.55,s.cor,s.rgb((1,1,1,1)))); c=s.mix(s.mt('MULTIPLY',g,.7),c,s.hexa('e6eefa')); a=s.passo(s.ao(4),.35,.95); c=s.mix(s.mt('MULTIPLY',s.mt('SUBTRACT',1.,a),.75),c,s.mix(1.,s.cor,s.rgb((.16,.18,.30,1)),'MULTIPLY')); s.rel(s.tex('denim_fabric_03_h.png',esc),.9,.28); s.b.inputs['Sheen Weight'].default_value=.12; s.b.inputs['Specular IOR Level'].default_value=.25; s.fim(c,.88,0.)
def canelado(m,S):
    s=M57.N(m,S); uv=s.n('UVMap'); x=s.n('SeparateXYZ'); s.l(uv.outputs[0],x.inputs[0]); r=s.passo(s.mt('SINE',s.mt('MULTIPLY',x.outputs[0],6.2832)),-.6,.6); c=s.mix(r,s.mix(1.,s.cor,s.rgb((.45,.45,.5,1)),'MULTIPLY'),s.cor); s.rel(r,.9,.35); s.rel(s.tex('cotton_jersey_h.png',.12),.6,.2); s.b.inputs['Sheen Weight'].default_value=.2; s.fim(c,.88,0.)
def pele(m,S):
    s=M57.N(m,S); x=s.n('SeparateXYZ'); s.l(s.P if 0 else s.n('TexCoord').outputs['Object'],x.inputs[0]); X,Y,Z=x.outputs   # objeto: y (Blender) = frente
    d=lambda px,py,pz,r:s.passo(s.mt('SQRT',s.mt('ADD',s.mt('ADD',s.mt('POWER',s.mt('SUBTRACT',s.mt('ABSOLUTE',X),px),2.),s.mt('POWER',s.mt('SUBTRACT',Y,py),2.)),s.mt('POWER',s.mt('SUBTRACT',Z,pz),2.))),r,.0)
    ver=s.mt('MAXIMUM',s.mt('MULTIPLY',d(.21,.27,1.25,.13),.55),s.mt('MULTIPLY',d(.36,-.01,1.33,.09),.5)); ver=s.mt('MAXIMUM',ver,s.mt('MULTIPLY',d(0.,.34,1.33,.07),.30)); c=s.varia(s.cor,.08,.06,.08); q=s.mix(1.,c,s.rgb((1.0,.50,.42,1)),'MULTIPLY');  po=s.voro(4.2); s.rel(po,.10,.10); s.rel(s.ruido(1.1,4),.10,.18); pin=s.voro(.42,'Distance'); c=s.mix(s.mt('MULTIPLY',s.passo(pin,.12,.04),.12),c,s.mix(1.,c,s.rgb((.55,.35,.28,1)),'MULTIPLY')); a=s.passo(s.ao(4),.3,.95); c=s.mix(s.mt('MULTIPLY',s.mt('SUBTRACT',1.,a),.55),c,s.mix(1.,c,s.rgb((.62,.30,.24,1)),'MULTIPLY'))
    s.b.inputs['Subsurface Weight'].default_value=.22; s.b.inputs['Subsurface Radius'].default_value=(.035,.012,.006); s.b.inputs['Subsurface Scale'].default_value=1; s.b.inputs['Coat Weight'].default_value=.10; s.b.inputs['Coat Roughness'].default_value=.35; s.fim(c,s.passo(s.ruido(.5,3),.3,.7,.44,.60),0.)
def cabelo(m,S):
    """fio a fio: ruído esticado ao longo da madeixa (UV), raiz escura, ponta clara, brilho em faixa"""
    s=M57.N(m,S); uv=s.n('UVMap'); mp=s.n('Mapping'); s.l(uv.outputs[0],mp.inputs[0]); mp.inputs[3].default_value=(150,1.6,1); n=s.n('TexNoise'); s.l(mp.outputs[0],n.inputs['Vector']); n.inputs['Scale'].default_value=1; n.inputs['Detail'].default_value=4; f=s.passo(n.outputs[0],.32,.68); c=s.mix(f,s.mix(1.,s.cor,s.rgb((.42,.40,.42,1)),'MULTIPLY'),s.mix(.10,s.cor,s.rgb((1,1,1,1)))); a=s.passo(s.ao(3.2),.25,.95); c=s.mix(s.mt('MULTIPLY',s.mt('SUBTRACT',1.,a),.7),c,s.mix(1.,s.cor,s.rgb((.14,.11,.12,1)),'MULTIPLY')); s.rel(n.outputs[0],.55,.22); s.b.inputs['Anisotropic'].default_value=.5; s.b.inputs['Specular IOR Level'].default_value=.35; s.l(s.mix(.5,s.cor,s.rgb((1,1,1,1))),s.b.inputs['Specular Tint']); s.b.inputs['Sheen Weight'].default_value=.0; s.b.inputs['Coat Weight'].default_value=.0; s.fim(c,s.passo(f,0.,1.,.42,.30),0.)
def tufo(m,S):
    s=M57.N(m,S); a=s.passo(s.ao(2.5),.2,.9); c=s.varia(s.cor,.10,.10); c=s.mix(s.mt('MULTIPLY',s.mt('SUBTRACT',1.,a),.55),c,s.mix(1.,s.cor,s.rgb((.35,.28,.25,1)),'MULTIPLY')); s.b.inputs['Sheen Weight'].default_value=.35; s.b.inputs['Sheen Roughness'].default_value=.5; s.b.inputs['Specular IOR Level'].default_value=.15; s.b.inputs['Subsurface Weight'].default_value=.15; s.b.inputs['Subsurface Scale'].default_value=.03; s.fim(c,.9,0.)
def massa_mat(m,S):
    """a massa por baixo das madeixas: fios verticais, da mesma cor"""
    s=M57.N(m,S); r=s.ruido(1.,4,nu=(2.6,2.6,.12),rug=.6); c=s.mix(s.passo(r,.32,.68),s.mix(1.,s.cor,s.rgb((.55,.52,.52,1)),'MULTIPLY'),s.cor); s.rel(r,.6,.35); s.b.inputs['Specular IOR Level'].default_value=.3; s.fim(c,.5,0.)
def pedra3(m,S):
    """pedra de desenho animado: cor lisa com manchas suaves, poros e um risco claro nos cantos"""
    s=M57.N(m,S); c=s.varia(s.cor,.07,.16,.10); e=s.aresta(1.3); c=s.mix(s.mt('MULTIPLY',e,.45),c,s.mix(.45,s.cor,s.rgb((1.,.75,.55,1)))); a=s.passo(s.ao(6),.25,.95); c=s.mix(s.mt('MULTIPLY',s.mt('SUBTRACT',1.,a),.6),c,s.rgb((.05,.012,.010,1))); s.rel(s.tex('rock_boulder_dry_h.png',.03),.35,1.0); s.rel(s.ruido(.6,4),.25,.35); s.b.inputs['Coat Weight'].default_value=0; s.fim(c,.72,0.)
def rapado(m,S):
    s=M57.N(m,S); p=s.voro(2.2); k=s.passo(p,.5,.2); c=s.mix(k,s.cor,s.mix(1.,s.cor,s.rgb((.30,.28,.28,1)),'MULTIPLY')); s.rel(p,.3,.10); s.fim(c,.75,0.)
def latex(m,S):
    s=M57.N(m,S); cr=s.voro(.075,feat='DISTANCE_TO_EDGE'); on=s.passo(s.ruido(.05,3),.46,.58); l=s.mt('MULTIPLY',s.passo(cr,.030,.006),on); su=s.passo(s.ruido(.09,5),.42,.68); c=s.varia(s.cor,.07,.12,.15); c=s.mix(s.mt('MULTIPLY',su,.5),c,s.mix(1.,s.cor,s.hexa('8a7050'),'MULTIPLY')); c=s.mix(l,c,s.hexa('140c0a')); a=s.passo(s.ao(5),.3,.95); c=s.mix(s.mt('MULTIPLY',s.mt('SUBTRACT',1.,a),.8),c,s.hexa('1c120c')); s.rel(s.mt('SUBTRACT',1.,l),1.,.7); s.rel(s.voro(2.6),.25,.12); s.b.inputs['Subsurface Weight'].default_value=.05; s.b.inputs['Subsurface Scale'].default_value=.03; s.fim(c,s.passo(su,0.,1.,.38,.62),0.)
def chifre(m,S):
    s=M57.N(m,S); r=s.ruido(.9,4,nu=(1.,1.,.25)); c=s.mix(s.passo(r,.35,.65),s.mix(1.,s.cor,s.rgb((.55,.42,.32,1)),'MULTIPLY'),s.mix(.15,s.cor,s.rgb((1,1,1,1)))); s.rel(r,.6,.5); s.b.inputs['Coat Weight'].default_value=.3; s.fim(c,.42,0.)
def olho(m): b=m.node_tree.nodes['Principled BSDF']; b.inputs['Coat Weight'].default_value=1; b.inputs['Coat Roughness'].default_value=.02; b.inputs['Roughness'].default_value=.25
def escama(m,S,modo):
    """escamas redondas: cada célula é uma bolinha achatada (Voronoi F1), mais clara no meio e escura na junta"""
    e={'g':.30,'p':.42}.get(modo,.5); s=M57.N(m,S)
    if modo=='b':   # barriga: pele lisa com poros e brilho húmido
        r=s.ruido(.25,4); c=s.varia(s.cor,.05,.14); a=s.passo(s.ao(4),.35,.95); c=s.mix(s.mt('MULTIPLY',s.mt('SUBTRACT',1.,a),.6),c,s.mix(1.,s.cor,s.rgb((.25,.4,.6,1)),'MULTIPLY')); s.rel(s.voro(1.6),.35,.22); s.b.inputs['Coat Weight'].default_value=.15; s.fim(c,s.passo(r,.3,.7,.36,.52),0.); return
    v=s.voro(e,'Distance',al=.55); col=s.bw(s.voro(e,'Color',al=.55)); c=s.mix(s.passo(v,.34,.62),s.mix(s.passo(v,.30,.0),s.cor,s.mix(.20,s.cor,s.rgb((1,1,1,1)))),s.mix(1.,s.cor,s.rgb((.30,.32,.45,1)),'MULTIPLY')); c=s.mix(s.mt('MULTIPLY',s.passo(col,.35,.7),.28),c,s.mix(1.,c,s.rgb((.5,.6,.75,1)),'MULTIPLY')); c=s.varia(c,.03,.18); z=s.mt('SQRT',s.mt('MAXIMUM',s.mt('SUBTRACT',.45,s.mt('MULTIPLY',v,v)),0.)); s.rel(z,.85,1.1); s.rel(s.ruido(2.,3),.15,.12); s.b.inputs['Coat Weight'].default_value=.12; s.fim(c,s.passo(col,0.,1.,.40,.56),0.)
# ---------------------------------------------------------------- objeto Blender
def poe(p,pai):
    m0=cena.material('B_'+p['tipo'].split(':')[0],.5,0); o=cena.objeto(p['nome'],p['v'],p['t'],p['c'],m0,pai,p.get('liso',True))
    if p.get('uv') is not None:
        uv=o.data.uv_layers.new(name='UVMap'); L=np.zeros(len(o.data.loops),int); o.data.loops.foreach_get('vertex_index',L); uv.data.foreach_set('uv',p['uv'][L].astype('f4').ravel())
    return o
REG=[(r'Brilho',None),(r'Olho|Iris|Pupila','olho'),(r'Sobrancelha|Bigode|Cavanhaque|Mosca|Barba|Pestana','cabelo0'),(r'Dente|Boca|Sorriso|Labio','lente'),(r'Cabeca|Orelha|Pescoco|Nariz','pele'),(r'Elo|Fio|Pendente|Anel|Brinco|Cruz|Tacha|Fecho|Relogio|Corrente|Fivela','metal'),(r'Lente','lente'),(r'Aro|Haste|Ponte','plast')]
def tipo_peca(p,extra=()):
    for rx,t in list(extra)+REG:
        if re.search(rx,p['n']): return t
    return 'metal' if refaz.DEF.get(p['m'],{}).get('metal',0)>.4 else 'pele' if 'pele' in p['m'] else 'malha'
import trajes57, todos57, rosto58 as rosto57
def alvo(t,c):
    """tecido branco: relevo mais leve, senão as sombras do fio deixam-no cinzento"""
    c=np.asarray(c); return 'branca' if t in('malha','felpa','calca','kimono') and c.min()>.74 and np.ptp(c)<.13 else t
def macio(o,junta=False,ang=.75):
    """curvas lisas e cantos vivos (sem facetas nos cilindros)"""
    me=o.data
    if junta:
        import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0006); bm.to_mesh(me); bm.free()
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.set_sharp_from_angle(angle=ang)
def faz(id):
    seq,d=intercepta(id,lambda n:False); P=Persona(id); extra=trajes57.T[id](P,seq,d) or {}
    extra['sup']=np.concatenate([l['v'] for l in P.L if l['nome'] in extra.get('sup',('Camisola',))] or [np.zeros((1,3))]); EA,EN=(bpy.data.objects.new(n,None) for n in'AN'); [cena.sc.collection.objects.link(e) for e in(EA,EN)]; cena.PAN=[p['pan'] for p in d['todas'] if 'pan' in p]; cena.FR=[p for p in d['orig'] if p['f']!='Quad' and p['g'].startswith('Tronco') and p['s'][0]*p['s'][1]>.004]
    if id==15:
        for p in d['orig']:
            if re.match('Aro|Ponte',p['n']): p['T']=p['T']+np.array([0,0,.022])
    velho=ANT[id]; sup=next((m['v'] for m in velho['malhas'] if m['nome']=='Tronco'),None)
    # "antes" = o que está mesmo no jogo (as mesmas regras do exporta.py)
    import re as _r; PE,MA=refaz.PEsap,refaz.MAO; todas=velho['todas']; O={p['i']:p for p in velho['orig']}; mal=velho['malhas']; PNOVA={12,19}; PERN=('Calca','Anca','Perna_','Sola','Sapato','Atacador'); pode=None
    if id in ORIG: mal=[]; pode=lambda p:False
    elif id in(11,50,51,12,19): mal=[m for m in mal if m['nome'].startswith('Cabelo') or m['nome'] in('Sola','Sapato','Atacador','Mao') or(id in PNOVA and m['nome'].startswith(PERN))]; pode=lambda p:p['g']=='Cabeca' or PE.match(p['n']) or(MA.match(p['n']) and id!=19) or(id in PNOVA and(_r.match('Perna|Canela',p['g']) or p['n']=='Anca'))
    elif id in(30,32,79): mal=[m for m in mal if not m['nome'].startswith('Cabelo')]; pode=lambda p:p['g']!='Cabeca'
    elif id in(3,4,46): mal=[m for m in mal if m['nome'].startswith('Cabelo')]; pode=lambda p:p['g']=='Cabeca'
    if pode: velho=dict(velho,malhas=mal,orig=[O.get(p['i']) if pode(p) else p for p in todas if not pode(p) or p['i'] in O]); sup=None if id in ORIG|{11,50,51,12,19} else sup
    for m in velho['malhas']: cena.objeto(m['nome'],m['v'],m['t'],m['c'],cena.material('N_'+m['mat'],**cena.MATS[m['mat']]),EA,tris=m['tris'])
    cena.pecas(EA,velho['orig'],sup)
    for l in P.L: tipo_mat(poe(l,EN),alvo(l['tipo'],np.median(l['c'],0)))
    tira=extra.get('tira'); fica=[p for p in extra.get('pecas',d['orig']) if not(tira and re.search(tira,p['n']))]; antes=set(EN.children); 
    for p in fica:
        ja=set(EN.children); cena.pecas(EN,[p],extra['sup']); [macio(o) for o in set(EN.children)-ja]; 
        for o in set(EN.children)-ja:
            if p['f']!='Quad': t=alvo(tipo_peca(p,extra.get('reg',())),refaz.cor(p['m'])); t and tipo_mat(o,t)
            if 0: t=tipo_peca(p,extra.get('reg',())); t and tipo_mat(o,t)
    if id in range(92,98):
        import deuses56; LT=dict(c='plast',m='metal',e='luz',h='cabelom',t='malha',p='pele',k='couro')
        for g_,md in deuses56.pecas(id,d['malhas']):
            for mat,(vv,nn,uv) in md.S.items():
                vv,uv=np.concatenate(vv),np.concatenate(uv); lt=deuses56.LETRA[mat[0]]
                for E in((EA,) if id==96 and g_=='Cabeca' and mat[0]=='h' else(EA,EN)): o=cena.objeto('D'+g_+mat,vv,np.arange(len(vv)).reshape(-1,3),deuses56.cores(mat,uv),cena.material('N_'+lt,**cena.MATS[lt]),E); E is EN and(macio(o,True,1.3 if mat[0]=='h' else .75),tipo_mat(o,LT[mat[0]]))
    if id in(2,6,52):
        import exporta
        for g_,md in(exporta.oculos() if id==52 else exporta.armadura(id)):
            for mat,(vv,nn,_) in md.S.items():
                vv=np.concatenate(vv); lt='luz' if mat[0]=='e' else 'metal' if mat[0]=='m' else 'liso'
                for E in(EA,EN): o=cena.objeto('K'+g_+mat,vv,np.arange(len(vv)).reshape(-1,3),np.tile(refaz.hx(mat[2:]),(len(vv),1)),cena.material('N_'+lt,**cena.MATS[lt]),E); E is EN and(macio(o,True),tipo_mat(o,dict(luz='luz',metal='metal',liso='esmalte' if id!=52 else 'plast')[lt]))
    if id in MAGRO: emagrece(EN,*MAGRO[id])
    return EA,EN
ORIG={2,6,21,66,67}
MAGRO={12:(.84,.86),52:(.86,.88)}
def emagrece(E,kx,kz):
    """corpo mais estreito do pescoço para baixo, cintura mais fina do que os ombros; a cabeça fica igual"""
    for o in E.children:
        n=len(o.data.vertices); v=np.zeros(n*3,'f4'); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3); W=np.array(o.matrix_basis); w=v@W[:3,:3].T+W[:3,3]; h=w[:,2]; t=ss(1.06,.98,h); cin=1-.07*np.exp(-((h-.62)/.13)**2); w[:,0]*=1+(kx*cin-1)*t; w[:,1]*=1+(kz-1)*t; o.data.vertices.foreach_set('co',((w-W[:3,3])@np.linalg.inv(W[:3,:3]).T).astype('f4').ravel()); o.data.update()
def area_reset():
    sc=cena.sc; mc=bpy.data.materials['chao'].node_tree.nodes['Principled BSDF']; mc.inputs['Base Color'].default_value=(*lin(hx('#39456e')),1)
ALTAS={4,48,21,22,23,24,26,42,40,43,44,45,49,50,58,60,61,63,66,67,68,71,72,73,74,84,88,94,95,97,2,8,9}
VIS=dict(f=(-26,(0,0,.90),4.45,60),t=(152,(0,0,.90),4.45,60),p=(-20,(0,0,1.12),2.75,62),c=(150,(0,0,1.12),2.75,62),r=(-16,(0,0,1.40),2.05,62))
def tira_fotos(id,EA,EN,vis):
    sc=cena.sc; co=sc.camera; sc.cycles.samples=int(q_.get('SPP','40')); esc=float(q_.get('ESC','1')); sc.render.resolution_x=int(760*esc); sc.render.resolution_y=int(1040*esc); sc.render.image_settings.file_format='PNG'; sc.view_settings.view_transform='Khronos PBR Neutral'; sc.cycles.max_bounces=5
    for fase,E,O in(('antes',EA,EN),('depois',EN,EA)):
        if fase in q_.get('SO','antesdepois'):
            for o in E.children: o.hide_render=False
            for o in O.children: o.hide_render=True
            for v in vis:
                a,al,dd,le=VIS[v]; le,al=((62,(0,0,.98)) if id in ALTAS else (74,(0,0,.90))) if v=='f' and 'PERTO' in q_ else (le,al); co.data.lens=le; l=Vector((0,dd,al[2]+.12)); co.location=l; co.rotation_euler=(Vector(al)-l).to_track_quat('-Z','Y').to_euler(); E.rotation_euler=(0,0,math.radians(a)); sc.render.filepath=OUT+f'p{id}_{fase}_{v}.png'; bpy.ops.render.render(write_still=True)
def expressoes(id,EA,EN,lista):
    """troca só o rosto e fotografa: p<id>_ex_<nome>.png"""
    sc=cena.sc
    for o in list(EN.children):
        if o.name.split('.')[0] in rosto57.NOMES: bpy.data.objects.remove(o)
    for n in lista:
        P=Persona(id); rosto57.junta(P,rosto57.rosto(n,**trajes57.CARA[id])); os_=[]
        for l in P.L: o=poe(l,EN); tipo_mat(o,l['tipo']); os_.append(o)
        VV=dict(VIS); q_['SO']='depois'; tira_fotos(id,EA,EN,'r'); os.replace(OUT+f'p{id}_depois_r.png',OUT+f'p{id}_ex_{n}.png'); [bpy.data.objects.remove(o) for o in os_]
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True); area_reset(); ANT={}
    for id in IDS:
        refaz.faz(id); ANT[id]=pickle.load(open(f'/home/claude/chars/{id}.pkl','rb')); EA,EN=faz(id); vis=q_.get('VIS','ftp'); vis and tira_fotos(id,EA,EN,vis)
        if 'EX' in q_ and id in trajes57.CARA: expressoes(id,EA,EN,q_['EX'].split(',') if len(q_['EX'])>1 else list(rosto57.EX))
        print('PERSONA',id,flush=True)
        for E in(EA,EN): [bpy.data.objects.remove(o) for o in list(E.children)]; bpy.data.objects.remove(E)

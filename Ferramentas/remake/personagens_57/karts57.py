"""python3 karts57.py <kart>... -> /home/claude/tx/out/kart_<k>_{antes,depois}_{f,t}.jpg   (PROPOSTA: não mexe no jogo)"""
import sys,os; A=sys.argv[1:]; sys.argv=['x']; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../lendas_57']
import cena; from cena import *; from mat57 import *
OUT='/home/claude/tx/out/'; os.makedirs(OUT,exist_ok=True); cena.OUT='/tmp/k_'; q=os.environ
def texturas(k):
    for m in list(bpy.data.materials):
        if not m.use_nodes or not m.users: continue
        n=m.name; S=1.
        if n=='corpo':
            if k=='diligencia': madeira(m,S,.012,(0,0,90),.55,.55,.5)
            elif k=='nave': escovado(m,S,.30,.45,'2a2e38',(.5,9,9),.10)
            elif k in('coroa','vulcao'): tinta(m,S,.5,.9,metal=.55,primario='8a90a0',sujid=.8)
            else: tinta(m,S,dict(jdm=.6,colegio=.5,trono=.35).get(k,.45),.9,sujid=1.3 if k=='jdm' else .9,grafico='7a0d1c' if k=='jdm' else '')
        elif n=='det':
            if k in('trono','coroa','diligencia'): escovado(m,S,.22,.75,'3a2408',(3,3,3),.22)
            else: tinta(m,S,.45,.6)
        elif k=='diligencia' and n in('branco','louca'): osso(m,S)
        elif k=='trono' and n=='branco': pano(m,'curly_teddy_natural',.05,S,1.,2.6,2.2,.6)
        elif n=='preto_brilho' and k in('jdm','colegio','coroa','nave'): carbono(m,S)
        elif n in('escuro','branco','vermelho','azul','rosa','preto_brilho','turquesa','laranja','alface'):
            if k=='diligencia' and n=='escuro': madeira(m,S,.012,(0,0,90),.3,.5)
            else: tinta(m,S,.35,.25,riscos=.7)
        elif n=='carbono' and k in('diligencia','trono'): ferrugem(m,S,.02,.25,.5) if k=='diligencia' else plastico(m,S,.45,.4)
        elif n=='carbono': carbono(m,S)
        elif n=='pneu': borracha(m,S,.5,[tuple(RF[:3]),tuple(RT[:3])])
        elif n in('preto','fenda'): plastico(m,S,.6,.35)
        elif n in('cromo','jante','aco','metal','travao','cobre'): escovado(m,S,{'cromo':.12,'jante':.24}.get(n,.34),{'cromo':.35}.get(n,.6),nu=(6,6,.6) if n!='travao' else (3,3,3),rel=.05 if n=='cromo' else .12)
        elif n=='ouro': escovado(m,S,.2,.7,'3a2408',(3,3,3),.2)
        elif n=='banco': pano(m,'scuba_suede',.05,S,.8,.5,1.4,.2,q=.1)
        elif n in('couro','cabedal'): couro(m,S,'brown_leather' if n=='cabedal' else 'fabric_leather_02',.028 if n=='cabedal' else .035,.8,.6)
        elif n.startswith('madeira'): madeira(m,S,.016,(0,0,90),.3)
        elif n=='tortilha': madeira(m,S,.02,(0,90,0),.6)
        elif n=='veludo': veludo(m,S)
        elif n=='basalto': tinta(m,S,.5,.6,metal=.4)
        elif n=='pelo': pano(m,'curly_teddy_natural',.04,S,1.,2.4,2.2,.6)
        elif n in('palha','corda'): palha(m,S)
sc=bpy.context.scene; ESC=float(q.get('ESC','1'))
PERTO=dict(jdm=((30,34,22),(.80,.62,.36),150),colegio=((22,10,30),(.80,.55,.52),165),diligencia=((22,60,24),(.75,.80,.42),165),trono=((16,20,40),(.70,.80,.40),190),vulcao=((22,50,26),(.75,.75,.50),165))
def vistas(k,fase):
    c=sc.camera; pts=[o.matrix_world@V(v) for o in s.pecas for v in o.bound_box]; lo=V([min(p[i] for p in pts) for i in range(3)]); hi=V([max(p[i] for p in pts) for i in range(3)]); cen=(lo+hi)/2; tam=max((hi-lo).length,250); sc.cycles.samples=int(q.get('SPP','24')); sc.render.resolution_x=int(1200*ESC); sc.render.resolution_y=int(800*ESC)
    for n,d in(('f',(.72,.92,.40)),('t',(-.80,-.86,.46)),('p',None)):
        if d is None: a,d,z=PERTO.get(k,PERTO['jdm']); d=V(d).normalized(); c.location=V(a)+d*z; c.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
        else: d=V(d).normalized(); c.location=cen-V((0,0,4))+d*tam*1.74; c.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); bpy.context.view_layer.update(); co,_=c.camera_fit_coords(bpy.context.evaluated_depsgraph_get(),[t for p in pts for t in p]); c.location=co+(co-cen).normalized()*tam*.10
        sc.render.filepath=OUT+f'kart_{k}_{fase}_{n}.jpg'; bpy.ops.render.render(write_still=True)
for k in A:
    s=fazer(k); t=dict(zip(('corpo','det','escuro','jante','neon'),KG.PINTURAS.get(k,KG.PINTURAS['itm']))); t.update(TINTA[k]); r0=cena.bpy.ops.render.render
    sc=bpy.context.scene; estudio(k,t,True); 'SODEP' in q or vistas(k,'antes'); texturas(k); vistas(k,'depois'); print('KART',k,flush=True)

"""23/12: enche os mapas de destruição de destroços (não só prédios). Por cima do JSON, marca "de":1. python3 destroi56.py [mapas]"""
from mapa56 import *
RUA=['de_carro0','de_carro1','de_carro2','de_carrinha','de_camiao','de_autocarro']; PEQ=['de_entulho2','de_laje','de_poste','de_semaforo','de_placa','de_bidao','de_vedacao','de_viga','de_casa']; GR=['de_entulho0','de_entulho1','de_muro0','de_muro1','de_tronco']
CFG=dict(MechaEspectro=(RUA,34,PEQ,70,GR,70,14,('dm_ruina','me_','g_nave')),Batalha=(['de_carro0','de_carrinha','de_camiao','de_carro2'],14,PEQ,40,GR,46,12,('dm_ruina','dm_forte','es_')),RioLava=(['de_carro0','de_carro1','de_carro2','de_carrinha'],16,['de_entulho2','de_laje','de_placa','de_bidao','de_viga','de_casa'],40,['de_entulho0','de_entulho1','de_muro0','de_tronco'],50,16,None),
 Autodestruicao=([],0,['de_entulho2','de_viga','de_bidao','de_vedacao'],46,['de_entulho0','de_entulho1','de_muro1'],36,14,None),Mecha=([],0,['de_viga','de_bidao'],10,[],0,0,None))
def faz(n):
    carros,nc,peq,np_,gr,ng,nf,perto=CFG[n]; c=C.abrir('ITM_'+n,set(),77,lambda o:not o.get('de')); O=c.m.objs; r=c.r; n0=len(O); R=[]
    for o in O:
        if o['t'].startswith('g_kr:'):
            try: q=c.cantos(o['t'][5:],o['p'][0],o['p'][2],o['r'],o['s'][0],-.1)
            except FileNotFoundError: continue
            if perto and o['t'][5:].startswith(perto): R.append((o['p'][0],o['p'][2]))
        elif o['t'] in('moeda','caixa','chevron','g_luz','mar','malha','arco'): continue
        else: x,z=o['p'][0],o['p'][2]; q=[(x-1.5,z-1.5),(x+1.5,z-1.5),(x+1.5,z+1.5),(x-1.5,z+1.5)]
        c.oc.append((((q[0][0]+q[2][0])/2,(q[0][1]+q[2][1])/2),math.dist(q[0],q[2])/2,q))
    K=cKDTree(R) if perto and R else None; P=c.P; lim=P.N if c.fim<=0 else c.fim; cont={}
    def esp(ns,q,a,b,folga,e=(.9,1.15),col=1,vira=0,onde=0):
        f=0
        for _ in range(q*30):
            if f>=q or not ns: break
            i=r.randrange(lim); ld=r.choice((-1,1)); x,z=c.lado(i,ld*(P.W[i]+a+(b-a)*r.random()**1.4)); d,k=P.arvore.query((x,z))
            if d<P.W[k]+a or P.flags[k]&3 or(K is not None and onde==0 and K.query((x,z))[0]>26) or (onde==1 and K.query((x,z))[0]<30): continue
            y=c.y(x,z)
            if abs(y-P.P[k,1])>10 or max(abs(c.y(x+2,z)-y),abs(c.y(x,z+2)-y))/2>.5: continue
            t=r.choice(ns)
            if cont.get(t,0)>max(3,q*1.9/len(ns)): continue
            ry=math.degrees(math.atan2(P.P[k,0]-x,P.P[k,2]-z))+r.uniform(-25,25) if vira==1 else P.yaw[k]+r.choice((0,180))+r.uniform(-14,14) if vira==2 else r.uniform(0,360)
            if vira==2: ry+=90
            if c.por(t,x,z,ry,round(r.uniform(*e),3),col,folga=folga,dy=-.06): f+=1; cont[t]=cont.get(t,0)+1; ult.append((x,y,z,t))
    ult=[]; esp(gr,ng,2.2,30,1.4); esp(carros,nc,3.,20,1.6,(1.,1.08)); esp(peq,np_,1.4,15,.9)
    if n=='Batalha':   # 24/12: o lado do Dino era relva vazia: acampamento, estacas, torres e crateras
        esp(['ba_estacas','dm_barricada'],22,1.8,5,.9,vira=2,onde=1); esp(['ba_tenda','ba_torre'],14,5,24,1.6,vira=1,onde=1); esp(['ba_carroca','ba_fogueira','dm_catapulta','dm_escudo'],20,3,18,1.4,vira=1,onde=1)
        esp(['dm_ovo','dm_osso','de_tronco','dm_estandarte'],18,2,16,1.,vira=1,onde=1); esp(['ba_cratera'],26,1.5,26,1.2,(.7,1.25),0,onde=1); esp(['dm_feto','av_arbusto','dm_rocha'],70,1.2,20,.8,(.6,1.1),0,onde=1)
    if n in('Batalha','MechaEspectro','RioLava','Autodestruicao'): esp(['ba_cratera'],16,1.6,22,1.2,(.7,1.2),0)
    fg=[u for u in ult if u[3].startswith(('de_carr','de_cam','de_auto','de_bid','de_entulho1'))]; r.shuffle(fg)
    for x,y,z,t in fg[:nf]: h=r.uniform(1.6,3.); c.m.add('g_fogo',(x+r.uniform(-.4,.4),y+.25,z+r.uniform(-.4,.4)),r.uniform(0,360),(round(h*.62,2),round(h,2),round(h*.62,2)),33524266)
    for o in O[n0:]: o['de']=1
    print(sum(cont.values()),cont); c.gravar()
if __name__=='__main__': [faz(x) for x in (sys.argv[1:] or CFG)]

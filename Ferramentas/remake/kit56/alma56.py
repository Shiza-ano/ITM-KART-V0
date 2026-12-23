"""23/12: ALMA 5.6 nos mapas normais — árvores com folhas, tufos, arbustos e flores na relva, e mais gente (no Colégio quase toda de amarelo).
Corre POR CIMA do JSON e marca o que põe ("al":1), por isso pode repetir-se. python3 alma56.py [mapas]"""
from mapa56 import *
RED={'g_kr:gt_escola0':'gt_col0','g_kr:gt_escola1':'gt_col1','g_kr:gt_pe0':'gt_col0','g_kr:gt_pe1':'gt_col1','g_kr:gt_pe2':'gt_col2','g_kr:gt_chao0':'gt_col3','g_kr:gt_chao1':'gt_col3'}
CFG=dict( # camada de relva, tufos, arbustos, flores, árvores, espécies, grupos de gente, tipos
 Colgaia=(0,420,46,40,26,['av_rua0','av_rua2','av_rua1'],58,['gt_col0','gt_col1','gt_col2']), Monaco=(0,300,50,60,16,['av_rua3','av_rua1'],52,['gt_pe0','gt_pe1','gt_pe2']), Porto=(0,340,50,40,34,['av_rua0','av_rua1','av_rua2'],46,['gt_pe0','gt_pe1','gt_pe2']),
 PortoAB=(0,520,70,50,60,['av_rua1','av_rua0'],50,['gt_pe0','gt_pe1']), CavesGaia=(0,320,44,36,34,['av_rua2','av_rua0'],30,['gt_pe0','gt_pe1']), Liberdade=(0,200,30,40,0,[],40,['gt_pe0','gt_pe1','gt_pe2']), Paulista=(0,160,40,26,18,['av_rua0','av_rua3'],40,['gt_pe0','gt_pe1','gt_pe2']),
 Favela=(0,260,40,20,18,['av_rua0','av_rua2'],24,['gt_pe0','gt_pe1']), RioAB=(0,300,40,20,20,['av_rua0'],30,['gt_pe0','gt_pe1']), Descida=(0,620,60,70,0,[],16,['gt_pe0','gt_pe1']), Minhocao=(3,160,30,20,20,['av_rua0','av_rua3'],40,['gt_pe0','gt_pe1','gt_pe2']), Arena=(3,0,0,0,0,[],40,['gt_pe0','gt_pe1','gt_pe2']))
CFG['25Marco']=(-1,0,0,0,0,[],80,['gt_pe0','gt_pe1','gt_pe2'])
def faz(n):
    cam,nt,na,nf,nr,esp,ng,gt=CFG[n]; nome='ITM_'+n; c=C.abrir(nome,set(),101,lambda o:not o.get('al')); O=c.m.objs; r=c.r; n0=len(O)
    T=c.d['terreno']; b=np.frombuffer(open(MAPAS+nome+'_camadas.bytes','rb').read(),'u1').reshape(T['res'],T['res'],4)
    def camada(x,z,l): i=int((x-T['x0'])/T['tam']*(T['res']-1)); k=int((z-T['z0'])/T['tam']*(T['res']-1)); return 0<=i<T['res'] and 0<=k<T['res'] and b[k,i,l]>170
    verde=lambda x,z:camada(x,z,cam)
    trocas=0
    for o in O:
        if n=='Colgaia':
            if o['t'] in RED: o['t']='g_kr:'+RED[o['t']]; trocas+=1
        if o['t'] in('g_kr:cg_arvore','g_kr:cg_arvore_l'):
            d,i=c.P.arvore.query((o['p'][0],o['p'][2])); o['t']='g_kr:'+r.choice(['av_rua0','av_rua0','av_rua2','av_rua1'])+('_l' if d>c.P.W[i]+26 else ''); s=o['s'][0]; o['s'][0]=round(min(1.25,s*.95),3); trocas+=1
    for o in O:   # o que já lá está ocupa espaço
        if o['t'].startswith('g_kr:'):
            try: q=c.cantos(o['t'][5:],o['p'][0],o['p'][2],o['r'],o['s'][0],-.1)
            except FileNotFoundError: continue
        elif o['t'] in('moeda','caixa','chevron','g_luz','mar','mar_verde','malha','arco','dirigivel'): continue
        else:
            sx,sz=(o['s'][0],o['s'][2]) if o['t'] in('campo','pavilhao','pista_vermelha','edificio','parede','portal') else (2.2,2.2); a=math.radians(o['r']); co,si=math.cos(a),math.sin(a); q=[(o['p'][0]+u*co+v*si,o['p'][2]-u*si+v*co) for u,v in((-sx/2,-sz/2),(sx/2,-sz/2),(sx/2,sz/2),(-sx/2,sz/2))]
        c.oc.append((((q[0][0]+q[2][0])/2,(q[0][1]+q[2][1])/2),math.dist(q[0],q[2])/2,q))
    P=c.P; lim=P.N if c.fim<=0 else c.fim; cont={}
    if n=='PortoAB' or n=='Porto' or n=='CavesGaia' or n=='Monaco': c.agua=.2
    def espalha(ns,q,dmin,dmax,teste,e=(.85,1.2),col=0,folga=.8,ocupa=True,tent=16,vira=False,dy=0,incl=.55):
        f=0
        for _ in range(q*tent):
            if f>=q: break
            i=r.randrange(lim); ld=r.choice((-1,1)); u=r.random()**1.5; x,z=c.lado(i,ld*(P.W[i]+dmin+(dmax-dmin)*u)); d,k=P.arvore.query((x,z))
            if d<P.W[k]+dmin or P.flags[k]&3 or not teste(x,z): continue
            y=c.y(x,z)
            if abs(y-P.P[k,1])>9 or max(abs(c.y(x+1.5,z)-y),abs(c.y(x,z+1.5)-y))/1.5>incl: continue
            ry=P.yaw[k]+(-90 if ld>0 else 90)+r.uniform(-25,25) if vira else r.uniform(0,360)
            if c.por(r.choice(ns),x,z,ry,round(r.uniform(*e),3),col,folga=folga,ocupa=ocupa,dy=dy): f+=1; cont[ns[0]]=cont.get(ns[0],0)+1
    if nr: espalha(esp,nr,5.5,34,verde,(.85,1.2),0,2.4)
    espalha(gt,ng,2.0,13,(lambda x,z:True) ,(.95,1.08),0,1.2,vira=True,incl=.2)
    if cam>=0:
        espalha(['av_arbusto','av_arbusto','av_sebe'],na,2.6,26,verde,(.7,1.15)); espalha(['av_flores'],nf,1.8,16,verde,(.6,1.0)); espalha(['av_tufo'],nt,1.4,20,verde,(.7,1.35),0,.5,tent=9)
    for o in O[n0:]: o['al']=1
    print(trocas,'trocas',cont); c.gravar()
if __name__=='__main__': [faz(x) for x in (sys.argv[1:] or CFG)]

"""22/12 (noite): troca as árvores feitas de bolas e discos pelas novas (av_*) e a bandeira de blocos pela verdadeira. python3 verde56.py"""
from mapa56 import *; from k56 import Mod
def bandeira():
    m=Mod(3); m.cil('m_c8ccd2',(0,-.4,0),.06,6.2,8); m.esf('m_d8b050',(0,5.85,0),.12,10,6); f=lambda u,v:(.06+2.7*u,3.9+1.85*v-.10*u*u,.16*math.sin(u*7.5)*u)
    for sg in(1,-1):
        for i in range(9):
            P=lambda a,b:np.array(f(a,b)); u0,u1=i/9,(i+1)/9; q=[P(u0,0),P(u1,0),P(u1,1),P(u0,1)]; n=np.cross(q[1]-q[0],q[3]-q[0]); n/=np.linalg.norm(n); n*=sg; uv=[(u0,0),(u1,0),(u1,1),(u0,1)] if sg<0 else [(1-u0,0),(1-u1,0),(1-u1,1),(1-u0,1)]
            q=[p+n*.004 for p in q]; o=(0,1,2,0,2,3) if sg>0 else (0,2,1,0,3,2); m.tri('t_br_bandeira',np.array([[q[k] for k in o[:3]],[q[k] for k in o[3:]]]),np.array([[n]*3]*2),np.array([[uv[k] for k in o[:3]],[uv[k] for k in o[3:]]]))
    print('br_bandeira',m.gravar('br_bandeira'))
IPE=0x4a3426; FIG=0x5a4a3a; EMB=0xd8d4c8; BAN=0x6f8a3a
def rio(nome='ITM_RioAB'):
    c=C.abrir(nome,set(),31,lambda o:True); O=c.m.objs; r=c.r; fora=set(); novos=[]; n=dict()
    por=lambda t,p,e:(novos.append((t,p,e)),n.__setitem__(t[:-1] if t[-1].isdigit() else t,n.get(t[:-1] if t[-1].isdigit() else t,0)+1))
    CORES={0xffcf1f,0xc04fd0,0x3fa83a,0x2f8a2f,0x7a2a3a,0x6a5848,0x1f5a24,0x2a6a2a,0x18481e,0x2f7a2a,0xb8c8b8,0x3a8a3a,0xe8203a,IPE,FIG,EMB,BAN}
    if nome=='ITM_RioAB':
        copas=[(o['p'],o['c']&0xffffff) for o in O if o.get('mt') and o['t']=='g_esf']; A=cKDTree([(p[0],p[2]) for p,_ in copas]) if copas else None
        for k,o in enumerate(O):
            if not o.get('mt') or not o['t'].startswith('g_') or (o['c']&0xffffff) not in CORES or o['t'].split(':')[0] not in('g_cil','g_esf','g_pir','g_cone') : continue
            fora.add(k); q=o['c']&0xffffff; p=[o['p'][0],c.y(o['p'][0],o['p'][2])-.15,o['p'][2]]
            if o['t']!='g_cil': continue
            if q==IPE: cor=copas[A.query((p[0],p[2]))[1]][1]; por(('av_ipe_am' if cor==0xffcf1f else 'av_ipe_rx')+str(r.randrange(3)),p,r.uniform(.75,1.1))
            elif q==FIG and o['s'][0]>1: por('av_velha_verde',p,r.uniform(.95,1.35))
            elif q==EMB: por(r.choice(['av_ipe_br0','av_velha_dourada']),p,r.uniform(.7,.95))
            elif q==BAN: O.append(dict(t='palmeira',p=p,r=r.uniform(0,360),s=[.8,.62,.8],c=0,mt=1))
    # as árvores verdes todas iguais: 1 em cada 3 passa a ipê ou árvore velha
    for k,o in enumerate(O):
        if o['t']=='arvore' and r.random()<.36: fora.add(k); por(r.choice(['av_ipe_am0','av_ipe_am1','av_ipe_rx1','av_velha_verde','av_velha_verde','av_ipe_br0']),o['p'],r.uniform(.6,.95))
        if o['t']=='g_caixa' and (o['c']&0xffffff)==0x009c3b and o['s'][2]<.08 and o['s'][0]>1.3:   # bandeira do Brasil
            e=o['s'][0]/1.9; yw=math.radians(o['r']); x,z=o['p'][0]-math.cos(yw)*e,o['p'][2]+math.sin(yw)*e; fora.add(k); novos.append(('br_bandeira',[x,o['p'][1]-3.2*e,z],.72*e*1.15,o['r'])); n['bandeira']=n.get('bandeira',0)+1
            for j,w in enumerate(O):
                if j!=k and w['t'].startswith('g_') and abs(w['p'][0]-o['p'][0])<1.6*e and abs(w['p'][2]-o['p'][2])<1.6*e and abs(w['p'][1]-o['p'][1])<4*e and (w['c']&0xffffff) in(0xffdf00,0x002776,0xd0d0d0) and w['s'][0]<2.2*e: fora.add(j)
    c.m.objs=[o for k,o in enumerate(O) if k not in fora]
    for q in novos: t,p,e=q[:3]; d,i=c.P.arvore.query((p[0],p[2])); (c.kr(t,*p,q[3] if len(q)>3 else r.uniform(0,360),e,0) if t=='br_bandeira' or d>c.P.W[i]+1.6 else None)
    print(nome,n,'peças a menos',len(O)-len(c.m.objs)); c.gravar()
def troca(nome,ts,prob,e=(.7,1.),mais=0,dm=(3,26)):
    c=C.abrir(nome,set(),33,lambda o:True); r=c.r; f=[];n=0
    for o in c.m.objs:
        if o['t']=='arvore' and r.random()<prob: d,i=c.P.arvore.query((o['p'][0],o['p'][2])); f.append((r.choice(ts),o['p'])) if d>c.P.W[i]+2 else None
        else: n+=1
    c.m.objs=[o for o in c.m.objs if o['t']!='arvore' or not any(o['p'] is q[1] for q in f)]
    for t,p in f: c.kr(t,p[0],p[1]-.1,p[2],r.uniform(0,360),r.uniform(*e),0)
    k=0
    if mais:
        for o in c.m.objs:   # ocupa o que já lá está
            if o['t'].startswith('g_kr:') and os.path.exists(KR+'kr_'+o['t'][5:]+'.bytes'): q=c.cantos(o['t'][5:],o['p'][0],o['p'][2],o['r'],o['s'][0],-.15); c.oc.append((((q[0][0]+q[2][0])/2,(q[0][1]+q[2][1])/2),math.dist(q[0],q[2])/2,q))
        k=c.enche(ts,mais,*dm,e,0,folga=1.0)
    print(nome,'trocadas',len(f),'novas',k); c.gravar()
if __name__=='__main__':
    bandeira(); rio('ITM_RioAB'); rio('ITM_Favela'); IP=['av_ipe_am0','av_ipe_am1','av_ipe_rx0','av_ipe_rx2','av_velha_verde']; OUT=['av_velha_outono','av_velha_dourada','av_velha_verde','av_velha_outono']
    troca('ITM_Paulista',IP,.5,(.55,.8)); troca('ITM_Arena',IP,.6,(.7,1.)); troca('ITM_Minhocao',IP,.6,(.6,.9)); troca('ITM_PortoAB',OUT,.4,(.6,.9)); troca('ITM_Liberdade',['av_cerejeira0','av_cerejeira1','av_cerejeira2'],1,(.55,.85),46)

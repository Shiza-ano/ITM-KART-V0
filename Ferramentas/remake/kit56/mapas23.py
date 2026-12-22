"""Mapas refeitos com o feedback da noite de 22/12. python3 mapas23.py colgaia,monaco,..."""
from mapa56 import *
import subprocess
PT=['pt_casa%d'%i for i in range(10)]; VILA=['g_vila1','g_vila2','g_vila3']; SP=['sp_predio%d'%i for i in range(8)]
def zona(c,x0,z0,x1,z1): c.oc.append((((x0+x1)/2,(z0+z1)/2),math.hypot(x1-x0,z1-z0)/2,[(x0,z0),(x1,z0),(x1,z1),(x0,z1)]))
def gente(c,ns,n,area,e=1.0,y=None,folga=1.0):
    k=0
    for _ in range(n*12):
        if k>=n: break
        x,z=c.r.uniform(area[0],area[2]),c.r.uniform(area[1],area[3]); k+=bool(c.por(c.r.choice(ns),x,z,c.r.uniform(0,360),e,0,folga=folga,y=y,assenta=False))
    return k
def tira_malhas(c,*pre): c.m.objs=[o for o in c.m.objs if not o['t'].startswith(pre)]
def colgaia():
    velho=json.loads(subprocess.check_output(['git','show','8e7d8d7f4:Assets/ITM_Jogo/Editor/Mapas/ITM_Colgaia.json'],cwd=AQ+'/../../..'))['objs']
    c=C.abrir('ITM_Colgaia',JOGO|{'candeeiro','campo','pavilhao','pista_vermelha','cesto','placa_itm','pintura_chao'},3,lambda o:o['t'].startswith('painel') and o['t'][7:] not in('placa_internato','placa_setor_a','cartaz_escola')); P=c.P; F=lambda n,x,y,z,ry=0,e=1,col=0:c.kr(n,x,y,z,ry,e,col,True)
    def lote(n,x,z,ry=0,e=1,col=1):
        ok=c.por(n,x,z,ry,e,col,folga=1.4); print('NAO COUBE',n,x,z) if not ok else 0; return ok
    # ---- corredor do Setor D: o edifício inteiro passa por cima da pista
    ks=list(range(85,135,4)); 
    for k in ks: p=P.P[k]; F('cg_tunel',p[0],p[1],p[2],float(P.yaw[k]))
    for k,s in((82,-1),(137,1)): p=P.P[k]; F('cg_portal',p[0],p[1],p[2],float(P.yaw[k]))
    zona(c,-78,-72,26,-49)
    for n_,k in enumerate(range(85,135,2)):
        for s in(-1,1):
            q=P.ponto(k,s*(P.W[k]+2.02)); 
            if not any(o['t'].startswith('painel') and math.hypot(o['p'][0]-q[0],o['p'][2]-q[2])<2.9 for o in c.m.objs): F('cg_cacifos',q[0],q[1],q[2],float(P.yaw[k])-90*s) 
        if n_%5==2: c.luz(k,0,4.2,20,1.9,'fff0d8')
    # ---- pátio em U (ExpoColgaia): ala nascente do corredor + corpo central com a escadaria + alas
    F('cg_corpo',-52,0,-19,90,1,1); zona(c,-62,-32,-36,-7); lote('cg_ala',-56,-38.5,90,.9) if False else 0
    # ala ao lado do corpo central (poente), virada para o pátio
    
    
    # tendas em fila dupla e alunos
    for x in range(-24,26,5): lote('cg_tenda',x,-42.5,0)
    for x in range(-24,30,5): lote('cg_tenda',x,2.5,180)
    lote('cg_canteiro',30,-20); lote('gt_plateia',-22,-19,-90); lote('gt_plateia',-14,-19,-90)
    c.por('av_velha_verde',30,-20,0,.45,0,folga=1,ocupa=False,forca=True)
    for o in c.m.objs:
        if o['t'] in('cesto','pintura_chao'): x,z=o['p'][0],o['p'][2]; zona(c,x-1.5,z-1.5,x+1.5,z+1.5) if o['t']=='cesto' else 0
    gente(c,['gt_escola0','gt_escola1','gt_pe0','gt_escola0'],26,(-32,-37,38,-2))
    # ---- capela, adro da rua com árvores, muro e portão
    lote('cg_capela',77,-54,-90); lote('cg_ala',74,-18,-90); lote('cg_rua166',-54.5,-88.2,180,.95); lote('cg_rua',-30.4,-88.2,180,.95); lote('cg_rua',-6.3,-88.2,180,.95); lote('cg_rua',17.8,-88.2,180,.95); lote('cg_mural',37,-95,180); lote('cg_mural',49.2,-95,180); [lote('cg_gradim',x,-99.2,0) for x in range(-62,54,8)]
    # ---- Setor A por trás da galeria do 1.º andar, e colunata por baixo
    for x in(-27,-1,25): lote('cg_ala',x,33.5,180,.96)
    # ---- campo: bancada, balizas, vedação, público
    ca=next(o for o in c.m.objs if o['t']=='campo'); cx,cz=ca['p'][0],ca['p'][2]; 
    lote('cg_bancada',cx-10,cz-32.5,0) ; lote('cg_bancada',cx+12,cz-32.5,0)
    zona(c,cx-50,cz-27,cx+50,cz+27)
    F('cg_baliza',cx-46.5,.06,cz,-90,1); F('cg_baliza',cx+46.5,.06,cz,90,1)
    for x in range(-48,49,6):
        for z in(-28.5,28.5): lote('cg_grade',cx+x,cz+z,0) if abs(z)>0 and z>0 else 0
    # ---- pavilhão e atletismo reservados, ginásio, piscina
    for o in c.m.objs:
        if o['t'] in('pavilhao','pista_vermelha'): x,z=o['p'][0],o['p'][2]; a,b=o['s'][0]/2+1,o['s'][2]/2+1; zona(c,x-a,z-b,x+a,z+b)
    lote('cg_piscina',131,-46,90); lote('cg_ginasio',-127,62,90,1.1); lote('cg_ginasio',140,-2,-90,1); lote('cg_tras',150,82,-90,1); lote('cg_tras',-124,-34,90); lote('cg_tras',-124,-3,90); lote('cg_estatua',86,-76); [c.por('cg_barreira',160,z,-90,1,1) for z in range(-90,60,8)]
    # ---- rua: casas de Gaia só do lado de fora do colégio
    velhas=[o for o in velho if o['t']=='casa_porto']
    x=-186
    while x<186:
        n=c.r.choice(PT); lo,hi=tam(n); w=hi[0]-lo[0]; c.por(n,x+w/2,-124-hi[2],0,1,1,folga=1.5); x+=w+.05
    for i in range(P.N):   # muro só junto à rua
        if i%4==0 and P.P[i,2]<-95:
            for l in(1,-1):
                x,z=c.lado(i,l*(P.W[i]+3.0)); 
                if z>-103 and not(-104<x<54): c.por('cg_muro',x,z,P.yaw[i]+(-90 if l>0 else 90),1,1,folga=1.6)
    c.enche(['cg_paragem'],3,1.2,4,area=(-150,-125,150,-116))
    # vizinhança por fora do campus
    c.enche(PT+VILA,130,26,130,alinha=True,area=(-230,-230,250,250),incl=.7) if False else 0
    n=0
    for _ in range(7000):
        if n>=190: break
        x,z=c.r.uniform(-225,230),c.r.uniform(-215,240)
        if -150<x<170 and -118<z<146: continue
        if c.por(c.r.choice(PT+VILA),x,z,math.degrees(math.atan2(10-x,10-z))//15*15,1,1,folga=5): n+=1
    # jardins: árvores a sério, bancos, alunos sentados na relva
    c.enche(['av_velha_verde','av_velha_verde','av_velha_dourada'],16,4,22,(.5,.7),1,area=(-108,-98,150,146)); c.enche(['g_oliveira'],10,3,18,(.8,1),0,area=(-108,-98,150,146))
    for _ in range(26): i=c.r.randrange(P.N); x,z=c.lado(i,c.r.choice((-1,1))*(P.W[i]+c.r.uniform(3.2,8))); c.por(c.r.choice(['gt_chao0','gt_chao1','gt_escola1']),x,z,P.yaw[i]+c.r.choice((90,-90)),1,0,folga=1.6)
    c.m.objs+=[o for o in velho if o['t'] in('arvore','carro','banco') and livre(c,o,2) and (o['t']!='carro' or o['p'][2]<-95)]
    c.m.objs=[o for o in c.m.objs if not(o['t']=='arvore' and o['p'][1]<-1)]
    c.gravar()
def livre(c,o,r):
    x,z=o['p'][0],o['p'][2]; q=[(x-r,z-r),(x+r,z-r),(x+r,z+r),(x-r,z+r)]; return not any((x-a[0])**2+(z-a[1])**2<(R_+r*1.5)**2 and sat(q,k) for a,R_,k in c.oc)
if __name__=='__main__':
    for n in sys.argv[1].split(','): globals()[n]()

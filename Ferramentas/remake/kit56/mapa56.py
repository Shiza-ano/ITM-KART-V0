"""Ajudas para montar mapas com o KIT 5.6: traçados à mão, ruas de casas, espalhar sem invadir a pista nem sobrepor."""
import sys,os,math,json,random,struct,numpy as np
AQ=os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0,os.path.join(AQ,p)) for p in('..','../..','../../estilo_novo','.')]
from mapas_base import *; import mapas_base as MB
from scipy.spatial import cKDTree
KR=os.path.join(AQ,'../../../Assets/ITM_Jogo/Resources/ITM_Teste/'); MAPAS=os.path.join(AQ,'../../../Assets/ITM_Jogo/Editor/Mapas/')
_T={}
def tam(n):
    if n not in _T:
        b=open(KR+'kr_'+n+'.bytes','rb').read(); nv=struct.unpack('<i',b[4:8])[0]; a=np.frombuffer(b,dtype=[('f','<f4',8),('c','u1',4)],count=nv,offset=12)['f'][:,:3]; _T[n]=(a.min(0),a.max(0))
    return _T[n]
def poli(pts,raio=18,passo=7):
    """polígono fechado (x,z[,y,w]) -> pontos com retas e cantos em arco"""
    P=[(p+(0,)*(3-len(p)) if len(p)<3 else p) for p in pts]; P=[(p[0],p[1],p[2] if len(p)>2 else 0,p[3] if len(p)>3 else 7.0,p[4] if len(p)>4 else raio) for p in P]; n=len(P); out=[]; seg=[]
    for i in range(n):
        a,b,c=(np.array(P[(i+k)%n][:2],float) for k in(-1,0,1)); u=(a-b);v=(c-b); lu,lv=np.linalg.norm(u),np.linalg.norm(v); u/=lu;v/=lv; ang=math.acos(np.clip(u@v,-1,1)); r=P[i][4]; t=min(r/math.tan(ang/2),.47*min(lu,lv)); r=t*math.tan(ang/2)
        p0,p1=b+u*t,b+v*t; bis=(u+v)/ (np.linalg.norm(u+v)+1e-9); ce=b+bis*r/math.sin(ang/2) if ang<3.1 else b; seg.append((p0,p1,ce,r,P[i],ang))
    for i in range(n):
        p0,p1,ce,r,Q,ang=seg[i]
        if ang<3.1:
            a0=math.atan2(*(p0-ce)[::-1]);a1=math.atan2(*(p1-ce)[::-1]); d=(a1-a0+math.pi)%(2*math.pi)-math.pi; k=max(2,int(abs(d)*r/passo)); out+=[(ce[0]+r*math.cos(a0+d*j/k),Q[2],ce[1]+r*math.sin(a0+d*j/k),Q[3]) for j in range(k+1)]
        q0=seg[(i+1)%n][0]; L=np.linalg.norm(q0-p1); k=int(L/passo); N=seg[(i+1)%n][4]
        out+=[(*(lambda q:(q[0],Q[2]+(N[2]-Q[2])*(lambda t:t*t*(3-2*t))(j/k),q[1],Q[3]+(N[3]-Q[3])*j/k))(p1+(q0-p1)*j/k),) for j in range(1,k)]
    return out
class PistaJ(Pista):
    """traçado lido do JSON de um mapa que já existe"""
    def __init__(s,d):
        A=np.array(d['amostras'],float).reshape(-1,4); s.P=A[:,:3];s.W=A[:,3];s.N=len(A); q=np.roll(s.P,-2,0)-np.roll(s.P,2,0); q[:,1]=0; 
        if d.get('fim',-1)>0: q[:2]=s.P[2]-s.P[0]; q[-2:]=s.P[-1]-s.P[-3]; q[:,1]=0
        s.F=q/np.linalg.norm(q,axis=1)[:,None]; s.D=np.stack([s.F[:,2],np.zeros(s.N),-s.F[:,0]],1); s.yaw=np.degrees(np.arctan2(s.F[:,0],s.F[:,2])); s.curva=((np.roll(s.yaw,-3)-np.roll(s.yaw,3)+180)%360-180)/12; s.flags=np.array(d['flags']); s.arvore=cKDTree(s.P[:,[0,2]]); s.incl=np.array(d['inclina']) if d.get('inclina') else np.zeros(s.N)
class TerJ:
    def __init__(s,nome,t): s.x0,s.z0,s.tam,s.res=t['x0'],t['z0'],t['tam'],t['res']; s.H=np.frombuffer(open(MAPAS+nome+'_altura.bytes','rb').read(),'<u2').reshape(s.res,s.res)/65535*(t['hmax']-t['hmin'])+t['hmin']
    altura=Terreno.altura
JOGO={'moeda','caixa','rampa','arco','chevron','bola_gigante','poste','tnt','bomba','esmagador','comboio','dirigivel','mar','mar_verde','malha'}
class C:
    """cena: Mapa novo (m) ou mapa existente (C.abrir)"""
    def __init__(s,m,seed=7): s.m=m; s.P=m.pista; s.r=random.Random(seed); s.oc=[]; s.d=None; s.agua=-999; s.fim=getattr(m,'fim',-1); s.n0=len(m.objs)
    @staticmethod
    def abrir(nome,manter=JOGO,seed=7,extra=None):
        d=json.load(open(MAPAS+nome+'.json')); m=Mapa(nome,d['tema'],PistaJ(d),seed); m.fim=d.get('fim',-1); m.objs=[o for o in d['objs'] if o['t'].split(':')[0] in manter or(callable(extra) and extra(o))]; m.ter=TerJ(nome,d['terreno']) if d['terreno']['tam']>0 else None; s=C(m,seed); s.d=d; s.ex=json.loads(d['extra']) if isinstance(d['extra'],str) else d['extra']; s.antes=len(d['objs']); return s
    def gravar(s):
        if s.d is None: s.m.gravar()
        else:
            s.d['objs']=s.m.objs; s.d['extra']=json.dumps(s.ex,ensure_ascii=False); s.d['flags']=[int(f) for f in s.P.flags]; s.d.pop('fr_tirados',None); json.dump(s.d,open(MAPAS+s.m.nome+'.json','w'),ensure_ascii=False)
        n=sum(o['t'].startswith('g_kr:') for o in s.m.objs); print(s.m.nome,'objs',len(s.m.objs),'kit',n,'tri ~%.1fM'%(sum(tris(o['t'][5:]) for o in s.m.objs if o['t'].startswith('g_kr:'))/1e6))
    def y(s,x,z): return s.m.chao(x,z)
    def kr(s,n,x,y,z,ry=0,e=1,col=1,forca=False):
        if not n.endswith('_l') and os.path.exists(KR+'kr_'+n+'_l.bytes'):
            lo,hi=tam(n); r=max(hi[0]-lo[0],hi[2]-lo[2])*e/2; d,i=s.P.arvore.query((x,z)); n+='_l' if d-s.P.W[i]-r>9 else ''
        s.m.add('g_kr:'+n,(x,y,z),ry%360,(e,2 if col==2 else 1,9 if forca else 1),COLIDE if col==1 else 0)
    def cantos(s,n,x,z,ry,e,f=0):
        lo,hi=tam(n); a=math.radians(ry); c,k=math.cos(a),math.sin(a); return [(x+u*c+v*k,z-u*k+v*c) for u,v in((lo[0]*e-f,lo[2]*e-f),(hi[0]*e+f,lo[2]*e-f),(hi[0]*e+f,hi[2]*e+f),(lo[0]*e-f,hi[2]*e+f))]
    def cabe(s,n,x,z,ry,e=1,folga=1.2,sobre=-.15,pista=True):
        q=s.cantos(n,x,z,ry,e,sobre); 
        if pista:
            A_=[]; 
            for i in range(4):
                a,b=q[i],q[(i+1)%4]; k=max(2,int(math.dist(a,b)/3)); A_+=[(a[0]+(b[0]-a[0])*t/k,a[1]+(b[1]-a[1])*t/k) for t in range(k)]
            cx,cz=(q[0][0]+q[2][0])/2,(q[0][1]+q[2][1])/2; A_.append((cx,cz)); A_=np.array(A_); d,i=s.P.arvore.query(A_)
            if (d<s.P.W[i]+folga).any(): return False
        R1=math.dist(q[0],q[2])/2; c=((q[0][0]+q[2][0])/2,(q[0][1]+q[2][1])/2)
        for (c2,R2,q2) in s.oc:
            if (c[0]-c2[0])**2+(c[1]-c2[1])**2<(R1+R2)**2 and sat(q,q2): return False
        s._u=(c,R1,q); return True
    def por(s,n,x,z,ry=0,e=1,col=1,dy=0,folga=1.2,y=None,forca=False,ocupa=True,assenta=True):
        """põe se couber; assenta no ponto mais baixo dos cantos"""
        if not forca and not s.cabe(n,x,z,ry,e,folga): return False
        if forca: q=s.cantos(n,x,z,ry,e,-.15); s._u=(((q[0][0]+q[2][0])/2,(q[0][1]+q[2][1])/2),math.dist(q[0],q[2])/2,q)
        if s.agua>-900 and min(s.y(*q) for q in s._u[2])<s.agua+.5: return False
        if ocupa: s.oc.append(s._u)
        if y is None: y=min([s.y(*q) for q in s._u[2]]+[s.y(x,z)]) if assenta else s.y(x,z)
        s.kr(n,x,y+dy,z,ry,e,col,forca); return True
    def lado(s,i,lat): p=s.P.ponto(int(i),lat); return p[0],p[2]
    def rua(s,ns,lado,i0=0,i1=None,recuo=3,gap=.2,col=1,vira=0,prob=1.,e=1,folga=1.2,dy=0,max_curva=99):
        """fila de casas encostadas, viradas para a pista"""
        P=s.P; i=i0; i1=i1 or (s.fim if s.fim>0 else P.N); k=0
        while i<i1:
            n=ns[k%len(ns)] if s.r.random()<.35 else s.r.choice(ns); k+=1; lo,hi=tam(n); w=(hi[0]-lo[0])*e; j=int(i+w/4)%P.N
            if s.r.random()>prob or abs(P.curva[j])>max_curva: i+=max(1,w/2); continue
            lat=lado*(P.W[j]+recuo+hi[2]*e); x,z=s.lado(j,lat); ry=P.yaw[j]+(-90 if lado>0 else 90)+vira
            if s.por(n,x,z,ry,e,col,folga=folga,dy=dy): i+=max(1,(w+gap)/2*(1+.0*lado))
            else: i+=2
    def enche(s,ns,n,dmin,dmax,e=(1,1),col=1,alinha=False,dy=0,area=None,ymin=-99,ymax=9999,tent=14,folga=1.2,incl=9):
        """espalha n peças entre dmin e dmax metros da berma"""
        P=s.P; f=0; lim=P.N if s.fim<=0 else s.fim
        for _ in range(n*tent):
            if f>=n: break
            if area: x,z=s.r.uniform(area[0],area[2]),s.r.uniform(area[1],area[3])
            else: i=s.r.randrange(lim); x,z=s.lado(i,s.r.choice((-1,1))*(P.W[i]+s.r.uniform(dmin,dmax)))
            d,i=P.arvore.query((x,z))
            if d<P.W[i]+dmin or(d>P.W[i]+dmax): continue
            y=s.y(x,z)
            if not ymin<=y<=ymax: continue
            if s.m.ter is not None and incl<9 and max(abs(s.y(x+2,z)-y),abs(s.y(x,z+2)-y))/2>incl: continue
            if s.m.ter is not None and not(s.m.ter.x0+6<x<s.m.ter.x0+s.m.ter.tam-6 and s.m.ter.z0+6<z<s.m.ter.z0+s.m.ter.tam-6): continue
            nm=s.r.choice(ns); ld=1 if (x-P.P[i,0])*P.D[i,0]+(z-P.P[i,2])*P.D[i,2]>0 else -1; ry=P.yaw[i]+(-90 if ld>0 else 90) if alinha else s.r.uniform(0,360)
            if s.por(nm,x,z,ry,s.r.uniform(*e),col,dy=dy,folga=folga): f+=1
        return f
    def luz(s,i,lat,alt,alc=26,inten=2.,cor='ffffff'): p=s.P.ponto(int(i),lat,alt); s.m.add('g_luz',p,0,(alc,inten,1),int(cor,16))
    def add(s,t,x,y,z,ry=0,sz=(1,1,1),c=0): s.m.add(t,(x,y,z),ry,sz,c)
def tris(n,_c={}):
    if n not in _c:
        b=open(KR+'kr_'+n+'.bytes','rb').read(); nv,ns=struct.unpack('<ii',b[4:12]); o=12+36*nv; t=0
        for _ in range(ns): l=struct.unpack('<i',b[o:o+4])[0]; o+=4+l; k=struct.unpack('<i',b[o:o+4])[0]; t+=k//3; o+=4+4*k
        _c[n]=t
    return _c[n]
def sat(a,b):
    for P in(a,b):
        for i in range(2):
            ex,ez=P[i+1][0]-P[i][0],P[i+1][1]-P[i][1]; p=[q[0]*ex+q[1]*ez for q in a]; r=[q[0]*ex+q[1]*ez for q in b]
            if max(p)<=min(r) or max(r)<=min(p): return False
    return True
def novo(nome,tema,pts,seed,extra,base,camadas_fn=None,margem=120,suave=25,sem_aterro=(),faixa=4.,rampa=28.,res=257):
    P=Pista(pts,suave_y=suave); m=Mapa(nome,tema,P,seed); m.extra=extra
    if base is not None: Terreno(m,base,margem=margem,camadas_fn=camadas_fn,sem_aterro=sem_aterro,faixa=faixa,rampa=rampa,res=res)
    mau=P.auto_cruzamentos(); print(nome,P.info(),'cruzamentos',len(mau),mau[:2]); return C(m,seed)
def jogo(c,**k): c.m.corrida(**k)

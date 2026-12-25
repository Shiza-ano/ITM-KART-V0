"""24/12: peças esculpidas à mão das personagens especiais (presas a um osso cada uma): cabelo por madeixas, auréolas, correntes, lava, vírus.
pecas(id, malhas) -> [(osso, Mod)]. Material: letra_cor1[-cor2] (c liso, m metal, e luz, h cabelo, t tecido, p pele, k couro); com 2 cores faz degradê pelo V do UV.
94 Dyaze Preso · 95 Vírus · 96 Dyaze Original · 97 Dyaze Deus da Morte · 92/93 número nas costas"""
import os,sys,math,numpy as np
AQ=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[AQ,os.path.join(AQ,'../kit56')]
from k56 import Mod
from scipy.spatial import cKDTree
A=np.array; rd=math.radians; CAB=A([0,1.35,0.]); RC=A([.37,.34,.34])
LETRA=dict(c='liso',m='metal',e='luz',h='cabelo',t='tecido',p='pele',k='couro')
def hx(h): return A([int(h[i:i+2],16)/255 for i in(0,2,4)])
def cores(mat,uv):
    c=mat[2:].split('-'); a=hx(c[0])
    if len(c)==1: return np.tile(a,(len(uv),1))
    t=np.clip(uv[:,1],0,1)*(len(c)-1); i=np.minimum(t.astype(int),len(c)-2); K=A([hx(x) for x in c]); f=(t-i)[:,None]; return K[i]*(1-f)+K[i+1]*f
na=lambda az,lat,e=1.0:CAB+RC*e*A([math.sin(az)*math.cos(lat),math.sin(lat),math.cos(az)*math.cos(lat)])   # ponto na cabeça (az 0 = frente)
nrm=lambda v:v/(np.linalg.norm(v)+1e-9)
def fita(m,mat,P,larg,esp,fora,n=6,perfil=None,sub=None):
    """madeixa/lâmina: tubo achatado que afina na ponta; fora(p) = direção para fora"""
    P=A(P,float); K=len(P); V=[];N=[];U=[]; an=np.linspace(0,2*math.pi,n+1); R=[]
    for i in range(K):
        T=nrm(P[min(i+1,K-1)]-P[max(i-1,0)]); f=fora(P[i]); f=nrm(f-T*(f@T)); s=np.cross(T,f); t=i/(K-1); k=perfil(t) if perfil else (.55+.45*math.sin(min(1,t*2.2)*math.pi/2))*(1-max(0,(t-.45)/.55)**1.7*.93)
        R.append((P[i],s*larg*k,f*esp*(.35+.65*k),s,f))
    q=lambda i,a:(R[i][0]+R[i][1]*math.cos(a)+R[i][2]*math.sin(a), nrm(R[i][3]*math.cos(a)*esp+R[i][4]*math.sin(a)*larg))
    for i in range(K-1):
        for j in range(n):
            c=[q(i,an[j]),q(i,an[j+1]),q(i+1,an[j+1]),q(i+1,an[j])]; u=[i/(K-1),i/(K-1),(i+1)/(K-1),(i+1)/(K-1)]
            for t in((0,1,2),(0,2,3)):
                a,b,d=[c[k][0] for k in t]; o=t if np.cross(b-a,d-a)@(c[t[0]][1]+c[t[1]][1]+c[t[2]][1])>0 else t[::-1]
                V+=[c[k][0] for k in o];N+=[c[k][1] for k in o];U+=[(0,u[k]) for k in o]
    m.tri(mat,V,N,U)
def suaviza(P,n):
    P=A(P,float); t=np.linspace(0,len(P)-1,n); o=[]
    for x in t:
        i=min(int(x),len(P)-2); f=x-i; p0,p1,p2,p3=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,len(P)-1)]
        o.append(.5*((2*p1)+(-p0+p2)*f+(2*p0-5*p1+4*p2-p3)*f*f+(-p0+3*p1-3*p2+p3)*f**3))
    return A(o)
def cabelo(m,tons,modo,sem=3):
    """risco ao meio, ondulado, até ao pescoço. modo: original (impecável) · preso (desgrenhado, pontas em brasa) · morte (a arder para cima)"""
    g=np.random.default_rng(sem); fora=lambda p:nrm((p-CAB-A([0,-.06,0]))*A([1,.55,1]))
    def casca(u,v):   # couro cabeludo já com sulcos de madeixa, a partir do risco
        az=(u-.5)*2*math.pi; fr=max(0,math.cos(az)); lo=rd(-34+66*min(1,max(0,(fr-.30)/.32))); lat=rd(90)+(lo-rd(90))*v; return na(az,lat,1.050+.022*abs(math.sin(az*11+v*2.2*math.sin(az)))*min(1,v*4))
    m.grelha('h_'+tons[1],casca,132,14)
    caos={'original':.35,'preso':1.5,'morte':1.0}[modo]; cam=[(1.075,34,.0),(1.125,30,.5)]
    for e,q,des in cam:
        for k in range(q):
            f=(k+des+.5)/q*2-1; az=f*math.pi; 
            if abs(az)<rd(24): continue
            s=1 if az>0 else -1; aa=abs(az); w=g.uniform(-1,1,6)*caos; tom=tons[g.integers(0,len(tons))]
            z0=.17-.33*min(1,aa/math.pi*1.05); topo=CAB+A([s*.012,0,z0]); topo[1]=CAB[1]+RC[1]*e*math.sqrt(max(.05,1-(z0/RC[2]/e)**2))+.008   # nasce no risco
            P=[topo]
            for t in(.30,.62,1.0): a=s*(rd(90)*(1-t)+aa*t) if aa<rd(90) else s*(rd(75)*(1-t)+aa*t); P.append(na(a+w[0]*.03*t,rd(76-70*t),e*(1+.035*math.sin(t*3))+.012*w[1]*t)) if aa>rd(48) else P.append(na(s*(rd(16)+(max(aa,rd(33))+rd(8)-rd(16))*t**1.3),rd(70-62*t),e*(1+.05*math.sin(t*3))))
            if 1:
                b=P[-1]; comp=(.40+.05*g.uniform(-1,1)*caos-(.05 if aa<rd(55) else 0)); dr=A([math.sin(az),0,math.cos(az)]); tg=A([math.cos(az),0,-math.sin(az)]); fase=k*1.9+des*3
                for t in(.25,.5,.75,1.0):
                    ond=.026*math.sin(fase+t*6.0)*(1+.4*caos); dentro=-.050*math.sin(t*math.pi*.85)+(.055*max(0,t-.62)/.38); P.append(b+dr*(dentro+w[3]*.018*t)+tg*(ond+w[4]*.03*t)+A([0,-comp*t,0]))
            PT=suaviza(P,11); mat='h_'+tom
            if modo=='preso' and g.random()<.42: mat='h_%s-%s-%s-%s-ff5a10'%(tom,tom,tom,'2a1510')
            if modo=='morte': mat='h_%s-%s-%s-c43a08-ff8a1e'%(tom,tom,tom); PT=PT+A([(q-A([0,q[1],-.02]))*max(0,(j-5)/5)**1.5*.45+A([0,.10,-.05])*max(0,(j-5)/5)**2 for j,q in enumerate(PT)])
            fita(m,mat,PT,.050 if e<1.1 else .044,.024,fora)
    # 25/12: franja — nasce no risco, atravessa a testa e cai para a têmpora dos dois lados (antes via-se a testa toda e parecia calvo)
    for s in(-1,1):
        for k,(z0,a1,l1,a2,l2,w) in enumerate(((.30,20,45,46,20,.062),(.27,30,50,58,18,.062),(.24,17,54,50,30,.060),(.21,36,58,66,24,.060),(.17,26,66,60,38,.056),(.31,12,38,38,15,.050))):
            j=g.uniform(-1,1,3)*caos*2.2; y0=CAB[1]+RC[1]*1.09*math.sqrt(max(.03,1-(z0/RC[2]/1.09)**2))
            P=[A([s*.006,y0,z0]),na(s*rd(a1*.55+j[0]),rd(l1+9),1.115),na(s*rd(a1+j[1]),rd(l1),1.125),na(s*rd((a1+a2)/2+j[1]),rd((l1+l2)/2+3),1.12),na(s*rd(a2+j[2]),rd(l2),1.105),na(s*rd(a2+13),rd(l2-17+j[0]),1.09)]
            t=tons[(k+(s>0))%len(tons)]; fita(m,'h_%s-%s-%s'%(t,t,tons[2]) if modo!='preso' or k%2 else 'h_%s-%s-2a1510-ff5a10'%(t,t),suaviza(P,11),w,.026,fora,6,lambda q:(.70+.30*math.sin(min(1,q*2.4)*math.pi/2))*(1-max(0,(q-.5)/.5)**1.8*.9))
    if modo=='morte':   # crista de fogo: nasce no topo e sopra para trás
        for k in range(44):
            az=k*2.39996; lat=rd(88-52*((k+.5)/44)); 
            if math.cos(az)*math.cos(lat)>.62: continue
            n0=nrm((na(az,lat)-CAB)/RC); b=na(az,lat,1.03); L=.34-.12*(k/44)+g.uniform(-.05,.05); w=g.uniform(-1,1,3)
            fita(m,'h_%s-7a2408-e0480a-ff9a24-ffe88a'%tons[k%3],[b+n0*(.17*t)*(1-.3*t)+A([w[0]*.03*t+.022*math.sin(t*6+k),L*t*t*.95+.05*t,-.16*t*t]) for t in np.linspace(0,1,10)],.046,.026,fora,6)
    if modo=='preso':   # madeixas caídas para a cara
        for x,z,L in((-.07,.30,.30),(.10,.31,.22),(.045,.33,.36),(-.17,.28,.42),(.19,.27,.40)):
            s=1 if x>0 else -1; P=[CAB+A([s*.012,.362,.06]),CAB+A([x*.55,.325,.20]),CAB+A([x*.95,.21,z+.02]),CAB+A([x*1.05,.21-L*.5,z+.075]),CAB+A([x*1.0+s*.02,.21-L,z+.07])]; fita(m,'h_%s-%s-2a1510-ff5a10'%(tons[0],tons[1]),suaviza(P,11),.024,.014,fora)
def setor(m,mat,R0,R1,esp,a0,a1,n=16,denta=0,g=None):
    """fatia de anel (no plano XY) com chanfro; denta = pontas partidas"""
    a=np.linspace(rd(a0),rd(a1),n+1); j0,j1=([g.uniform(-denta,denta) for _ in range(2)] if denta else (0,0)); V=[];U=[]; b=min(.35*(R1-R0),esp*.7)
    perf=[(R0,-esp/2+b),(R0,esp/2-b),(R0+b,esp/2),(R1-b,esp/2),(R1,esp/2-b),(R1,-esp/2+b),(R1-b,-esp/2),(R0+b,-esp/2)]
    def pt(i,k): r,z=perf[k%8]; x=a[i]; x+=(j0*(r-R0)/(R1-R0) if i==0 else j1*(r-R0)/(R1-R0) if i==n else 0); return A([r*math.cos(x),r*math.sin(x),z])
    for i in range(n):
        for k in range(8):
            q=[pt(i,k),pt(i+1,k),pt(i+1,k+1),pt(i,k+1)]; c=A([(R0+R1)/2*math.cos((a[i]+a[i+1])/2),(R0+R1)/2*math.sin((a[i]+a[i+1])/2),0])
            if np.cross(q[1]-q[0],q[2]-q[0])@(sum(q)/4-c)<0: q=q[::-1]
            V+=[q[0],q[1],q[2],q[0],q[2],q[3]]
    for i,s in((0,-1),(n,1)):
        P=[pt(i,k) for k in range(8)]; c=sum(P)/8; tg=A([-math.sin(a[i]),math.cos(a[i]),0])*s
        for k in range(8): x,y=P[k],P[(k+1)%8]; V+=[c,x,y] if np.cross(x-c,y-c)@tg>0 else [c,y,x]
    m.tri(mat,V)
def corrente(m,mat,P,passo=.05,tam=(.030,.0085),alterna=True):
    P=suaviza(P,80); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=int(d[-1]/passo)
    for k in range(n+1):
        s=k*passo; p=A([np.interp(s,d,P[:,i]) for i in range(3)]); T=nrm(A([np.interp(min(s+.01,d[-1]),d,P[:,i])-np.interp(max(s-.01,0),d,P[:,i]) for i in range(3)])); u=nrm(np.cross(T,A([.13,.31,.94]))); w=np.cross(T,u)
        if k%2: u,w=w,-u
        R_,r=tam; q=[p+T*R_*1.25*math.cos(a)+u*R_*.72*math.sin(a) for a in np.linspace(0,2*math.pi,9)]; m.tubo(mat,q,r,4,fecho=False)
class Corpo:
    """nuvem de pontos da roupa esculpida: para colar fendas, correntes e emblemas à superfície"""
    def __init__(s,malhas):
        s.V={}
        for d in malhas:
            if d['nome'].startswith('Cabelo'): continue
            s.V.setdefault(d['nome'],[]).append((d['v'],nn(d['v'],d['t'])))
        L=[x for n,l in s.V.items() if not n.startswith(('RK_','Brasa')) for x in l]; s.v=np.concatenate([x[0] for x in L]); s.n=np.concatenate([x[1] for x in L]); s.k=cKDTree(s.v)
    def cola(s,p,e=0): i=s.k.query(p)[1]; return s.v[i]+s.n[i]*e,s.n[i]
    def raio(s,a,y,e=0):
        d=A([math.sin(a),0,math.cos(a)]); q=s.v[np.abs(s.v[:,1]-y)<.018]; q=q[np.abs(q[:,0])<.255]; l=np.abs(q@A([d[2],0,-d[0]])); r=(q@d)[l<.03]; r=r.max() if len(r) else .2; return d*(r+e)+A([0,y,0])
def nn(v,t): n=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); N=np.zeros_like(v); [np.add.at(N,t[:,k],n) for k in range(3)]; N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9; return N if (N*(v-v.mean(0))).sum()>0 else -N
def fenda(m,cola,p,d,L,g,mat='e_ff4a0a-ffb020',r=.0085,passo=.028,ramos=.35,vivo=lambda p:True,reto=False):
    """fenda de lava em ziguezague colada à superfície, com ramos"""
    P=[];d=nrm(A(d,float)); p=A(p,float); n=max(2,int(L/passo))
    for i in range(n+1):
        q,N=cola(p,.0015)
        if not vivo(q): break
        P.append(q); d=nrm(d-N*(d@N)); lat=np.cross(N,d)
        if reto: d2=nrm(d+lat*g.choice([0,0,1,-1])); 
        else: d2=nrm(d+lat*g.uniform(-.95,.95))
        if i and i<n-1 and g.random()<ramos: fenda(m,cola,q,nrm(d+lat*g.choice([-1.2,1.2])),L*.42,g,mat,r*.7,passo,0,vivo,reto)
        p=q+d2*passo
    if len(P)>1: 
        P=A(P); K=len(P); V=[];U=[];Nn=[]
        S=[]
        for i in range(K):
            N=cola(P[i])[1]; T=nrm(P[min(i+1,K-1)]-P[max(i-1,0)]); s=nrm(np.cross(T,N)); w=r*(1-.75*i/(K-1)); S.append((P[i]+s*w,P[i]+N*r*.55,P[i]-s*w,N))
        for i in range(K-1):
            for a,b in((0,1),(1,2)):
                q=[S[i][a],S[i][b],S[i+1][b],S[i+1][a]]; N=S[i][3]; u=[i/(K-1),i/(K-1),(i+1)/(K-1),(i+1)/(K-1)]
                for t in((0,1,2),(0,2,3)):
                    o=t if np.cross(q[t[1]]-q[t[0]],q[t[2]]-q[t[0]])@N>0 else t[::-1]; V+=[q[k] for k in o]; U+=[(0,1-u[k]) for k in o]; Nn+=[N]*3
        m.tri(mat,V,Nn,U)
def pano(m,mat,f,nu,nv,mat2=None):
    """capa: os dois lados; f(u,v)->ponto"""
    G=A([[f(i/nu,j/nv) for i in range(nu+1)] for j in range(nv+1)]); V=[];U=[]
    for j in range(nv):
        for i in range(nu):
            for t in(((j,i),(j+1,i),(j+1,i+1)),((j,i),(j+1,i+1),(j,i+1))): V.append([G[a] for a in t]);U.append([(0,a[0]/nv) for a in t])
    V=A(V);U=A(U); m.tri(mat,V.reshape(-1,3),None,U.reshape(-1,2)); m.tri(mat2 or mat,V[:,::-1].reshape(-1,3)-A([0,0,.002]),None,U[:,::-1].reshape(-1,2))
def capa(m,mat,g,y1,larg=.27,abre=.40,z0=-.165,z1=-.36,rasga=.16,fund=.05):
    nu=22; dente=[g.uniform(0,1)**1.4*rasga*(1 if i%2 else .35) for i in range(nu+1)]
    def f(u,v): x=(u-.5)*2; w=larg+(abre-larg)*v; y=.965-(.965-y1-dente[int(round(u*nu))])*v; dob=.024*math.sin(u*math.pi*7)*v; return A([x*w,y-.03*x*x*(1-v),z0+(z1-z0)*v**1.2+dob+fund*x*x*(1.6-v)])
    pano(m,mat,f,nu,9)
def rosto(cola_e=1.004): return lambda p,e=0:((lambda n:(CAB+RC*cola_e*n+nrm(n/RC)*e,nrm(n/RC)))(nrm((A(p)-CAB)/RC)))
def digito(m,mat,q,x,y,w,h,g_,z):
    """números de camisola: barras grossas"""
    S={'1':[(0,0,g_,h)],'6':[(-w/2+g_/2,0,g_,h),(0,h/2-g_/2,w,g_),(0,0,w,g_),(0,-h/2+g_/2,w,g_),(w/2-g_/2,-h/4,g_,h/2)],'3':[(w/2-g_/2,0,g_,h),(0,h/2-g_/2,w,g_),(0,0,w,g_),(0,-h/2+g_/2,w,g_)]}[q]
    for a,b,c,d in S: m.cx(mat,(x+a,y+b-d/2,z),(c,d,.012),b=.003)
    if q=='1': m.cx(mat,(x-g_*.75,y+h/2-g_*1.25,z),(g_,g_*.9,.012),b=.003,rz=0)
FERRO,FERRU='m_6e6a66','m_7a4326'
def lava(id,C,g,L,forte):
    """fendas de lava no corpo todo, cada uma no osso certo"""
    def grupo(o,pts,viv,comp,q):
        m=Mod(3); 
        for p,d in pts[:q]: fenda(m,C.cola,p,d,comp,g,vivo=viv,r=.0095 if forte else .0080)
        if m.S: L.append((o,m))
    T=[((.12,.60,.2),(-.3,1,0)),((-.16,.62,.2),(.2,1,0)),((.17,.88,.2),(-.6,-1,0)),((-.05,.72,-.2),(.4,1,0)),((.14,.62,-.2),(-.4,1,0)),((-.16,.90,-.2),(.5,-1,0)),((-.2,.84,.15),(.3,-1,0)),((.02,.62,.2),(.4,1,0))]
    grupo('Tronco',T,lambda p:p[1]>.585 and p[1]<1.0 and abs(p[0])<.25,.34 if forte else .26,8 if forte else 6)
    for s,l in((-1,'E'),(1,'D')):
        grupo('Braco'+l,[((s*.33,.93,.09),(0,-1,0)),((s*.36,.90,-.08),(0,-1,0)),((s*.40,.86,.0),(0,-1,.2))],lambda p,s=s:p[1]>.745 and p[0]*s>.24,.20,3 if forte else 2)
        grupo('Antebraco'+l,[((s*.36,.70,.09),(0,-1,0)),((s*.41,.69,0),(0,-1,.1)),((s*.33,.69,-.1),(0,-1,0))],lambda p,s=s:p[1]<.715 and p[1]>.48 and p[0]*s>.24,.20,3)
        grupo('Perna'+l,[((s*.13,.50,.2),(0,-1,0)),((s*.2,.49,0),(0,-1,.3)),((s*.10,.50,-.2),(.1,-1,0))],lambda p,s=s:p[1]<.52 and p[1]>.325 and p[0]*s>.015,.19,3 if forte else 2)
        grupo('Canela'+l,[((s*.13,.265,.2),(0,-1,0)),((s*.2,.26,-.05),(0,-1,.2))],lambda p,s=s:p[1]<.275 and p[1]>.13 and p[0]*s>.015,.16,2)
def pecas(id,malhas):
    if id not in(92,93,94,95,96,97): return []
    L=[]; g=np.random.default_rng(id); C=Corpo(malhas); add=lambda o,f:(lambda m:(f(m),L.append((o,m))))(Mod(id))
    if id in(92,93):
        def nu(m):
            z=C.raio(math.pi,.80)[2]-.007
            if id==92: m.cx('t_f7f8fb',(0,.665,z+.004),(.25,.215,.012),b=.02); digito(m,'t_0a3a22','1',-.062,.772,.09,.16,.036,z-.006); digito(m,'t_0a3a22','6',.045,.772,.105,.16,.032,z-.006)
        add('Tronco',nu); a,b=('t_12a35a','t_f7f8fb') if id==92 else ('t_ffe326','t_1c1c20')
        for s,l in((-1,'E'),(1,'D')):   # meias altas com risca e punhos das mangas
            add('Canela'+l,lambda m,s=s:(m.torno(a,[(.088,.120),(.0925,.135),(.0930,.215),(.0945,.228),(.0945,.254),(.0850,.262)],(s*.117,0,.009),22),m.torno(b,[(.0945,.226),(.0962,.228),(.0962,.238),(.0945,.240)],(s*.117,0,.009),22),m.torno(b,[(.0938,.206),(.0950,.208),(.0950,.216),(.0938,.218)],(s*.117,0,.009),22)))
        return [x for x in L if x[1].S]
    if id in(94,96,97):
        modo={94:'preso',96:'original',97:'morte'}[id]; tons={94:['3a2417','4a2f1e','5b3a24','33200f'],96:['5a3820','6e4527','80532f','8f5f36'],97:['1c100a','2a170d','3a1d0c']}[id]
        add('Cabeca',lambda m:cabelo(m,tons,modo,sem=id))
    if id in(94,97):
        forte=id==97; lava(id,C,g,L,forte)
        def cara(m):
            f=rosto(); 
            for az,lat,d,c in(((-.62,.42,(.3,-1,0),.30),(.70,.05,(-.2,-1,0),.24),(.28,.62,(.4,-1,0),.18),(-.80,-.15,(.3,-1,0),.22)) if forte else ((-.60,.36,(.2,-1,0),.26),(.78,.10,(-.2,-1,0),.18))): fenda(m,f,na(az,lat),d,c,g,r=.0085)
            # marca celestial na testa: losango de fogo
            for e,mt in((1.0,'m_d9a63a'),(.62,'e_ff7a1e')): p,n=f(na(0,.50)); m.prisma(mt,[(0,-.050*e),(.026*e,0),(0,.050*e),(-.026*e,0)],.016/e*.7,tuple(p+n*(.002/e)),rx=-28)
        def olhos(m):
            for s in(-1,1):
                if id==94:   # olhar cansado: íris em brasa e pálpebra caída
                    m.esf('e_ff7a1e',(s*.125,1.372,.317),(.031,.043,.032),14,10); m.esf('c_120805',(s*.125,1.372,.337),(.012,.019,.014),10,8); m.esf('e_fff0c0',(s*.125+.014,1.392,.342),(.009,.009,.008),8,6)
                    m.esf('p_7e675c',(s*.125,1.424,.306),(.062,.040,.042),14,8,rz=12*s); m.tubo('h_2a1810',[(s*.055,1.512,.312),(s*.12,1.500,.305),(s*.190,1.466,.275)],.013,6)
                else:
                    m.esf('e_ffb020',(s*.125,1.378,.303),(.060,.080,.041),16,10); m.esf('e_fffbe6',(s*.122,1.376,.314),(.036,.048,.038),14,10)
                    m.tubo('c_0a0605',[(s*.030,1.428,.336),(s*.10,1.462,.330),(s*.205,1.508,.268)],.020,7,raios=[.016,.024,.012])
        add('Cabeca',cara); add('Cabeca',olhos)
    if id==94:
        OURO,OUR2='m_b98a3c','m_8a6530'
        def aureola(m):   # auréola de deus: partida, torta e a descair
            with m.em((0,1.50,-.335),rz=-13,rx=-7):
                for a0,a1,dx,dy,rt in((18,98,0,0,0),(104,150,-.02,.012,4),(196,262,-.015,-.02,-3),(286,340,.035,-.045,-9)):
                    with m.em((dx,dy,0),rz=rt):
                        setor(m,OURO,.435,.505,.040,a0,a1,14,.10,g); setor(m,OUR2,.385,.415,.022,a0+4,a1-3,12,.12,g); setor(m,'e_ff5a10',.418,.432,.012,a0+2,a1-2,12)
                        for a in np.arange(a0+10,a1-6,22):
                            h=.13 if int(a)%3 else .075; c,s_=math.cos(rd(a)),math.sin(rd(a)); m.prisma(OURO,[(-.026,0),(.026,0),(.006 if h<.1 else 0,h),(-.012 if h<.1 else 0,h*.86)],.022,(c*.500,s_*.500,0),rz=a-90)
                for a,r,e,ry in((164,.50,.05,30),(174,.43,.035,-20),(182,.55,.042,70),(352,.53,.05,40),(4,.46,.034,-50),(272,.60,.045,15)): m.pedra(OURO,(r*math.cos(rd(a)),r*math.sin(rd(a)),.01),(e,e*1.3,e*.7),sem=int(a),sub=0)
        add('Cabeca',aureola)
        def mordaca(m):
            f=lambda u,v,e=1.075:na(rd(-60+120*u),rd(-50+36*v-7*math.cos((u-.5)*math.pi)),e)
            m.grelha('m_57534f',lambda u,v:f(u,v,1.055+.035*math.sin(math.pi*min(1,max(0,v)))**.4),22,7)
            for v in(0,1): m.tubo('m_8d8780',[f(u,v,1.066) for u in np.linspace(0,1,23)],.0125,6)
            for u in(0,1): m.tubo('m_8d8780',[f(u,v,1.066) for v in np.linspace(0,1,6)],.0125,6)
            for k in range(7): u=.20+.10*k; m.tubo('e_c43a08-ff8a1e',[f(u,v,1.096) for v in(.24,.4,.6,.76)],.0095,6); m.tubo('m_3a3633',[f(u+.05,v,1.10) for v in(.16,.4,.6,.84)],.0105,6)
            for u in(.07,.93):
                for v in(.2,.8): p=f(u,v,1.095); m.esf('m_9a8f84',tuple(p),.017,8,6)
            for lat in(-.30,-.62): m.tubo('k_2c211b',[na(a,lat*.75,1.05) for a in np.linspace(rd(58),rd(302),26)],.018,6)
        add('Cabeca',mordaca)
        def tronco(m):
            for y,i in((.80,.13),(.80,-.13)):   # correntes em X, com volta completa ao corpo
                corrente(m,FERRO,[C.raio(a,y+i*math.sin(a+.0)*1.0,.020) for a in np.linspace(0,2*math.pi,25)],.050,(.030,.0095))
            corrente(m,FERRO,[C.raio(a,.635,.018) for a in np.linspace(0,2*math.pi,25)],.050,(.028,.009))
            z=C.raio(0,.80)[2]+.045   # o cadeado: sol partido, o que resta da divindade dele
            with m.em((0,.80,z)):
                m.cil(OURO,(0,0,-.012),.082,.024,20,rx=90); m.cil('e_ff5a10',(0,0,.010),.046,.008,16,rx=90); setor(m,OUR2,.050,.064,.030,20,250,14)
                for k in range(8):
                    a=rd(45*k+10); h=.055 if k not in(2,5) else .020; m.prisma(OURO,[(-.018,0),(.018,0),(0,h)],.018,(math.cos(a)*.078,math.sin(a)*.078,0),rz=45*k+10-90)
                m.tubo('m_1c1816',[(-.05,.07,.017),(-.015,.025,.018),(-.028,-.01,.018),(.02,-.045,.018),(.03,-.078,.017)],.006,5)
            m.toro(FERRO,(0,1.005,0),.150,.024,24,8); m.toro(FERRU,(0,1.030,0),.140,.010,24,6)
            for a in range(0,360,45): m.esf('m_9a8f84',(math.sin(rd(a))*.172,1.005,math.cos(rd(a))*.172),.014,7,5)
            capa(m,'t_191416-1c1516-241412-7a2408-ff6a14',g,.40,.25,.33,-.170,-.315,.20)
            for s in(-1,1):   # ombreiras de ouro: a da direita dele está partida
                with m.em((s*.300,.955,0),rz=-26*s):
                    for k,(e,mt) in enumerate(((1.0,OURO),(.84,OUR2)) if s>0 else ((.86,OUR2),)): m.torno(mt,[(.128*e,-.050+.055*k),(.134*e,-.030+.055*k),(.118*e,.020+.055*k),(.070*e,.052+.055*k),(0,.060+.055*k)],n=14,ang=360 if s>0 else 250)
                    m.toro('e_ff5a10',(0,-.030,0),.128 if s>0 else .110,.006,20,5,ang=360 if s>0 else 240)
        add('Tronco',tronco)
        for s,l in((-1,'E'),(1,'D')):
            def grilh(m,s=s):
                m.torno(FERRO,[(.070,-.040),(.092,-.036),(.096,0),(.092,.036),(.070,.040)],(s*.325,.665,.012),16,rz=12*s); m.torno(FERRU,[(.094,-.008),(.101,0),(.094,.008)],(s*.325,.665,.012),16,rz=12*s)
                corrente(m,FERRO,[(s*.395,.655,.03),(s*.42,.56,.05),(s*.415,.45,.04),(s*.40,.35 if s>0 else .42,.05)],.047,(.028,.009))
                m.tubo('e_ff8a1e',[(s*.40,(.35 if s>0 else .42)-.012,.05),(s*.41,(.35 if s>0 else .42)-.036,.055)],.008,5)   # elo partido, ainda em brasa
            add('Antebraco'+l,grilh)
            add('Canela'+l,lambda m,s=s:(m.torno(FERRO,[(.100,-.032),(.130,-.028),(.134,0),(.130,.028),(.100,.032)],(s*.118,.185,.0),16),m.torno(FERRU,[(.132,-.007),(.139,0),(.132,.007)],(s*.118,.185,.0),16)))
    if id==97:
        OB='c_17110f'; OURO='m_e0a83a'
        def aureola(m):   # auréola inteira, a arder, com 8 lâminas
            with m.em((0,1.52,-.37)):
                setor(m,OURO,.50,.565,.040,0,359.9,48); setor(m,'e_ff6a14',.468,.498,.022,0,359.9,48); setor(m,OURO,.43,.462,.024,0,359.9,40)
                for k in range(12):
                    a=30*k+15; h=.30 if k%2==0 else .15; c,s_=math.cos(rd(a)),math.sin(rd(a)); w=.040 if k%2==0 else .026
                    if s_<-.75: continue
                    m.prisma(OURO,[(-w,0),(w,0),(w*.75,h*.55),(0,h),(-w*.75,h*.55)],.026,(c*.555,s_*.555,0),rz=a-90); m.prisma('e_ff7a1e-ffe07a',[(-w*.35,.02),(w*.35,.02),(0,h*.86)],.034,(c*.555,s_*.555,0),rz=a-90)
        add('Cabeca',aureola)
        def coroa(m):
            for k,(a,h) in enumerate(((-52,.12),(-31,.17),(-10,.13),(10,.13),(31,.17),(52,.12))): p=na(rd(a),rd(44),1.08); m.prisma(OURO,[(-.030,0),(.030,0),(0,h)],.026,tuple(p),ry=a,rx=-24)
            m.tubo(OURO,[na(rd(a),rd(43),1.09) for a in range(-66,67,6)],.018,7)
        add('Cabeca',coroa)
        def tronco(m):
            capa(m,'t_120c0b-160e0c-2a120a-b03408-ffb020',g,.16,.29,.50,-.175,-.42,.24)
            with m.em((0,.82,C.raio(0,.82)[2]+.012)):
                m.cil(OURO,(0,0,-.012),.088,.022,24,rx=90); m.cil('e_ffb020',(0,0,.006),.056,.010,20,rx=90); m.esf('e_fff0b0',(0,0,.014),(.030,.030,.012),12,8)
                for k in range(12): a=30*k; h=.075 if k%2==0 else .042; m.prisma(OURO,[(-.017,0),(.017,0),(0,h)],.018,(math.cos(rd(a))*.082,math.sin(rd(a))*.082,0),rz=a-90)
            m.torno(OURO,[(.150,.985),(.172,1.0),(.158,1.035)],n=24); m.torno(OURO,[(.243,.575),(.252,.60),(.243,.625)],n=28) if False else None
            for s in(-1,1):
                with m.em((s*.315,.965,0),rz=-24*s):
                    for k,(e,mt) in enumerate(((1.12,OB),(.94,OURO),(.72,OB))): m.torno(mt,[(.140*e,-.060+.055*k),(.150*e,-.036+.055*k),(.126*e,.020+.055*k),(.070*e,.052+.055*k),(0,.060+.055*k)],n=16)
                    m.toro('e_ff6a14',(0,-.045,0),.166,.007,22,5)
                    for a,h in((0,.20),(38,.15),(-38,.15)): m.prisma(OURO,[(-.026,0),(.026,0),(.004,h)],.030,(s*.03,.07,math.sin(rd(a))*.10),rx=a*.7,rz=-14*s)
            # seis espadas de fogo em leque atrás das costas
            for s in(-1,1):
                for k,(a,h) in enumerate(((28,.62),(58,.70),(90,.60))):
                    b=(s*.16,.80-.06*k,-.30)
                    with m.em(b,rz=-s*a): 
                        m.prisma('m_3a3030',[(-.016,.06),(.016,.06),(.016,.20),(-.016,.20)],.026); m.cx(OURO,(0,.195,0),(.13,.026,.036),b=.008); m.esf(OURO,(0,.055,0),.022,8,6)
                        fita(m,'e_ff4a0a-ff8a1e-ffe07a',[(math.sin(t*7+k)*.012*t,.215+h*t,0) for t in np.linspace(0,1,12)],.040,.012,lambda p:A([0,0,1.]),6,lambda t:(1.0+.16*math.sin(t*16+k))*(1-max(0,t-.55)/.45)+.03)
        add('Tronco',tronco)
        for s,l in((-1,'E'),(1,'D')):   # as grilhetas partidas, já de ouro
            def grilh(m,s=s): m.torno(OURO,[(.074,-.055),(.098,-.05),(.104,0),(.098,.05),(.074,.055)],(s*.325,.665,.012),16,rz=12*s); m.toro('e_ff6a14',(s*.325,.665,.012),.104,.006,20,5,rz=12*s); corrente(m,FERRO,[(s*.40,.66,.03),(s*.43,.60,.06),(s*.44,.52,.06)],.047,(.028,.009))
            add('Antebraco'+l,grilh)
            add('Canela'+l,lambda m,s=s:(m.torno(OB,[(.10,.10),(.135,.12),(.128,.25),(.105,.27)],(s*.118,0,0),12,liso=False),m.prisma(OURO,[(-.05,.02),(0,-.03),(.05,.02),(0,.13)],.03,(s*.118,.17,.120))))
    if id==96:
        OURO='m_d8b050'; F1,F2='t_1f2126-2b2e36','t_2b2e36'
        zf=lambda x,y,e=.004:(lambda q:q[np.argmax(q[:,2])][2] if len(q) else .15)(C.v[(np.abs(C.v[:,0]-x)<.02)&(np.abs(C.v[:,1]-y)<.02)])+e
        def fato(m):
            def faixa(mt,P,e,esp=.012):   # polígono colado ao peito
                for a,b,c in((0,k,k+1) for k in range(1,len(P)-1)):
                    T=[A(P[i]) for i in(a,b,c)]; N=6; V=[]
                    for i in range(N):
                        for j in range(N-i):
                            q=lambda i,j:T[0]+(T[1]-T[0])*i/N+(T[2]-T[0])*j/N
                            for t in(((i,j),(i+1,j),(i,j+1)),((i+1,j),(i+1,j+1),(i,j+1))) if i+j<N-1 else (((i,j),(i+1,j),(i,j+1)),): V.append([(lambda p:(p[0],p[1],zf(p[0],p[1],e)))(q(*x)) for x in t])
                    V=A(V); s=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0])[:,2]<0; V[s]=V[s][:,::-1]; m.tri(mt,V.reshape(-1,3))
            faixa('t_f7f6f2',[(-.085,.99),(.085,.99),(.062,.80),(0,.70),(-.062,.80)],.004); faixa('t_7a1622',[(-.055,.875),(.055,.875),(.075,.66),(0,.60),(-.075,.66)],.006)   # camisa e colete bordeaux
            for s in(-1,1): faixa('t_f7f6f2',[(0,.965),(s*.085,1.005),(s*.075,.925)],.014); faixa('t_14161b',[(s*.075,1.0),(s*.155,.93),(s*.135,.89),(s*.165,.875),(s*.040,.675)],.013)
            m.prisma('c_b01f2e',[(-.022,.03),(.022,.03),(.015,-.02),(-.015,-.02)],.022,(0,.945,zf(0,.945,.014))); fita(m,'c_b01f2e',[(0,.93-.035*k,zf(0,.93-.035*k,.012)) for k in range(6)],.024,.009,lambda p:A([0,0,1.]),6,lambda t:.55+.45*t)
            m.esf(OURO,(0,.80,zf(0,.80,.020)),.010,8,6)
            for y in(.70,.655,.61): m.esf(OURO,(.0,y,zf(0,y,.010)),.010,8,6)
            m.prisma('e_ff7a1e',[(-.012,-.018),(.012,-.018),(.016,.004),(0,.028),(-.016,.004)],.014,(-.125,.875,zf(-.125,.875,.016))); corrente(m,OURO,[(.03,.665,zf(.03,.665,.014)),(.07,.635,zf(.07,.635,.018)),(.115,.66,zf(.115,.66,.014))],.016,(.0095,.0028))
            # casaca comprida atrás
            def f(u,v): x=(u-.5)*2; w=.235+.045*v; r=abs(x); return A([x*w,.60-.28*v+(.035*(1-r) if v>.9 else 0),-.150*math.sqrt(max(0,1-(x*.80)**2))-.045*v+.012*math.sin(u*math.pi*4)*v+(.035 if abs(x)<.05 else 0)*v])
            pano(m,F1,f,20,6)
            # espada de fogo às costas
            with m.em((0,.735,-.225),rz=44):
                m.prisma('m_3a2a20',[(-.017,.36),(.017,.36),(.017,.52),(-.017,.52)],.030); [m.cx(OURO,(0,.38+.04*k,0),(.040,.010,.036),b=.003) for k in range(4)]; m.esf(OURO,(0,.545,0),.030,12,8); m.cx(OURO,(0,.335,0),(.20,.032,.042),b=.010); m.esf('e_ff7a1e',(0,.352,-.024),.014,8,6)
                fita(m,'m_e8d8c0',[(0,.335-.09*k,0) for k in range(9)],.034,.009,lambda p:A([0,0,-1.]),6,lambda t:1-max(0,t-.8)/.2*.95)
                fita(m,'e_ff5a10-ff8a1e-ffd23f',[(.006*math.sin(k*1.7),.32-.08*k,0) for k in range(10)],.050,.006,lambda p:A([0,0,-1.]),6,lambda t:(1+.22*math.sin(t*19))*(1-max(0,t-.7)/.3)+.02)
        add('Tronco',fato)
        for s,l in((-1,'E'),(1,'D')): add('Antebraco'+l,lambda m,s=s:(m.torno('t_f7f6f2',[(.056,-.014),(.064,-.004),(.064,.018)],(s*.318,.640,.012),16,rz=12*s),m.esf(OURO,(s*.383,.630,.02),.009,8,6)))
    if id==95: virus(L,add,C,g)
    return [x for x in L if x[1].S]
def virus(L,add,C,g):
    VD,VM,PT='e_39ff6a','e_ff2a3c','c_101318'; f=rosto()
    def cab(m):
        m.grelha(PT,lambda u,v:na((u-.5)*2*math.pi,rd(-80+170*v),1.035),40,20)   # capacete
        vis=lambda u,v,e=1.10:na(rd(-58+116*u),rd(-34+66*v),e)
        m.grelha('m_2a3038',lambda u,v:vis(u,v,1.06),24,10); m.grelha('c_04140a',lambda u,v:vis(.04+.92*u,.05+.90*v,1.075),24,10)
        for v in(0,1): m.tubo('m_59636e',[vis(u,v,1.065) for u in np.linspace(0,1,25)],.013,6)
        for u in(0,1): m.tubo('m_59636e',[vis(u,v,1.065) for v in np.linspace(0,1,9)],.013,6)
        px=lambda mt,az,lat,w=.034,h=.034:(lambda p:m.cx(mt,tuple(p+A([0,-h/2,0])),(w,h,.012),ry=math.degrees(az),rx=0,b=0))(na(az,lat,1.098))
        E=['X....','XXX..','XXXX.','.XXX.'];   # olho mau em pixels
        for s in(-1,1):
            for j,l in enumerate(E):
                for i,c in enumerate(l):
                    if c=='X': px(VM if not(i==2 and j==2) else 'e_ffd0d0',s*rd(38-i*6.2),rd(21-j*5.6))
        for i in range(11): px(VD,rd(-31+i*6.2),rd(-13-(5.6 if i%2 else 0)-(5.6 if 1<i<9 else 0)))
        for k in range(5): m.tubo('c_0a2a16',[vis(u,.14+.18*k,1.079) for u in np.linspace(.06,.94,17)],.0022,4)
        # espigões de vírus
        n=26; pts=[]
        for i in range(n):
            y=1-2*(i+.5)/n; a=i*2.39996; d=A([math.cos(a)*math.sqrt(1-y*y),y,math.sin(a)*math.sqrt(1-y*y)])
            if d[2]>.52 and -.62<d[1]<.68 or d[1]<-.55: continue
            p=CAB+RC*1.02*d; q=nrm(d/RC); h=.11+.05*(i%3)/2; m.tubo('c_2a1216-7a1420' if False else 'c_5a1420',[p,p+q*h*.6,p+q*h],.018,6,raios=[.026,.013,.013]); m.esf(VM,tuple(p+q*(h+.018)),.034 if i%3 else .026,10,7)
        m.cx('m_59636e',(-.365,1.30,0),(.05,.12,.12),b=.02); m.cx('m_59636e',(.365,1.30,0),(.05,.12,.12),b=.02)
    add('Cabeca',cab)
    cir=lambda o,P,viv,L_,mt='e_12b84a-39ff6a':add(o,lambda m:[fenda(m,C.cola,p,d,L_,g,mt,.0065,.034,.5,viv,True) for p,d in P])
    cir('Tronco',[((.15,.60,.2),(0,1,0)),((-.15,.62,.2),(0,1,0)),((.1,.95,-.2),(0,-1,0)),((-.12,.95,-.2),(0,-1,0)),((0,.6,-.2),(0,1,0))],lambda p:.585<p[1]<1.0 and abs(p[0])<.25,.36)
    for s,l in((-1,'E'),(1,'D')):
        cir('Braco'+l,[((s*.36,.92,.08),(0,-1,0)),((s*.38,.90,-.06),(0,-1,0))],lambda p,s=s:p[1]>.745 and p[0]*s>.24,.2)
        cir('Antebraco'+l,[((s*.37,.70,.08),(0,-1,0)),((s*.36,.70,-.1),(0,-1,0))],lambda p,s=s:.5<p[1]<.715 and p[0]*s>.24,.2)
        cir('Perna'+l,[((s*.13,.50,.2),(0,-1,0)),((s*.2,.49,0),(0,-1,0))],lambda p,s=s:.325<p[1]<.52 and p[0]*s>.015,.2)
        cir('Canela'+l,[((s*.13,.265,.2),(0,-1,0)),((s*.2,.26,-.05),(0,-1,0))],lambda p,s=s:.13<p[1]<.275 and p[0]*s>.015,.16)
    def tr(m):
        z=C.raio(0,.80)[2]
        with m.em((0,.80,z+.010)):   # núcleo: por aqui saiu o Magma
            hexa=lambda r:[(r*math.cos(rd(60*k+30)),r*math.sin(rd(60*k+30))) for k in range(6)]
            m.prisma('m_59636e',hexa(.108),.026); m.prisma('c_0a0c10',hexa(.090),.034); m.prisma('e_ff5a10',hexa(.060),.040); m.prisma('e_ffd23f',hexa(.032),.050)
        m.torno('m_2a3038',[(.145,.985),(.172,1.0),(.160,1.04)],n=20)
        for s in(-1,1):
            with m.em((s*.31,.955,0),rz=-22*s): m.cx('m_2a3038',(0,-.03,0),(.20,.085,.24),b=.03); m.cx(VD,(s*.02,.052,0),(.12,.010,.03),b=0); [m.cx(PT,(s*.05,.05,z_),(.045,.09,.045),b=.008) for z_ in(-.07,.07)]
        # mochila com cabos
        m.cx('m_2a3038',(0,.68,-.225),(.30,.27,.12),b=.03); [m.cx(VM if k%2 else VD,(-.09+.06*k,.88,-.288),(.034,.016,.01),b=0) for k in range(4)]; m.cx('c_04140a',(0,.73,-.288),(.20,.11,.010),b=0); [m.cx(VD,(-.07+.02*(k%2),.745+.022*k,-.295),(.10-.02*(k%3),.008,.006),b=0) for k in range(4)]
        for s in(-1,1): m.tubo('c_5a1420',suaviza([(s*.10,.90,-.26),(s*.16,1.02,-.34),(s*.20,1.20,-.36),(s*.17,1.30,-.30)],10),.018,7)
    add('Tronco',tr)
    for o,c,q,sem in(('BracoE',A([-.42,.90,0]),16,1),('AntebracoD',A([.42,.58,.02]),14,2),('Cabeca',A([.30,1.66,-.10]),16,3),('CanelaE',A([-.25,.20,0]),8,4)):   # a desfazer-se em pixels
        def pix(m,c=c,q=q,sem=sem):
            r=np.random.default_rng(sem); d0=nrm(A([np.sign(c[0]),.55,-.2]))
            for k in range(q): t=(k+.5)/q; e=.052*(1-t*.72); p=c+d0*t*.30+r.normal(0,1,3)*A([.05,.07,.06])*(.5+t); m.cx([PT,PT,VD,'c_1c2a22',VM,'e_39e0ff'][r.integers(0,6)],tuple(p),(e,e,e),b=0)
        add(o,pix)

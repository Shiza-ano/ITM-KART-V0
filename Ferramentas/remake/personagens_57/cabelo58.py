"""cabelo 5.8: primeiro uma MASSA cheia com o volume do penteado; depois madeixas largas que ESCORREM por cima dela, coladas, e só a ponta se dobra"""
import numpy as np, math
from geo57 import *; from refaz import smin,smax,ell,cap
def desce(F,p0,d0,L,h=(.006,.012,.004),n=14,grav=(0,-1,0),q=.30,onda=0.,fase=0.,nond=2.):
    """caminho de comprimento L sobre a superfície F=0: sai de p0 na direção d0 e a gravidade vai-o puxando para baixo"""
    p=cola(F,A(p0)[None])[0]; d=nrm(A(d0)); st=L/(n-1); P=[];N=[]; g=A(grav)
    for i in range(n):
        t=i/(n-1); nn=grad(F,p[None])[0]; P.append(p+nn*np.interp(t,(0,.5,1),h)); N.append(nn); gt=g-nn*(g@nn); d=d-nn*(d@nn); d=nrm(nrm(d)*(1-q)+gt*q); lado=np.cross(nn,d); pas=d+lado*onda*math.cos(t*math.pi*nond+fase); p=cola(F,(p+nrm(pas)*st)[None],0.,3)[0]
    return A(P),A(N)
def cai(M,F,p0,d0,L,W,cor,E=.014,tom=0.,n=22,**k):
    P,N=desce(F,p0,d0,L,**k); M.madeixa(P,N,W,E,cor,n=n,raiz=.62,meio=.50,tom=tom,vinco=.22,ponta=1.5)
def topo(C,R,a,f): a,f=math.radians(a),math.radians(f); return A(C)+A(R)*A(math.sin(a)*math.sin(f),math.cos(a),math.sin(a)*math.cos(f))
def rad(f,sobe=0.): f=math.radians(f); return A(math.sin(f),sobe,math.cos(f))

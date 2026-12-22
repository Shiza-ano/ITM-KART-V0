"""formas das peças antigas (tiradas do cena.py) sem precisar do Blender"""
import math,numpy as np
def grelha(nu,nv,f):
    V=[f(-math.pi/2+math.pi*j/nv,2*math.pi*i/nu) for j in range(nv+1) for i in range(nu)]
    F=[(j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i) for j in range(nv) for i in range(nu)]; return np.array(V),F
sg=lambda x,p:0 if abs(x)<1e-9 else math.copysign(abs(x)**p,x)
TRI={'Esfera':768,'Cubo':12,'Cilindro':80,'Capsula':832,'CaixaRedonda':1280,'MeioDisco':68,'Quad':2}
def forma(n,e):
    c,s=math.cos,math.sin
    if n=='Esfera': V,F=grelha(24,16,lambda a,u:(.5*c(a)*c(u),.5*s(a),.5*c(a)*s(u))); return V,F,V[:,1]+.5,1
    if n=='Capsula': V,F=grelha(32,24,lambda a,u:(.5*c(a)*c(u),.5*s(a)+(.5 if a>0 else -.5),.5*c(a)*s(u))); return V,F,(V[:,1]+1)/2,1
    if n=='CaixaRedonda': V,F=grelha(32,20,lambda a,u:(.5*sg(c(a),e)*sg(c(u),e),.5*sg(s(a),e),.5*sg(c(a),e)*sg(s(u),e))); return V,F,V[:,1]+.5,1
    if n=='Cubo':
        V=np.array([(x,y,z) for x in(-.5,.5) for y in(-.5,.5) for z in(-.5,.5)]); return V,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],V[:,1]+.5,0
    if n=='Cilindro':
        V=np.array([(.5*c(2*math.pi*i/20),y,.5*s(2*math.pi*i/20)) for y in(-1,1) for i in range(20)]); return V,[(i,(i+1)%20,20+(i+1)%20,20+i) for i in range(20)]+[tuple(range(20)),tuple(range(20,40))],(V[:,1]+1)/2,0
    if n=='MeioDisco':
        P=[(.5*c(math.pi+math.pi*i/16),.5*s(math.pi+math.pi*i/16)) for i in range(17)]; V=np.array([(x,y,z) for z in(.5,-.5) for x,y in P]); return V,[(i,i+1,18+i,17+i) for i in range(16)]+[(16,0,17,33),tuple(range(17)),tuple(range(17,34))],V[:,1]*0+1,0
def eul(rx,ry,rz):
    rx,ry,rz=map(math.radians,(rx,ry,rz)); X=np.array([[1,0,0],[0,math.cos(rx),-math.sin(rx)],[0,math.sin(rx),math.cos(rx)]]); Y=np.array([[math.cos(ry),0,math.sin(ry)],[0,1,0],[-math.sin(ry),0,math.cos(ry)]]); Z=np.array([[math.cos(rz),-math.sin(rz),0],[math.sin(rz),math.cos(rz),0],[0,0,1]]); return Y@X@Z

def forma2(n,e):
    if n=='Cone':
        c,s=math.cos,math.sin; V=np.array([(.5*c(2*math.pi*i/20),0,.5*s(2*math.pi*i/20)) for i in range(20)]+[(0,1,0)]); return V,[(i,(i+1)%20,20) for i in range(20)]+[tuple(range(20))],V[:,1],1
    return forma(n,e)

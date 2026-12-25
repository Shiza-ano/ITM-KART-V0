"""25/12: peças dos 9 mapas que faltavam à história (7 biomas x 5 mapas)."""
import sys
from k56 import *
CR='f_k5_reboco@e8e0d0'; GR='f_granito@a8a49c'
# ---------- Porto: monumentos (servem de base às versões em ruínas)
@mod
def pt_clerigos(m):
    """torre barroca: 6 corpos a estreitar, janelas em arco, cornijas, sinos e agulha"""
    y=0; w=9.2
    for i,h in enumerate((13,11,10,8.5,7)):
        m.predio(w,h,w,lambda l,L,i=i,h=h:dict(mat=GR,vaos=[(L*.32,h*.2,L*.36,h*.52)],esp=.6,vidro='v_1c2a38',moldura='c_c8c2b4',barras=(1,3)),(0,y,0))
        for sx in(-1,1):
            for sz in(-1,1): m.cx('c_b8b2a4',(sx*(w/2-.3),y,sz*(w/2-.3)),(1.1,h,1.1),b=.08)
        m.cx('c_d0cabc',(0,y+h,0),(w+1.3,.7,w+1.3),b=.12); m.cx('c_b8b2a4',(0,y+h+.7,0),(w+.6,.4,w+.6)); y+=h+1.1; w*=.9
        for sx in(-1,1):
            for sz in(-1,1): m.torno('c_c8c2b4',[(0,0),(.5,0),(.35,.6),(.6,1.2),(.2,1.9),(0,2.3)],(sx*w*.52,y-.2,sz*w*.52),8)
    m.torno(GR,[(w*.52,0),(w*.5,1.5),(w*.34,4),(w*.3,6.5),(w*.18,8.5),(.5,10),(.18,14),(0,16)],(0,y,0),12); m.esf('m_d8b45a',(0,y+16,0),.5,10,6)
@mod
def pt_se(m):
    """Sé do Porto: duas torres com cúpula, rosácea, nave com ameias"""
    m.predio(18,16,34,lambda l,L:dict(mat=GR,vaos=[(L/2-1.7,0,3.4,5.2,'p')]+([(L/2-2.4,8,4.8,4.8)] if l==0 else []) if l in(0,) else [(3+k*6.2,5,1.6,6) for k in range(int((L-4)/6.2))],esp=.5,vidro='v_2a3a4a',moldura='c_b8b2a4',barras=(2,2)),(0,0,-6))
    m.telhado2('telha' if False else 'f_telha@b8786a',34,18,5,(0,16,-6),ry=90,parede=GR)
    for sx in(-1,1):
        m.predio(9,26,9,lambda l,L:dict(mat=GR,vaos=[(L/2-.9,5,1.8,3.2),(L/2-.9,12,1.8,3.2),(L/2-1.3,19.5,2.6,4.4)],esp=.5,vidro='v_1c2a38',moldura='c_b8b2a4'),(sx*13.4,0,6.6))
        for q in(-1,1):
            for z in(-1,1): m.cx('c_a8a294',(sx*13.4+q*4.3,0,6.6+z*4.3),(1.3,26.5,1.3),b=.1)
        m.cx('c_c0baac',(sx*13.4,26,6.6),(10.4,.8,10.4),b=.12); m.torno('c_9a948a',[(4,0),(3.9,1.6),(3.2,3.4),(1.6,4.8),(.5,5.4),(.35,7),(0,7.6)],(sx*13.4,26.8,6.6),14)
        for i in range(5): m.cx(GR,(sx*13.4-4+i*2,26.8,11.4),(1,1.3,.7))
    for i in range(14): m.cx(GR,(-8.6 if i%2 else 8.6,16,-22+i*2.3),(.7,1.2,1.1))
    m.cx('c_a8a294',(0,0,12.6),(22,.5,5)); m.cx('c_b0aa9c',(0,.5,12.2),(20,.4,3.8))
@mod
def pt_serra(m):
    """Serra do Pilar: igreja redonda com cúpula e muralha"""
    m.torno(GR,[(13,0),(13,13),(13.7,13.2),(13.7,14.2),(12.6,14.4),(12.6,17)],(0,0,0),32); m.torno('c_c8c2b4',[(12.6,17),(13.4,17.2),(13.2,18),(11.6,18.2)],(0,0,0),32); m.torno('f_telha@a8705e',[(11.6,18),(10.6,21.6),(8,24.6),(4,26.4),(1.8,26.9)],(0,0,0),32); m.torno('c_c8c2b4',[(1.8,26.6),(1.8,30),(2.2,30.2),(1.6,31.6),(0,33.4)],(0,0,0),12)
    for k in range(12):
        a=k*math.tau/12; 
        with m.em((13*math.sin(a),0,13*math.cos(a)),math.degrees(a)): m.cx('c_b8b2a4',(0,0,.1),(1.1,14,.9),b=.08); 
        a+=math.tau/24
        with m.em((13.02*math.sin(a),0,13.02*math.cos(a)),math.degrees(a)): m.cx('c_c8c2b4',(0,6.6,0),(2.2,4.4,.3)); m.cx('v_1c2a38',(0,7,.1),(1.5,3.6,.2))
    m.cx(GR,(0,0,-24),(26,12,20)); m.telhado2('f_telha@a8705e',26,20,4,(0,12,-24),parede=GR)
# ---------- Vírus: falhas digitais (Colégio em Ruínas)
VN=['e_ff2ad4','e_2affb0','e_8a3aff']
def pix(m,x,y,z,t,r):
    q=r.random(); m.cx(r.choice(VN) if q<.3 else 'c_0c0a14' if q<.75 else 'c_241c38',(x,y,z),(t,t,t))
@mod
def vr_cubos0(m):
    r=m.r
    for k in range(46): q=k/46; t=r.choice((.35,.5,.7,1.0))*(1.15-q*.7); a=r.uniform(0,6.28); R_=r.uniform(0,2.4)*(1-q*.6); pix(m,round(math.cos(a)*R_*2)/2,q*5.5,round(math.sin(a)*R_*2)/2,t,r)
@mod
def vr_cubos1(m):
    r=m.r
    for i in range(-5,6):
        for j in range(-3,4):
            d=math.hypot(i/5,j/3); 
            if d<1 and r.random()<.8: h=max(.2,(1-d)*2.6*r.uniform(.4,1.2)); q=r.random(); m.cx(r.choice(VN) if q<.22 else 'c_0c0a14' if q<.8 else 'c_2a2044',(i*.7,0,j*.7),(.68,h,.68))
@mod
def vr_coluna(m):
    """feixe de pixéis a apagar o prédio para o céu"""
    r=m.r
    for k in range(120): y=30*(k/120)**1.25; R_=1.6+y*.07; a=r.uniform(0,6.28); q=r.uniform(.2,1); pix(m,math.cos(a)*R_*q,y,math.sin(a)*R_*q,r.uniform(.25,.9)*(1-y/48),r)
    m.cil('e_ff2ad4',(0,0,0),.28,30,6); m.torno('c_0c0a14',[(3.4,0),(3.0,.35),(2.2,.4),(2.2,0)],(0,0,0),12); m.toro('e_2affb0',(0,.42,0),2.6,.09,24,6)
@mod
def vr_erro(m):
    """placa de erro a pairar"""
    m.cx('c_0c0a14',(0,2.2,0),(5.4,3.2,.3),b=.08); [m.cx('e_ff2ad4',c,t) for c,t in(((0,2.2,.16),(5.4,.12,.06)),((0,5.28,.16),(5.4,.12,.06)),((-2.64,2.2,.16),(.12,3.2,.06)),((2.64,2.2,.16),(.12,3.2,.06)))]
    m.cx('e_ff2ad4',(0,4.7,.17),(5.2,.5,.05)); [m.cx('c_0c0a14',(1.6+i*.42,4.8,.21),(.28,.28,.05)) for i in range(3)]
    with m.em((-1.5,3.45,.18)): m.prisma('e_ffd23a',[(0,.95),(-.95,-.75),(.95,-.75)],.08); m.cx('c_0c0a14',(0,-.2,.05),(.2,.72,.08)); m.cx('c_0c0a14',(0,-.52,.05),(.2,.2,.08))
    [m.cx('e_2affb0',(-.1+w/2,4.05-i*.42,.17),(w,.2,.05)) for i,w in enumerate((2.3,1.7,2.1,1.0))]; r=m.r
    for _ in range(16): pix(m,r.choice((-1,1))*r.uniform(2.6,3.6),r.uniform(1.2,6),r.uniform(-.4,.4),r.uniform(.15,.5),r)
    m.cil('m_3a3a44',(0,0,0),.12,2.3,8); m.cil('c_0c0a14',(0,0,0),.8,.14,10)
if __name__=='__main__': fazer(sys.argv[1].split(',') if len(sys.argv)>1 else None)

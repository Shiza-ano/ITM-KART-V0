"""Gente de baixo custo para encher os sítios (22/12): grupos de pé, sentados na relva e sentados em bancada."""
from k56 import *
PELE=['e8b48a','c98a62','f0c8a4','8a5a3a','d8a078','5a3a28']; CAB=['2a1c14','4a2e1c','14100e','7a5030','c89a58','1c1c22']; CAL=['2c3a58','1e2026','4a5a78','6a5a48','3a3a40','8a7a64']
ROUPA=['f4f4f2','e8d24a','c8384a','2a4a8a','8ae0b8','1c1e26','7a2a3a','e88ab0','5a9a6a','3aa0c8','d87a3a','6a5ab0']
def pessoa(m,x,z,ry=0,modo=0,roupa=None,h=1.0,y=0):
    r=m.r; q=lambda l:'c_'+r.choice(l); pe,ca,cl,ro=q(PELE),q(CAB),q(CAL),'c_'+roupa if roupa else q(ROUPA)
    with m.em((x,y,z),ry,e=h*r.uniform(.94,1.06)):
        b=0
        if modo==0:
            for s in(-1,1): m.torno(cl,[(.075,.06),(.085,.45),(.1,.86)],(s*.1,0,0),6); m.cx('c_f0f0f0' if r.random()<.5 else 'c_22242a',(s*.1,0,.05),(.12,.09,.28))
            b=.84
        elif modo==1:   # sentado no chão, joelhos dobrados
            for s in(-1,1): m.tubo(cl,[(s*.11,.12,0),(s*.13,.45,.34),(s*.13,.08,.6)],.085,5)
        else:           # sentado num banco/degrau (assento em y=0)
            for s in(-1,1): m.tubo(cl,[(s*.11,.09,0),(s*.12,.1,.42),(s*.12,-.34,.46)],.085,5)
        with m.em((0,b,0),rx=-10 if modo==1 else 0,e=(1,1,.72)): m.torno(ro,[(.17,0),(.19,.12),(.215,.42),(.13,.56),(.06,.6)],n=8)
        o=b+.46; g=r.random()
        for s in(-1,1):
            if modo==0 and g<.25: m.tubo(ro,[(s*.2,o,0),(s*.32,o+.22,.06),(s*.26,o+.52,.06)],.055,5); m.esf(pe,(s*.26,o+.56,.06),.055,5,3)
            elif modo==0 and g<.5 : m.tubo(ro,[(s*.2,o,0),(s*.28,o-.24,.04),(s*.12,o-.2,.24)],.055,5); m.esf(pe,(s*.1,o-.18,.26),.055,5,3)
            else: m.tubo(ro,[(s*.2,o,0),(s*.27,o-.26,.02),(s*.24,o-.48 if modo==0 else o-.3,.1 if modo==0 else .26)],.055,5); m.esf(pe,(s*.24,o-.52 if modo==0 else o-.3,.12 if modo==0 else .3),.055,5,3)
        m.cil(pe,(0,b+.56,0),.055,.12,6); m.esf(pe,(0,b+.78,0),(.125,.15,.135),8,6)
        k=r.random(); m.esf(ca,(0,b+.82,-.025),(.14,.145,.14),8,5)
        if k<.4: m.torno(ca,[(.1,-.32),(.13,-.12),(.12,.02)],(0,b+.82,-.06),6)
        m.cx(ca,(0,b+.87,.1),(.2,.05,.05))
def grupo(nome,n,modo,roupas=None,raio=1.5):
    def f(m):
        for i in range(n):
            a=i*2.399; ra=raio*math.sqrt((i+.4)/n); x,z=math.cos(a)*ra,math.sin(a)*ra; pessoa(m,x,z,math.degrees(math.atan2(-x,-z))+m.r.uniform(-40,40) if modo==0 else m.r.uniform(-35,35),modo,m.r.choice(roupas) if roupas else None)
    f.__name__=nome; mod(f)
grupo('gt_pe0',5,0); grupo('gt_pe1',4,0); grupo('gt_pe2',7,0,None,2.1); grupo('gt_escola0',6,0,['1c2238','1c2238','f4f4f2','8ae0b8','c8384a','e8d24a'],1.8); grupo('gt_escola1',5,0,['7a2a3a','1c2238','f4f4f2','e88ab0'],1.6); grupo('gt_chao0',4,1,None,1.5); grupo('gt_chao1',3,1,None,1.2)
@mod
def gt_plateia(m):
    """três filas de cadeiras com alunos (virados para +z)"""
    for f in range(3):
        for k in range(8):
            x=-3.15+k*.9; z=-f*1.1
            m.cx('c_f0f0ee',(x,.42,z),(.46,.05,.44)); m.cx('c_f0f0ee',(x,.5,z-.22),(.46,.45,.04)); [m.cx('c_c8ccd0',(x+a,0,z+b),(.04,.42,.04)) for a in(-.2,.2) for b in(-.2,.2)]
            if m.r.random()<.8: pessoa(m,x,z,0,2,y=.42)

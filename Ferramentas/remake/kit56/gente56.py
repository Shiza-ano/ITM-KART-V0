"""Gente de baixo custo para encher os sítios (22/12): grupos de pé, sentados na relva e sentados em bancada."""
from k56 import *
PELE=['e8b48a','c98a62','f0c8a4','8a5a3a','d8a078','5a3a28']; CAB=['2a1c14','4a2e1c','14100e','7a5030','c89a58','1c1c22']; CAL=['2c3a58','1e2026','4a5a78','6a5a48','3a3a40','8a7a64']
ROUPA=['f4f4f2','e8d24a','c8384a','2a4a8a','8ae0b8','1c1e26','7a2a3a','e88ab0','5a9a6a','3aa0c8','d87a3a','6a5ab0']
AM=['ffd21f','f7c600','ffdc4a','f2b900','ffe27a']; COL=AM*5+['1c1e26','f4f4f2','2a3a66','1c1e26','5a9a6a']
def pessoa(m,x,z,ry=0,modo=0,roupa=None,h=1.0,y=0):
    """23/12: a gente do público é da família das personagens (cabeça grande, olhos, mãos redondas, ténis de sola branca, camisola com capuz ou t-shirt)."""
    r=m.r; q=lambda l:'c_'+r.choice(l); pe,ca,cl,ro=q(PELE),q(CAB),q(CAL),'c_'+roupa if roupa else q(ROUPA); ten=q(['f0f0f0','22242a','c8384a','e8e2d6']); esc='c_%02x%02x%02x'%tuple(int(int(ro[2+i:4+i],16)*.78) for i in(0,2,4))
    with m.em((x,y,z),ry,e=h*r.uniform(.92,1.1)):
        b=0; pose=r.random(); curto=r.random()<.45; pa=r.uniform(-.05,.05)
        if modo==0:
            for s in(-1,1):
                zz=s*pa; m.torno(cl,[(.088,.10),(.098,.32),(.118,.56)],(s*.105,0,zz),6); m.esf(ten,(s*.108,.075,zz+.045),(.082,.07,.145),6,3,de=-20); m.cx('c_f4f4f2',(s*.108,0,zz+.045),(.17,.05,.29))
            b=.52
        elif modo==1:
            for s in(-1,1): m.tubo(cl,[(s*.11,.12,0),(s*.14,.40,.26),(s*.14,.09,.46)],.095,6); m.esf(ten,(s*.14,.07,.53),(.08,.075,.13),7,4)
        else:
            for s in(-1,1): m.tubo(cl,[(s*.11,.09,0),(s*.12,.11,.34),(s*.12,-.26,.38)],.095,6); m.esf(ten,(s*.12,-.31,.44),(.08,.075,.13),7,4)
        with m.em((0,b,0),rx=-8 if modo==1 else 0,e=(1,1,.78)): m.torno(ro,[(.19,0),(.215,.05),(.225,.2),(.19,.40),(.10,.50),(.05,.52)],n=8); m.torno(esc,[(.196,-.012),(.222,-.005),(.222,.045)],n=8)
        if r.random()<.35: m.torno(esc,[(.16,.40),(.20,.45),(.15,.53),(.09,.52)],(0,b,-.03),7)      # capuz
        o=b+.40
        for s in(-1,1):
            if modo==0 and pose<.30: L=[(s*.19,o,0),(s*.33,o+.16,.04),(s*.38,o+.40,.05)]             # braços no ar
            elif modo==0 and pose<.42 and s>0: L=[(s*.19,o,0),(s*.36,o+.10,.06),(s*.34,o+.36,.10)]   # acena
            elif modo==0 and pose<.62: L=[(s*.19,o,0),(s*.29,o-.17,.06),(s*.10,o-.16,.27)]           # palmas
            elif modo==0 and pose<.72: L=[(s*.19,o,0),(s*.33,o-.17,-.02),(s*.21,o-.30,.10)]          # mãos na anca
            elif modo==0: L=[(s*.19,o,0),(s*.27,o-.18,.0),(s*.27,o-.36,.05)]
            else: L=[(s*.19,o,0),(s*.28,o-.18,.06),(s*.20,o-.24,.26)]
            A_=lambda k:tuple(L[1][i]*(1-k)+L[2][i]*k for i in range(3))
            if curto: m.tubo(ro,[L[0],L[1]],.078,5,raios=[.075,.082]); m.tubo(pe,[L[1],L[2]],.05,5)
            else: m.tubo(ro,L,.07,5,raios=[.075,.072,.06])
            m.esf(pe,L[2],.066,5,4)
        c=b+.78; m.cil(pe,(0,b+.48,0),.06,.1,7); m.esf(pe,(0,c,0),(.235,.245,.225),10,7)              # cabeça grande
        for s in(-1,1): m.esf('c_16161c',(s*.085,c+.005,.205),(.030,.043,.02),6,3); m.esf(pe,(s*.232,c-.01,0),(.03,.05,.04),4,3)
        m.cx('c_7a3a34',(0,c-.10,.196),(.075,.018,.02))
        k=r.random()
        m.esf(ca,(0,c+.045,-.030),(.252,.232,.232),10,4,de=-14)
        if k<.38: m.torno(ca,[(.13,-.34),(.21,-.16),(.225,.05)],(0,c,-.075),9)                        # comprido
        elif k<.55: m.esf(ca,(0,c+.27,-.06),.095,8,5)                                                # carrapito
        elif k<.75:                                                                                  # boné
            cb=q(ROUPA); m.esf(cb,(0,c+.065,-.015),(.262,.232,.25),10,4,de=4); m.cx(cb,(0,c+.075,.27),(.27,.03,.17),b=.012,rx=8)
        else:
            for i in range(5): m.esf(ca,((i-2)*.085,c+.215-abs(i-2)*.03,.085),(.075,.06,.09),5,3)       # franja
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
            if m.r.random()<.86: pessoa(m,x,z,0,2,m.r.choice(COL),y=.42)
# 23/12: gente do Colégio de Gaia — quase toda de amarelo (a cor do colégio), alguma de preto, branco e azul-escuro e só um ou outro de verde
grupo('gt_col0',6,0,COL,1.6); grupo('gt_col1',4,0,COL,1.2); grupo('gt_col2',8,0,COL,2.1); grupo('gt_col3',5,1,COL,1.7)

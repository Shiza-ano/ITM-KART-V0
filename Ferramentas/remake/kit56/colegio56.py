"""COLÉGIO DE GAIA (Rua Pádua Correia) — peças: ala do pátio, corpo central com escadaria, corredor por dentro, capela, tendas, bancada, piscina."""
from k56 import *
MENTA,BR,GRA,TEL,VD,VID='f_k5_reboco@aec6b8','c_f4f4ee','f_granito@d8d4cc','f_telha','c_24543f','v_3a4c56'
HP=3.7
PIL,BET,PED='f_k5_reboco@4a4c48','f_k5_reboco@d4d4cc','f_granito@e4d4cc'
def pilares(m,w,n,H,mat='c_2e3c36',l=.34,z=.16):
    for i in range(n+1): m.cxf(mat,(max(-w/2+l/2,min(w/2-l/2,-w/2+w/n*i)),0,z),(l,H,.42))
def fachada(m,w,y0,andares,n,base=False):
    """fachada do PÁTIO (+z): faixas verde e branca, janelas em banda com estores brancos meio descidos, pilares verde-escuros"""
    p=w/n; r=m.r
    with m.em((0,y0,0)):
        m.parede(MENTA,w,HP*andares,[(p*i+.42,HP*f+1.15,p-.84,1.6) for f in range(andares) for i in range(n)],.28,'c_8a948e',vidro=VID,barras=(3,0)); pilares(m,w,n,HP*andares)
        for f in range(andares):
            y=HP*f; m.cxf('c_f2f3ee',(0,y+.28,.05),(w,.82,.14)); m.cxf('c_d8dcd4',(0,y+2.8,.12),(w,.14,.5)); m.cxf('c_f2f3ee',(0,y+HP-.32,.05),(w,.32,.14))
            for i in range(n):
                if r.random()<.4: h=r.choice((.45,.6,.9)); m.cxf('c_f6f6f2',(-w/2+p*(i+.5),y+1.15+1.6-h,-.06),(p-.9,h,.08))
def rua_f(m,w,n,porta=False):
    """fachada da RUA PÁDUA CORREIA (+z): pilares escuros rugosos, faixas de betão, janelas altas aos pares, tijolo de vidro e pedra rosada em baixo"""
    p=w/n; V=[]
    for f in(1,2,3):
        for i in range(n):
            if porta and i>=n-2: V.append((p*i+.35,HP*f+1.25,p-.7,1.5)); continue
            for k in(0,1): V.append((p*i+.55+k*(p-1.1)/2+.12,HP*f+.55,(p-1.1)/2-.34 if p<4 else .85,2.45))
    m.parede('f_k5_reboco@b4c2b6',w,HP*4,V,.24,'c_9aa09c',vidro='v_4a5c66',barras=(0,2)); pilares(m,w,n,HP*4,PIL,.5,.2)
    for f in(1,2,3): m.cxf(BET,(0,HP*f-.2,.16),(w,.5,.62)); m.cxf(BET,(0,HP*f-.62,.06),(w,.42,.2))
    m.cxf(BET,(0,HP*4-.4,.1),(w,.4,.4))
    for i in range(n):
        x=-w/2+p*(i+.5); m.cxf(PED,(x,0,.03),(p-.5,1.75,.12)); m.cxf(BET,(x,1.75,.05),(p-.5,.16,.2)); m.cxf('v_8a9a90',(x,1.95,.02),(p-.55,1.1,.1))
        for k in range(int((p-.5)/.3)): m.cxf('c_b8c0b4',(x-(p-.5)/2+.15+k*.3,1.95,.08),(.03,1.1,.03))
        for k in range(1,4): m.cxf('c_b8c0b4',(x,1.95+k*.28,.08),(p-.55,.03,.03))
    if porta:
        x=w/2-p*1.5; m.cxf('c_1a1c20',(x,0,.1),(p-.7,2.95,.1)); m.cxf(PED,(x,2.95,.12),(p-.4,.25,.2))
        for k in range(12): m.cxf('c_1e3f8a',(x-(p-.8)/2+.1+k*(p-.9)/11,.05,.2),(.05,2.8,.05))
        for y in(.1,1.0,1.9,2.8): m.cxf('c_1e3f8a',(x,y,.2),(p-.8,.06,.05))
        texto(m,'c_f0ece0','166',(x-p*.62,2.2,.2),.34)
def cobertura(m,w,d,al=2.9): m.cx('c_e8e6de',(0,HP*4,0),(w+.9,.35,d+1.8),b=.05); m.telhado2(TEL,w,d,al,(0,HP*4+.35,0),.8,'f_k5_reboco@b4c2b6')
def topos(m,w,d,creche=False):
    for s in(-1,1):
        with m.em((s*w/2,0,0),90*s):
            m.parede('f_k5_reboco@b4c2b6',d,HP*4,[],.2); [m.cxf(PIL,(x,0,.06),(.5,HP*4,.2)) for x in(-d/2+.25,d/2-.25)]; [m.cxf(BET,(0,HP*f-.2,.1),(d+.2,.4,.4)) for f in(1,2,3)]; [m.cxf('c_2a3036',(x,HP*4+.75,.04),(.55,.55,.06)) for x in(-1,1)]
@mod
def cg_ala(m):
    """ala do pátio: 24 m, 4 pisos, telhado de telha, alpendre em baixo"""
    w,d=24,11
    for ry in(0,180):
        with m.em((math.sin(math.radians(ry))*d/2,0,math.cos(math.radians(ry))*d/2),ry): fachada(m,w,0,4,6)
    topos(m,w,d); cobertura(m,w,d)
    m.cx('c_c8d0c0',(0,3.25,d/2+1.3),(w,.16,2.6),rx=4); m.cx('c_5a6a60',(0,3.1,d/2+2.55),(w,.22,.1)); [m.cil('c_2e3c36',(x,0,d/2+2.4),.08,3.15,8) for x in(-11.6,-7,-2.3,2.3,7,11.6)]
@mod
def cg_rua(m):
    """bloco da rua (24 m): fachada da Rua Pádua Correia para +z, pátio para -z"""
    w,d=24,11
    with m.em((0,0,d/2)): rua_f(m,w,6)
    with m.em((0,0,-d/2),180): fachada(m,w,0,4,6)
    topos(m,w,d); cobertura(m,w,d); [m.tubo('c_4a6a5e',[(x,HP*4,d/2+.55),(x,HP*4-.4,d/2+.5),(x,0,d/2+.5)],.07,5) for x in(-8,8)]; [m.tubo('m_e0e4e8',[(-1.6+i*.9,HP-.1,d/2+.55),(-1.6+i*.9,HP*2+.6,d/2+.95)],.03,4) for i in range(5)]
@mod
def cg_rua166(m):
    """bloco da rua com a entrada n.º 166 (grade azul)"""
    w,d=24,11
    with m.em((0,0,d/2)): rua_f(m,w,6,True)
    with m.em((0,0,-d/2),180): fachada(m,w,0,4,6)
    topos(m,w,d); cobertura(m,w,d)
@mod
def cg_mural(m):
    """muro da rua com o mural de azulejo azul e formas cor de areia (12 m, frente +z)"""
    m.cx('f_k5_reboco@b8b4a8',(0,0,0),(12,2.2,.5)); m.cx('c_6f88a4',(0,2.2,0),(12,1.9,.4)); m.cx('c_e4e4de',(0,4.1,0),(12.1,.1,.9)); r=m.r
    for i in range(25): m.cx('c_5f7894',(-6+i*.5,2.2,.205),(.02,1.9,.01))
    for j in range(1,4): m.cx('c_5f7894',(0,2.2+j*.48,.205),(12,.02,.01))
    for i in range(15):
        x=-5.5+i*.78; y=2.35+r.uniform(0,.15); C='c_c8b894'; m.tubo(C,[(x,y,.2),(x+r.uniform(-.2,.2),y+.5,.2),(x+r.uniform(-.25,.25),y+1.0,.2),(x+r.uniform(-.1,.1),y+1.45,.2)],r.uniform(.09,.16),5); m.esf(C,(x+r.uniform(-.2,.2),y+r.uniform(.3,1.3),.2),(r.uniform(.18,.3),r.uniform(.12,.28),.05),9,5); m.tubo(C,[(x,y+.7,.2),(x+.35,y+.85,.2),(x+.4,y+1.2,.2)],.08,5)
    m.cx('c_3a4640',(3.6,0,.1),(1.3,2.0,.36))
@mod
def cg_gradim(m):
    """gradeamento de tubo do passeio (8 m)"""
    for k in range(3): x=-4+k*2.68; m.tubo('m_9aa0a4',[(x,0,0),(x,.9,0),(x+.08,1.0,0),(x+2.4,1.0,0),(x+2.48,.9,0),(x+2.48,0,0)],.035,5); m.cil('m_9aa0a4',(x+1.24,0,0),.03,1.0,5)
@mod
def cg_tras(m):
    """bloco das traseiras: verde-acinzentado liso, muitas janelas pequenas, telhado vermelho (30 x 12)"""
    P='f_k5_reboco@9aa694'; m.predio(30,HP*4,12,lambda l,L:dict(mat=P,vaos=[((L/n_)*i+.35,HP*f+1.2,L/n_-.7,1.35) for n_ in((15 if l in(0,2) else 4),) for f in range(4) for i in range(n_) if l in(0,2) or i in(0,3)],esp=.2,aro='c_e4e6e0',vidro=VID,barras=(1,1)))
    m.cx('c_d8d8d0',(0,HP*4,0),(30.6,.25,13),b=.04); m.telhado2(TEL,30,12,2.8,(0,HP*4+.25,0),.5,P); m.cx('c_1e4a4a',(4,0,6.05),(3,3.2,.12))
@mod
def cg_barreira(m):
    """barreira acústica axadrezada da via rápida (8 m)"""
    m.cx('f_betao',(0,0,0),(8,.5,.4))
    for i in range(8):
        for j in range(4):
            c='c_'+m.r.choice(['34383a']*9+['6a2a30','6a7a4a','8a9298']); m.cx(c,(-3.5+i,.5+j,0),(.98,.98,.25))
            for k in range(4): m.cx('c_1e2224',(-3.5+i+(0 if (i+j)%2 else -.36+k*.24),.5+j+(.1+k*.24 if (i+j)%2 else .02),.13),((.94,.05,.03) if (i+j)%2 else (.05,.94,.03)))
def corpo(m,letras=True):
    """corpo central do pátio: centro recuado com as duas portas de madeira entre colunas, dois blocos laterais salientes, faixas brancas, escadaria de granito em dois lanços"""
    w,H=20,HP*4; W='c_f2f3ee'
    m.cx(MENTA,(0,0,-2.5),(w,H,5)); [m.cx(MENTA,(s*7.6,0,.9),(4.8,H,2.0)) for s in(-1,1)]
    for k,(y,h) in enumerate(((2.05,.75),(5.6,.85),(9.3,.85),(12.6,.45))):
        m.cx(W,(0,y,.06),(10.5,h,.2)); [m.cx(W,(s*7.6,y,.96),(4.95,h,2.08)) for s in(-1,1)]
    m.cx('c_e8e6de',(0,H,-.6),(w+1,.4,6.4),b=.05); m.telhado2(TEL,w,8,2.4,(0,H+.4,-1.6),.5,MENTA)
    for f in range(4):
        for s in(-1,1): y=[.4,3.7,7.2,10.7][f]; m.cxf('c_c8ccc4',(s*7.6,y,1.92),(1.9,1.5,.08)); m.cxf(VID,(s*7.6,y+.1,1.95),(1.7,1.3,.08)); [m.cxf('c_c8ccc4',(s*7.6+a,y+.1,2.0),(.06,1.3,.05)) for a in(-.4,.4)]
    m.cxf('c_c8ccc4',(0,7.1,.02),(5.4,1.8,.12)); m.cxf(VID,(0,7.2,.08),(5.2,1.6,.1)); [m.cxf('c_c8ccc4',(-2.6+k*1.3,7.2,.14),(.07,1.6,.05)) for k in range(5)]; [m.cxf('c_f6f6f2',(x,10.8,.05),(1.7,1.4,.1)) for x in(-3,0,3)]
    # portas entre colunas de granito
    m.cxf('f_granito@c8c0b0',(0,2.4,.1),(6.6,3.4,.3)); [m.cxf('f_k5_tabuas@5a2e20',(s*1.65,2.4,.3),(2.1,3.0,.14)) for s in(-1,1)]
    for s in(-1,1):
        for i in range(2):
            for j in range(4): m.cxf('v_8a5a48',(s*1.65-.45+i*.9,2.65+j*.68,.38),(.55,.5,.05))
    for x in(-3.1,-.28,.28,3.1): m.cil('f_granito@d8d0c0',(x,2.4,.55),.2,3.0,10)
    m.cx('f_granito@d8d0c0',(0,5.4,.5),(7,.35,1.0),b=.04)
    # escadaria: patamar, lanço estreito, patamar largo
    G='f_granito@c4c2bc'; m.cx(G,(0,0,1.6),(7.4,2.4,2.6))
    for k in range(9): m.cx(G,(0,0,2.9+k*.36+.18),(6.4,2.4-.17*(k+1)+.02,.37))
    for k in range(4): m.cx(G,(0,0,3.6-k*.2+1.6),(15.5-k*1.1,.21*(k+1),6.4-k*1.0+.2)) 
    for s in(-1,1): m.prisma(G,[(1.0,3.2),(1.0,0),(6.2,0),(6.2,1.5)],.55,(s*3.5,0,0),ry=-90); m.esf('f_k5_pedra@d8d4cc',(s*3.5,1.85,5.9),.42,14,9); m.cx('f_k5_pedra@4f7a3a',(s*3.5,3.1,1.6),(.6,.5,1.2),b=.15)
    if letras: texto(m,'c_123a5c','COLÉGIO DE GAIA',(0,9.44,.2),.6)
FN={'C':'111 100 100 100 111','O':'111 101 101 101 111','L':'100 100 100 100 111','É':'111 100 110 100 111','E':'111 100 110 100 111','G':'111 100 101 101 111','I':'1 1 1 1 1','D':'110 101 101 101 110','A':'111 101 111 101 101','B':'110 101 110 101 111','P':'111 101 111 100 100','V':'101 101 101 101 010','N':'1001 1101 1111 1011 1001','T':'111 010 010 010 010','R':'111 101 110 101 101','S':'111 100 111 001 111','F':'111 100 110 100 100','U':'101 101 101 101 111','M':'10001 11011 10101 10001 10001','Q':'111 101 101 111 001','Z':'111 001 010 100 111','H':'101 101 111 101 101','K':'101 101 110 101 101','0':'111 101 101 101 111','1':'01 11 01 01 01','9':'111 101 111 001 111','2':'111 001 111 100 111','Ó':'111 101 101 101 111','Ã':'111 101 111 101 101','Ç':'111 100 100 100 111','X':'101 101 010 101 101','W':'10001 10001 10101 11011 10001','J':'011 001 001 101 111','Á':'111 101 111 101 101','·':'0 0 1 0 0'}
def texto(m,mat,s,c,h=.6,esp=.06):
    """letras de bloco viradas a +z, centradas em c (c = base)"""
    u=h/5; L=[(FN[x].split() if x in FN else None) for x in s]; W=sum((len(l[0])+1 if l else 2)*u for l in L)-u; x=c[0]+W/2   # +z visto de frente: x decresce para a direita do observador
    for l in L:
        if l is None: x-=2*u; continue
        for j,ln in enumerate(l):
            i=0
            while i<len(ln):
                if ln[i]=='1':
                    k=i
                    while k<len(ln) and ln[k]=='1': k+=1
                    m.cxf(mat,(x-(i+k)/2*u,c[1]+(4-j)*u,c[2]),((k-i)*u,u*1.02,esp)); i=k
                else: i+=1
        x-=(len(l[0])+1)*u
@mod
def cg_corpo(m): corpo(m)
@mod
def cg_tunel(m):
    """8,3 m de edifício com o corredor do Setor D por dentro (vão de 15,8 m) e 3 pisos por cima; a pista corre em z"""
    L=8.3; a=7.9; b=9.1; h=5.0
    for s in(-1,1):
        x=s*a; ry=-90*s
        with m.em((x,0,0),ry):   # parede de dentro (+z local = para a pista)
            m.cx('f_k5_reboco@d4e6da',(0,0,-.2),(L,h,.4)); m.cxf('c_7fae8a',(0,0,.0),(L,1.15,.08)); m.cxf('c_f4f4ee',(0,1.15,.0),(L,.09,.12)); m.cxf('c_5a7a68',(0,0,.0),(L,.16,.14)); m.cxf('c_f4f4ee',(0,h-.4,0),(L,.4,.16))
        with m.em((s*b,0,0),90*s): fachada(m,L,0,4,2)
        m.cx('f_betao',(s*(a+.62),h-.02,0),(1.2,.1,L))
        for z in(-L/2+.02,L/2-.02): m.cx(MENTA,(s*(a+.6),0,z),(1.3,h,.06))
    m.cx('c_f2efe6',(0,h,0),(2*b,.45,L)); [m.cx('f_piso_escola',(q*6.9,-.02,0),(2.2,.09,L)) for q in(-1,1)]; m.cx('e_fffbe8',(0,h-.1,0),(3.4,.12,1.3)); [m.cx('e_fffbe8',(x,h-.1,0),(1.2,.12,1.3)) for x in(-5,5)]; [m.cx('c_dcd8cc',(0,h-.22,z),(2*a,.24,.35)) for z in(-L/2+.18,L/2-.18)]
    for z in(-L/2+.05,L/2-.05): m.cx(MENTA,(0,h+.45,z),(2*b,HP*4-h-.45,.1))
    with m.em(ry=90): m.cx(BR,(0,HP*4,0),(L+.1,.5,2*b+1.6)); m.telhado2(TEL,L,2*b,4.2,(0,HP*4+.5,0),.5,'f_k5_reboco@bcd0c2')
@mod
def cg_portal(m):
    """boca do corredor: arco de granito com o nome do setor (a pista passa em z)"""
    for s in(-1,1): m.cx(GRA,(s*8.5,0,0),(1.7,5.4,1.2),b=.08)
    m.cx(GRA,(0,5.0,0),(18.7,1.5,1.2),b=.08); 
    for ry in(0,180):
        with m.em((0,0,0),ry): m.cxf(VD,(0,5.15,.58),(9,1.15,.1)); texto(m,'c_ffffff','SETOR D',(0,5.4,.66),.62)
@mod
def cg_cacifos(m):
    """fila de cacifos azuis com um aberto, mochila no chão (frente +z, 3,6 m)"""
    for i in range(8):
        x=-1.58+i*.45
        for j in(0,1): m.cx('c_2f5ca8' if (i+j)%5 else 'c_e8a83a',(x,.08+j*.98,0),(.43,.95,.5),b=.015); [m.cxf('c_1e3c74',(x,.6+j*.98+k*.07,.25),(.24,.025,.02)) for k in range(3)]; m.cxf('m_c8ccd2',(x+.15,.45+j*.98,.25),(.04,.12,.04))
    m.cx('c_1e2a44',(0,0,0),(3.65,.08,.48)); m.cx('c_d8d2c4',(0,2.04,0),(3.7,.06,.54)); m.cx('c_c8384a',(1.2,0,.5),(.42,.55,.28),b=.1); m.cx('c_8a2030',(1.2,.08,.66),(.3,.24,.08),b=.03)
@mod
def cg_capela(m):
    """capela nova (2017): branca, telhado de duas águas, torre sineira"""
    m.predio(11,7,18,lambda l,L:dict(mat='f_k5_reboco@f6f3ea',vaos=[(L/2-1.3,.05,2.6,4.2,'p','f_k5_tabuas@6a4426')] if l==0 else [(2.2+i*3.6,1.4,1.1,4,'a') for i in range(4)] if l in(1,3) else [],esp=.35,moldura='f_granito@d8d4cc'))
    m.telhado2('f_telha@a8584a',18,11,3.6,(0,7,0),.6,'f_k5_reboco@f6f3ea',ry=90); m.cx('f_k5_reboco@f6f3ea',(6.4,0,7),(2.8,13,2.8)); [m.cx('f_granito@d8d4cc',(6.4,y,7),(3.1,.35,3.1)) for y in(9.4,13)]; m.telhado4('f_telha@a8584a',2.8,2.8,2.2,(6.4,13.4,7),.25); m.cx('m_d8b45a',(6.4,15.5,7),(.14,1.8,.14)); m.cx('m_d8b45a',(6.4,16.5,7),(.9,.14,.14)); m.torno('m_b8862a',[(.55,0),(.42,.3),(.3,.75),(0,.9)],(6.4,10.6,8.45),12)
    m.cx('m_d8b45a',(0,8,9.12),(.2,1.9,.1)); m.cx('m_d8b45a',(0,9.1,9.12),(1.2,.2,.1)); [m.cx('f_granito@dcd8d0',(0,0,9.4+k*.4),(5-k*.0,.45-.15*k,.42)) for k in range(3)]
@mod
def cg_tenda(m):
    """tenda branca da ExpoColgaia (4 m) com balcão de madeira, cartazes e alunos"""
    import gente56 as g
    for x in(-2,2):
        for z in(-2,2): m.cil('c_f4f4f4',(x,0,z),.05,2.5,6)
    P=[(2.1,2.5,2.1),(2.1,2.5,-2.1),(-2.1,2.5,-2.1),(-2.1,2.5,2.1)]
    for i in range(4):
        a,b=A(P[i]),A(P[(i+1)%4]); t=lambda q,k:A([q[0]*(1-k),2.5+1.5*k**1.9,q[2]*(1-k)])
        for k in range(4): k0,k1=k/4,(k+1)/4; m.quad('c_fdfdfb',t(a,k0),t(b,k0),t(b,k1),t(a,k1)); m.quad('c_e8e8e4',t(a,k1),t(b,k1),t(b,k0),t(a,k0))
        m.quad('c_fdfdfb',a+[0,-.35,0],b+[0,-.35,0],b,a); m.quad('c_f0f0ec',a,b,b+[0,-.35,0],a+[0,-.35,0])
    m.cx('f_k5_tabuas@c88a4c',(0,0,-1.95),(4,2.4,.08)); [m.cx('f_k5_tabuas@c88a4c',(x,0,-.9),(.08,2.4,2.1)) for x in(-1.96,1.96)]; m.cx('f_k5_tabuas@b87a40',(0,0,1.3),(3.4,.95,.6)); m.cx('c_f4f2ec',(0,.95,1.3),(3.6,.06,.75))
    for i,c in enumerate(('3aa0c8','e8d24a','c8384a','5a9a6a','f4f4f2')): m.cxf('c_'+c,(-1.5+i*.75,1.25+.15*(i%2),-1.9),(.58,.8,.03)); m.cxf('c_ffffff',(-1.5+i*.75,1.32+.15*(i%2),-1.87),(.44,.3,.02))
    m.cx('c_1c1e26',(-1,1.01,1.25),(.5,.34,.03)); m.cx('e_8ad0ff',(-1,1.04,1.27),(.45,.28,.02)); m.cx('c_c8384a',(.9,1.01,1.3),(.3,.22,.3),b=.04); g.pessoa(m,-.6,.4,0,0); g.pessoa(m,.9,.2,20,0)
@mod
def cg_bancada(m):
    """bancada do campo com cobertura (18 m), frente +z"""
    import gente56 as g
    for i in range(5): m.cx('f_betao@d8d4cc',(0,0,-i*.85),(18,.45+i*.42,.86)); m.cx('c_7fae8a' if i%2 else 'c_f4f4ee',(0,.45+i*.42,-i*.85-.1),(17.4,.08,.42))
    for i in range(5):
        for k in range(17):
            if m.r.random()<.3: g.pessoa(m,-8+k,-i*.85-.1,0,2,y=.53+i*.42)
    for x in(-8.6,-2.9,2.9,8.6): m.tubo('c_24543f',[(x,0,-4),(x,5,-4.2),(x,5.6,.9)],.12,6)
    m.quad('c_e8ece8',(9,5.7,1.2),(9,5.05,-4.6),(-9,5.05,-4.6),(-9,5.7,1.2)); m.quad('c_c8d0cc',(-9,5.68,1.2),(-9,5.03,-4.6),(9,5.03,-4.6),(9,5.68,1.2)); m.cx('c_24543f',(0,5.45,1.2),(18.1,.3,.1))
@mod
def cg_baliza(m):
    for x in(-3.66,3.66): m.cil('c_f8f8f8',(x,0,0),.07,2.44,8); m.tubo('c_d8dce0',[(x,2.44,0),(x,2.3,-.9),(x,0,-2)],.03,4)
    m.cx('c_f8f8f8',(0,2.4,0),(7.46,.13,.13)); 
    for i in range(16): x=-3.66+i*.488; m.tubo('c_e8ecf0',[(x,2.44,0),(x,2.3,-.9),(x,0,-2)],.012,3)
    for y,z in((.5,-1.8),(1,-1.55),(1.5,-1.3),(2,-1.03)): m.cx('c_e8ecf0',(0,y,z),(7.3,.02,.02))
@mod
def cg_piscina(m):
    """piscina coberta: tanque, pistas e nave de vidro (24 x 16)"""
    m.cx('f_azulejo_balneario',(0,0,0),(24,.35,16)); m.cx('f_azulejo_balneario@a8e0f0',(0,.3,0),(18,.09,10)); m.cx('v_4ac0e0',(0,.4,0),(17.6,.04,9.6)); [m.cx('c_e84a3a' if z else 'c_f4d03a',(0,.44,z),(17.4,.06,.1)) for z in(-3,-1,1,3)]
    for x in range(-12,13,4): m.tubo('c_f4f4f2',[(x,0,-8),(x,4.4,-8)]+[(x,4.4+3*math.sin(math.pi*t),-8+16*t) for t in np.linspace(.1,.9,7)]+[(x,4.4,8),(x,0,8)],.16,6)
    m.grelha('v_a8d8e8',lambda u,v:(-12+24*v,4.4+3*math.sin(math.pi*u),-8+16*u),10,1); m.cx('v_a8d8e8',(0,.35,-8),(24,4,.06)); [m.cx('c_7fae8a',(0,y,z),(24.2,.25,.2)) for y in(.3,4.3) for z in(-8,8)]
    for i in range(4): m.cx('c_f4f4f2',(-9.8,.35,-3+i*2),(.7,.6,.7),b=.05); m.cx('c_24436b',(-9.8,.95,-3+i*2),(.8,.06,.8))
@mod
def cg_grade(m):
    """vedação verde do campo (6 m x 3,4)"""
    for x in(-3,0,3): m.cil('c_2f6a4a',(x,0,0),.05,3.4,6)
    for y in(.05,1.7,3.35): m.cx('c_2f6a4a',(0,y,0),(6,.05,.05))
    for i in range(20): m.cx('c_4a8a64',(-3+i*.316,0,0),(.015,3.4,.015))
    for i in range(11): m.cx('c_4a8a64',(0,.3*i,0),(6,.015,.015))
@mod
def cg_canteiro(m):
    """canteiro redondo de granito com banco à volta e flores"""
    m.torno(GRA,[(2.6,0),(2.6,.5),(2.2,.5),(2.2,.62),(1.9,.62),(1.9,.5)],n=20); m.cil('f_relva',(0,.45,0),1.95,.12,20)
    for i in range(16): a=i*2.4; r=1.7*math.sqrt(i/16); m.esf('c_'+m.r.choice(['e85a7a','f4d03a','f8f8f0','b05ad0']),(math.cos(a)*r,.72,math.sin(a)*r),.13,5,4)
@mod
def cg_estatua(m):
    """arcos azuis entrelaçados do adro"""
    m.cx(GRA,(0,0,0),(2.6,.4,2.6),b=.06)
    for a in(0,60,120):
        with m.em((0,2.3,0),a,rx=90): m.toro('m_2f6bea',(0,0,0),1.7,.16,24,8)

@mod
def cg_xadrez(m):
    """tabuleiro de xadrez gigante pintado no pátio, com peças de meio metro"""
    for i in range(8):
        for j in range(8): m.cx('c_f2f0ea' if (i+j)%2 else 'c_22242a',(-3.5+i,0,-3.5+j),(1,.04,1))
    def peca(x,z,c,t):
        h=[.55,.75,.95,1.1][t]; m.torno('c_'+c,[(.3,0),(.3,.1),(.16,.2),(.11,h*.6),(.2,h*.68),(.09,h*.76)],(x,.04,z),10); m.esf('c_'+c,(x,.04+h*.86,z),h*.17,8,6)
        if t==3: m.cx('c_'+c,(x,.04+h,z),(.06,.24,.06)); m.cx('c_'+c,(x,.12+h,z),(.18,.06,.06))
        if t==2: m.torno('c_'+c,[(.16,0),(.2,.16)],(x,h*.92,z),8)
    for i in range(8): peca(-3.5+i,-3.5,'f8f6f0',[2,1,1,3,2,1,1,2][i]); peca(-3.5+i,3.5,'2a2c34',[2,1,1,3,2,1,1,2][i])
    for x,z in((-3.5,-2.5),(-2.5,-1.5),(-.5,.5),(1.5,-2.5),(2.5,-.5)): peca(x,z,'f8f6f0',0)
    for x,z in((-3.5,2.5),(-1.5,1.5),(.5,1.5),(1.5,2.5),(3.5,.5)): peca(x,z,'2a2c34',0)
@mod
def cg_jogo(m):
    """jogo da macaca e caracol às cores pintados no chão (como na foto do pátio)"""
    C=['e8483a','f2b41e','3aa0c8','5ab05a','e88ab0','8a5ac8']
    for i in range(12): m.cx('c_'+C[i%6],(-6+i,0,0),(.92,.035,1.6)); m.cx('c_ffffff',(-6+i,.02,0),(.3,.03,.5))
    for k in range(20): a=k*.55; r_=.5+k*.14; m.cx('c_'+C[k%6],(10+math.cos(a)*r_,0,math.sin(a)*r_),(.7,.035,.55),ry=-math.degrees(a))
@mod
def cg_vaso(m): m.torno('c_2a2c32',[(.42,0),(.6,.9),(.66,.95),(.5,.95)],n=14); m.torno('f_k5_pedra@3f7a3a',[(.2,.9),(.85,1.3),(.7,2.1),(.35,2.9),(0,3.3)],n=10)
@mod
def cg_arvore(m):
    """plátano do pátio: tronco inclinado, copa larga em cachos"""
    m.tubo('f_k5_tabuas@6a5444',[(0,-.2,0),(.1,1.6,.05),(.0,3.2,.1)],.2,8); [m.tubo('f_k5_tabuas@6a5444',[(0,2.6,.1),(math.cos(a)*1.3,4.1,math.sin(a)*1.3)],.1,5) for a in(0,1.6,3.1,4.7)]
    for i in range(15): a=i*2.4; q=2.1*math.sqrt(i/15); m.pedra('c_'+m.r.choice(['4a7a38','5a8a40','3f6e34','6a9a48']),(math.cos(a)*q,4.5+m.r.uniform(-.3,.9)-q*.18,math.sin(a)*q),(1.25,.85,1.25),i+3,1)

@mod
def cg_gate(m):
    """portão do colégio: dois pilares de granito, grade azul aberta e o nome por cima (a pista passa em z)"""
    for s in(-1,1): m.cx(GRA,(s*9,0,0),(1.5,6.2,1.5),b=.08); m.cx(BET,(s*9,6.2,0),(1.9,.3,1.9),b=.05); m.esf('f_granito@e4e0d8',(s*9,6.95,0),.5,12,8); [m.cx('c_1e3f8a',(s*8.1,.1,.8+k*.34),(.07,3.4,.07)) for k in range(12)]; [m.cx('c_1e3f8a',(s*8.1,y,2.7),(.1,.1,4.0)) for y in(.2,1.8,3.4)]
    m.cx('c_123a5c',(0,5.0,0),(16.6,1.3,.4),b=.06)
    for ry in(0,180):
        with m.em((0,0,0),ry): texto(m,'c_ffffff','COLÉGIO DE GAIA',(0,5.3,.23),.72)

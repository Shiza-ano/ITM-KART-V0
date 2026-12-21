import re
s=open('novo.py').read()
def r(a,b):
    global s
    assert a in s,a; s=s.replace(a,b)
i=s.index("def cab0(p):"); j=s.index("def nariz(p):"); s=s[:i]+"def cab0(p): return ell(p,(0,1.35,0),(.37,.34,.34))\n"+s[j:]
i=s.index("def cabS(p):"); j=s.index("PELE,PELE2,PELE3="); s=s[:i]+"def cabS(p): return cab0(p)\n"+s[j:]
r("hx('#ab6f47')","hx('#a86c45')")
i=s.index("    c=mix(np.tile(PELE,(len(v),1)),PELE2,.55*ss(1.2,1.03,y))"); j=s.index("    # fade: rente"); s=s[:i]+"    c=np.tile(PELE,(len(v),1))\n"+s[j:]
r("ell(np.abs(v)*[1,1,0]+v*[0,0,1],(.36,1.345,-.015),(.04,.08,.06))","ell(np.abs(v)*[1,1,0]+v*[0,0,1],(.355,1.33,-.01),(.042,.064,.05))")
r("c2=np.array([0,1.365,-.005]);R2=np.array([.355,.328,.328])","c2=np.array([0,1.35,0.]);R2=np.array([.372,.342,.342])")
r("novo.pkl","junto.pkl"); open('junto.py','w').write(s)
c=open('cena.py').read()
def q(a,b):
    global c
    assert a in c,a; c=c.replace(a,b)
q("def atual(pai):","CARA=re.compile(r'^(Orelha|Olho|Brilho|HD_Brilho|Sobrancelha|Sorriso|Dentes|RK_Bigode|RK_Cavanhaque|RK_Mosca)')\nFORA={'Dentes','Lingua','Olho','Brilho','Palpebra','Sobrancelha','Barba'}\ndef atual(pai,so=None):")
q("        if not m: continue\n        a=[float","        if not m or (so and not so.match(m[2])): continue\n        a=[float")
q("pickle.load(open(D+'novo.pkl','rb')):","pickle.load(open(D+'junto.pkl','rb')):\n        if p['nome'] in FORA: continue")
q("print('NOVO malhas'","print('CORPO+CABELO NOVOS malhas'"); q("print('ATUAL pecas'","print('ORIGINAIS pecas'")
q("atual(EA); novo(EN)","atual(EA); novo(EN); atual(EN,CARA)")
q("{q}_{nome}.png","{q}_{nome}2.png")
c=c.replace("'cara':(-24","'reto':(0,1.5,1.37,2.6,62,900,900),'cara':(-24")
open('cena2.py','w').write(c)
s=open('junto.py').read()
r("-np.maximum(q-.094,y+.12)","-np.maximum(q-.084,y+.12)"); r("<.0975)","<.0885)")
r("(1.615,8,.215,.27),(1.54,9,.235,.27),(1.46,8,.225,.25)","(1.615,8,.20,.27),(1.54,9,.205,.27),(1.46,8,.205,.25)")
r("np.array([x*.35+rng.uniform(-.2,.2),-1,0])","np.array([-x*.25+rng.uniform(-.14,.14),-1,0])")
r("junta('Mechas',M_,'cabelo')","""for y0,n,lar in ((1.665,7,.17),(1.70,6,.11)):   # coroa: fecha a zona lisa
    for i in range(n):
        x=-lar+2*lar*i/(n-1)+rng.uniform(-.01,.01); q=max(.01,1-(x/R[0])**2-((y0-ctr[1])/R[1])**2); a=np.array([x,y0,ctr[2]-R[2]*math.sqrt(q)])
        M_.append(mecha(a,np.array([x*1.2+rng.uniform(-.3,.3),-.6,-1]),rng.uniform(.19,.24),rng.uniform(.066,.085),.036,.022,rng.uniform(-.02,.0),rng.uniform(-.3,.3),CO*rng.uniform(.85,1.2),tw=rng.uniform(-.3,.3)))
junta('Mechas',M_,'cabelo')""")
open('junto.py','w').write(s)
c=open('cena2.py').read()
q("        pos=lambda V:","        if so and m[2]=='RK_Bigode': T0=T0+np.array([0,0,.009])\n        pos=lambda V:")
open('cena2.py','w').write(c)

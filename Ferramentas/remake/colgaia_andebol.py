# 25/12: obstáculos de ANDEBOL no Colégio (bolas, carrinhos de bolas, defesas, carimbo FALTA). Corre POR CIMA do JSON; marca o que põe com 'an'.
import json, math
P='Assets/ITM_Jogo/Editor/Mapas/ITM_Colgaia.json'
b=open(P).read(); d=json.loads(b); A=d['amostras']; N=len(A)//4
C=33554432
objs=[o for o in d['objs'] if not o.get('an')]
def em(i,lado=0.0):
    i%=N; x,y,z,w=A[4*i:4*i+4]; j=(i+1)%N; h=(i-1)%N
    dx,dz=A[4*j]-A[4*h],A[4*j+2]-A[4*h+2]; L=math.hypot(dx,dz); dx/=L; dz/=L
    return [round(x+dz*lado,3),round(y,3),round(z-dx*lado,3)],round(math.degrees(math.atan2(dx,dz)),1),w
novos=[]
def por(t,i,lado,s,c=C):
    p,r,w=em(i,lado); novos.append({'t':t,'p':p,'r':r,'s':s(w) if callable(s) else s,'c':c,'an':1})
fechadas=[]
for k,i in enumerate((40,533)): por('comboio',i,0,lambda w:[round(w,2),11,round(.3+.4*k,2)])
for i,ls in ((143,(-1,)),(156,(1,)),(390,(-1,)),(402,(1,)),(494,(-1,))):
    w=em(i)[2]
    for l in ls:
        for f in (1.5,3.7): por('poste',i,l*(w-f),[1,1,1],0)
for k,i in enumerate((169,403+15,559)): por('bomba',i,0,[6,8,round(.33*k,2)])
for k,i in enumerate((215,330)): por('bola_gigante',i,0,[3.8,4.4,4.6+.3*k])
por('esmagador',299,0,lambda w:[round(w,2),5,.2])
d['objs']=objs+novos
velho=json.dumps(json.loads(b),separators=(',',':'),ensure_ascii=False)==b.strip()
open(P,'w').write(json.dumps(d,ensure_ascii=False,**({'separators':(',',':')} if ',"' in b[:4000] or velho else {})))
for o in novos:
    perto=min((math.hypot(o['p'][0]-q['p'][0],o['p'][2]-q['p'][2]),q['t']) for q in objs if q['t'] in('caixas','moedas','moeda','rampa','bola_gigante','turbo','cura','arco') or 'moeda' in q['t'])
    print(o['t'],o['p'],o['r'],o['s'],'larg',round(em(0)[2],1),'mais perto:',round(perto[0],1),perto[1])
print(len(novos),'obstáculos;',sorted({o['t'] for o in objs if not o['t'].startswith('g_')}))

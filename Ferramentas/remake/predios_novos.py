# 21/12 (noite): caixas com tiras de janelas -> "g_predio" (fachada a sério). Corre por cima dos JSON; pode repetir-se.
import json,math,collections,os,random
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../Assets/ITM_Jogo/Editor/Mapas/')
E={'Paulista':['vidro','escritorio','residencial','vidro'],'NeoPorto':['neon'],'BolsaCripto':['vidro','neon','vidro','escritorio'],'25Marco':['residencial','escritorio','residencial'],'Minhocao':['residencial','residencial','escritorio'],
   'Monaco':['classico','classico','residencial'],'MonacoAB':['classico'],'Liberdade':['residencial','escritorio'],'Hospital':['escritorio','residencial'],'RioAB':['residencial','escritorio'],'Favela':['residencial'],'ClubeLiteratura':['escritorio'],'CavesGaia':['classico'],'Ponte25':['residencial','classico'],'Autodestruicao':['neon']}
LOJAS={'25Marco','Liberdade','Paulista','Minhocao','Monaco','MonacoAB','BolsaCripto','Ponte25'}
for m,est in E.items():
    f=P+f'ITM_{m}.json'; d=json.load(open(f)); O=d['objs']; g=collections.defaultdict(list)
    tiras=[i for i,o in enumerate(O) if o['t']=='g_caixa' and min(o['s'][0],o['s'][2])<=.16 and o['s'][1]>=.9 and max(o['s'][0],o['s'][2])>1.5]
    for i in tiras: g[(int(O[i]['p'][0]//20),int(O[i]['p'][2]//20))].append(i)
    fora=set(); n=0
    for o in O:
        if not o['t'].startswith('g_caixa') or o['s'][1]<9 or min(o['s'][0],o['s'][2])<6 or max(o['s'][0],o['s'][2])>70: continue
        if o['t'] not in('g_caixa','g_caixa:fachada'): continue
        x,y,z=o['p']; w,h,l=o['s']; a=math.radians(o['r']); c,s=math.cos(a),math.sin(a); meus=[]
        for gx in range(int(x//20)-2,int(x//20)+3):
            for gz in range(int(z//20)-2,int(z//20)+3):
                for i in g.get((gx,gz),()):
                    t=O[i]; dx,dz=t['p'][0]-x,t['p'][2]-z; lx=dx*c-dz*s; lz=dx*s+dz*c
                    if abs(lx)<w/2+.3 and abs(lz)<l/2+.3 and y-1<t['p'][1]<y+h+1: meus.append(i)
        if o['t']=='g_caixa' and len(meus)<2: continue
        noite=any(O[i].get('c',0)>>24&1 for i in meus) or m in('Minhocao','RioAB'); r=random.Random(int(x*7+z*13))
        pir=any(q['t'].startswith('g_pir') and abs(q['p'][0]-x)<1 and abs(q['p'][2]-z)<1 for q in O) if m in('MonacoAB','CavesGaia','ClubeLiteratura','Ponte25','Monaco') else False
        op=('n' if noite else '')+('l' if m in LOJAS and r.random()<.7 else '')+('t' if pir else ''); o['t']='g_predio:'+est[r.randrange(len(est))]+('_'+op if op else ''); fora.update(meus); n+=1
        q=o.get('c',0xcccccc); 
        if m in('BolsaCripto','Paulista') and max(q>>16&255,q>>8&255,q&255)<110: o['c']=(q&~0xffffff)|r.choice([0xb8c4d0,0xc8c0b4,0xa8b4c0,0xd0ccc4])
    d['objs']=[o for i,o in enumerate(O) if i not in fora]; json.dump(d,open(f,'w'),ensure_ascii=False,separators=(',',':')); print(m,n,'prédios;',len(fora),'tiras fora; ficam',len(d['objs']))

import pickle,re,refaz
refaz.faz(0); d=pickle.load(open('0.pkl','rb')); FORA={'Dentes','Lingua','Olho','Brilho','Palpebra','Sobrancelha','Barba'}
d['malhas']=[dict(nome='Tronco' if p['nome']=='Tshirt' else p['nome'],v=p['v'],t=p['t'],c=p['c'],mat=p['mat'],tris=p['tris']) for p in pickle.load(open('/home/claude/paulo56/junto.pkl','rb')) if p['nome'] not in FORA]
d['orig']=[p for p in d['todas'] if re.match('(Orelha|Olho|Brilho|HD_Brilho|Sobrancelha|Sorriso|Dentes|RK_Bigode|RK_Cavanhaque|RK_Mosca|Estampa)',p['n'])]; pickle.dump(d,open('0.pkl','wb'))

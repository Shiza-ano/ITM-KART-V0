import tarfile,sys,os,glob
for f in glob.glob('/mnt/user-data/uploads/**/*.unitypackage',recursive=True):
    t=tarfile.open(f); nomes={}; 
    m={x.name.lstrip('./'):x for x in t.getmembers()}
    for k,x in m.items():
        if k.endswith('/pathname'): nomes[k[:-9]]=t.extractfile(x).read().decode().split('\n')[0]
    idx=open('/home/claude/pk/guids.txt','a')
    for g,p in nomes.items():
        idx.write(g+' '+p+'\n')
        if any(s in p for s in('..',)) : continue
        if g+'/asset' in m and p.lower().endswith(('.prefab','.asset','.mat','.png','.tif','.psd','.tga')) and 'Effects' not in p and 'Billboard' not in p:
            d='/home/claude/pk/a/'+g+os.path.splitext(p)[1]; os.makedirs('/home/claude/pk/a',exist_ok=True); open(d,'wb').write(t.extractfile(m[g+'/asset']).read())

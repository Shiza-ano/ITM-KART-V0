import numpy as np, json, glob, os
exec(open('seg2.py').read().split('res={}')[0])
from PIL import Image, ImageDraw
F=json.load(open('falas2.json'))
def flags(y,sr=16000):
    w=1024; ave=0; bird=0; tot=0; snore=0
    for i in range(0,len(y)-w,w//2):
        z=y[i:i+w]
        if np.sqrt(np.mean(z**2))<0.01: continue
        tot+=1
        Y=np.abs(np.fft.rfft(z*np.hanning(w)))+1e-9; f=np.fft.rfftfreq(w,1/sr)
        pk=f[np.argmax(Y)]; ton=Y.max()/Y.mean()
        if pk>1800 and ton>25: bird+=1
        lo=Y[f<500].sum()/Y.sum()
        ac=np.correlate(z,z,'full')[w-1:]; a,b=int(sr/120),int(sr/40); k=a+np.argmax(ac[a:b])
        if lo>0.45 and ac[k]>0.5*ac[0]: snore+=1
    return round(bird/max(1,tot),2), round(snore/max(1,tot),2)
tiles=[]
for f in sorted(glob.glob(PASTA+'*.mp3')):
    nome=os.path.basename(f); x=ler(f)
    for r in F[nome]:
        y=x[int(r['ini']*16000):int(r['fim']*16000)]
        r['passaro'],r['ronco']=flags(y)
        if r['passaro']>0.15 or r['ronco']>0.15:
            print('%-30s %2d %5.2fs passaro=%.2f ronco=%.2f | %s'%(nome[:30],r['k'],r['fim']-r['ini'],r['passaro'],r['ronco'],r['txt']))
            tiles.append((nome,r,y))
json.dump(F,open('falas2.json','w'),ensure_ascii=False,indent=0)
# mosaico de espectrogramas dos suspeitos
ims=[]
for nome,r,y in tiles:
    hop=160;win=512; fr=[y[i:i+win]*np.hanning(win) for i in range(0,len(y)-win,hop)]
    S=np.abs(np.fft.rfft(np.array(fr),axis=1)).T[:256]; S=20*np.log10(S+1e-6); S=np.clip((S-S.max()+70)/70,0,1)
    im=Image.fromarray((255*(1-S[::-1])).astype(np.uint8)).convert('RGB').resize((260,140))
    d=ImageDraw.Draw(im); d.text((3,2),'%s %d'%(nome[:10],r['k']),fill=(255,0,0)); ims.append(im)
cols=6; rows=(len(ims)+cols-1)//cols
o=Image.new('RGB',(cols*262,rows*142),'white')
for i,im in enumerate(ims): o.paste(im,((i%cols)*262,(i//cols)*142))
o.save('/tmp/suspeitos.png'); print(len(ims))

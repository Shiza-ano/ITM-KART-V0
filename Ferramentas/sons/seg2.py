import numpy as np, subprocess, glob, os, json, sys
from PIL import Image, ImageDraw, ImageFont
PASTA='/home/claude/sons_zip/x/ITM Kart SoundTracks/Voices/'
def ler(f, sr=16000):
    raw=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.float32).copy()
def segs(x,sr=16000,rel=-32,min_sil=0.18,min_seg=0.2):
    w=int(0.01*sr); n=len(x)//w
    e=np.array([np.sqrt(np.mean(x[i*w:(i+1)*w]**2)+1e-12) for i in range(n)])
    db=20*np.log10(e+1e-9); ref=np.percentile(db,99); at=db>ref+rel
    out=[];i=0
    while i<n:
        if at[i]:
            j=i;sil=0
            while j<n and sil<int(min_sil/0.01):
                sil=sil+1 if not at[j] else 0; j+=1
            fim=j-sil
            if (fim-i)*0.01>=min_seg: out.append((max(0,i-4)*0.01,min(n,fim+4)*0.01))
            i=j
        else: i+=1
    return out,db
res={}
for f in sorted(glob.glob(PASTA+'*.mp3')):
    x=ler(f); s,db=segs(x); res[os.path.basename(f)]=s
    # espectrograma
    sr=16000; hop=160; win=512
    frames=[x[i:i+win]*np.hanning(win) for i in range(0,len(x)-win,hop)]
    S=np.abs(np.fft.rfft(np.array(frames),axis=1)).T[:200]  # até 6250 Hz
    S=20*np.log10(S+1e-6); S=np.clip((S-S.max()+70)/70,0,1)
    im=Image.fromarray((255*(1-S[::-1])).astype(np.uint8)).convert('RGB')
    W=im.width; im=im.resize((min(W,3000),200))
    sc=im.width/W*100  # px por segundo
    d=ImageDraw.Draw(im)
    for k,(a,b) in enumerate(s):
        d.rectangle([a*sc,0,b*sc,199],outline=(255,0,0)); d.text((a*sc+2,2),str(k),fill=(255,0,0))
    for t in range(0,int(len(x)/sr)+1,5): d.text((t*sc,188),'%ds'%t,fill=(0,0,255))
    im.save('/tmp/esp_%s.png'%os.path.basename(f)[:12].replace(' ','_').replace('#',''))
    print(os.path.basename(f), len(s), 'segmentos')
json.dump(res,open('segs.json','w'),indent=0)

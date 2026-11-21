import numpy as np, json, os, glob, sherpa_onnx
exec(open('seg2.py').read().split('res={}')[0])
D='/home/claude/asr/sherpa-onnx-whisper-small/'
rec=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=D+'small-encoder.int8.onnx',decoder=D+'small-decoder.int8.onnx',tokens=D+'small-tokens.txt',language='pt',task='transcribe')
def feat(y,sr=16000):
    X=np.abs(np.fft.rfft(y*np.hanning(len(y))))+1e-9; f=np.fft.rfftfreq(len(y),1/sr)
    cen=float((X*f).sum()/X.sum()); alto=float(X[f>3000].sum()/X.sum()); baixo=float(X[f<300].sum()/X.sum())
    # tonalidade: pico espectral face à média, em janelas
    w=1024; ton=[]
    for i in range(0,len(y)-w,w//2):
        Y=np.abs(np.fft.rfft(y[i:i+w]*np.hanning(w)))+1e-9
        if Y.sum()>1e-3: ton.append(Y.max()/Y.mean())
    # pitch médio (autocorrelação) nas janelas com voz
    ps=[]
    for i in range(0,len(y)-800,400):
        z=y[i:i+800]; 
        if np.sqrt(np.mean(z**2))<0.01: continue
        ac=np.correlate(z,z,'full')[799:]; lo,hi=int(sr/1000),int(sr/70)
        k=lo+np.argmax(ac[lo:hi]); 
        if ac[k]>0.4*ac[0]: ps.append(sr/k)
    return dict(c=int(cen),alto=round(alto,2),baixo=round(baixo,2),ton=round(float(np.median(ton)) if ton else 0,1),f0=int(np.median(ps)) if ps else 0,voz=round(len(ps)/max(1,(len(y)-800)//400),2))
out={}
for f in sorted(glob.glob(PASTA+'*.mp3')):
    x=ler(f); s,_=segs(x); nome=os.path.basename(f); out[nome]=[]
    print('\n##',nome)
    for k,(a,b) in enumerate(s):
        y=x[int(a*16000):int(b*16000)]
        st=rec.create_stream(); st.accept_waveform(16000,y[:16000*29]); rec.decode_stream(st)
        r=dict(k=k,ini=round(a,2),fim=round(b,2),txt=st.result.text.strip()[:60],**feat(y)); out[nome].append(r)
        print('%2d %6.2f %5.2fs c=%4d alto=%.2f baixo=%.2f ton=%5.1f f0=%4d voz=%.2f | %s'%(k,a,b-a,r['c'],r['alto'],r['baixo'],r['ton'],r['f0'],r['voz'],r['txt']))
json.dump(out,open('falas2.json','w'),ensure_ascii=False,indent=0)

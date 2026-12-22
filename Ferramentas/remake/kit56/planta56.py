"""planta vista de cima: python3 planta56.py ITM_X saida.png [x0 z0 x1 z1]"""
import sys; from mapa56 import *; from PIL import Image,ImageDraw
def planta(n,out,cx=None,L=1000):
    d=json.load(open(MAPAS+n+'.json')); A_=np.array(d['amostras']).reshape(-1,4); f=d.get('fim',-1); A_=A_[:f+1] if f>0 else A_; x0,z0,x1,z1=cx or (A_[:,0].min()-60,A_[:,2].min()-60,A_[:,0].max()+60,A_[:,2].max()+60); s=L/max(x1-x0,z1-z0); X=lambda x,z:((x-x0)*s,(z1-z)*s); W=Image.new('RGB',(int((x1-x0)*s),int((z1-z0)*s)),(225,232,220)); g=ImageDraw.Draw(W)
    for v in range(int(x0//50)*50,int(x1),50): g.line([X(v,z0),X(v,z1)],fill=(200,206,196)); g.text(X(v,z1),str(v),fill=(90,90,90))
    for v in range(int(z0//50)*50,int(z1),50): g.line([X(x0,v),X(x1,v)],fill=(200,206,196)); g.text(X(x0,v),str(v),fill=(90,90,90))
    cr={}; 
    for o in d['objs']:
        t=o['t']; x,z=o['p'][0],o['p'][2]
        if t in('moeda','poste','chevron'): continue
        if t.startswith('g_kr:') and os.path.exists(KR+'kr_'+t[5:]+'.bytes'):
            lo,hi=tam(t[5:]); e=o['s'][0]; a=math.radians(o['r']); c,k=math.cos(a),math.sin(a); q=[X(x+u*e*c+v*e*k,z-u*e*k+v*e*c) for u,v in((lo[0],lo[2]),(hi[0],lo[2]),(hi[0],hi[2]),(lo[0],hi[2]))]; h=hash(t[5:8])%255; g.polygon(q,fill=(120+h//3,140,210-h//3),outline=(60,60,90)); big=max(hi[0]-lo[0],hi[2]-lo[2])*e>16; nm=t[5:]
        else:
            sx,sz=o['s'][0],o['s'][2]; 
            if max(sx,sz)<6: continue
            a=math.radians(o['r']); c,k=math.cos(a),math.sin(a); q=[X(x+u*c+v*k,z-u*k+v*c) for u,v in((-sx/2,-sz/2),(sx/2,-sz/2),(sx/2,sz/2),(-sx/2,sz/2))]; g.polygon(q,outline=(200,80,80)); big=True; nm=t
        if big: g.text(X(x,z),nm,fill=(120,0,0))
    for i in range(len(A_)): x,y,z,w=A_[i]; p=X(x,z); r=w*s; g.ellipse((p[0]-r,p[1]-r,p[0]+r,p[1]+r),fill=(70,70,76))
    for i in range(0,len(A_),25): p=X(A_[i][0],A_[i][2]); g.text(p,f'{i}:{A_[i][1]:.0f}',fill=(255,240,90))
    W.save(out)
if __name__=='__main__': planta(sys.argv[1],sys.argv[2],tuple(map(float,sys.argv[3:7])) if len(sys.argv)>6 else None)

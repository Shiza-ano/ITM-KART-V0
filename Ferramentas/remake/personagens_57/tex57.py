"""texturas do Poly Haven (2K) -> 1K em /home/claude/tx/t: <n>_c (cor), <n>_d (detalhe cinzento à volta de 0,5), <n>_r (rugosidade), <n>_h (relevo)"""
import os; os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import cv2,glob,numpy as np
import OpenEXR
def exr(f):
    c=OpenEXR.File(f).channels(); a=next(iter(c.values())).pixels; return np.array(a if a.ndim==2 else a[...,0],'f4')
S='/home/claude/tx/src/';O='/home/claude/tx/t/'
for n in sorted({os.path.basename(f).split('_disp_')[0] for f in glob.glob(S+'*_disp_2k.png')}):
    f=[x for x in(S+n+s for s in('_diff_2k.jpg','_albedo_2k.jpg','_coll1_2k.png')) if os.path.exists(x)][0]; c=cv2.resize(cv2.imread(f),(1024,1024),interpolation=cv2.INTER_AREA); cv2.imwrite(O+n+'_c.jpg',c,[1,93])
    g=c.astype('f4').mean(2); b=cv2.GaussianBlur(np.tile(g,(3,3)),(0,0),160)[1024:2048,1024:2048]; d=np.clip(127*g/b,0,255); cv2.imwrite(O+n+'_d.png',d.astype('u1'))
    h=cv2.imread(S+n+'_disp_2k.png',-1); h=(h if h.ndim==2 else h[...,0]).astype('f4'); h=cv2.resize(h,(1024,1024),interpolation=cv2.INTER_AREA); lo,hi=np.percentile(h,(.5,99.5)); cv2.imwrite(O+n+'_h.png',np.clip((h-lo)/(hi-lo+1e-6)*65535,0,65535).astype('u2'))
    rf=[x for x in(S+n+'_rough_2k.exr',S+n+'_rough_2k.jpg') if os.path.exists(x)][0]; r=exr(rf) if rf.endswith('exr') else cv2.imread(rf,-1); r=r if r.ndim==2 else r[...,0]; r=r.astype('f4')/(255 if r.dtype=='u1' else 1); r=cv2.resize(r,(1024,1024),interpolation=cv2.INTER_AREA); cv2.imwrite(O+n+'_r.png',np.clip(r*255,0,255).astype('u1')); print(n,c.mean((0,1)).round()[::-1],'rug',r.mean().round(2),'relevo',round(float(hi-lo)),'d',d.std().round(1))

# leather_red_03 não trouxe relevo: tira-se da própria foto
n='leather_red_03'; c=cv2.resize(cv2.imread(S+n+'_coll1_2k.png'),(1024,1024),interpolation=cv2.INTER_AREA); cv2.imwrite(O+n+'_c.jpg',c,[1,93]); g=cv2.cvtColor(c,cv2.COLOR_BGR2GRAY).astype('f4'); q=cv2.resize(g,(128,128),interpolation=cv2.INTER_AREA); b=cv2.resize(cv2.GaussianBlur(q,(0,0),12,borderType=cv2.BORDER_REFLECT),(1024,1024)); d=g/b; cv2.imwrite(O+n+'_d.png',np.clip(127*d,0,255).astype('u1')); f=g-cv2.GaussianBlur(g,(0,0),14,borderType=cv2.BORDER_REFLECT); lo,hi=np.percentile(f,(1,99)); cv2.imwrite(O+n+'_h.png',np.clip((f-lo)/(hi-lo)*65535,0,65535).astype('u2')); r=cv2.resize(exr(S+n+'_rough_2k.exr'),(1024,1024),interpolation=cv2.INTER_AREA); cv2.imwrite(O+n+'_r.png',np.clip(r*255,0,255).astype('u1')); print(n,d.std())

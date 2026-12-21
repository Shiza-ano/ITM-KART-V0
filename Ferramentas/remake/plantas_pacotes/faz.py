from conv import *
import tifffile,colorsys
from PIL import ImageEnhance
def viva(im,ganho,sat,so_verde=False):
    im=im.convert('RGBA'); a=np.array(im).astype(np.float32); g=a[...,:3].mean(2,keepdims=True); verde=(a[...,1:2]>=a[...,0:1]*.98); k=np.where(verde,sat,min(sat,.75)); q=np.where(verde,ganho,ganho*.9); a[...,:3]=((g+(a[...,:3]-g)*k)*q).clip(0,255); a[...,1]=np.where(verde[...,0],a[...,1]*1.06,a[...,1]).clip(0,255); return Image.fromarray(a.astype(np.uint8))
def neve(im,q=.72):
    a=np.array(im.convert('RGBA')).astype(np.float32); l=a[...,:3].mean(2); m=a[...,3]>100; t=np.percentile(l[m],35) if m.any() else 40
    k=(((l-t)/(np.percentile(l[m],85)-t+1)).clip(0,1)*q+.22)[...,None]; a[...,:3]=a[...,:3]*(1-k)+np.array([236,243,252])*k; return Image.fromarray(a.clip(0,255).astype(np.uint8))
# palmeiras (casca e folhas no mesmo atlas)
d=Image.open(path('Assets/Coconut Palm Tree Pack/Textures/Coconut_Palm_Tree_diffuse.psd')); tex('ta_pk_palma',viva(d,1.45,1.25),1024,True)
for i,k in enumerate((7,12,10,4,5,2)):
    V,N,U,S,_=unity(f'Assets/Coconut Palm Tree Pack/Models/Coconut_Palm_Tree{k:02d}_AFS.asset')[0]; grava(f'pk_palma{i+1}',*compacta(V,N,U,[('ta_pk_palma',S[0])]))
# árvores e arbustos de folha
for n in('tree01','tree02','tree03','tree04','bush01','bush03','bush05'):
    V,N,U,S,_=unity(f'Assets/NatureStarterKit2/Nature/{n}.prefab')[0]
    tex('ta_pk_'+n,viva(Image.open(path(f'Assets/NatureStarterKit2/Nature/{n}_Textures/diffuse.png')),2.0,1.25),1024 if 'tree' in n else 512,True)
    grava('pk_'+n,*compacta(V,N,U,[('ta_pk_'+n,np.concatenate(S))]))
# coníferas: LOD1, com e sem neve
b=tifffile.imread(path('Assets/Forst/Conifers [BOTD]/Sources/Textures/BODT Conifer  Branches [Albedo] [Alpha].tif')); print(b.shape,b.dtype,[ (b[...,c].min(),b[...,c].max()) for c in range(b.shape[-1])])
t=Image.open(path('Assets/Forst/Conifers [BOTD]/Sources/Textures/BODT Conifer Trunk [Albedo] [Smoothness].tif'))
import cv2; b=b.copy(); al=cv2.dilate(b[...,3],np.ones((9,9),np.uint8)); cc=b[...,:3].astype(np.float32)*(b[...,3:4]>90); w=(b[...,3]>90).astype(np.float32); s1=cv2.blur(cc,(13,13)); s2=cv2.blur(w,(13,13)); novo=(w==0)&(s2>0); b[...,:3][novo]=(s1[novo]/s2[novo][:,None]).clip(0,255); b[...,3]=al; ram=viva(Image.fromarray(b[...,:4]),1.3,1.7); tex('ta_pk_pinho',ram,1024,True); tex('ta_pk_pinhoneve',neve(ram,.95),1024,True); tex('t_pk_pinhocasca',viva(t,1.0,1.1),512,False)
for n,k in(('Small',1),('Medium',2),('Tall',3)):
    V,N,U,S=yaml(f'Assets/Forst/Conifers [BOTD]/Sources/Conifer {n}/SM Conifer {n} LOD1.asset')
    for suf in('','neve'): grava(f'pk_pinho{suf}{k}',*compacta(V,N,U,[('t_pk_pinhocasca',S[0]),('ta_pk_pinho'+suf,S[1])]))
import glob
for f in glob.glob('out/kr_ta_pk_*.png'):
    if 'neve' not in f and 'pinho' not in f: neve(Image.open(f),.8).save(f[:-4]+'_neve.png')

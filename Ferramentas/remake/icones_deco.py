"""Ícones da loja que o estúdio não apanha bem: maior peça de cada imagem, graffiti ao direito, e as 5 decorações sem modelo próprio."""
import sys,os,numpy as np; from PIL import Image,ImageDraw; from scipy import ndimage as nd
E=sys.argv[1]; UI=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../Assets/ITM_Jogo/Resources/ITM_UI/')
def grava(im,n):
    im=im.crop(im.getbbox()); k=min(240/im.width,240/im.height); im=im.resize((max(1,int(im.width*k)),max(1,int(im.height*k))),Image.LANCZOS); o=Image.new('RGBA',(256,256),(0,0,0,0)); o.paste(im,((256-im.width)//2,(256-im.height)//2),im); o.save(UI+'Deco/'+n+'.png')
    m=UI+'Deco/'+n+'.png.meta'
    if not os.path.exists(m): import re,uuid; t=open(UI+'Cartas/00_Paulo.png.meta').read(); open(m,'w').write(re.sub(r'guid: \w+','guid: '+uuid.uuid5(uuid.NAMESPACE_URL,'itm-deco/'+n).hex,t,count=1))
for n in('bilhar','plantas','luzes'):
    a=np.array(Image.open(E+'/d_'+n+'.png').convert('RGBA')); L,c=nd.label(a[...,3]>40); s=nd.sum(np.ones_like(L),L,range(1,c+1)); a[L!=1+int(np.argmax(s))]=0; grava(Image.fromarray(a),n)
grava(Image.open(UI+'galpao_graffiti.png').convert('RGBA'),'graffiti'); grava(Image.open(UI+'logo_itm_kart.png').convert('RGBA'),'neon')
for n,f in(('dino','05_Dino'),('magma','13_Magma'),('espectro','21_Espectro')): grava(Image.open(UI+'Cabecas/Normal/'+f+'.png').convert('RGBA'),n)
t=Image.new('RGBA',(512,512),(0,0,0,0)); d=ImageDraw.Draw(t); p=lambda u,v:(256+(u-v)*240,130+(u+v)*130)
for i in range(6):
    for j in range(6): d.polygon([p(i/6,j/6),p((i+1)/6,j/6),p((i+1)/6,(j+1)/6),p(i/6,(j+1)/6)],fill=(245,245,245,255) if (i+j)%2 else (24,26,34,255))
grava(t,'tapete')

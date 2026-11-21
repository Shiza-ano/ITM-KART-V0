# v0.9v FUNDO DO MENU: junta as 2 artes do Augusto — pilotos e karts da arte_logo.png (bem proporcionados, recortados com o rembg
# isnet-general-use -> mask_a.png; o logo fica de fora porque o menu já o desenha) por cima da arte_monstros.png (Magma e
# Espectro no céu); depois reduz a cena para 86% encostada à direita (para os botões da esquerda) e prolonga o céu e os prédios.
# Uso (dentro desta pasta): python3 fundo_menu_v09v.py  -> ../../Assets/ITM_Jogo/Resources/ITM_UI/Fundos/fundo_menu.png
import numpy as np
from PIL import Image, ImageFilter, ImageOps
W, H = 1920, 1080
a = Image.open('arte_logo.png').convert('RGB').resize((W, H), Image.LANCZOS)
b = Image.open('arte_monstros.png').convert('RGB').resize((W, H), Image.LANCZOS)
m = Image.open('mask_a.png').convert('L').resize((W, H), Image.LANCZOS)
mm = np.array(m); mm[:400] = 0
m = Image.fromarray(mm).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
sm = np.array(m).astype(np.float32) / 255
sh = Image.fromarray((np.clip(np.roll(sm, 14, axis=0) * 150, 0, 150)).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14))
base = b.copy(); base.paste((10, 6, 20), (0, 0), sh); base.paste(a, (0, 0), m)
k=0.86; w2,h2=int(W*k),int(H*k); sc=np.array(base.resize((w2,h2),Image.LANCZOS)).astype(np.float32)
dx,dy=W-w2,H-h2
F=np.zeros((H,W,3),np.float32)
esq=np.array(ImageOps.mirror(b.crop((0,0,215,H))).resize((dx+160,H),Image.LANCZOS)).astype(np.float32)
F[:, :dx+160]=esq
cena=np.zeros_like(F); cena[dy:, dx:]=sc
ker=np.exp(-0.5*(np.arange(-150,151)/50.0)**2); ker/=ker.sum()
linha=np.stack([np.convolve(np.pad(sc[40:60].mean(0)[:,c],150,mode='edge'),ker,'valid') for c in range(3)],1); topo=np.array([38,22,70],np.float32)
for y in range(dy+40):
    t=y/(dy+40); cena[y, dx:]=topo*(1-t)**1.3+linha*(1-(1-t)**1.3)
wv=np.linspace(1,0,60)[:,None,None]**1.5
cena[dy:dy+60, dx:]=linha[None]*wv+sc[0:60]*(1-wv)
mx=np.clip((np.arange(W)-dx)/160,0,1)**1.4
M=np.tile(mx,(H,1))[...,None]
F=F*(1-M)+cena*M
ceuE=cena[:, dx+170]
my=(np.clip(1-np.arange(H)/(dy+60),0,1)**1.5).reshape(H,1,1)
F[:, :dx+160]=F[:, :dx+160]*(1-my)+ceuE[:,None,:]*my
img=Image.fromarray(np.clip(F,0,255).astype(np.uint8)); img.save('../../Assets/ITM_Jogo/Resources/ITM_UI/Fundos/fundo_menu.png', optimize=True)

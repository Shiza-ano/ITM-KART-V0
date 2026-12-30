"""ícones da loja/garagem com o shader do jogo (384x288, fundo transparente): python3 icones58.py [kart...]"""
import sys,os; Q=sys.argv[1:]; sys.argv=['x']; H=os.path.dirname(os.path.abspath(__file__)); exec(open(H+'/folhas58.py').read())
W.W_,W.H_=2400,1600; S=H+'/../../../Assets/ITM_Jogo/Resources/ITM_UI/Karts/'
for k in Q or ORD:
    I=[]
    for f in(0.,1.): W.FUNDO[:]=[f]*3; I.append(np.asarray(foto(k,5,((-255,150,318),(0,34,2),27))).astype('f4')/255)
    a=1-np.clip((I[1]-I[0]).mean(2),0,1); c=np.where(a[...,None]>.02,I[0]/np.maximum(a[...,None],.02),0); q=Image.fromarray((np.dstack([np.clip(c,0,1),a])*255+.5).astype('u1'),'RGBA'); q=q.crop(Image.fromarray((a>.02).astype('u1')*255).getbbox()); e=min(362/q.width,262/q.height); q=q.resize((int(q.width*e),int(q.height*e)),Image.LANCZOS); Z=Image.new('RGBA',(384,288)); Z.paste(q,((384-q.width)//2,(288-q.height)//2)); Z.save(S+k+'.png'); print(k,end=' ')

"""folhas dos karts com o shader do jogo: todos os LENDA e a comparação por nível"""
import sys,os; os.environ['PRONTO']=''; H='/home/claude/itm-kart-v0/Ferramentas/remake/lendas_57'; sys.path.insert(0,H); A=sys.argv[1:]; sys.argv=['x']
import ver58 as W, numpy as np, json, cv2; from PIL import Image,ImageDraw,ImageFont
RD=json.load(open('/tmp/rodas.json')); F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s); S='/home/claude/tx/folhas/'; FD=(17,21,42)
cs=open(H+'/../../../Assets/ITM_Jogo/Scripts/ITMGaragemTeste.cs').read(); import re; PAL={m[2]:re.findall(r'"([0-9a-f]{6})"',m[3]) for m in re.finditer(r'new KartG\("([^"]+)", "(\w+)", new\[\] \{([^}]*)\}',cs)}; NOME={m[2]:m[1] for m in re.finditer(r'new KartG\("([^"]+)", "(\w+)"',cs)}; ORD=list(PAL)
SEM='treno tanque broca nave motaneve'.split()
def rodas(k,n):
    if n==5 and W.existe(f'roda_l5_{k}_f'): r=f'l5_{k}'
    elif k in('tanque','broca','motaneve') or(k in('treno','nave') and n==5): return []
    else: r=['velha','media','gorda','gorda','gorda'][n-1]
    if k=='dragao' and n==5: p=[34.5,17.0,48.5,1.236,.880,35.5,18.5,-48.5,1.135,.764]; return [(f'roda_gorda_{q}',(s*p[i*5],p[i*5+1],p[i*5+2]),(s*p[i*5+4],p[i*5+3]/.93,p[i*5+3]/.93)) for i,q in enumerate('ft') for s in(1,-1)]
    e=1.2 if n==5 and r=='gorda' else 1.; return [(f'roda_{r}_{q}',(s*x,z,y),(s*e,e,e)) for q,(y,z,Rr,Ww,x) in zip('ft',RD) for s in(1,-1)]
def foto(k,n,vista,lig=1,velho=False):
    W.VELHO[0]=velho; p=PAL[k]; W.PALETA.clear(); W.PALETA.update(det=p[1],jante='f0b93a' if n==5 else p[3]); r=rodas(k,n)
    if k=='broca' and n==5: r=r+[('kg_broca_5_broca',(0,29,84),1.)]
    return Image.fromarray(cv2.cvtColor(W.desenha(f'kg_{k}_{n}' if not(k=='dragao' and n==5) else 'kg_ia_dragao_5',vista,lig,r),cv2.COLOR_BGR2RGB))
V1=((250,150,315),(0,34,2),30); V2=((-265,150,-300),(0,34,0),30); VP=((130,85,150),(20,24,36),33)
def cad(L,tit,f,c,w,leg=26):
    h=int(w*.667); n=-(-len(L)//c); I=Image.new('RGB',(c*(w+8)+8,90+n*(h+44)),FD); d=ImageDraw.Draw(I); d.text((I.width//2,22),tit,font=F(38),fill='white',anchor='ma')
    for i,(t,q) in enumerate(L): x=8+i%c*(w+8); y=90+i//c*(h+44); I.paste(q.resize((w,h),3),(x,y)); d.text((x+w//2,y+h+6),t,font=F(leg),fill=(255,211,63) if 'SEM' not in t else (150,160,190),anchor='ma')
    I.save(S+f,quality=90); print(f,I.size)

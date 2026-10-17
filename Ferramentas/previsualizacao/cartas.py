from ver import ver
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math, uuid, shutil, os
S='/tmp/claude-0/-home-claude/5f9397ad-2abd-5cda-9392-c4669f03bbd2/scratchpad/'
UI='/home/claude/itm-kart-v0/Assets/ITM_Jogo/Resources/ITM_UI/'
F='/home/claude/itm-kart-v0/Assets/ITM_Jogo/Resources/ITM_Fonte/LilitaOne-Regular.ttf'
CH={15:dict(fich='MJC',nome='MJC',cab=1.36,corpo=0.95,bg=('#3b2a8f','#1b1550'),ry=20,e=0,t=0.95),
    16:dict(fich='Francesinha',nome='FRANCESINHA',cab=1.12,corpo=0.85,bg=('#ff9f1c','#c2410c'),ry=-18,e=7,t=0.5)}
def meta_de(ref, novo):
    m=open(ref+'.meta').read(); import re
    m=re.sub(r'guid: \w+','guid: '+uuid.uuid4().hex,m,count=1); open(novo+'.meta','w').write(m)
for cid,c in CH.items():
    # retrato 686x343 (cabeça e ombros, fundo azul como os outros)
    ver(dict(items=[dict(id=cid,ry=c['ry']*0.4)],cam=[0,c['cab']+0.05,1.9],alvo=[0,c['cab']-0.08,0],fov=34,bg1='#bfe6ff',bg2='#2f6bea'),S+'ret.png',686,343)
    r=Image.open(S+'ret.png').convert('RGB')
    out=UI+'Retratos/%02d_%s.png'%(cid,c['fich']); r.save(out)
    os.path.exists(out+'.meta') or meta_de(UI+'Retratos/00_Paulo.png', out)
    # carta 420x512: personagem (fundo transparente) por cima de um fundo desenhado + placa com o nome
    ver(dict(items=[dict(id=cid,ry=c['ry'],e=c['e'],t=c['t'])],cam=[0.35,c['corpo']+0.25,2.75],alvo=[0,c['corpo'],0],fov=36,alpha=True),S+'carta.png',420,512)
    fig=Image.open(S+'carta.png').convert('RGBA')
    bg=Image.new('RGBA',(420,512)); d=ImageDraw.Draw(bg)
    c1=tuple(int(c['bg'][0][i:i+2],16) for i in (1,3,5)); c2=tuple(int(c['bg'][1][i:i+2],16) for i in (1,3,5))
    for y in range(512):
        k=y/511; d.line([(0,y),(420,y)],fill=tuple(int(c1[i]*(1-k)+c2[i]*k) for i in range(3)))
    # xadrez de corrida inclinado e riscas de velocidade
    ov=Image.new('RGBA',(900,900),(0,0,0,0)); od=ImageDraw.Draw(ov)
    for i in range(0,900,60):
        for j in range(0,900,60):
            if (i//60+j//60)%2==0: od.rectangle([i,j,i+59,j+59],fill=(255,255,255,26))
    ov=ov.rotate(28,resample=Image.BICUBIC).crop((240,190,660,702)); bg.alpha_composite(ov)
    for k in range(7):
        y=40+k*70; d.polygon([(420,y),(420,y+10),(180+k*15,y+30),(200+k*15,y+24)],fill=(255,255,255,40))
    # sombra suave da figura
    sh=Image.new('RGBA',(420,512),(0,0,0,0)); sh.putalpha(fig.split()[3].point(lambda a:int(a*0.45)))
    sh=sh.filter(ImageFilter.GaussianBlur(8)); bg.alpha_composite(sh,(6,8)); bg.alpha_composite(fig)
    # placa do nome (como nas outras cartas)
    pl=Image.new('RGBA',(420,512),(0,0,0,0)); pd=ImageDraw.Draw(pl)
    pd.polygon([(14,420),(404,412),(396,490),(22,498)],fill=(18,22,74,235),outline=(120,140,220,255))
    pd.polygon([(14,420),(404,412),(396,490),(22,498)],outline=(140,160,235,255),width=3)
    txt='%d. %s'%(cid+1,c['nome']); f=ImageFont.truetype(F,46)
    while pd.textlength(txt,font=f)>300: f=ImageFont.truetype(F,f.size-2)
    pd.text((40,455),txt,font=f,fill='white',anchor='lm',stroke_width=2,stroke_fill=(10,12,40))
    # ícone
    cx,cy=360,453
    if cid==15:
        for dx in (-17,17): pd.rounded_rectangle([cx+dx-14,cy-10,cx+dx+14,cy+10],radius=4,outline=(200,210,240),width=5)
        pd.line([(cx-3,cy-2),(cx+3,cy-2)],fill=(200,210,240),width=4)
    else:
        pd.ellipse([cx-22,cy-18,cx+22,cy+18],fill=(250,246,234)); pd.ellipse([cx-9,cy-9,cx+9,cy+9],fill=(255,173,20))
    bg.alpha_composite(pl)
    out=UI+'Cartas/%02d_%s.png'%(cid,c['fich']); bg.convert('RGB').save(out)
    os.path.exists(out+'.meta') or meta_de(UI+'Cartas/00_Paulo.png', out)
im=Image.new('RGB',(420*2+686,512),'white')
im.paste(Image.open(UI+'Cartas/15_MJC.png'),(0,0)); im.paste(Image.open(UI+'Cartas/16_Francesinha.png'),(420,0))
im.paste(Image.open(UI+'Retratos/15_MJC.png'),(840,0)); im.paste(Image.open(UI+'Retratos/16_Francesinha.png').crop((0,0,686,169)),(840,343))
im.save(S+'cartas.png')

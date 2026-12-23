"""FUNDOS DOS 7 CAPÍTULOS DA HISTÓRIA (23/12/2026): um cenário desenhado e único por capítulo, 1920x1080, com o traço dos cartões dos biomas.
A faixa do meio fica calma (é lá que passa a estrada com os mapas). Também faz os cartões (500x1040) e os símbolos que faltavam: cidade e espaco.
python3 Ferramentas/capitulos_fundos.py [so_este]  →  Resources/ITM_UI/Capitulos/<id>.jpg, Biomas/<id>.png, Biomas/s_<id>.png"""
import sys,os,math,random,glob
from playwright.sync_api import sync_playwright
import cv2,numpy as np
A=os.path.dirname(os.path.abspath(__file__)); U=A+'/../Assets/ITM_Jogo/Resources/ITM_UI/'; O='#12164A'; W,H=1920,1080
def st(f,w=6): return f'fill="{f}" stroke="{O}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"'
def ceu(c): return '<defs><linearGradient id="c" x1="0" y1="0" x2="0" y2="1">'+''.join(f'<stop offset="{o}" stop-color="{k}"/>' for o,k in c)+f'</linearGradient></defs><rect width="{W}" height="{H}" fill="url(#c)"/>'
def poli(p,f,w=6): return '<polygon points="'+' '.join(f'{x:.0f},{y:.0f}' for x,y in p)+f'" {st(f,w)}/>'
def ret(x,y,w,h,f,s=6,rx=0): return f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" rx="{rx}" {st(f,s) if s else f"fill={chr(34)}{f}{chr(34)}"}/>'
def cir(x,y,r,f,s=6): return f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.0f}" {st(f,s) if s else f"fill={chr(34)}{f}{chr(34)}"}/>'
def cam(d,f='none',s=O,w=6,o=1): return f'<path d="{d}" fill="{f}" stroke="{s}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" opacity="{o}"/>'
def nuvem(x,y,e,c='#fff'):
    B=((-62,8,34),(-22,-14,46),(30,-6,40),(68,12,28)); return ''.join(cir(x+a*e,y+b*e,r*e+4,O,0) for a,b,r in B)+ret(x-70*e,y+14*e,146*e,26*e+4,O,0,14)+''.join(cir(x+a*e,y+b*e,r*e-1,c,0) for a,b,r in B)+ret(x-66*e,y+10*e,138*e,26*e,c,0,12)
def estrelas(r,n,y1): return ''.join(cir(r.uniform(0,W),r.uniform(0,y1),r.choice([2,2,3,4]),'#fff',0) for _ in range(n))
def casa(r,x,y,w,h,c,t='#d8552c'):
    s=ret(x,y-h,w,h,c,5)+poli([(x-6,y-h),(x+w/2,y-h-w*.38),(x+w+6,y-h)],t,5); nx=max(2,int(w//34)); ny=max(1,int(h//52))
    for i in range(nx):
        for j in range(ny): s+=ret(x+w*(i+.5)/nx-9,y-h+16+j*50,18,26,'#ffe48a' if r.random()<.35 else '#2a3a6a',3,3)
    return s
def predio(r,x,y,w,h,c,j='#ffe48a',j2='#2a3a6a'):
    s=ret(x,y-h,w,h,c,5); nx=max(2,int(w//28)); ny=int(h//34)
    for i in range(nx):
        for k in range(ny): s+=ret(x+w*(i+.5)/nx-7,y-h+14+k*34,14,17,j if r.random()<.5 else j2,0,2)
    return s
def pinheiro(x,y,e,neve=True):
    s=ret(x-7*e,y-22*e,14*e,24*e,'#6a4426',4)
    for k in range(3): w=(66-k*16)*e; b=y-(20+k*44)*e; s+=poli([(x-w,b),(x,b-70*e),(x+w,b)],'#1f7a5a' if k%2==0 else '#2a8f68',4)+(cam(f'M{x-w*.5} {b-34*e} L{x} {b-68*e} L{x+w*.5} {b-34*e}',w=8*e,s='#eaf6ff') if neve else '')
    return s
def palmeira(x,y,e): 
    s=cam(f'M{x} {y} Q{x+14*e} {y-90*e} {x+34*e} {y-170*e}',w=26*e)+cam(f'M{x} {y} Q{x+14*e} {y-90*e} {x+34*e} {y-170*e}',s='#a8743c',w=15*e)
    for a in(-170,-140,-90,-40,-10): dx,dy=math.cos(math.radians(a))*90*e,math.sin(math.radians(a))*46*e; d=f'M{x+34*e} {y-170*e} q{dx*.6} {dy-30*e} {dx} {dy+16*e}'; s+=cam(d,w=26*e)+cam(d,s='#35b04a',w=15*e)
    return s
def ondas(r,y0,y1,n,c): return ''.join(cam(f'M{x} {y} q18 -10 36 0 q18 10 36 0',s=c,w=5) for x,y in((r.uniform(0,W-80),r.uniform(y0,y1)) for _ in range(n)))
F={}
def porto():
    r=random.Random(1); s=ceu([(0,'#3a2a7a'),(.3,'#e8567a'),(.6,'#ffb45a')])+cir(960,470,150,'#ffe9a0',0)+nuvem(300,150,1.1,'#ffd9c8')+nuvem(1500,110,1.3,'#ffd9c8')+nuvem(1130,220,.7,'#ffe4d0')
    s+=ret(330,210,50,330,'#cbbfae')+ret(316,190,78,26,'#e4dac8')+ret(336,120,38,72,'#cbbfae')+poli([(330,122),(355,60),(380,122)],'#8a8f98')+cir(355,160,11,'#ffe48a',4)  # torre
    x=-20
    while x<W: w=r.uniform(74,112); h=r.uniform(110,230)*(1.25-.5*math.sin(math.pi*x/W)); s+=casa(r,x,640,w,h,r.choice(['#ffcf3f','#ff6a5c','#4fb3ff','#7ed36a','#ff9ad5','#ffa64d','#f4efe2'])); x+=w+3
    s+=cam('M330 640 Q960 40 1590 640',w=44)+cam('M330 640 Q960 40 1590 640',s='#5a6e8a',w=30)+cam('M330 640 Q960 130 1590 640',w=16)
    for k in range(1,24): t=k/24; x=330+1260*t; y=640-600*2*t*(1-t); s+=cam(f'M{x} {min(y,322)} L{x} {max(y,322)}',w=7)
    s+=ret(-10,300,1940,26,'#5a6e8a')+ret(840,262,240,40,'#f4c81e',5,10)+''.join(ret(856+i*44,270,32,18,'#2a3a6a',0,3) for i in range(5))
    s+=ret(-10,636,1940,34,'#b8a890')+ret(-10,668,1940,420,'#2b63c8',0)+ondas(r,700,1040,34,'#7fbcff')
    for x,y,e in((420,760,1),(1420,800,1.25),(930,960,1.5)): s+=cam(f'M{x-120*e} {y} Q{x} {y+34*e} {x+130*e} {y-14*e} L{x+104*e} {y+40*e} Q{x} {y+66*e} {x-96*e} {y+40*e}Z','#8a4a24')+ret(x-3*e,y-150*e,8*e,160*e,O,0)+poli([(x+8*e,y-146*e),(x+86*e,y-130*e),(x+82*e,y-44*e),(x+8*e,y-44*e)],'#fff4dc',5)+''.join(cam(f'M{x+(24+k*20)*e} {y-138*e} V{y-48*e}',s='#e0483a',w=9*e) for k in range(3))+''.join(f'<ellipse cx="{x+a*e}" cy="{y+2*e}" rx="{20*e}" ry="{15*e}" {st("#6a3a1c",4)}/>' for a in(-60,-22,60))
    return s
def brasil():
    r=random.Random(2); s=ceu([(0,'#1a9be8'),(.55,'#9fe6ff')])+cir(1600,150,84,'#ffd21f')+nuvem(420,130,1.2)+nuvem(1130,90,1)+nuvem(1800,330,.8)
    s+=cam('M-40 660 C140 180 330 120 420 190 C560 260 640 520 760 660Z','#3f9e52')+cam('M560 660 C640 420 760 380 830 420 C960 470 1000 580 1080 660Z','#2f8246')
    s+=ret(372,96,16,100,'#f4f4f0',5)+ret(318,112,124,15,'#f4f4f0',5,6)+cir(380,86,13,'#f4f4f0',5)+cam('M420 220 L800 414',w=5)+ret(580,306,46,32,'#e0483a',5,6)
    for y,n in((470,9),(520,12),(570,15),(620,17)):
        for i in range(n): x=60+i*42+(y%3)*9+(620-y)*.7; s+=ret(x,y-r.uniform(0,12),40,44,r.choice(['#ff6a5c','#ffcf3f','#4fb3ff','#ff9ad5','#f4a24a','#b28bff','#f4efe2']),4)+ret(x+12,y+10,14,14,'#2a3a6a',0)
    x=1010
    while x<W: w=r.uniform(56,96); s+=predio(r,x,664,w,r.uniform(130,330),r.choice(['#8fa6c8','#b9c6dc','#6f88b4','#d8dfec']),'#fff3b0'); x+=w+4
    s+=ret(-10,656,1940,120,'#2b8fe8',0)+ondas(r,680,760,16,'#bfe8ff')+cam('M-10 770 Q960 735 1930 770 V1090 H-10Z','#ffe3a0')
    # calçadão às ondas
    for k in range(4): y=905+k*48; s+=cam(f'M-60 {y} '+' '.join(f'q60 -44 120 0 q60 44 120 0' for _ in range(9)),s='#1c1c24' if k%2==0 else '#ffffff',w=26)
    for x,y,e in((110,850,1.3),(560,830,1.0),(1260,835,1.05),(1760,860,1.4)): s+=palmeira(x,y,e)
    return s+cir(900,835,30,'#fff')+cam('M880 815 l40 14 m-44 16 l44 -8 m-22 -26 l4 44',w=5)
def gelo():
    r=random.Random(3); s=ceu([(0,'#0a1648'),(.5,'#1f5a9a'),(.8,'#7fc4e8')])+estrelas(r,120,520)
    for y,c in((190,'#4affc0'),(240,'#4ac8ff'),(290,'#a06aff')): s+=f'<path d="M-20 {y} C300 {y-150} 620 {y+130} 980 {y-20} S1640 {y-130} 1940 {y+40}" fill="none" stroke="{c}" stroke-width="54" opacity=".42" stroke-linecap="round"/>'
    for x,w,h,c in((210,430,330,'#5f7fb4'),(1690,470,360,'#5f7fb4'),(620,480,420,'#6f90c4'),(1330,520,450,'#6f90c4'),(980,680,600,'#86a6d4')):
        s+=poli([(x-w/2,700),(x,700-h),(x+w/2,700)],c)+poli([(x,700-h),(x-w*.17,700-h*.66),(x-w*.07,700-h*.72),(x,700-h*.6),(x+w*.08,700-h*.7),(x+w*.17,700-h*.66)],'#f4faff',5)
    s+=cam(f'M980 100 V52',w=6)+poli([(980,52),(1030,66),(980,82)],'#e0483a',4)
    s+=cam('M-20 700 Q300 620 640 690 T1320 680 T1960 690 V1100 H-20Z','#e4f2ff')+cam('M-20 850 Q400 780 960 850 T1960 840 V1100 H-20Z','#ffffff',O,5)
    for x,y,e in((90,760,1.3),(210,720,.9),(1840,770,1.4),(1720,715,.9),(520,700,.7),(1450,700,.75),(40,1010,1.9),(1880,1020,2.0),(300,980,1.2),(1610,985,1.2)): s+=pinheiro(x,y,e)
    for x,y,e in((370,780,1.0),(1570,790,1.05)): s+=ret(x-60*e,y-62*e,120*e,64*e,'#a8623a')+poli([(x-80*e,y-58*e),(x,y-130*e),(x+80*e,y-58*e)],'#f4faff')+ret(x-14*e,y-40*e,28*e,42*e,'#ffe48a',4)+cam(f'M{x+34*e} {y-110*e} q14 -20 0 -36 q-14 -18 4 -36',s='#dfe8f4',w=9)
    s+=cir(960,985,52,'#fff')+cir(960,915,38,'#fff')+cir(947,908,4,O,0)+cir(973,908,4,O,0)+poli([(960,916),(1000,922),(960,926)],'#ff8a2a',3)+ret(928,866,64,18,'#1c2a5a',5)+ret(938,828,44,42,'#1c2a5a',5); return s
def cidade():
    r=random.Random(4); s=ceu([(0,'#0f8a9a'),(.35,'#4fd0c0'),(.62,'#ffd27a')])+nuvem(250,120,1,'#fff0d0')+nuvem(1240,80,1.2,'#fff0d0')+nuvem(1720,230,.8,'#fff0d0')
    x=-10
    while x<W: w=r.uniform(70,120); s+=predio(r,x,700,w,r.uniform(150,300),r.choice(['#2f8fa8','#3aa6b4','#287a96']),'#bff4ec','#1f5a7a'); x+=w
    # hospital com um comprimido no telhado
    s+=ret(120,360,270,345,'#fff')+ret(120,360,270,40,'#e0484a')+ret(238,440,34,110,'#e0484a',4)+ret(200,478,110,34,'#e0484a',4)+ret(214,610,82,95,'#8fd8f4')+f'<g transform="rotate(-24 255 300)">'+ret(165,265,180,76,'#fff',6,38)+cam('M255 265 H203 A38 38 0 0 0 203 341 H255Z','#ff5a6a')+'</g>'
    # bolsa cripto: torre de moedas e seta
    for k in range(9): s+=f'<ellipse cx="560" cy="{690-k*34}" rx="92" ry="26" {st("#ffc93c" if k%2 else "#ffb020",5)}/>'
    s+=cir(560,356,60,'#ffc93c')+cam('M560 322 V390 M538 340 H572 Q592 340 576 356 H544 H578 Q598 374 572 374 H538',w=8)+cam('M680 640 L760 540 L820 590 L960 390',w=30)+cam('M680 640 L760 540 L820 590 L960 390',s='#4be07a',w=17)+poli([(925,384),(990,350),(985,424)],'#4be07a',6)
    # mónaco: casino e iate
    s+=ret(1040,470,330,235,'#f8ecd0')+cam('M1120 470 a85 85 0 0 1 170 0Z','#3ab0a0')+cam('M1205 385 V340',w=6)+poli([(1205,340),(1250,352),(1205,366)],'#e0483a',4)+''.join(cam(f'M{1070+i*62} 705 V600 a22 22 0 0 1 44 0 V705Z','#5a3a7a',O,5) for i in range(5))+''.join(cir(1062+i*36,520,9,'#ffe48a',3) for i in range(9))
    # pizzaria abandonada
    s+=ret(1470,440,300,265,'#6a3a7a')+ret(1450,410,340,44,'#e0483a')+poli([(1530,404),(1620,200),(1712,404)],'#ffd070')+''.join(cir(x,y,17,'#d8402a',4) for x,y in((1600,340),(1650,360),(1622,280)))+cam('M1530 404 Q1620 440 1712 404',s='#b8703a',w=20)+ret(1590,590,70,115,'#1c1430')+''.join(ret(x,510,56,56,'#ffe48a' if x<1600 else '#1c1430',5) for x in(1500,1690))+cam('M1690 510 l56 56 m0 -56 l-56 56',s='#a8743c',w=11)
    s+=ret(-10,700,1940,44,'#e8d8c0')+ret(-10,742,1940,350,'#4a4470',0)+''.join(ret(60+i*170,905,96,16,'#ffe48a',0,6) for i in range(12))+ret(-10,1010,1940,90,'#e8d8c0')
    for i,x in enumerate((200,660,1180,1640)): c=['#ff5a6a','#ffc93c','#4fb3ff','#7ed36a'][i]; y=[840,985,835,980][i]; s+=ret(x,y-56,190,52,c,6,20)+cam(f'M{x+34} {y-56} l28 -42 h76 l30 42Z','#dff4ff')+''.join(cir(x+a,y-4,22,'#1c1c24')+cir(x+a,y-4,9,'#d8dce4',3) for a in(44,146))
    return s
def espaco():
    r=random.Random(5); s=ceu([(0,'#050618'),(.5,'#1c1050'),(.85,'#5a2a8a')])+estrelas(r,260,800)+f'<ellipse cx="560" cy="330" rx="700" ry="120" fill="#7a3ac8" opacity=".25" transform="rotate(-14 560 330)"/>'
    s+=cir(1460,300,190,'#ff9a5a')+f'<clipPath id="p"><circle cx="1460" cy="300" r="187"/></clipPath><g clip-path="url(#p)">'+''.join(ret(1240,y,440,h,c,0) for y,h,c in((150,34,'#ffb87a'),(230,50,'#e87a44'),(330,30,'#ffc894'),(390,60,'#d8683a')))+'</g>'+cam('M1210 372 C1130 440 1500 420 1700 250 C1790 170 1690 190 1640 214',w=30)+cam('M1210 372 C1130 440 1500 420 1700 250 C1790 170 1690 190 1640 214',s='#ffe0a0',w=17)
    s+=cir(300,210,84,'#4fb3ff')+cam('M240 180 q40 -40 80 -10 q30 30 -10 50 q-50 20 -70 -40Z','#6ad07a',O,4)
    def nave(x,y,e,c,d): k=1 if d else -1; return f'<g transform="translate({x} {y}) scale({e*k} {e})">'+poli([(-90,0),(-30,-26),(70,-16),(120,0),(70,16),(-30,26)],c)+poli([(-40,-22),(-96,-72),(10,-20)],'#c8d0e4')+poli([(-40,22),(-96,72),(10,20)],'#c8d0e4')+f'<ellipse cx="46" cy="-4" rx="26" ry="11" {st("#7fe7ff",4)}/>'+poli([(-90,-12),(-150,0),(-90,12)],'#ffb040',4)+'</g>'
    for x1,y1,x2,y2,c in((760,170,1080,250,'#4affa0'),(690,430,980,330,'#4affa0'),(1240,560,900,480,'#ff4a6a')): s+=cam(f'M{x1} {y1} L{x2} {y2}',s=c,w=9)
    s+=nave(620,140,1,'#4f7af0',1)+nave(560,470,.8,'#4f7af0',1)+nave(1330,590,.95,'#e0485a',0)+nave(1120,130,.6,'#e0485a',0)+cir(1170,300,26,'#ffb040',4)+poli([(1170+math.cos(a*.524)*(64 if a%2 else 32),300+math.sin(a*.524)*(64 if a%2 else 32)) for a in range(12)],'#ffe48a',5)
    s+=cam('M-20 760 Q300 690 700 740 T1400 720 T1960 750 V1100 H-20Z','#8a7ab4')+cam('M-20 880 Q500 820 1000 880 T1960 870 V1100 H-20Z','#a294c8',O,5)
    for x,y,a in((420,820,70),(1010,790,52),(1500,830,84),(720,980,110),(1250,1000,90),(180,1010,80)): s+=f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{a*.32}" {st("#7466a0",5)}/>'
    for x,y,e in((190,770,1.2),(1720,775,1.35)): s+=cam(f'M{x-100*e} {y} a{100*e} {100*e} 0 0 1 {200*e} 0Z','#dfe6f4')+cam(f'M{x-50*e} {y-86*e} V{y} M{x} {y-100*e} V{y} M{x+50*e} {y-86*e} V{y}',w=4)+ret(x-24*e,y-46*e,48*e,48*e,'#4affc8',5,6)+cam(f'M{x+84*e} {y-54*e} l{34*e} -{80*e}',w=8)+cir(x+120*e,y-140*e,13*e,'#ff4a6a',4)
    return s
def dvm():
    r=random.Random(6); s=ceu([(0,'#7a1c3a'),(.4,'#e8562a'),(.7,'#ffc05a')])+cir(960,330,200,'#ffe08a',0)+''.join(ret(700,y,520,12,'#ffb45a',0,6) for y in(300,350,400,446))
    for x,y,w,h,c in((-40,700,330,360,'#c8562e'),(250,700,220,230,'#d8683a'),(520,700,150,140,'#d8683a')): s+=poli([(x,y),(x+w*.1,y-h),(x+w*.86,y-h),(x+w,y)],c)+''.join(cam(f'M{x+w*.09+k*3} {y-h+40+k*62} H{x+w*.88+k*4}',s='#f0905a',w=11) for k in range(int(h/70)))
    s+=poli([(1240,700),(1480,250),(1640,250),(1900,700)],'#4a2430')+cam('M1480 250 Q1560 290 1640 250 L1670 300 Q1640 380 1610 330 Q1590 480 1560 360 Q1530 420 1510 320 Q1490 350 1470 280Z','#ff7a1a')+''.join(cir(x,y,q,c,5) for x,y,q,c in((1530,180,58,'#6a3a48'),(1610,140,74,'#7a4654'),(1700,90,92,'#8a5260')))+''.join(poli([(x,y),(x+14,y-26),(x+28,y)],'#ff9a2a',4) for x,y in((1420,220),(1700,250),(1390,320),(1760,340)))
    s+=ret(-10,692,1940,400,'#f0a04a',0)+cam('M-10 700 Q480 664 960 700 T1930 700',w=6)+f'<path d="M960 692 H1930 V1090 H960Z" fill="#8a3a30"/>'
    s+=cam('M930 690 C1010 760 840 830 930 920 C1000 990 900 1050 940 1100 H1100 C1050 1040 1130 990 1060 910 C990 840 1110 770 1010 690Z','#ff7a1a')+cam('M965 696 C1030 770 890 830 980 920 C1050 990 960 1050 1000 1096',s='#ffe04a',w=22)
    for x,y,e in((150,850,1.2),(560,780,.8),(700,980,1.25)): s+=cam(f'M{x} {y} V{y-130*e} M{x} {y-50*e} h{-44*e} v{-44*e} M{x} {y-34*e} h{44*e} v{-50*e}',w=36*e)+cam(f'M{x} {y} V{y-130*e} M{x} {y-50*e} h{-44*e} v{-44*e} M{x} {y-34*e} h{44*e} v{-50*e}',s='#3fa04a',w=24*e)
    def pata(x,y,e,c): return f'<ellipse cx="{x}" cy="{y}" rx="{44*e}" ry="{26*e}" fill="{c}"/>'+''.join(f'<ellipse cx="{x+a*e}" cy="{y-34*e}" rx="{12*e}" ry="{16*e}" fill="{c}"/>' for a in(-34,0,34))
    s+=''.join(pata(x,y,1,'#c87830') for x,y in((330,900),(430,1000),(240,1030)))+''.join(pata(x,y,1.1,'#5a2024') for x,y in((1390,860),(1530,980),(1300,1010),(1740,890)))
    for x,y in((1640,800),(1840,1010),(1220,790)): s+=poli([(x-50,y),(x-30,y-46),(x+20,y-54),(x+54,y)],'#4a2430')+cam(f'M{x-14} {y-40} l12 18 l-14 20',s='#ff7a1a',w=6)
    s+=poli([(395,470),(410,300),(440,300),(455,470)],'#2f6be0')+poli([(440,300),(560,330),(440,372)],'#4f8cff')+poli([(1200,694),(1212,554),(1236,554),(1248,694)],'#3a1a22')+poli([(1212,554),(1100,582),(1212,620)],'#ff5a2a'); return s
def destruicao():
    """a mesma cidade, depois do Magma: prédios partidos, lava na rua, cinza no ar"""
    r=random.Random(11); s=ceu([(0,'#2a1220'),(.45,'#8a2a20'),(.8,'#ff8a3a')])+cir(1430,300,120,'#ffb060',0)+''.join(f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{a*.34:.0f}" fill="#1c0e18" opacity=".55"/>' for x,y,a in((300,150,340),(860,90,420),(1560,170,400),(1180,250,260)))
    def ruina(x,y,w,h,c,j='#2a1420'):
        t=[(x,y),(x,y-h*r.uniform(.6,1))]; n=6
        for k in range(1,n): t.append((x+w*k/n,y-h*r.uniform(.5,1)))
        t+=[(x+w,y-h*r.uniform(.5,.95)),(x+w,y)]; q=poli(t,c); lim=min(h-(y-p[1]) for p in t[1:-1])
        for a in range(int(w//46)):
            for b in range(int(h//62)):
                yy=y-40-b*62
                if y-yy<h*.46: q+=ret(x+16+a*46,yy-26,24,34,r.choice([j,j,'#ff9a3a']),4)
        return q+cam(f'M{x+w*.3:.0f} {y-h*.5:.0f} l{w*.12:.0f} 40 l-{w*.1:.0f} 34 l{w*.14:.0f} 50',s='#140a12',w=6)
    for k in range(12): s+=ruina(k*170-30,690,150,r.randint(180,330),r.choice(['#5a3440','#4a2c3c','#6a3a40']))
    for x,w,h,c in((-30,270,520,'#8a5048'),(270,200,360,'#a05a48'),(1440,230,420,'#8a5048'),(1690,280,560,'#70404a')): s+=ruina(x,780,w,h,c)
    s+=poli([(620,770),(700,500),(1010,420),(1060,520),(800,640),(760,780)],'#7a4a4c')+''.join(ret(740+k*64,560-k*22,30,30,'#2a1420',4) for k in range(4))
    s+=cam('M-20 770 Q480 736 960 770 T1960 766 V1100 H-20Z','#3a2430')+cam('M700 1100 C760 960 980 930 940 850 C920 800 1000 780 1010 768 H1090 C1090 800 1050 830 1090 880 C1150 960 980 1010 1020 1100Z','#ff6a1a')+cam('M800 1100 C850 980 1040 950 1000 868 C990 830 1030 800 1046 776',s='#ffe04a',w=24)
    for x,y,e in((180,900,1.2),(470,1000,1),(1380,940,1.1),(1700,1010,1.3),(1240,1040,.8),(640,880,.7)): s+=poli([(x-70*e,y),(x-50*e,y-50*e),(x-6*e,y-66*e),(x+44*e,y-34*e),(x+74*e,y)],'#6a4650')+poli([(x-20*e,y),(x+6*e,y-34*e),(x+40*e,y)],'#8a5c5e',5)+cam(f'M{x+30*e} {y-30*e} l{34*e} {-50*e}',s='#d0c0b8',w=7)
    for x,y,e in((330,800,1.1),(1520,800,1.2),(110,700,.9),(1820,760,1),(880,610,.8)): s+=cam(f'M{x} {y} q{-44*e} {-46*e} {-8*e} {-104*e} q{6*e} {36*e} {24*e} {24*e} q{-4*e} {-46*e} {26*e} {-74*e} q{-2*e} {60*e} {28*e} {88*e} q{12*e} {44*e} {-28*e} {66*e}Z','#ff7a1a')+cam(f'M{x+8*e} {y} q{-18*e} {-26*e} {4*e} {-56*e} q{8*e} {26*e} {20*e} {30*e} q{4*e} {16*e} {-10*e} {26*e}Z','#ffe04a',w=4)
    return s+''.join(cir(r.uniform(0,W),r.uniform(0,H),r.choice([3,4,5,7]),r.choice(['#ffb060','#ff7a2a','#d8c8c0']),0) for _ in range(120))
def espectro():
    r=random.Random(7); s=ceu([(0,'#0a0420'),(.45,'#3a1070'),(.8,'#8a2ab8')])+estrelas(r,110,560)
    s+=f'<ellipse cx="960" cy="300" rx="560" ry="250" fill="#1a0638" opacity=".75"/>'+''.join(f'<path d="M{960+k*330} 210 q{-k*150} 10 {-k*220} 110 q{k*150} 20 {k*220} -110Z" fill="#e8a0ff"/><circle cx="{960+k*215}" cy="276" r="17" fill="#fff"/>' for k in(-1,1))
    s+='<path d="M610 410 Q960 610 1310 410 Q1240 560 960 566 Q680 560 610 410Z" fill="#e8a0ff"/>'+''.join(f'<path d="M{690+k*60} {452+36*math.sin(math.pi*(k+1)/10):.0f} l26 60 l26 -56Z" fill="#1a0638"/>' for k in range(9))
    def torre(x,y,w,h,c='#3a2058'): return ret(x-w/2,y-h,w,h,c)+poli([(x-w*.72,y-h),(x,y-h-w*1.5),(x+w*.72,y-h)],'#7a2ac8')+cam(f'M{x-9} {y-h+70} v-22 a9 9 0 0 1 18 0 v22Z','#ffd84a',O,4)+cam(f'M{x-9} {y-h+170} v-22 a9 9 0 0 1 18 0 v22Z','#ffd84a',O,4)
    for x,w,h in((90,90,330),(230,70,430),(350,84,270),(1580,84,280),(1700,74,450),(1840,94,340)): s+=torre(x,740,w,h)
    s+=ret(40,560,370,184,'#2a1644')+''.join(ret(40+i*47,536,26,28,'#2a1644') for i in range(8))+ret(1530,560,360,184,'#2a1644')+''.join(ret(1530+i*46,536,26,28,'#2a1644') for i in range(8))
    for x,y,e in((520,640,1),(760,690,.7),(1180,680,.75),(1420,630,1)): s+=poli([(x-80*e,y),(x+80*e,y),(x+34*e,y+62*e),(x,y+90*e),(x-40*e,y+56*e)],'#5a3a80')+f'<ellipse cx="{x}" cy="{y}" rx="{80*e}" ry="{15*e}" {st("#8a5ab8",5)}/>'+poli([(x-12*e,y-4),(x+4*e,y-66*e),(x+20*e,y-4)],'#e070ff',4)
    s+=cam('M-20 770 Q480 720 960 770 T1960 760 V1100 H-20Z','#241040')+cam('M-20 920 Q480 870 960 920 T1960 910 V1100 H-20Z','#180a2e',O,5)
    for x,y,e in((130,880,1.2),(420,840,.8),(1500,845,.85),(1790,890,1.3),(700,1030,1.1),(1240,1035,1.15)): s+=''.join(poli([(x+a*e-14*e,y),(x+a*e+b*e,y-h*e),(x+a*e+14*e,y)],c,4) for a,b,h,c in((-26,-10,56,'#b04aff'),(24,8,64,'#c86aff'),(0,0,100,'#e8a0ff')))
    for x,y,e in((300,980,1),(980,900,.8),(1620,1010,1)): s+=cam(f'M{x-34*e} {y} v{-54*e} a{34*e} {34*e} 0 0 1 {68*e} 0 v{54*e} l{-17*e} {-14*e} l{-17*e} {14*e} l{-17*e} {-14*e}Z','#efe6ff',O,5)+cir(x-12*e,y-54*e,6*e,O,0)+cir(x+12*e,y-54*e,6*e,O,0)
    return s
F=dict(porto=porto,brasil=brasil,gelo=gelo,cidade=cidade,espaco=espaco,destruicao=destruicao,dvm=dvm,espectro=espectro)
CARTAO=dict(cidade=1290,espaco=1200,destruicao=700,dvm=700)     # de onde se corta o cartão ao alto (x)
SIMB=dict(destruicao=f'<svg viewBox="0 0 256 256" width="256" height="256">{cir(128,128,116,"#5a2430",10)}'+poli([(60,200),(60,96),(92,70),(108,104),(136,60),(160,96),(196,82),(196,200)],'#c86a50',9)+''.join(ret(x,y,22,28,'#2a1420',5) for x,y in((78,120),(118,130),(158,120)))+cam('M96 214 C110 180 150 186 138 150 C176 176 168 200 158 218Z','#ff9a2a',w=8)+'</svg>',cidade=f'<svg viewBox="0 0 256 256" width="256" height="256">{cir(128,128,116,"#3ab0b8",10)}'+poli([(70,190),(128,46),(188,190)],'#ffd070',9)+''.join(cir(x,y,13,'#d8402a',5) for x,y in((112,140),(146,160),(126,100)))+cam('M70 190 Q128 214 188 190',s='#b8703a',w=20)+'</svg>',
 espaco=f'<svg viewBox="0 0 256 256" width="256" height="256">{cir(128,128,116,"#2a1a70",10)}'+cir(128,124,54,'#ff9a5a',8)+cam('M58 160 C40 190 150 160 196 96 C214 66 184 74 172 82',w=22)+cam('M58 160 C40 190 150 160 196 96 C214 66 184 74 172 82',s='#ffe0a0',w=12)+'</svg>',
 dvm=f'<svg viewBox="0 0 256 256" width="256" height="256"><path d="M128 12 A116 116 0 0 0 128 244Z" fill="#2f6be0"/><path d="M128 12 A116 116 0 0 1 128 244Z" fill="#ff6a1a"/>'+cir(128,128,116,'none',10)+poli([(140,20),(96,132),(130,132),(112,236),(168,108),(132,108)],'#ffe04a',8)+'</svg>')
if __name__=='__main__':
    os.makedirs(U+'Capitulos',exist_ok=True); so=sys.argv[1:] or list(F)
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(viewport=dict(width=W,height=H))
        for n in so:
            g.set_content(f'<body style="margin:0"><svg viewBox="0 0 {W} {H}" width="{W}" height="{H}">{F[n]()}</svg>'); g.screenshot(path='/tmp/_f.png'); im=cv2.imread('/tmp/_f.png'); cv2.imwrite(U+f'Capitulos/{n}.jpg',im,[1,90])
            if n in CARTAO: x=CARTAO[n]; cv2.imwrite(U+f'Biomas/{n}.png',cv2.resize(im[:,x:x+519],(500,1040),interpolation=3))
            if n in SIMB: g.set_content(f'<body style="margin:0;background:transparent">{SIMB[n]}'); g.screenshot(path=U+f'Biomas/s_{n}.png',clip=dict(x=0,y=0,width=256,height=256),omit_background=True)
        b.close()

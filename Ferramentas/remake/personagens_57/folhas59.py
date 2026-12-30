"""folhas de aprovação das personagens: como está | agora, com número e nome"""
import os,sys; from PIL import Image,ImageDraw,ImageFont
O='/home/claude/tx/out/'; S='/home/claude/tx/folhas/'; ft=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
N='Paulo,Kuma,Mecha Paulo,Animatronic,Golden,Dino,Mecha Dino,Indian Pride,Team Dino Guy,Team Magma Guy,Mourão,Jhonny B.,Santos,Magma,PNG,MJC,Francesinha,João Sujo,Vicente,Santos Gym,Hélder,Espectro,Cria,Guna,João Limpo,Mentelisa,Dragão Azul,Gavião,Coxinha,Paula,Mei Vox,Rui Turbo,Mei Sakura,Rui Retro,O Doutor,Prepúcio Lopez,Aurélio Supremo,Francisco Moedas,Yumi Hoshino,Paulo Gala,Team Espectro Guy,Cria Copa,Guna São João,Guna Inverno,Kuma Sumo,Kuma Panda,Nightmare,Dino Fóssil,Mourão Pasteleiro,Mourão Pai Natal,Jhonny Finalista,Jhonny Rockstar,Santini Elegantini,Magma Gelo,Magma Diamante,JPG,GIF,MJC Diretora,MJC Bruxa,Francesinha Veg.,Francesinha Prato,João Pirata,Vicente Golfista,Vicente do Iate,Hélder Surfista,Hélder Alpinista,Espectro de Luz,Espectro Rubro,Cria Carnaval,Mentelisa Grito,Mentelisa Pop Art,Dragão Vermelho,Dragão Esqueleto,Gavião Polícia,Gavião Ninja,Pastel de Bacalhau,Coxinha Brigadeiro,Paula Graffiti,Paula Basquete,Mei Halloween,Rui Rali,Doutor de Bata,Doutor Praia,Prepúcio Skater,Prepúcio Mariachi,Aurélio Imperador,Aurélio Sombrio,Francisco Cripto,Francisco Natal,Yumi Inverno,Yumi Leitura,Makene,Vaz.,Tiago,Dyaze Preso,Vírus,Dyaze Original,Dyaze Deus da Morte'.split(',')
G=[('1 Turma e amigos',[12,15,10,11,18,37,91,92,93,36,17,24]),('2 Pilotos',[7,8,9,20,22,23,34,35,38,29,30,31]),('3 Bichos robos e comida',[1,2,4,6,26,27,16,28,21,25,40,33]),('4 Fatos 1',[19,52,39,48,49,50,51,57,58,62,63,87]),('5 Fatos 2',[41,42,43,61,64,65,68,69,70,77,78,88]),('6 Fatos 3',[32,79,80,81,82,83,84,85,86,89,90,96]),('7 Fatos de bichos e comida',[44,45,46,47,53,54,59,60,71,72,73,74]),('8 Especiais',[75,76,66,67,94,95,97])]
for t,ids in G:
    if len(sys.argv)>1 and t[0] not in sys.argv[1]: continue
    w,h=300,411; c=3; r=-(-len(ids)//c); cw=2*w+8; m=22; W=Image.new('RGB',(c*cw+(c+1)*m,96+r*(h+66)),(15,18,34)); d=ImageDraw.Draw(W); d.text((m,14),t[2:].replace('robos','robôs').replace('Bichos rob','Bichos, rob'),font=ft(36),fill='white'); d.text((W.width-m,22),'esquerda: como está   ·   direita: novo',font=ft(24),fill=(255,206,70),anchor='ra')
    for k,i in enumerate(ids):
        x=m+k%c*(cw+m); y=74+k//c*(h+66); d.text((x,y+4),f'{i:02d}  {N[i]}',font=ft(28),fill=(255,206,70))
        for j,f in enumerate(('antes','depois')):
            p=O+f'p{i}_{f}_f.png'
            if os.path.exists(p): W.paste(Image.open(p).convert('RGB').resize((w,h),Image.LANCZOS),(x+j*(w+8),y+44))
    W.save(S+f'Personagens {t}.jpg',quality=90); print(t,W.size)

"""22/12: faixa dos pórticos (era uma placa lisa a brilhar): setas, xadrez e 'ITM KART', com moldura."""
from PIL import Image, ImageDraw, ImageFont
import os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../Assets/ITM_Jogo')
W, H = 2048, 136; im = Image.new('RGB', (W, H), (16, 18, 34)); d = ImageDraw.Draw(im); F = ImageFont.truetype(R + '/Resources/ITM_Fonte/Bungee.ttf', 92)
for x0 in (0, W - 204):
    for i in range(12):
        for j in range(8): d.rectangle([x0 + i * 17, j * 17, x0 + i * 17 + 16, j * 17 + 16], fill=(245, 245, 245) if (i + j) % 2 else (20, 20, 26))
def seta(x, s, c): d.polygon([(x, 26), (x + 26 * s, 26), (x + 62 * s, 68), (x + 26 * s, 110), (x, 110), (x + 36 * s, 68)], fill=c)
for k in range(5): seta(262 + k * 58, 1, (255, 201, 60) if k % 2 == 0 else (255, 140, 40)); seta(W - 262 - k * 58, -1, (255, 201, 60) if k % 2 == 0 else (255, 140, 40))
t = 'ITM KART'; w = d.textlength(t, font=F); d.text(((W - w) / 2 + 4, 68 + 4), t, font=F, fill=(0, 0, 0), anchor='lm'); d.text(((W - w) / 2, 68), t, font=F, fill=(255, 255, 255), anchor='lm')
for s in (-1, 1): d.polygon([(W / 2 + s * (w / 2 + 70) + a, b) for a, b in ((-34, 96), (-40, 44), (-18, 66), (0, 32), (18, 66), (40, 44), (34, 96))], fill=(255, 201, 60))
d.rectangle([0, 0, W - 1, H - 1], outline=(255, 201, 60), width=7); im.save(R + '/Favela/Texturas/faixa_itm.png')

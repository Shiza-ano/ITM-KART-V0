import sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, '/tmp/comparar')
KARTS = ['colegio', 'rabelo', 'eletrico', 'trono', 'chuveiro', 'treno', 'vulcao', 'tanque', 'banana', 'taco', 'fusca', 'kombi',
         'broca', 'diligencia', 'trex', 'dragao', 'jdm', 'formula', 'nave', 'ninja', 'pizza', 'abobora', 'pesadelo', 'coroa']
NOMES = dict(colegio='KART DO COLÉGIO', rabelo='BARCO RABELO', eletrico='ELÉTRICO 67', trono='TRONO', chuveiro='CHUVEIRO', treno='TRENÓ A JATO',
             vulcao='KART VULCÃO', tanque='TANQUE', banana='BANANA', taco='TACO', fusca='FUSCA DE CARNAVAL', kombi='KOMBI DA PRAIA', broca='BROCA',
             diligencia='DILIGÊNCIA DO XERIFE', trex='ESQUELETO T-REX', dragao='DRAGÃO', jdm='JDM 09', formula='FÓRMULA RIVIERA', nave='NAVE HOVER',
             ninja='NINJA', pizza='PIZZA', abobora='ABÓBORA ASSOMBRADA', pesadelo='PESADELO', coroa='KART ITM COROA')
A = ['frente', 'lado', 'tras', 'cima']
W, H = 480, 330
f = ImageFont.truetype('/home/claude/itm-kart-v0/Assets/ITM_Jogo/Resources/ITM_Fonte/Bungee.ttf', 26)
f2 = ImageFont.truetype('/home/claude/itm-kart-v0/Assets/ITM_Jogo/Resources/ITM_Fonte/Bungee.ttf', 20)
for n, k in enumerate(KARTS):
    im = Image.new('RGB', (W * 4, H * 2 + 100), (18, 20, 42)); d = ImageDraw.Draw(im)
    d.text((12, 8), '%02d · %s LENDA' % (n + 1, NOMES[k]), fill=(255, 225, 77), font=f)
    for r, p in enumerate(['original', 'novo']):
        y0 = 50 + r * (H + 25)
        d.text((12, y0 - 4), 'A — ORIGINAL (o do jogo)' if r == 0 else 'B — NOVO (modelado agora)', fill=(124, 245, 207) if r else (201, 204, 242), font=f2)
        for c, a in enumerate(A):
            im.paste(Image.open('/tmp/comparar/karts/%s_%s_%s.png' % (k, p, a)).convert('RGB').resize((W, H)), (c * W, y0 + 22))
    im.save('/tmp/comparar/folhas/%02d_%s.jpg' % (n + 1, k), quality=85)
print('ok')

import json
from mapa import mapa
from PIL import Image
import uuid, re, os
UI = '/home/claude/itm-kart-v0/Assets/ITM_Jogo/Resources/ITM_UI/Mapas/'
V = {'Arena': (0.04, 30, 16), 'Toquio': (0.28, 30, 14), 'Jurassico': (0.03, 34, 14), 'Monaco': (0.12, 30, 16), 'Galactico': (0.2, 30, 14),
     'Submerso': (0.1, 26, 10), 'Natal': (0.92, 30, 14), 'Canyon': (0.68, 34, 16), 'Pantano': (0.12, 30, 10), 'Vulcao': (0.3, 36, 18),
     'Aeroporto': (0.02, 30, 14), 'Fabrica': (0.3, 30, 12), 'Oeste': (0.96, 26, 10), 'Egito': (0.6, 34, 14), 'Medieval': (0.1, 32, 16), 'Parque': (0.4, 34, 16)}
ref = open(UI + 'porto.png.meta').read()
for n, (f, atras, alto) in V.items():
    N = len(json.load(open('/home/claude/itm-kart-v0/Assets/ITM_Jogo/Editor/Mapas/ITM_%s.json' % n))['flags'])
    out = UI + n.lower() + '.png'
    mapa(dict(nome='ITM_' + n, i=int(N * f), atras=atras, alto=alto, frente=60, olhar=2, fov=58), out, 686, 343)
    if not os.path.exists(out + '.meta'):
        open(out + '.meta', 'w').write(re.sub(r'guid: \w+', 'guid: ' + uuid.uuid4().hex, ref, count=1))
im = Image.new('RGB', (686 * 4, 343 * 4))
for k, n in enumerate(V): im.paste(Image.open(UI + n.lower() + '.png'), ((k % 4) * 686, (k // 4) * 343))
im.resize((1372, 686)).save('/tmp/claude-0/-home-claude/5f9397ad-2abd-5cda-9392-c4669f03bbd2/scratchpad/fotos_mapas.png')

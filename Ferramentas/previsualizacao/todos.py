import json, sys
from mapa import mapa
from PIL import Image
S='/tmp/claude-0/-home-claude/5f9397ad-2abd-5cda-9392-c4669f03bbd2/scratchpad/'
nomes = sys.argv[1].split(',')
for n in nomes:
    N = len(json.load(open('/home/claude/itm-kart-v0/Assets/ITM_Jogo/Editor/Mapas/ITM_%s.json' % n))['flags'])
    mapa(dict(nome='ITM_'+n, vista='cima'), '/tmp/a.png', 900, 560)
    mapa(dict(nome='ITM_'+n, i=int(N*0.3)), '/tmp/b.png', 900, 560)
    f = Image.new('RGB', (1800, 560)); f.paste(Image.open('/tmp/a.png'), (0, 0)); f.paste(Image.open('/tmp/b.png'), (900, 0)); f.save(S + 'mm_%s.png' % n)

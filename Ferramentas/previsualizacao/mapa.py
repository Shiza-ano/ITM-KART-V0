import json, sys, urllib.parse
from shot import run
from PIL import Image
def mapa(q, out, w=900, h=560):
    run('/prev/mapa.html?q=' + urllib.parse.quote(json.dumps(q)), out, w, h)
def folha(nome, out, vistas=None):
    vistas = vistas or [dict(vista='cima'), dict(i=0), dict(i=0.33), dict(i=0.66)]
    ims = []
    for k, v in enumerate(vistas):
        q = dict(nome=nome, **v)
        if 'i' in q and isinstance(q['i'], float): q['i'] = q['i']
        mapa(q, '/tmp/m%d.png' % k); ims.append(Image.open('/tmp/m%d.png' % k))
    f = Image.new('RGB', (1800, 1120))
    for k, im in enumerate(ims): f.paste(im, ((k % 2) * 900, (k // 2) * 560))
    f.save(out)
if __name__ == '__main__':
    import json as J
    N = len(J.load(open('/home/claude/itm-kart-v0/Assets/ITM_Jogo/Editor/Mapas/%s.json' % sys.argv[1]))['flags'])
    folha(sys.argv[1], sys.argv[2], [dict(vista='cima'), dict(i=2), dict(i=int(N * 0.33)), dict(i=int(N * 0.66))])

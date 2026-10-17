import json, sys, urllib.parse
from shot import run
from PIL import Image
def carro(q, out, w=800, h=500):
    run('/prev/carro.html?q=' + urllib.parse.quote(json.dumps(q)), out, w, h, transparente=bool(q.get('alpha')))
def folha(n, out, extra={}):
    vistas = [dict(az=35, el=18), dict(az=150, el=20), dict(az=90, el=2), dict(az=0, el=60), dict(az=-20, el=8, dist=330), dict(az=200, el=35)]
    ims = []
    for i, v in enumerate(vistas):
        q = dict(carro=n, **v); q.update(extra); carro(q, '/tmp/v%d.png' % i); ims.append(Image.open('/tmp/v%d.png' % i))
    f = Image.new('RGB', (1600, 1500))
    for i, im in enumerate(ims): f.paste(im, ((i % 2) * 800, (i // 2) * 500))
    f.save(out)
if __name__ == '__main__':
    folha(int(sys.argv[1]), sys.argv[2], json.loads(sys.argv[3]) if len(sys.argv) > 3 else {})

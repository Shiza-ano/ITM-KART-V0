import json, sys, urllib.parse
sys.path.insert(0,'/home/claude/prev'); from shot import run
def ver(q, out, w=1600, h=900):
    run('/prev/ver.html?q=' + urllib.parse.quote(json.dumps(q)), out, w, h, transparente=bool(q.get('alpha')))
if __name__ == '__main__':
    ids = [int(x) for x in sys.argv[1].split(',')]
    e = None if sys.argv[2] == '-' else int(sys.argv[2])
    ver(dict(items=[dict(id=i, x=k*1.2, e=e, t=0.7) for k, i in enumerate(ids)]), sys.argv[3])

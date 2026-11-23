import json, sys, urllib.parse
sys.path.insert(0,'/home/claude/prev'); from shot import run
def combo(q, out, w=1400, h=1000):
    run('/prev/combo.html?q=' + urllib.parse.quote(json.dumps(q)), out, w, h, transparente=bool(q.get('alpha')))

# Lê o ITMElenco*.cs e o ITMMateriais*.cs e escreve um JSON para a pré-visualização em three.js.
import re, json, glob, os, sys
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SC = os.path.join(RAIZ, 'Assets/ITM_Personagens/Scripts')
BASE = os.path.join(RAIZ, 'Ferramentas/personagens_base')   # v0.9o: as personagens antigas (só para o gerador)
num = r'(-?[\d.]+)f'
def nums(s): return [float(x) for x in re.findall(r'-?[\d.]+(?=f)', s)]

mats = {}
for f in glob.glob(SC + '/ITMMateriais*.cs'):
    for m in re.finditer(r'\{ "(\w+)", new DefMaterial\("(#\w+)", ([\d.]+)f, ([\d.]+)f, (null|"#\w+"), ([\d.]+)f, (null|"\w+"), (true|false)\) \}', open(f).read()):
        k, cor, liso, metal, em, emi, tex, rec = m.groups()
        mats[k] = dict(cor=cor, liso=float(liso), metal=float(metal), em=None if em == 'null' else em.strip('"'), emi=float(emi), tex=None if tex == 'null' else tex.strip('"'), rec=rec == 'true')

chars = {}
for f in sorted(glob.glob(BASE + '/ITMElenco*.cs')):
    src = open(f).read()
    for m in re.finditer(r'static GameObject (C(\d+)_\w+)\(\)\s*\{(.*?)\n        \}', src, re.S):
        fn, cid, body = m.groups()
        nodes = {'raiz': dict(nome='raiz', pai=None, pos=[0, 0, 0], rot=[0, 0, 0])}
        parts = []
        rig = {}
        for line in body.split('\n'):
            line = line.strip()
            g = re.match(r'var (g\d+) = ITMKit\.Grupo\((\w+), "([^"]*)", (.*)\);', line)
            if g:
                v = nums(g.group(4)); nodes[g.group(1)] = dict(nome=g.group(3), pai=g.group(2), pos=v[0:3], rot=v[3:6]); continue
            p = re.match(r'ITMKit\.Parte\((\w+), "([^"]*)", Forma\.(\w+), (.*), "(\w+)", (-?[\d.]+)f\);', line)
            if p:
                v = nums(p.group(4) + ',')
                parts.append(dict(pai=p.group(1), nome=p.group(2), forma=p.group(3), pos=v[0:3], rot=v[3:6], esc=v[6:9], mat=p.group(5), param=float(p.group(6)))); continue
            r = re.match(r'ITMKit\.Rig\(raiz, (\w+), (\w+), (\w+), (\w+), (\w+), (\w+), (-?[\d.]+)f, (-?[\d.]+)f, (\w+)\);', line)
            if r:
                k = r.groups(); rig.update(pernaE=k[0], pernaD=k[1], bracoE=k[2], bracoD=k[3], cabeca=k[4], cauda=k[5], angP=float(k[6]), angB=float(k[7]), plano=k[8] == 'true')
            ef = re.search(r'ITMEfeitos\.Tipo\.(\w+)', line)
            if ef: rig['efeito'] = ef.group(1)
            a = re.match(r'ITMKit\.Articulacoes\(raiz, (\w+), (\w+), (\w+), (\w+), (\w+)\);', line)
            if a:
                k = a.groups(); rig.update(antebracoE=k[0], antebracoD=k[1], canelaE=k[2], canelaD=k[3], tronco=k[4])
        chars[int(cid)] = dict(fn=fn, nodes=nodes, parts=parts, rig=rig)
out = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/prev/elenco.json'
json.dump(dict(mats=mats, chars=chars), open(out, 'w'))
print(len(mats), 'materiais', len(chars), 'personagens ->', out)

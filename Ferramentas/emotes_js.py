# Converte o ITMEmote.Calcular (C#) em JavaScript para a pré-visualização.
import re, os, sys
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
src = open(os.path.join(RAIZ, 'Assets/ITM_Jogo/Scripts/ITMEmote.cs')).read()
body = re.search(r'static Pose Calcular\(int e, float t\)\s*\{(.*?)\n        \}\n', src, re.S).group(1)
body2 = re.search(r'static Pose Exclusivo\(int id, float t\)\s*\{(.*?)\n        \}\n', src, re.S).group(1)
nexc = len(re.search(r'NomesExclusivos =\s*\{(.*?)\};', src, re.S).group(1).split('",'))
body = body.replace('NomesExclusivos.Length', str(nexc)).replace('BaseExclusivo', '100')
js = body + '\n}\nfunction Exclusivo(id, t){' + body2
js = js.replace('var p = new Pose();', 'let p = {};').replace('float PI = Mathf.PI;', 'let PI = Math.PI;')
js = re.sub(r'new Vector3\(', '[', js)
# fecha os Vector3: troca o ")" que fecha cada "[" (contagem de parênteses)
out = []; stack = []
for ch in js:
    if ch == '[': stack.append('['); out.append('['); continue
    if ch == '(': stack.append('('); out.append('('); continue
    if ch == ')':
        k = stack.pop() if stack else '('
        out.append(']' if k == '[' else ')'); continue
    out.append(ch)
js = ''.join(out)
js = re.sub(r'(\d)f\b', r'\1', js)
js = re.sub(r'\bfloat (\w+) =', r'let \1 =', js)
js = js.replace('Mathf.Sin', 'Math.sin').replace('Mathf.Min', 'Math.min').replace('Mathf.Cos', 'Math.cos').replace('Mathf.Abs', 'Math.abs').replace('Mathf.SmoothStep', 'SmoothStep').replace('Mathf.Floor', 'Math.floor').replace('Mathf.Max', 'Math.max').replace('Mathf.PI', 'Math.PI')
js = re.sub(r'(\w+) % ([\d.]+)', r'mod(\1, \2)', js)
pre = '''
function S(x){return Math.sin(x)} function Pos(x){return Math.max(0,Math.sin(x))} function Abs(x){return Math.abs(Math.sin(x))}
function mod(a,b){return a-b*Math.floor(a/b)}
function SmoothStep(a,b,t){t=Math.min(1,Math.max(0,t)); t=-2*t*t*t+3*t*t; return b*t+a*(1-t)}
export function Calcular(e, t){'''
open(sys.argv[1] if len(sys.argv) > 1 else '/home/claude/prev/emotes.js', 'w').write(pre + js + '\n}\n')

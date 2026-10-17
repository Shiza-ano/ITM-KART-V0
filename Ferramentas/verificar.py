# Verificação rápida dos scripts C# (sem Unity): erros de sintaxe com tree-sitter.
import sys, glob, os
import tree_sitter_c_sharp as tscs
from tree_sitter import Language, Parser
P = Parser(Language(tscs.language()))
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
fs = sys.argv[1:] or glob.glob(RAIZ + '/Assets/ITM_*/**/*.cs', recursive=True)
erros = 0
def andar(n, f, src):
    global erros
    if n.type == 'ERROR' or n.is_missing:
        l = n.start_point[0]
        print('%s:%d: %s %r' % (os.path.relpath(f, RAIZ), l + 1, 'FALTA' if n.is_missing else 'ERRO', src.splitlines()[l].strip()[:120])); erros += 1
        return
    for c in n.children: andar(c, f, src)
for f in fs:
    src = open(f, encoding='utf-8').read()
    t = P.parse(src.encode())
    if t.root_node.has_error: andar(t.root_node, f, src)
print(len(fs), 'ficheiros,', erros, 'erros')

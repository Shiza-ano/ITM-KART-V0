# Procura variáveis locais repetidas em âmbitos encaixados (erro CS0136 do C#).
import sys, glob, os
import tree_sitter_c_sharp as tscs
from tree_sitter import Language, Parser
P = Parser(Language(tscs.language()))
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
ESCOPOS = {'block', 'for_statement', 'foreach_statement', 'using_statement', 'catch_clause', 'lambda_expression', 'switch_section', 'local_function_statement'}
erros = 0
def nomes_declarados(n, src):
    out = []
    t = n.type
    if t == 'variable_declarator':
        idn = n.child_by_field_name('name') or n.children[0]
        out.append(src[idn.start_byte:idn.end_byte].decode())
    elif t == 'foreach_statement':
        l = n.child_by_field_name('left')
        if l is not None and l.type == 'identifier': out.append(src[l.start_byte:l.end_byte].decode())
    elif t == 'parameter':
        idn = n.child_by_field_name('name')
        if idn is not None: out.append(src[idn.start_byte:idn.end_byte].decode())
    elif t in ('declaration_pattern', 'var_pattern'):
        for c in n.children:
            if c.type in ('identifier',): out.append(src[c.start_byte:c.end_byte].decode())
    return out
def andar(n, src, pilha, f):
    global erros
    for nome in nomes_declarados(n, src):
        for esc in pilha[:-1]:
            if nome in esc:
                print('%s:%d: "%s" já existe num âmbito de fora' % (os.path.relpath(f, RAIZ), n.start_point[0] + 1, nome)); erros += 1
                break
        pilha[-1].add(nome)
    novo = n.type in ESCOPOS or n.type in ('method_declaration', 'constructor_declaration', 'accessor_declaration')
    if novo: pilha.append(set())
    for c in n.children:
        if c.type in ('class_declaration', 'struct_declaration'):
            andar(c, src, [set()], f)
        else:
            andar(c, src, pilha, f)
    if novo:
        # nomes de um âmbito filho contam também para irmãos seguintes? não: removemos
        pilha.pop()
fs = sys.argv[1:] or glob.glob(RAIZ + '/Assets/ITM_*/**/*.cs', recursive=True)
for f in fs:
    src = open(f, 'rb').read()
    andar(P.parse(src).root_node, src, [set()], f)
print(erros, 'possíveis CS0136')

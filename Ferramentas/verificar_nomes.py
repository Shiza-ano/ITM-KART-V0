# Procura variáveis locais repetidas em âmbitos encaixados (erro CS0136 do C#):
# uma declaração não pode ter o mesmo nome que outra num âmbito que a contém, mesmo que essa venha DEPOIS.
import sys, glob, os
import tree_sitter_c_sharp as tscs
from tree_sitter import Language, Parser
P = Parser(Language(tscs.language()))
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
ESCOPOS = {'block', 'for_statement', 'foreach_statement', 'using_statement', 'catch_clause', 'lambda_expression', 'switch_section',
           'local_function_statement', 'method_declaration', 'constructor_declaration', 'accessor_declaration', 'operator_declaration'}
FUNCOES = {'method_declaration', 'constructor_declaration', 'accessor_declaration', 'operator_declaration', 'local_function_statement', 'lambda_expression'}
erros = 0

def txt(n, src): return src[n.start_byte:n.end_byte].decode()

def decls(n, src):
    t = n.type
    if t == 'variable_declarator':
        # "a * b" dentro de expressões é lido como declaração de ponteiro: ignora
        dec = n.parent
        if dec is not None and dec.type == 'variable_declaration':
            ty = dec.child_by_field_name('type')
            if ty is not None and ty.type == 'pointer_type': return []
        idn = n.child_by_field_name('name') or n.children[0]
        return [txt(idn, src)]
    if t == 'foreach_statement':
        l = n.child_by_field_name('left')
        if l is not None and l.type == 'identifier': return [txt(l, src)]
    if t == 'parameter':
        idn = n.child_by_field_name('name')
        if idn is not None: return [txt(idn, src)]
    if t in ('declaration_pattern', 'var_pattern', 'declaration_expression'):
        return [txt(c, src) for c in n.children if c.type == 'identifier'][-1:]
    return []

def ambito(n):
    # âmbito de uma declaração: para parâmetros, a função; para o resto, o âmbito mais próximo
    p = n.parent
    if n.type == 'parameter':
        while p is not None and p.type not in FUNCOES: p = p.parent
        return p
    if n.type == 'foreach_statement': return n
    while p is not None and p.type not in ESCOPOS: p = p.parent
    return p

def recolher(n, src, out):
    for nome in decls(n, src):
        a = ambito(n)
        if a is not None: out.append((nome, n, a))
    for c in n.children:
        if c.type in ('class_declaration', 'struct_declaration'): continue
        recolher(c, src, out)

def contem(a, n): return a.start_byte <= n.start_byte and n.end_byte <= a.end_byte

def classes(n):
    if n.type in ('class_declaration', 'struct_declaration'): yield n
    for c in n.children: yield from classes(c)

fs = sys.argv[1:] or glob.glob(RAIZ + '/Assets/ITM_*/**/*.cs', recursive=True) + glob.glob(RAIZ + '/Assets/Karting/Scripts/**/*.cs', recursive=True)
for f in fs:
    src = open(f, 'rb').read()
    raiz = P.parse(src).root_node
    for cl in classes(raiz):
        corpo = cl.child_by_field_name('body')
        if corpo is None: continue
        for membro in corpo.children:
            if membro.type in ('class_declaration', 'struct_declaration'): continue
            ds = []; recolher(membro, src, ds)
            vistos = set()
            for i, (n1, d1, a1) in enumerate(ds):
                for n2, d2, a2 in ds[i + 1:]:
                    if n1 != n2 or a1 == a2: continue
                    if contem(a1, d2) or contem(a2, d1):
                        k = (d1.start_byte, d2.start_byte)
                        if k in vistos: continue
                        vistos.add(k)
                        print('%s:%d/%d: "%s" declarado em âmbitos encaixados' % (os.path.relpath(f, RAIZ), d1.start_point[0] + 1, d2.start_point[0] + 1, n1)); erros += 1
print(erros, 'possíveis CS0136')

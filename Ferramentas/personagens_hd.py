# v0.9n PERSONAGENS HD: versões mais detalhadas das 30 personagens (mesmo estilo, mesmo esqueleto e emotes).
# Lê as definições atuais (ITMElenco*.cs), copia cada personagem e acrescenta detalhe peça a peça:
#   mãos com polegar · sapatilhas com atacadores, biqueira e risca de lado · segundo brilho nos olhos ·
#   bainha e gola nas camisolas · punhos nas mangas · cinto com fivela · costuras nas calças
# e mais umas peças próprias de algumas personagens (ver EXTRA). No jogo levam o contorno preto do estilo novo.
# Ligam-se com o comando de ADM (CTRL+SHIFT+ALT+H ou ADMIN > EXTRAS > PERSONAGENS HD).
# Escreve Assets/ITM_Personagens/Scripts/ITMElencoHD.cs + ITMMateriaisHD.cs e (para a pré-visualização) um JSON.
# Uso: python3 Ferramentas/personagens_hd.py [saida_json]
import re, json, glob, os, sys, colorsys
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SC = os.path.join(RAIZ, 'Assets/ITM_Personagens/Scripts')
BASE = os.path.join(RAIZ, 'Ferramentas/personagens_base')   # v0.9o: as personagens antigas (só para o gerador)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def nums(s): return [float(x) for x in re.findall(r'-?[\d.]+(?=f)', s)]


# ------------------------------------------------------------------ ler materiais e personagens
mats = {}
for f in glob.glob(SC + '/ITMMateriais*.cs'):
    if f.endswith('HD.cs'): continue
    for m in re.finditer(r'\{ "(\w+)", new DefMaterial\("(#\w+)", ([\d.]+)f, ([\d.]+)f, (null|"#\w+"), ([\d.]+)f, (null|"\w+"), (true|false)\) \}', open(f).read()):
        k, cor, liso, metal, em, emi, tex, rec = m.groups()
        mats[k] = dict(cor=cor, liso=float(liso), metal=float(metal), em=None if em == 'null' else em.strip('"'), emi=float(emi), tex=None if tex == 'null' else tex.strip('"'), rec=rec == 'true')

chars = {}
for f in sorted(glob.glob(BASE + '/ITMElenco*.cs')):
    if f.endswith('HD.cs'): continue
    src = open(f).read()
    for m in re.finditer(r'static GameObject (C(\d+)_(\w+))\(\)\s*\{(.*?)\n        \}', src, re.S):
        fn, cid, nome, body = m.groups()
        chars[int(cid)] = dict(fn=fn, nome=nome, body=body)


def lum(hexc):
    h = hexc.lstrip('#'); r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return 0.299 * r + 0.587 * g + 0.114 * b


novos = {}   # materiais novos
def escuro(mat, k=0.7):
    if mat not in mats: return mat
    nome = 'hd_' + mat + '_esc'
    if nome not in novos:
        h = mats[mat]['cor'].lstrip('#'); r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
        hh, ll, ss = colorsys.rgb_to_hls(r, g, b)
        r, g, b = colorsys.hls_to_rgb(hh, max(0.05, ll * k), min(1, ss * 1.05))
        novos[nome] = dict(cor='#%02x%02x%02x' % (int(r * 255), int(g * 255), int(b * 255)), liso=mats[mat]['liso'], metal=mats[mat]['metal'], em=None, emi=0, tex=None, rec=False)
    return nome
novos['hd_bochecha'] = dict(cor='#ff7f86', liso=0.3, metal=0, em=None, emi=0, tex=None, rec=False)
novos['hd_cinto'] = dict(cor='#3a2618', liso=0.45, metal=0, em=None, emi=0, tex=None, rec=False)
novos['hd_fivela'] = dict(cor='#e8b43a', liso=0.8, metal=0.8, em=None, emi=0, tex=None, rec=False)
novos['hd_relogio'] = dict(cor='#1b1c22', liso=0.7, metal=0.3, em=None, emi=0, tex=None, rec=False)
novos['hd_ecra'] = dict(cor='#35e0ff', liso=0.9, metal=0, em='#35e0ff', emi=0.8, tex=None, rec=False)
novos['hd_ouro'] = dict(cor='#f0c040', liso=0.85, metal=0.9, em=None, emi=0, tex=None, rec=False)


def f(v): return ('%.4f' % v).rstrip('0').rstrip('.') + 'f' if v != 0 else '0f'


# ------------------------------------------------------------------ regras de detalhe
PARTE = re.compile(r'ITMKit\.Parte\((\w+), "([^"]*)", Forma\.(\w+), (.*), "(\w+)", (-?[\d.]+)f\);')
GRUPO = re.compile(r'var (g\d+) = ITMKit\.Grupo\((\w+), "([^"]*)", (.*)\);')


def melhorar(cid, ch):
    linhas = ch['body'].split('\n')
    grupos = {'raiz': dict(nome='raiz', pai=None, pos=[0, 0, 0])}
    partes = []
    for l in linhas:
        g = GRUPO.search(l)
        if g:
            v = nums(g.group(4)); grupos[g.group(1)] = dict(nome=g.group(3), pai=g.group(2), pos=v[0:3])
        p = PARTE.search(l)
        if p:
            v = nums(p.group(4) + ',')
            partes.append(dict(g=p.group(1), nome=p.group(2), forma=p.group(3), pos=v[0:3], rot=v[3:6], esc=v[6:9], mat=p.group(5), param=float(p.group(6))))
    def xraiz(gv):
        x = 0.0
        while gv:
            x += grupos[gv]['pos'][0]; gv = grupos[gv]['pai']
        return x
    def yraiz(gv):
        y = 0.0
        while gv:
            y += grupos[gv]['pos'][1]; gv = grupos[gv]['pai']
        return y
    def tapada(anca):
        # o cinto fica escondido debaixo da camisola? (fundo da camisola abaixo do sítio do cinto)
        yc = yraiz(anca['g']) + anca['pos'][1] + anca['esc'][1] * 0.36
        for q in partes:
            if re.sub(r'_\d+$', '', q['nome']) in ('Tronco', 'TroncoRoupa', 'Casaco', 'Camisola') and 'pele' not in q['mat']:
                if yraiz(q['g']) + q['pos'][1] - q['esc'][1] * 0.5 < yc + 0.02: return True
        return False
    nomes = set(re.sub(r'_\d+$', '', p['nome']) for p in partes)
    tem = lambda *ks: any(any(n.startswith(k) for n in nomes) for k in ks)
    extra = []
    def add(g, nome, forma, pos, esc, mat, param=0.0, rot=(0, 0, 0)):
        extra.append(dict(g=g, nome='HD_' + nome, forma=forma, pos=list(pos), rot=list(rot), esc=list(esc), mat=mat, param=param))
    sem_rot = lambda p: all(abs(a) < 0.01 for a in p['rot'])
    pele_cabeca = None
    for p in partes:
        n = re.sub(r'_\d+$', '', p['nome']); x, y, z = p['pos']; sx, sy, sz = p['esc']
        lado = -1 if xraiz(p['g']) + x < -0.02 else (1 if xraiz(p['g']) + x > 0.02 else 0)
        if not sem_rot(p): continue
        # mãos: polegar virado para dentro e para a frente
        if n.startswith('Mao') and p['forma'] == 'Esfera' and lado != 0:
            add(p['g'], 'Polegar', 'Esfera', (x - lado * sx * 0.36, y + sy * 0.1, z + sz * 0.36), (sx * 0.46, sy * 0.56, sz * 0.46), p['mat'])
            for k in range(3):   # nós dos dedos (relevo à frente)
                add(p['g'], 'Dedo%d' % k, 'Esfera', (x + lado * sx * (0.12 - k * 0.14), y - sy * 0.3, z + sz * 0.26), (sx * 0.3, sy * 0.36, sz * 0.3), p['mat'])
        # sapatos: atacadores, biqueira e risca de lado
        elif re.match(r'(Sapato|Bota|Sapatilha)', n) and p['forma'] == 'CaixaRedonda':
            claro = lum(mats.get(p['mat'], dict(cor='#808080'))['cor']) > 0.55
            cont = 'sola_escura' if claro else 'branco'
            for k in range(3):
                add(p['g'], 'Atacador%d' % k, 'Cubo', (x, y + sy * 0.43, z + sz * (0.02 + k * 0.12)), (sx * 0.5, sy * 0.07, sz * 0.045), cont)
            add(p['g'], 'Biqueira', 'CaixaRedonda', (x, y - sy * 0.12, z + sz * 0.3), (sx * 1.03, sy * 0.72, sz * 0.42), escuro(p['mat'], 0.82) if not claro else 'sola_clara', p['param'])
            if lado != 0:
                add(p['g'], 'Risca', 'CaixaRedonda', (x + lado * sx * 0.49, y, z - sz * 0.02), (sx * 0.07, sy * 0.32, sz * 0.55), cont, 0.5)
        # olhos: um segundo brilho, mais pequeno, em baixo
        elif n.startswith('Brilho') and p['forma'] == 'Esfera':
            # do lado oposto ao brilho grande, dentro do olho mais próximo
            olhos_g = [o for o in partes if o['g'] == p['g'] and o['nome'].startswith('Olho') and o['forma'] == 'Esfera']
            if olhos_g:
                o = min(olhos_g, key=lambda o: (o['pos'][0] - x) ** 2 + (o['pos'][1] - y) ** 2)
                ex, ey = o['pos'][0], o['pos'][1]
                add(p['g'], 'Brilho2', 'Esfera', (ex - (x - ex) * 0.55, ey - (y - ey) * 0.75, z - 0.004), (sx * 0.5, sy * 0.5, sz * 0.5), 'brilho')
        # camisola: bainha mais escura; gola (se não houver)
        elif n in ('Tronco', 'TroncoRoupa', 'Casaco', 'Camisola') and p['forma'] == 'CaixaRedonda' and 'pele' not in p['mat']:
            add(p['g'], 'Bainha', 'CaixaRedonda', (x, y - sy * 0.43, z), (sx * 1.025, sy * 0.1, sz * 1.04), escuro(p['mat']), p['param'])
            if not tem('Gola', 'Lenco', 'Lapela', 'Capuz'):
                add(p['g'], 'Gola', 'CaixaRedonda', (x, y + sy * 0.47, z), (sx * 0.48, sy * 0.09, sz * 0.62), escuro(p['mat']), 0.6)
        # mangas: punho
        elif n.startswith('Manga') and p['forma'] == 'CaixaRedonda':
            add(p['g'], 'Punho', 'CaixaRedonda', (x, y - sy * 0.42, z), (sx * 1.06, sy * 0.16, sz * 1.06), escuro(p['mat']), p['param'])
        # calças: cinto com fivela
        elif n == 'Anca' and p['forma'] == 'CaixaRedonda' and 'pele' not in p['mat'] and not tem('Cinto', 'Faixa', 'Saia', 'Barriga') and not p['mat'].startswith(('mecha', 'metal', 'anim', 'gold', 'dino', 'magma')) and not tapada(p):
            add(p['g'], 'Cinto', 'CaixaRedonda', (x, y + sy * 0.36, z), (sx * 1.03, sy * 0.17, sz * 1.05), 'hd_cinto', p['param'])
            add(p['g'], 'Fivela', 'CaixaRedonda', (x, y + sy * 0.36, z + sz * 0.52), (0.075, sy * 0.15, 0.025), 'hd_fivela', 0.4)
        # pernas das calças: costura de lado
        elif re.match(r'Perna', n) and p['forma'] == 'Capsula' and lado != 0 and 'calca' in p['mat']:
            add(p['g'], 'Costura', 'Cubo', (x + lado * sx * 0.5, y, z), (0.012, sy * 1.5, 0.03), escuro(p['mat'], 0.62))
        # bainha das calças junto ao tornozelo (só nas canelas)
        if re.match(r'Perna', n) and p['forma'] == 'Capsula' and 'calca' in p['mat'] and 'Canela' in grupos[p['g']]['nome']:
            add(p['g'], 'BainhaCalca', 'Cilindro', (x, y - sy * 0.72, z), (sx * 1.07, sy * 0.12, sz * 1.07), escuro(p['mat'], 0.8))
        # robôs e animatrónicos: parafusos nos cantos das placas grandes
        if p['forma'] == 'CaixaRedonda' and re.match(r'(mecha|metal|anim|gold)', p['mat']) and sx > 0.2 and sy > 0.2:
            for a in (-1, 1):
                for b in (-1, 1):
                    add(p['g'], 'Parafuso', 'Esfera', (x + a * sx * 0.36, y + b * sy * 0.36, z + sz * 0.47), (0.035, 0.035, 0.02), 'metal')
        # cabelo encaracolado: segunda camada de caracóis, mais pequenos, entre os primeiros
        if re.match(r'(Onda|Caracol)', n) and p['forma'] == 'Esfera' and sy < 0.2:
            add(p['g'], 'Caracol2', 'Esfera', (x * 0.92, y + sy * 0.35, z + sz * 0.28), (sx * 0.62, sy * 0.62, sz * 0.62), escuro(p['mat'], 1.35) if lum(mats.get(p['mat'], dict(cor='#000000'))['cor']) < 0.15 else p['mat'])
        if n == 'Cabeca' and p['forma'] == 'Esfera' and 'pele' in p['mat'] and not p['mat'].startswith(('anim', 'gold')): pele_cabeca = p
    # (v0.9o: sem nariz nem bochechas, a pedido do Augusto)
    for e in EXTRA.get(cid, lambda gr, pa: [])(grupos, partes): extra.append(e)
    return linhas, extra, grupos, partes


def g_de(grupos, nome):
    for k, v in grupos.items():
        if v['nome'] == nome: return k
    return None


# ------------------------------------------------------------------ peças próprias de algumas personagens
def _relogio(lado_nome):
    def fn(gr, pa):
        g = g_de(gr, 'Antebraco' + lado_nome)
        if g is None: return []
        maos = [p for p in pa if p['g'] == g and p['nome'].startswith('Mao')]
        if not maos: return []
        m = maos[0]; y = m['pos'][1] + m['esc'][1] * 0.75
        return [dict(g=g, nome='HD_Relogio', forma='Cilindro', pos=[0, y, 0], rot=[0, 0, 0], esc=[0.115, 0.022, 0.115], mat='hd_relogio', param=0),
                dict(g=g, nome='HD_Ecra', forma='CaixaRedonda', pos=[0, y, 0.056], rot=[0, 0, 0], esc=[0.05, 0.04, 0.012], mat='hd_ecra', param=0.4)]
    return fn


def _corrente(gr, pa):
    g = g_de(gr, 'Tronco') or next((k for k, v in gr.items() if v['nome'].startswith('Tronco')), None)
    if g is None: return []
    tr = [p for p in pa if p['g'] == g and re.sub(r'_\d+$', '', p['nome']) in ('Tronco', 'TroncoRoupa', 'Casaco')]
    if not tr: return []
    t = tr[0]; x, y, z = t['pos']; sx, sy, sz = t['esc']
    out = []
    for k in range(9):
        a = -1 + k * 0.25
        out.append(dict(g=g, nome='HD_Elo%d' % k, forma='Esfera', pos=[x + a * sx * 0.22, y + sy * 0.38 - (1 - a * a) * sy * 0.22, z + sz * 0.5], rot=[0, 0, 0], esc=[0.03, 0.03, 0.02], mat='hd_ouro', param=0))
    return out


def _cabeca(gr, pa):
    g = g_de(gr, 'Cabeca')
    cab = [p for p in pa if p['g'] == g and re.sub(r'_\d+$', '', p['nome']) == 'Cabeca'] if g else []
    olhos = [p for p in pa if p['g'] == g and re.match(r'Olho(E|D)?(_\d+)?$', p['nome'])] if g else []
    return g, (cab[0] if cab else None), olhos


def _brincos(gr, pa):
    """brincos de argola dourados nas orelhas (ou dos lados da cabeça)"""
    g, cab, olhos = _cabeca(gr, pa)
    if g is None or cab is None: return []
    orelhas = [p for p in pa if p['g'] == g and p['nome'].startswith('Orelha')]
    out = []
    for s_ in (-1, 1):
        o = [p for p in orelhas if (p['pos'][0] > 0) == (s_ > 0)]
        if o: x, y, z = o[0]['pos']; y -= o[0]['esc'][1] * 0.55
        else: x, y, z = s_ * cab['esc'][0] * 0.49, cab['pos'][1] - cab['esc'][1] * 0.12, cab['pos'][2]
        out.append(dict(g=g, nome='HD_Brinco', forma='Esfera', pos=[x, y - 0.03, z], rot=[0, 0, 0], esc=[0.035, 0.05, 0.012], mat='hd_ouro', param=0))
        out.append(dict(g=g, nome='HD_BrincoArgola', forma='Cilindro', pos=[x, y - 0.065, z], rot=[0, 0, 90], esc=[0.05, 0.006, 0.05], mat='hd_ouro', param=0))
    return out


def _pestanas(gr, pa):
    """três pestanas pretas por cima do canto de fora de cada olho"""
    g, cab, olhos = _cabeca(gr, pa)
    out = []
    for o in olhos:
        x, y, z = o['pos']; sx, sy, sz = o['esc']; s_ = 1 if x > 0 else -1
        for k in range(3):
            out.append(dict(g=g, nome='HD_Pestana', forma='CaixaRedonda', pos=[x + s_ * sx * (0.25 + k * 0.17), y + sy * (0.5 - k * 0.08), z + 0.004],
                            rot=[0, 0, s_ * (-25 - k * 18)], esc=[0.012, 0.045, 0.012], mat='preto', param=0.5))
    return out


def _coroa(gr, pa):
    """coroa dourada com pontas e gemas (Paulo Golden)"""
    g, cab, olhos = _cabeca(gr, pa)
    if g is None or cab is None: return []
    x, y, z = cab['pos']; r = cab['esc'][0] * 0.5; topo = y + cab['esc'][1] * 0.47
    out = [dict(g=g, nome='HD_Coroa', forma='Cilindro', pos=[x, topo + 0.03, z], rot=[0, 0, 0], esc=[r * 1.15, 0.035, r * 1.15], mat='hd_ouro', param=0)]
    import math
    for k in range(6):
        a = k * math.pi / 3
        px, pz = x + math.cos(a) * r * 0.5, z + math.sin(a) * r * 0.5
        out.append(dict(g=g, nome='HD_CoroaPonta', forma='Cone', pos=[px, topo + 0.12, pz], rot=[0, 0, 0], esc=[0.06, 0.1, 0.06], mat='hd_ouro', param=0))
        out.append(dict(g=g, nome='HD_CoroaGema', forma='Esfera', pos=[px, topo + 0.2, pz], rot=[0, 0, 0], esc=[0.035, 0.035, 0.035], mat='fio_vermelho', param=0))
    return out


def _pulseira(lado_nome):
    """pulseira de tecido no pulso (personagens sem relógio)"""
    def fn(gr, pa):
        g = g_de(gr, 'Antebraco' + lado_nome)
        if g is None: return []
        maos = [p for p in pa if p['g'] == g and p['nome'].startswith('Mao')]
        if not maos: return []
        m = maos[0]; y = m['pos'][1] + m['esc'][1] * 0.72
        return [dict(g=g, nome='HD_Pulseira', forma='Cilindro', pos=[0, y, 0], rot=[0, 0, 0], esc=[0.12, 0.03, 0.12], mat='fio_vermelho', param=0)]
    return fn


def juntar(*fs):
    return lambda gr, pa: [e for fn in fs for e in fn(gr, pa)]


EXTRA = {
    0: _relogio('D'),                               # Paulo: relógio inteligente
    1: _pulseira('E'),                              # Paulo Judo
    7: _pulseira('D'),                              # Indian Pride
    10: _relogio('E'),                              # Mourão
    11: juntar(_corrente, _pulseira('E')),          # Jhonny B.
    12: _relogio('D'),                              # Santos
    15: juntar(_brincos, _pestanas),                # MJC
    17: _pulseira('D'),                             # João o Sujo
    18: _relogio('E'),                              # Vicente
    19: _pulseira('E'),                             # Santos Gym
    20: _relogio('D'),                              # Hélder
    22: juntar(_corrente, _pulseira('D')),          # Cria do Rio
    23: _corrente,                                  # Guna do Porto
    24: _relogio('E'),                              # João o Limpo
    25: juntar(_brincos, _pestanas),                # Mentelisa
    29: juntar(_brincos, _pestanas),                # Paula
}


# ------------------------------------------------------------------ escrever o C#
def linha_parte(e):
    x, y, z = e['pos']; rx, ry, rz = e['rot']; sx, sy, sz = e['esc']
    return '            ITMKit.Parte(%s, "%s", Forma.%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, "%s", %s);' % (
        e['g'], e['nome'], e['forma'], f(x), f(y), f(z), f(rx), f(ry), f(rz), f(sx), f(sy), f(sz), e['mat'], f(e['param']))


cs = ['// GERADO por Ferramentas/personagens_hd.py — v0.9n PERSONAGENS HD (comando de ADM). Não edites à mão.',
      'using UnityEngine;', '', 'namespace ITMPersonagens', '{', '    public static partial class ITMElenco', '    {',
      '        // versão HD de cada personagem (null = não há)',
      '        static GameObject CriarHD(int id)', '        {', '            switch (id)', '            {']
for cid in sorted(chars): cs.append('                case %d: return H%d();' % (cid, cid))
cs += ['            }', '            return null;', '        }', '']
dados_prev = {}
total_extra = 0
for cid in sorted(chars):
    ch = chars[cid]
    linhas, extra, grupos, partes = melhorar(cid, ch)
    total_extra += len(extra)
    corpo = []
    inserido = False
    for l in linhas:
        if '"Bochecha' in l: continue          # v0.9o: sem bochechas rosadas nas HD
        if not inserido and ('ITMKit.Rig(' in l or 'return raiz.gameObject' in l):
            corpo += [linha_parte(e) for e in extra]; inserido = True
        corpo.append(l)
    cs.append('        // %d. %s (+%d peças)' % (cid + 1, ch['nome'], len(extra)))
    cs.append('        static GameObject H%d()' % cid)
    cs.append('        {' + '\n'.join(corpo).rstrip())
    cs.append('        }')
    cs.append('')
    dados_prev[cid] = (ch['fn'], extra)
cs += ['    }', '}', '']
open(os.path.join(SC, 'ITMElencoHD.cs'), 'w').write('\n'.join(cs))

mm = ['// GERADO por Ferramentas/personagens_hd.py. Não edites à mão.', 'using System.Collections.Generic;', '', 'namespace ITMPersonagens', '{',
      '    public static class ITMMateriaisHD', '    {', '        public static readonly Dictionary<string, DefMaterial> Defs = new Dictionary<string, DefMaterial>', '        {']
for k, d in novos.items():
    mm.append('            { "%s", new DefMaterial("%s", %sf, %sf, %s, %sf, %s, %s) },' % (
        k, d['cor'], d['liso'], d['metal'], 'null' if not d['em'] else '"%s"' % d['em'], d['emi'], 'null' if not d['tex'] else '"%s"' % d['tex'], 'true' if d['rec'] else 'false'))
mm += ['        };', '    }', '}', '']
open(os.path.join(SC, 'ITMMateriaisHD.cs'), 'w').write('\n'.join(mm))
print(len(chars), 'personagens HD ·', total_extra, 'peças novas ·', len(novos), 'materiais novos')

# pré-visualização: JSON igual ao do elenco_json.py, com as peças novas
if len(sys.argv) > 1:
    import subprocess
    tmp = sys.argv[1] + '.base.json'
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'elenco_json.py'), tmp], check=True, capture_output=True)
    d = json.load(open(tmp))
    for k, v in novos.items(): d['mats'][k] = v
    for cid, (fn, extra) in dados_prev.items():
        for e in extra:
            d['chars'][str(cid)]['parts'].append(dict(pai=e['g'], nome=e['nome'], forma=e['forma'], pos=e['pos'], rot=e['rot'], esc=e['esc'], mat=e['mat'], param=e['param']))
    json.dump(d, open(sys.argv[1], 'w'))
    print('->', sys.argv[1])

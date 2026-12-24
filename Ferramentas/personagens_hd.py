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
    src = mats.get(mat) or novos.get(mat)
    if src is None: return mat
    nome = 'hd_' + mat + '_esc'
    if nome not in novos:
        base = src['cor']
        if src.get('tex') and src['tex'].startswith('grad:'): base = src['tex'][5:].split(':')[0]   # degradê: usa a cor de baixo
        h = base.lstrip('#'); r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
        hh, ll, ss = colorsys.rgb_to_hls(r, g, b)
        r, g, b = colorsys.hls_to_rgb(hh, max(0.05, ll * k), min(1, ss * 1.05))
        novos[nome] = dict(cor='#%02x%02x%02x' % (int(r * 255), int(g * 255), int(b * 255)), liso=src['liso'], metal=src['metal'], em=None, emi=0, tex=None, rec=False)
    return nome
novos['hd_bochecha'] = dict(cor='#ff7f86', liso=0.3, metal=0, em=None, emi=0, tex=None, rec=False)
novos['hd_cinto'] = dict(cor='#3a2618', liso=0.45, metal=0, em=None, emi=0, tex=None, rec=False)
novos['hd_fivela'] = dict(cor='#e8b43a', liso=0.8, metal=0.8, em=None, emi=0, tex=None, rec=False)
novos['hd_relogio'] = dict(cor='#1b1c22', liso=0.7, metal=0.3, em=None, emi=0, tex=None, rec=False)
novos['hd_ecra'] = dict(cor='#35e0ff', liso=0.9, metal=0, em='#35e0ff', emi=0.8, tex=None, rec=False)
novos['hd_ouro'] = dict(cor='#f0c040', liso=0.85, metal=0.9, em=None, emi=0, tex=None, rec=False)
# V2.1p: materiais das remodelações (Santos, Santos Gym, Hélder, João o Sujo e João o Limpo)
def _m(cor, liso=0.4, metal=0.0, em=None, emi=0.0): return dict(cor=cor, liso=liso, metal=metal, em=em, emi=emi, tex=None, rec=False)
novos['hd_prata'] = _m('#d6dbe2', 0.85, 0.9)
novos['hd_tshirt'] = _m('#f2f2ee', 0.3)
novos['hd_faixa_verm'] = _m('#d8302f', 0.35)
novos['hd_luva'] = _m('#22252c', 0.45)
# V2.1r: o fato de ski do Hélder passou a BRANCO acolchoado com detalhes pretos (foto de referência do Augusto)
novos['hd_ski'] = _m('#f3f5f8', 0.3)
novos['hd_ski_branco'] = _m('#16181d', 0.5)    # (nome antigo) = os detalhes PRETOS do fato: gola, riscas, fecho
novos['hd_ski_calca'] = _m('#eef1f5', 0.3)
novos['hd_ski_gomo'] = _m('#d5dbe3', 0.45)     # costuras/gomos do acolchoado
novos['hd_ski_tabua'] = _m('#2f7bff', 0.8, 0.1)   # V2.1r: esquis azuis
novos['hd_capa_forro'] = _m('#7a1fa2', 0.55)   # forro roxo da capa do João o Sujo
novos['hd_arminho'] = _m('#f6f3ea', 0.2)
novos['hd_lente_ski'] = _m('#ff9a2e', 0.95, 0.4, '#ff8a1a', 0.35)
novos['hd_lata'] = _m('#b9c0c8', 0.75, 0.85)
novos['hd_capa_lixo'] = _m('#21462a', 0.88)   # saco do lixo brilhante
novos['hd_tampa_azul'] = _m('#2f6bea', 0.6, 0.3)
novos['hd_sabonete'] = _m('#ff9ec4', 0.8, 0.0, '#ff9ec4', 0.15)
novos['hd_pato'] = _m('#ffd23f', 0.75)
novos['hd_bolha'] = _m('#bfefff', 0.95, 0.2, '#bfefff', 0.25)

# ------------------------------------------------------------------ REMAKE (dez. 2026): personagens remodeladas
# degradê vertical: tex = "grad:#cor_de_baixo[:início]" (em cima fica a cor do material). Ver ITMKit.Degrade.
def _g(cor_cima, cor_baixo, liso=0.35, metal=0.0, ini=0.0, em=None, emi=0.0):
    return dict(cor=cor_cima, liso=liso, metal=metal, em=em, emi=emi, tex='grad:%s%s' % (cor_baixo, (':%g' % ini) if ini else ''), rec=False)
# Paulo
novos['rk_paulo_tshirt'] = _g('#22cdb5', '#075a50', 0.32)
novos['rk_paulo_tshirt_esc'] = _m('#08574e', 0.35)
novos['rk_paulo_manga'] = _g('#2b2c35', '#101014', 0.38)
novos['rk_paulo_cabelo'] = _g('#2b2826', '#050404', 0.5)
novos['rk_paulo_caracol'] = _g('#4a3527', '#120d0a', 0.5)
novos['rk_ganga'] = _g('#4a6cbd', '#16214a', 0.28)
novos['rk_ganga_lavada'] = _g('#9bbbe6', '#4a6aa6', 0.25)
novos['rk_paulo_fade'] = _g('#0b0a0a', '#5a3d2a', 0.4, ini=0.2)
novos['rk_barba'] = _m('#120d0a', 0.3)
novos['rk_paulo_pele'] = _m('#a86c45', 0.45)
novos['rk_ganga_bolso'] = _m('#22356c', 0.3)
novos['rk_costura_ouro'] = _m('#d7a43c', 0.45)
novos['rk_sapatilha'] = _g('#ffffff', '#dfe3ea', 0.55)
novos['rk_sola'] = _g('#2a2c33', '#15161a', 0.35)
novos['rk_teal'] = _m('#17b39f', 0.55)
novos['rk_rebite'] = _m('#d9b35a', 0.85, 0.8)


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
                    add(p['g'], 'Parafuso', 'Esfera', (x + a * sx * 0.34, y + b * sy * 0.34, z + sz * 0.45), (0.035, 0.035, 0.025), 'metal')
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
        out.append(dict(g=g, nome='HD_Elo%d' % k, forma='Esfera', pos=[x + a * sx * 0.22, y + sy * 0.38 - (1 - a * a) * sy * 0.22, z + sz * 0.5 + 0.012], rot=[0, 0, 0], esc=[0.036, 0.036, 0.026], mat='hd_ouro', param=0))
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


# v0.9u REMODEL das duas personagens das equipas (peças a mais por cima do modelo base)
def _gt(gr):
    m = {'raiz': 'raiz'}
    for k, v in gr.items():
        n = v['nome']
        if n.startswith('Tronco'): m['T'] = k
        elif n in ('Cabeca', 'BracoE', 'BracoD', 'AntebracoE', 'AntebracoD', 'CanelaE', 'CanelaD'): m[n] = k
    return m


def _pp(g, nome, forma, pos, rot, esc, mat, param=0):
    return dict(g=g, nome=nome, forma=forma, pos=list(pos), rot=list(rot), esc=list(esc), mat=mat, param=param)


def _team_dino(gr, pa):
    """capuz com boca de dino (dentes, olhos, narinas), placas de estegossauro nas costas, cauda, cinto com fivela,
    ombreiras e garras nas luvas e nas botas"""
    g = _gt(gr); C, T = g.get('Cabeca'), g.get('T')
    if C is None or T is None: return []
    o = [_pp(C, 'Capuz_Mandibula', 'CaixaRedonda', (0, 0.5, 0.31), (-8, 0, 0), (0.62, 0.1, 0.3), 'team_azul', 0.5)]
    for i in range(7):
        x = -0.24 + i * 0.08
        o.append(_pp(C, 'Dente%d' % i, 'Cone', (x, 0.43, 0.47 - abs(x) * 0.3), (180, 0, 0), (0.055, 0.08, 0.055), 'branco'))
    for sx, l in ((-1, 'E'), (1, 'D')):
        o.append(_pp(C, 'OlhoDino' + l, 'Esfera', (sx * 0.17, 0.66, 0.26), (0, 0, 0), (0.13, 0.13, 0.11), 'branco'))
        o.append(_pp(C, 'PupilaDino' + l, 'Esfera', (sx * 0.17, 0.67, 0.31), (0, 0, 0), (0.06, 0.07, 0.04), 'preto'))
        o.append(_pp(C, 'Narina' + l, 'Esfera', (sx * 0.07, 0.56, 0.46), (0, 0, 0), (0.04, 0.03, 0.03), 'hd_team_azul_esc'))
    for i, y in enumerate((0.36, 0.2, 0.04)):
        t = 0.14 - 0.02 * i
        o.append(_pp(T, 'Placa%d' % i, 'CaixaRedonda', (0, y, -0.2), (45, 0, 0), (0.045, t * 1.25, t * 1.25), 'team_amarelo', 0.3))
    o.append(_pp('raiz', 'CaudaBase', 'Esfera', (0, 0.5, -0.16), (0, 0, 0), (0.22, 0.2, 0.2), 'team_azul'))
    o.append(_pp('raiz', 'Cauda', 'Cone', (0, 0.47, -0.3), (-100, 0, 0), (0.2, 0.24, 0.2), 'team_azul'))
    o.append(_pp('raiz', 'CaudaRisca', 'Cilindro', (0, 0.465, -0.33), (-100, 0, 0), (0.15, 0.02, 0.15), 'team_amarelo'))
    o.append(_pp('raiz', 'Cinto', 'CaixaRedonda', (0, 0.64, 0), (0, 0, 0), (0.445, 0.055, 0.31), 'preto', 0.4))
    o.append(_pp('raiz', 'Fivela', 'CaixaRedonda', (0, 0.64, 0.16), (0, 0, 0), (0.11, 0.075, 0.025), 'team_amarelo', 0.3))
    for l in 'ED':
        if g.get('Braco' + l): o.append(_pp(g['Braco' + l], 'Ombreira' + l, 'CaixaRedonda', (0, 0.02, 0), (0, 0, 0), (0.18, 0.09, 0.18), 'team_amarelo', 0.5))
        a = g.get('Antebraco' + l); sg = 1 if l == 'E' else -1
        if a:
            for i, x in enumerate((-0.0192, 0.0032, 0.0256)):
                o.append(_pp(a, 'Garra%d' % i, 'Cone', (x * sg, -0.225, 0.06), (160, 0, 0), (0.025, 0.04, 0.025), 'osso'))
        c = g.get('Canela' + l)
        if c:
            for i, x in enumerate((-0.06, 0, 0.06)):
                o.append(_pp(c, 'GarraPe%d' % i, 'Cone', (x, -0.22, 0.215), (90, 0, 0), (0.035, 0.05, 0.035), 'osso'))
    return o


def _team_magma(gr, pa):
    """capuz de pedra vulcânica com fendas de lava, peitoral preto com veios a brilhar (e o emblema por cima),
    ombreiras-vulcão, braçadeiras de lava, cinto, mochila-tanque e solas a brilhar"""
    g = _gt(gr); C, T = g.get('Cabeca'), g.get('T')
    if C is None or T is None: return []
    o = [_pp(C, 'Capuz', 'CaixaRedonda', (0, 0.12, -0.2), (12, 0, 0), (0.7, 0.34, 0.36), 'hd_team_vermelho_esc', 0.5)]
    for i, (x, y, z, rz) in enumerate([(-0.405, 0.36, 0.08, 18), (0.405, 0.3, 0.05, -22), (0.12, 0.73, -0.02, 70), (-0.22, 0.5, -0.33, 40)]):
        o.append(_pp(C, 'FendaLava%d' % i, 'CaixaRedonda', (x, y, z), (0, 0, rz), (0.018, 0.19, 0.035), 'laranja_brilho', 0.3))
    o.append(_pp(T, 'Peitoral', 'CaixaRedonda', (0, 0.21, 0.15), (0, 0, 0), (0.36, 0.34, 0.06), 'team_preto', 0.4))
    o.append(_pp(T, 'EstampaPeitoral', 'Quad', (0, 0.22, 0.183), (0, 0, 0), (0.2, 0.2, 1), 'emblema_magma', 0))
    for i, (x, y, rz, l) in enumerate([(-0.15, 0.24, 8, 0.22), (0.15, 0.22, -12, 0.2), (0, 0.07, 90, 0.18)]):
        o.append(_pp(T, 'VeioLava%d' % i, 'CaixaRedonda', (x, y, 0.182), (0, 0, rz), (0.016, l, 0.012), 'laranja_brilho', 0.3))
    for l in 'ED':
        b = g.get('Braco' + l)
        if b:
            o.append(_pp(b, 'Ombreira' + l, 'Cone', (0, 0.03, 0), (0, 0, 0), (0.21, 0.11, 0.21), 'team_preto'))
            o.append(_pp(b, 'Ombreira%sCratera' % l, 'Esfera', (0, 0.11, 0), (0, 0, 0), (0.08, 0.04, 0.08), 'laranja_brilho'))
        a = g.get('Antebraco' + l)
        if a: o.append(_pp(a, 'Bracadeira' + l, 'Cilindro', (0, -0.09, 0), (0, 0, 0), (0.155, 0.022, 0.155), 'laranja_brilho'))
        c = g.get('Canela' + l)
        if c: o.append(_pp(c, 'SolaLava', 'CaixaRedonda', (0, -0.255, 0.045), (0, 0, 0), (0.22, 0.012, 0.33), 'laranja_brilho', 0.3))
    o.append(_pp('raiz', 'Cinto', 'CaixaRedonda', (0, 0.64, 0), (0, 0, 0), (0.445, 0.055, 0.31), 'team_preto', 0.4))
    o.append(_pp('raiz', 'Fivela', 'CaixaRedonda', (0, 0.64, 0.16), (0, 0, 0), (0.1, 0.075, 0.025), 'laranja_brilho', 0.3))
    o.append(_pp(T, 'Mochila', 'CaixaRedonda', (0, 0.2, -0.22), (0, 0, 0), (0.3, 0.32, 0.14), 'team_preto', 0.6))
    o.append(_pp(T, 'MochilaJanela', 'Cilindro', (0, 0.2, -0.295), (90, 0, 0), (0.14, 0.01, 0.14), 'laranja_brilho'))
    for sx, l in ((-1, 'E'), (1, 'D')):
        o.append(_pp(T, 'MochilaTubo' + l, 'Cilindro', (sx * 0.12, 0.42, -0.22), (0, 0, 0), (0.045, 0.06, 0.045), 'metal_escuro'))
    return o


def juntar(*fs):
    return lambda gr, pa: [e for fn in fs for e in fn(gr, pa)]


# ------------------------------------------------------------------ v0.9v: peças orientadas entre pontos
import math as _m


def _sub(a, b): return [a[i] - b[i] for i in range(3)]
def _add(a, b): return [a[i] + b[i] for i in range(3)]
def _mul(a, k): return [x * k for x in a]
def _dot(a, b): return sum(a[i] * b[i] for i in range(3))
def _cross(a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
def _len(a): return _m.sqrt(_dot(a, a))
def _nor(a): l = _len(a) or 1; return [x / l for x in a]


def _euler(ex, ey, ez):
    """eixos locais (colunas) -> ângulos de Quaternion.Euler do Unity (ordem YXZ, em graus)"""
    m13, m23, m33 = ez[0], ez[1], ez[2]
    m21, m22, m11, m31 = ex[1], ey[1], ex[0], ex[2]
    x = _m.asin(max(-1, min(1, -m23)))
    if abs(m23) < 0.9999: y = _m.atan2(m13, m33); z = _m.atan2(m21, m22)
    else: y = _m.atan2(-m31, m11); z = 0
    return [round(_m.degrees(v), 2) for v in (x, y, z)]


def _eixos(ey, dica):
    ey = _nor(ey); ex = _sub(dica, _mul(ey, _dot(dica, ey)))
    if _len(ex) < 1e-4: ex = _cross(ey, [0, 0, 1])
    ex = _nor(ex); ez = _cross(ex, ey)
    return ex, ey, ez


def _osso(g, nome, a, b, raio, mat):
    """cápsula de a até b (pontas redondas incluídas)"""
    d = _sub(b, a); L = _len(d)
    ex, ey, ez = _eixos(d, [1, 0, 0] if abs(d[0]) < 0.9 * L else [0, 0, 1])
    return _pp(g, nome, 'Capsula', [round(v, 4) for v in _mul(_add(a, b), 0.5)], _euler(ex, ey, ez), (raio * 2, max(L / 2, raio), raio * 2), mat)


def _espinho(g, nome, base, ponta, raio, mat):
    """cone com a base em 'base' e o bico em 'ponta'"""
    d = _sub(ponta, base); ex, ey, ez = _eixos(d, [1, 0, 0] if abs(d[0]) < 0.9 * _len(d) else [0, 0, 1])
    return _pp(g, nome, 'Cone', [round(v, 4) for v in base], _euler(ex, ey, ez), (raio * 2, _len(d), raio * 2), mat)


def _pano(g, nome, bico, p1, p2, esp, mat):
    """membrana em triângulo: cone achatado com o bico em 'bico' e a base de p1 a p2"""
    c = _mul(_add(p1, p2), 0.5); d = _sub(bico, c)
    ex, ey, ez = _eixos(d, _sub(p2, p1))
    return _pp(g, nome, 'Cone', [round(v, 4) for v in c], _euler(ex, ey, ez), (_len(_sub(p2, p1)), _len(d), esp), mat)


def _espelho(p):
    q = dict(p); q['pos'] = [-p['pos'][0], p['pos'][1], p['pos'][2]]; q['rot'] = [p['rot'][0], -p['rot'][1], -p['rot'][2]]
    q['nome'] = p['nome'][:-1] + 'D' if p['nome'].endswith('E') else p['nome'] + 'D'
    return q


novos['hd_dr_membrana'] = dict(cor='#3b78e0', liso=0.35, metal=0.05, em=None, emi=0, tex=None, rec=False)
novos['hd_dr_veio'] = dict(cor='#1d4fb8', liso=0.45, metal=0.05, em=None, emi=0, tex=None, rec=False)
novos['hd_dr_lingua'] = dict(cor='#ff6f8a', liso=0.6, metal=0, em=None, emi=0, tex=None, rec=False)
novos['hd_dr_bigode'] = dict(cor='#bfe6ff', liso=0.6, metal=0, em='#7fc8ff', emi=0.6, tex=None, rec=False)


def _dragao(gr, pa):
    """v0.9v Dragão Azul: ASAS NOVAS (braço, pulso com garra, 4 dedos e 3 membranas em leque, com veios) e CABEÇA
    melhorada (chifres curvos em 3 segmentos com anéis, barbatanas de lado com espinhos, ponte do nariz, narinas com
    rebordo, língua e presas de baixo, bigodes celestiais e pálpebras). Só de um lado; o outro é o espelho."""
    g = _gt(gr); C, T = g.get('Cabeca'), g.get('T')
    if C is None or T is None: return []
    E = []
    # ---- asa esquerda (no Tronco; x negativo)
    R, Co, Pu = [-0.15, 0.36, -0.2], [-0.38, 0.6, -0.3], [-0.6, 0.76, -0.36]
    dedos = [[-0.96, 0.62, -0.44], [-0.98, 0.32, -0.45], [-0.84, 0.06, -0.42], [-0.58, -0.06, -0.36]]
    corpo = [-0.24, 0.0, -0.24]
    E.append(_pp(T, 'AsaRaizE', 'Esfera', R, (0, 0, 0), (0.15, 0.15, 0.13), 'dr_azul'))
    E.append(_osso(T, 'AsaBracoE', R, Co, 0.055, 'dr_azul'))
    E.append(_pp(T, 'AsaCotoveloE', 'Esfera', Co, (0, 0, 0), (0.1, 0.1, 0.1), 'dr_azul'))
    E.append(_osso(T, 'AsaAntebracoE', Co, Pu, 0.045, 'dr_azul'))
    E.append(_pp(T, 'AsaPulsoE', 'Esfera', Pu, (0, 0, 0), (0.095, 0.095, 0.095), 'dr_azul'))
    E.append(_espinho(T, 'AsaPolegarE', _add(Pu, [0.0, 0.03, 0]), _add(Pu, [-0.03, 0.15, 0.02]), 0.03, 'dr_garra'))
    pontos = dedos + [corpo]
    for i, d in enumerate(dedos):
        E.append(_osso(T, 'AsaDedo%dE' % i, Pu, d, 0.026 - i * 0.003, 'dr_azul'))
        E.append(_espinho(T, 'AsaUnha%dE' % i, d, _add(d, _mul(_nor(_sub(d, Pu)), 0.07)), 0.022, 'dr_garra'))
    for i in range(4):
        a, b = pontos[i], pontos[i + 1]
        # a membrana fica um pouco atrás dos ossos e "cai" a meio (fica côncava como uma vela)
        E.append(_pano(T, 'AsaMembrana%dE' % i, _add(Pu, [0, -0.02, 0.005]), _add(a, [0, 0.0, 0.01]), _add(b, [0, 0.0, 0.01]), 0.022, 'hd_dr_membrana'))
        # veio a meio de cada membrana (mais escuro)
        m = _mul(_add(a, b), 0.5)
        E.append(_osso(T, 'AsaVeio%dE' % i, _add(Pu, _mul(_sub(m, Pu), 0.18)), _add(Pu, _mul(_sub(m, Pu), 0.86)), 0.008, 'hd_dr_veio'))
    # membrana da frente (entre o braço e o primeiro dedo)
    E.append(_pano(T, 'AsaFrenteE', Co, Pu, _add(dedos[0], _mul(_sub(Pu, dedos[0]), 0.35)), 0.02, 'hd_dr_membrana'))
    # ---- cabeça (lado esquerdo)
    H = []
    # chifres curvos: 3 segmentos a afinar + anéis + ponta
    cp = [[-0.19, 0.6, -0.02], [-0.25, 0.78, -0.09], [-0.28, 0.92, -0.22], [-0.26, 0.98, -0.36]]
    for i, rr in enumerate((0.078, 0.058, 0.04)):   # 3 cones encaixados: afinam sem degraus
        a, b = cp[i], cp[i + 1]
        H.append(_espinho(C, 'ChifreSeg%dE' % i, a, _add(b, _mul(_sub(b, a), 0.55 if i < 2 else 0.9)), rr, 'dr_chifre'))
    H.append(_pp(C, 'ChifreBaseE', 'Esfera', cp[0], (0, 0, 0), (0.17, 0.08, 0.17), escuro('dr_chifre', 0.8)))
    # barbatana de lado (no lugar das orelhas): 3 espinhos brancos com membrana
    fb = [-0.35, 0.42, -0.05]
    fp = [[-0.6, 0.62, -0.18], [-0.66, 0.42, -0.22], [-0.56, 0.22, -0.18]]
    for i, p in enumerate(fp):
        H.append(_espinho(C, 'BarbatanaEsp%dE' % i, fb, p, 0.032, 'dr_barriga'))
    for i in range(2):
        H.append(_pano(C, 'BarbatanaPele%dE' % i, fb, fp[i], fp[i + 1], 0.018, 'hd_dr_membrana'))
    # narina com rebordo, presa de baixo, bigode, escamas e pálpebra
    H.append(_pp(C, 'NarinaRebordoE', 'Esfera', (-0.085, 0.305, 0.42), (0, -15, 0), (0.1, 0.075, 0.06), 'dr_azul'))
    H.append(_pp(C, 'PresaBaixoE', 'Cone', (-0.14, 0.13, 0.415), (16, 0, 0), (0.036, 0.055, 0.036), 'dr_garra'))
    bg = [[-0.22, 0.24, 0.37], [-0.42, 0.18, 0.4], [-0.55, 0.26, 0.32]]
    H.append(_osso(C, 'Bigode0E', bg[0], bg[1], 0.014, 'hd_dr_bigode'))
    H.append(_osso(C, 'Bigode1E', bg[1], bg[2], 0.012, 'hd_dr_bigode'))
    H.append(_pp(C, 'PalpebraE', 'Esfera', (-0.15, 0.515, 0.265), (-4, -20, 0), (0.185, 0.09, 0.095), 'dr_azul'))
    out = E + [_espelho(p) for p in E] + H + [_espelho(p) for p in H]
    # peças do meio
    out.append(_pp(C, 'NarizPonte', 'CaixaRedonda', (0, 0.37, 0.36), (-38, 0, 0), (0.13, 0.17, 0.08), 'dr_azul', 0.6))
    out.append(_pp(C, 'Lingua', 'Esfera', (0, 0.145, 0.418), (16, 0, 0), (0.16, 0.04, 0.05), 'hd_dr_lingua'))
    return out


novos['hd_cx_crosta'] = dict(cor='#c97a26', liso=0.25, metal=0, em=None, emi=0, tex=None, rec=False)
novos['hd_cx_pao_claro'] = dict(cor='#f2c27a', liso=0.25, metal=0, em=None, emi=0, tex=None, rec=False)
novos['hd_cx_lingua'] = dict(cor='#ff7f8f', liso=0.5, metal=0, em=None, emi=0, tex=None, rec=False)


def _coxinha(gr, pa):
    """v0.9v Coxinha: forma de gota a sério (bico redondo e um pouco torto, em vez do cone direito), crosta de pão
    ralado com grãos de vários tamanhos, DENTADA de lado com o frango desfiado à vista e catupiry a escorrer,
    guardanapo de papel com folhos e língua na boca."""
    g = _gt(gr); C, T = g.get('Cabeca'), g.get('T')
    if C is None or T is None: return []
    o = []
    # gota: esferas encadeadas (do corpo até ao bico), o bico tomba um pouco para trás e para a direita
    N = 11; perfil = []
    for i in range(N):
        t = i / (N - 1)
        r = 0.3 * (1 - t) ** 0.9 + 0.045
        c = [0.05 * t * t, -0.16 + 0.6 * t, -0.04 * t * t]
        perfil.append((c, r))
        o.append(_pp(C, 'Gota%d' % i, 'Esfera', c, (0, 0, 0), (r * 2, r * 2.1, r * 2), 'cx_massa'))
    o.append(_pp(C, 'Bico', 'Esfera', _add(perfil[-1][0], [0.015, 0.035, -0.01]), (0, 0, 0), (0.1, 0.11, 0.1), 'hd_cx_crosta'))
    # grãos de pão ralado (crosta): em espiral à volta da gota, tamanhos alternados
    k = 0
    for i in range(2, N - 1):
        c, r = perfil[i]
        for j in range(3):
            a = (i * 2.4 + j * 2.09)
            if 0.2 < (a % 6.283) < 1.1 and 4 <= i <= 7: continue   # deixa livre o sítio da dentada
            p = [c[0] + _m.sin(a) * r * 0.97, c[1] + (j - 1) * 0.02, c[2] + _m.cos(a) * r * 0.97]
            s = 0.03 + 0.018 * ((i + j) % 3)
            o.append(_pp(C, 'Grao%d' % k, 'Esfera', [round(v, 4) for v in p], (0, 0, 0), (s, s * 0.7, s), 'hd_cx_pao_claro' if k % 3 == 0 else 'cx_massa_esc'))
            k += 1
    # dentada (lado direito, de frente): frango à vista, rebordo da massa com marcas dos dentes e catupiry
    c, r = perfil[5]
    a = 0.62; n = [_m.sin(a), 0, _m.cos(a)]
    centro = [c[0] + n[0] * r * 0.93, c[1], c[2] + n[2] * r * 0.93]
    rot = (0, round(_m.degrees(a), 1), 0)
    o.append(_pp(C, 'DentadaFrango', 'Esfera', centro, rot, (0.3, 0.25, 0.1), 'cx_frango'))
    for i in range(7):   # frango desfiado
        b = i * 0.9
        p = _add(centro, [n[0] * 0.03 + _m.cos(b) * 0.06 * n[2], _m.sin(b) * 0.06, n[2] * 0.03 - _m.cos(b) * 0.06 * n[0]])
        o.append(_pp(C, 'Fiapo%d' % i, 'Capsula', [round(v, 4) for v in p], (0, round(_m.degrees(a), 1), 40 + i * 47), (0.022, 0.035, 0.022), 'hd_cx_pao_claro' if i % 2 else 'cx_frango'))
    for i in range(7):   # marcas dos dentes à volta
        b = i / 7 * 6.283
        p = _add(centro, [_m.cos(b) * 0.155 * n[2] + n[0] * 0.01, _m.sin(b) * 0.13, -_m.cos(b) * 0.155 * n[0] + n[2] * 0.01])
        o.append(_pp(C, 'Rebordo%d' % i, 'Esfera', [round(v, 4) for v in p], rot, (0.075, 0.07, 0.05), 'hd_cx_crosta'))
    cat = _add(centro, [n[0] * 0.04, -0.07, n[2] * 0.04])
    o.append(_pp(C, 'Catupiry', 'Esfera', cat, rot, (0.14, 0.08, 0.08), 'cx_catupiry'))
    o.append(_osso(C, 'Escorre0', cat, _add(cat, [0.02, -0.12, 0.03]), 0.022, 'cx_catupiry'))
    o.append(_pp(C, 'Pingo0', 'Esfera', _add(cat, [0.02, -0.13, 0.03]), (0, 0, 0), (0.06, 0.07, 0.06), 'cx_catupiry'))
    o.append(_osso(C, 'Escorre1', _add(cat, [-0.04, 0, 0]), _add(cat, [-0.05, -0.07, 0.03]), 0.018, 'cx_catupiry'))
    # guardanapo: folhos (ondas) na borda de cima
    for i in range(24):
        b = i / 24 * 6.283
        o.append(_pp(T, 'Folho%d' % i, 'Esfera', (round(_m.sin(b) * 0.385, 4), -0.262, round(_m.cos(b) * 0.355, 4)), (0, round(_m.degrees(b), 1), 0), (0.1, 0.045, 0.03), 'cx_guardanapo'))
    # língua na boca
    o.append(_pp(T, 'Lingua', 'Esfera', (0, -0.02, 0.327), (10, 0, 0), (0.08, 0.03, 0.02), 'hd_cx_lingua'))
    return o


# ------------------------------------------------------------------ V2.1p REMODELAÇÕES (raridade)
import math as _mm
def _santos(gr, pa):
    """Santos (Super Raro): fio de prata, brinco, t-shirt branca por baixo do casaco e tachas na gola (a cabeça aparece no menu)"""
    m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = []
    for k in range(9):
        a = -1 + k * 0.25
        out.append(_pp(T, 'HD_EloPrata%d' % k, 'Esfera', (a * 0.1, 0.37 - (1 - a * a) * 0.1, 0.198 + (1 - a * a) * 0.008), (0, 0, 0), (0.026, 0.026, 0.018), 'hd_prata'))
    out.append(_pp(T, 'HD_Medalha', 'CaixaRedonda', (0, 0.255, 0.205), (0, 0, 45), (0.055, 0.055, 0.015), 'hd_prata', 0.3))
    # 21/12: sem brinco (pedido do Augusto)
    for s_ in (-1, 1):
        for k in range(3):
            out.append(_pp(T, 'HD_Tacha', 'Esfera', (s_ * (0.12 + k * 0.04), 0.33 + k * 0.015, 0.175 - k * 0.012), (0, 0, 0), (0.018, 0.018, 0.012), 'hd_prata'))
    return out


def _santos_gym(gr, pa):
    """Santos Gym: fita na cabeça, luvas de ginásio e placa militar ao peito"""
    m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = []
    out.append(_pp(C, 'HD_Fita', 'Cilindro', (0, 0.5, -0.02), (-8, 0, 0), (0.76, 0.05, 0.72), 'hd_faixa_verm'))
    out.append(_pp(C, 'HD_FitaNo', 'CaixaRedonda', (0, 0.5, -0.37), (20, 0, 0), (0.07, 0.12, 0.03), 'hd_faixa_verm', 0.4))
    for lado in ('E', 'D'):
        g = m.get('Antebraco' + lado)
        out.append(_pp(g, 'HD_Luva', 'Esfera', (0, -0.15, 0.005), (0, 0, 0), (0.172, 0.15, 0.172), 'hd_luva'))
        out.append(_pp(g, 'HD_LuvaFita', 'Cilindro', (0, -0.085, 0), (0, 0, 0), (0.165, 0.03, 0.165), 'hd_faixa_verm'))
    for k in range(7):
        a = -1 + k / 3.0
        out.append(_pp(T, 'HD_Corrente%d' % k, 'Esfera', (a * 0.1, 0.4 - (1 - a * a) * 0.13, 0.15 + (1 - a * a) * 0.04), (0, 0, 0), (0.022, 0.022, 0.016), 'hd_prata'))
    out.append(_pp(T, 'HD_Placa', 'CaixaRedonda', (0, 0.25, 0.205), (0, 0, 0), (0.06, 0.085, 0.012), 'hd_prata', 0.5))
    return out


def _helder(gr, pa):
    """Hélder (esquiador na vida real). V2.1r: fato de ski BRANCO acolchoado (gomos), detalhes pretos (gola alta, fecho,
    riscas, luvas, botas), óculos de ski na testa (a cara e a careca continuam à vista) e os esquis cruzados às costas"""
    m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = []
    out.append(_pp(T, 'HD_GolaAlta', 'Cilindro', (0, 0.385, 0), (0, 0, 0), (0.22, 0.07, 0.22), 'hd_ski_branco'))
    out.append(_pp(T, 'HD_Fecho', 'CaixaRedonda', (0, 0.17, 0.158), (0, 0, 0), (0.022, 0.42, 0.012), 'hd_ski_branco', 0.4))
    for k, y in enumerate((-0.01, 0.1, 0.21, 0.31)):   # gomos do casaco acolchoado (um bocadinho mais largos que o tronco)
        out.append(_pp(T, 'HD_Gomo%d' % k, 'CaixaRedonda', (0, y, 0), (0, 0, 0), (0.51 - (k == 3) * 0.03, 0.035, 0.335), 'hd_ski_gomo', 0.5))
    out.append(_pp(T, 'HD_Bolso', 'CaixaRedonda', (0.12, 0.25, 0.163), (0, 0, 0), (0.11, 0.07, 0.015), 'hd_ski_branco', 0.4))
    out.append(_pp(T, 'HD_Cintura', 'CaixaRedonda', (0, -0.06, 0), (0, 0, 0), (0.5, 0.05, 0.33), 'hd_ski_branco', 0.4))
    for lado in ('E', 'D'):
        b, ab = m.get('Braco' + lado), m.get('Antebraco' + lado)
        out.append(_pp(b, 'HD_MangaPufo', 'Capsula', (0, -0.1, 0), (0, 0, 0), (0.17, 0.14, 0.17), 'hd_ski'))
        out.append(_pp(b, 'HD_MangaRisca', 'Cilindro', (0, -0.04, 0), (0, 0, 0), (0.175, 0.025, 0.175), 'hd_ski_branco'))
        out.append(_pp(ab, 'HD_AntebracoPufo', 'Capsula', (0, -0.05, 0), (0, 0, 0), (0.16, 0.08, 0.16), 'hd_ski'))
        out.append(_pp(ab, 'HD_Luva', 'Esfera', (0, -0.15, 0.005), (0, 0, 0), (0.17, 0.165, 0.17), 'hd_luva'))
        out.append(_pp(ab, 'HD_LuvaPunho', 'Cilindro', (0, -0.075, 0), (0, 0, 0), (0.175, 0.05, 0.175), 'hd_luva'))
        cn = m.get('Canela' + lado)
        if cn: out.append(_pp(cn, 'HD_Joelho', 'Cilindro', (0, 0.0, 0), (0, 0, 0), (0.19, 0.025, 0.19), 'hd_ski_gomo'))
    # óculos de ski na testa (elástico preto à volta da cabeça): não tapam a cara nem a careca
    out.append(_pp(C, 'HD_Elastico', 'Cilindro', (0, 0.5, -0.02), (-10, 0, 0), (0.738, 0.028, 0.695), 'hd_ski_branco'))
    out.append(_pp(C, 'HD_OculosSki', 'CaixaRedonda', (0, 0.52, 0.29), (-28, 0, 0), (0.42, 0.13, 0.08), 'hd_luva', 0.6))
    out.append(_pp(C, 'HD_LenteSki', 'CaixaRedonda', (0, 0.522, 0.325), (-28, 0, 0), (0.37, 0.095, 0.03), 'hd_lente_ski', 0.6))
    # esquis cruzados às costas, mais baixos (as pontas ficam abaixo dos ombros, longe da cabeça)
    for lado in (-1, 1):
        out.append(_pp(T, 'HD_Ski', 'CaixaRedonda', (lado * 0.0, 0.02, -0.2 - (lado > 0) * 0.025), (0, 0, lado * 22), (0.07, 0.62, 0.02), 'hd_ski_tabua', 0.6))
        out.append(_pp(T, 'HD_SkiPonta', 'CaixaRedonda', (lado * -0.115, 0.3, -0.215 - (lado > 0) * 0.025), (-25, 0, lado * 22), (0.07, 0.08, 0.02), 'hd_ski_tabua', 0.6))
        out.append(_pp(T, 'HD_SkiFixacao', 'CaixaRedonda', (0, 0.02, -0.22 - (lado > 0) * 0.025), (0, 0, lado * 22), (0.085, 0.07, 0.03), 'hd_ski_branco', 0.5))
    return out


def _joao_sujo(gr, pa):
    """João o Sujo (Lendário, REI DAS MOSCAS). V2.1r: sem coroa; capa real de saco do lixo maior, com forro roxo, gola alta,
    gola de arminho branca às pintas, bainha dourada e a ponta rasgada; tampa de caixote como escudo"""
    m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = []
    # V2.1r: a coroa saiu de vez (pedido do Augusto)
    # capa: dos ombros até aos joelhos, larga, a abrir dos lados
    out.append(_pp(T, 'HD_Capa', 'CaixaRedonda', (0, 0.02, -0.23), (7, 0, 0), (0.66, 0.8, 0.03), 'hd_capa_lixo', 0.3))
    for lado in (-1, 1):
        out.append(_pp(T, 'HD_CapaAba', 'CaixaRedonda', (lado * 0.32, 0.0, -0.2), (7, lado * -14, lado * -5), (0.17, 0.76, 0.025), 'hd_capa_lixo', 0.3))
        out.append(_pp(T, 'HD_CapaAbaForro', 'CaixaRedonda', (lado * 0.312, 0.0, -0.186), (7, lado * -14, lado * -5), (0.155, 0.74, 0.012), 'hd_capa_forro', 0.3))
        out.append(_pp(T, 'HD_Fecho', 'Cilindro', (lado * 0.16, 0.37, 0.165), (90, 0, 0), (0.075, 0.012, 0.075), 'hd_ouro'))
    out.append(_pp(T, 'HD_CapaBainha', 'CaixaRedonda', (0, -0.37, -0.28), (7, 0, 0), (0.67, 0.035, 0.035), 'hd_ouro', 0.5))
    for k in range(5):
        out.append(_pp(T, 'HD_CapaRasgo', 'Cone', ((k - 2) * 0.13, -0.43, -0.288), (187, 0, (k - 2) * 7), (0.13, 0.11 + (k % 2) * 0.04, 0.03), 'hd_capa_lixo'))
    # gola alta atrás do pescoço (verde por fora, roxa por dentro)
    out.append(_pp(T, 'HD_CapaGola', 'CaixaRedonda', (0, 0.48, -0.25), (-22, 0, 0), (0.56, 0.22, 0.03), 'hd_capa_lixo', 0.4))
    out.append(_pp(T, 'HD_CapaGolaForro', 'CaixaRedonda', (0, 0.475, -0.235), (-22, 0, 0), (0.52, 0.2, 0.012), 'hd_capa_forro', 0.4))
    # gola de arminho por cima dos ombros
    for k in range(9):
        a = (-1 + k * 0.25) * 1.75
        px, pz = _mm.sin(a) * 0.25, -_mm.cos(a) * 0.15
        out.append(_pp(T, 'HD_Arminho', 'Esfera', (px, 0.415, pz), (0, 0, 0), (0.15, 0.115, 0.15), 'hd_arminho'))
        if k % 2: out.append(_pp(T, 'HD_ArminhoPinta', 'Esfera', (px * 1.04, 0.43, pz * 1.04 + (0.03 if abs(a) > 1.3 else 0)), (0, 0, 0), (0.025, 0.04, 0.025), 'hd_luva'))
    g = m.get('AntebracoE')
    out.append(_pp(g, 'HD_Tampa', 'Cilindro', (-0.1, -0.07, 0.02), (0, 0, 90), (0.3, 0.025, 0.3), 'hd_lata'))
    out.append(_pp(g, 'HD_TampaPega', 'CaixaRedonda', (-0.12, -0.07, 0.02), (0, 0, 90), (0.1, 0.03, 0.04), 'hd_luva', 0.5))
    return out


def _corrente_cria(gr, pa):
    """V2.1r Cria do Rio: corrente de ouro grossa a cair no peito até à medalha (a antiga começava no queixo)"""
    T = _gt(gr).get('T'); out = []
    for k in range(11):
        a = -1 + k * 0.2
        out.append(_pp(T, 'HD_Elo%d' % k, 'Esfera', (a * 0.125, 0.37 - (1 - a * a) * 0.095, 0.158 + (1 - a * a) * 0.008), (0, 0, 0), (0.04, 0.04, 0.03), 'hd_ouro'))
    return out


def _joao_limpo(gr, pa):
    """João o Limpo (Lendário): ceptro de ouro com um sabonete na ponta, bolhas à volta e um patinho de borracha ao ombro"""
    m = _gt(gr); T = m.get('T'); out = []
    g = m.get('AntebracoD')
    out.append(_pp(g, 'HD_Ceptro', 'Cilindro', (0, -0.15, 0.06), (90, 0, 0), (0.035, 0.22, 0.035), 'hd_ouro'))
    out.append(_pp(g, 'HD_Sabonete', 'CaixaRedonda', (0, -0.15, 0.31), (0, 0, 0), (0.13, 0.08, 0.09), 'hd_sabonete', 0.7))
    for k, (dx, dy, dz, r) in enumerate(((0.05, 0.05, 0.33, 0.05), (-0.05, 0.045, 0.3, 0.035), (0.0, 0.065, 0.36, 0.03))):
        out.append(_pp(g, 'HD_Bolha%d' % k, 'Esfera', (dx, -0.15 + dy, dz), (0, 0, 0), (r, r, r), 'hd_bolha'))
    b = m.get('BracoE')
    out.append(_pp(T, 'HD_Pato', 'Esfera', (-0.2, 0.47, 0.0), (0, 0, 0), (0.12, 0.1, 0.13), 'hd_pato'))
    out.append(_pp(T, 'HD_PatoCabeca', 'Esfera', (-0.2, 0.56, 0.04), (0, 0, 0), (0.075, 0.075, 0.075), 'hd_pato'))
    out.append(_pp(T, 'HD_PatoBico', 'CaixaRedonda', (-0.2, 0.55, 0.085), (0, 0, 0), (0.04, 0.02, 0.04), 'fio_vermelho', 0.5))
    out.append(_pp(T, 'HD_PatoOlho', 'Esfera', (-0.17, 0.575, 0.07), (0, 0, 0), (0.014, 0.014, 0.01), 'olho'))
    out.append(_pp(T, 'HD_PatoOlho', 'Esfera', (-0.23, 0.575, 0.07), (0, 0, 0), (0.014, 0.014, 0.01), 'olho'))
    return out


def _paulo_rk(gr, pa):
    """REMAKE Paulo (aprovado a 18/12/2026, depois mudado para streetwear): t-shirt oversized, ganga larga lavada,
    sapatilhas chunky, fio de prata, bigode fino ("de cafajeste"), cavanhaque e warrior cut preto
    (lados em degradê rente, em cima comprido e desfiado para a frente)"""
    import math as _mm, random as _rr
    m = _gt(gr); T, C = m.get('T'), m.get('Cabeca'); out = []
    rnd = _rr.Random(9)
    # --- cabelo: base com fade (pele em baixo -> preto em cima)
    out.append(_pp(C, 'RK_CabeloFade', 'Esfera', (0, 0.44, -0.07), (0, 0, 0), (0.77, 0.665, 0.695), 'rk_paulo_fade'))
    # mechas em cima, desfiadas para a frente e para fora (cada uma toca na base)
    cx, cy, cz, rx, ry, rz = 0.0, 0.44, -0.07, 0.385, 0.3325, 0.3475
    n = 0; t = 0
    while n < 38 and t < 5000:
        t += 1
        u = rnd.uniform(0, 2 * _mm.pi); dy = rnd.uniform(0.5, 1.0); rr = _mm.sqrt(1 - dy * dy)
        dx, dz = rr * _mm.cos(u), rr * _mm.sin(u)
        if dz > 0.55: continue                                  # a franja trata da frente
        px, py, pz = cx + dx * rx * 0.97, cy + dy * ry * 0.97, cz + dz * rz * 0.97
        tx, ty, tz = dx * 0.5, -0.35, 1.0                      # direção: para a frente, a cair e um pouco para fora
        l = _mm.sqrt(tx * tx + ty * ty + tz * tz); tx, ty, tz = tx / l, ty / l, tz / l
        pitch = _mm.degrees(-_mm.asin(ty)); yaw = _mm.degrees(_mm.atan2(tx, tz))
        comp = rnd.uniform(0.18, 0.25)
        out.append(_pp(C, 'RK_Mecha%d' % n, 'CaixaRedonda', (px, py, pz), (pitch, yaw, rnd.uniform(-15, 15)), (rnd.uniform(0.12, 0.15), rnd.uniform(0.04, 0.055), comp), 'rk_paulo_cabelo', 0.7))
        n += 1
    # franja a cair sobre a testa (acaba acima das sobrancelhas)
    for k, x in enumerate((-0.17, -0.085, 0.0, 0.085, 0.17)):
        out.append(_pp(C, 'RK_Franja%d' % k, 'CaixaRedonda', (x, 0.575 - abs(x) * 0.25, 0.245 - abs(x) * 0.2), (52 + rnd.uniform(-6, 6), x * 60, rnd.uniform(-12, 12)), (0.11, 0.06, 0.17), 'rk_paulo_cabelo', 0.65))
    # comprimento atrás (o "warrior" tem a nuca mais comprida)
    for k, x in enumerate((-0.2, -0.12, -0.04, 0.04, 0.12, 0.2)):
        comp_ = 0.2 - abs(x) * 0.25 + (0.03 if k % 2 else 0)
        out.append(_pp(C, 'RK_Nuca%d' % k, 'CaixaRedonda', (x, 0.36 - comp_ * 0.35, -0.39 + abs(x) * 0.18), (14, x * -120, x * 40), (0.08, comp_, 0.04), 'rk_paulo_cabelo', 0.6))
    # --- cara: bigode fino e cavanhaque
    for s_ in (-1, 1):
        out.append(_pp(C, 'RK_Bigode', 'CaixaRedonda', (s_ * 0.048, 0.285, 0.323), (14, 0, s_ * -10), (0.09, 0.017, 0.02), 'rk_barba', 0.5))
    out.append(_pp(C, 'RK_Cavanhaque', 'CaixaRedonda', (0, 0.138, 0.272), (32, 0, 0), (0.095, 0.06, 0.045), 'rk_barba', 0.55))
    out.append(_pp(C, 'RK_Mosca', 'CaixaRedonda', (0, 0.168, 0.296), (22, 0, 0), (0.032, 0.03, 0.016), 'rk_barba', 0.5))
    # --- fio de prata ao pescoço (encostado à t-shirt)
    for k in range(9):
        a = -1 + k * 0.25
        out.append(_pp(T, 'RK_Elo%d' % k, 'Esfera', (a * 0.1, 0.385 - (1 - a * a) * 0.06, 0.168 + (1 - a * a) * 0.01), (0, 0, 0), (0.024, 0.024, 0.016), 'hd_prata'))
    # --- t-shirt oversized: costuras e ombro descaído
    for s_ in (-1, 1):
        out.append(_pp(T, 'RK_CosturaLado', 'Cubo', (s_ * 0.262, 0.14, 0), (0, 0, 0), (0.012, 0.44, 0.03), 'rk_paulo_tshirt_esc'))
        out.append(_pp(T, 'RK_CosturaOmbro', 'CaixaRedonda', (s_ * 0.2, 0.385, 0), (0, 0, s_ * -8), (0.15, 0.012, 0.3), 'rk_paulo_tshirt_esc', 0.4))
    # --- sapatilhas chunky: língua, calcanhar e faixa na sola em verde-água
    for lado in ('CanelaE', 'CanelaD'):
        g = m.get(lado)
        if not g: continue
        for k in range(2):
            out.append(_pp(g, 'RK_Bainha%d' % k, 'Esfera', (0, -0.125 + k * 0.045, 0.0), (0, k * 40, 0), (0.27 - k * 0.01, 0.05, 0.265 - k * 0.01), 'rk_ganga_lavada'))
        out.append(_pp(g, 'RK_Lingua', 'CaixaRedonda', (0, -0.125, 0.06), (-25, 0, 0), (0.13, 0.045, 0.11), 'rk_sapatilha', 0.5))
        out.append(_pp(g, 'RK_Calcanhar', 'CaixaRedonda', (0, -0.18, -0.118), (0, 0, 0), (0.19, 0.1, 0.035), 'rk_teal', 0.45))
        out.append(_pp(g, 'RK_FaixaSola', 'CaixaRedonda', (0, -0.236, 0.045), (0, 0, 0), (0.245, 0.014, 0.355), 'rk_teal', 0.3))
    return out


# V2.1p cores trocadas em peças das personagens base: cid -> [(nome da peça (regex), material antigo, material novo)]
RECOR = {
    0: [(r'.*', 'paulo_tshirt', 'rk_paulo_tshirt'), (r'.*', 'manga_preta', 'paulo_pele'), (r'^Sobrancelha', 'paulo_cabelo', 'rk_barba'),
        (r'.*', 'calca_ganga', 'rk_ganga_lavada'), (r'^Sapato', 'branco', 'rk_sapatilha'), (r'^Sola', 'sola_escura', 'rk_sola')],   # REMAKE Paulo streetwear
    12: [(r'^(Blusa|Peitoral)', 'blusa_preta', 'hd_tshirt')],
    20: [(r'.*', 'he_polo', 'hd_ski'), (r'.*', 'he_polo_gola', 'hd_ski_branco'), (r'.*', 'he_calca', 'hd_ski_calca'),
         (r'^(Braco|Antebraco)', 'he_pele', 'hd_ski'), (r'^Sapato', 'branco', 'hd_luva')],   # V2.1r: botas pretas
}


# v0.9v: peças das personagens base que saem (substituídas pelas novas do EXTRA)
REMOVER = {
    0: re.compile(r'^(Cabelo|Onda(_\d+)?)$'),   # REMAKE: o Paulo passou a warrior cut
    20: re.compile(r'^(GolaPonta[ED]|Botoes|Gola|Emblema)$'),   # V2.1p: o pólo do Hélder passou a fato de ski
    22: re.compile(r'^Fio\d$'),   # V2.1r: o fio antigo do Cria começava no queixo (parecia uma barba); fica só a corrente HD
    26: re.compile(r'^(Asa\w+|Orelha2?[ED]|Chifre[ED]|ChifrePonta[ED])$'),
    28: re.compile(r'^(Bico|Dentada|Fio\d|Catupiry|Escorre\d|Ponta)$'),
}
def linha_parte(e):
    x, y, z = e['pos']; rx, ry, rz = e['rot']; sx, sy, sz = e['esc']
    return '            ITMKit.Parte(%s, "%s", Forma.%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, "%s", %s);' % (
        e['g'], e['nome'], e['forma'], f(x), f(y), f(z), f(rx), f(ry), f(rz), f(sx), f(sy), f(sz), e['mat'], f(e['param']))


# REMAKE: medidas novas de peças base. cid -> [(regex do nome, dict(esc=(x,y,z) multiplicar, pos=(x,y,z) somar))]
AJUSTAR = {
    0: [(r'^Tronco$', dict(esc=(1.13, 1.11, 1.1), pos=(0, -0.03, 0))),                  # t-shirt oversized
        (r'^Manga(_\d+)?$', dict(esc=(1.17, 1.55, 1.17), pos=(0, -0.04, 0))),         # mangas largas até ao cotovelo
        (r'^Estampa$', dict(pos=(0, -0.025, 0.016))),
        (r'^Anca$', dict(esc=(1.07, 1, 1.07))),
        (r'^Perna(_\d+)?$', dict(esc=(1.38, 1.05, 1.38))),                             # ganga larga
        (r'^Perna(_\d+)?_B$', dict(esc=(1.5, 1.08, 1.5))),
        (r'^Sapato(_\d+)?$', dict(esc=(1.15, 1.15, 1.1))),                             # sapatilhas chunky
        (r'^Sola(_\d+)?$', dict(esc=(1.16, 1.55, 1.11), pos=(0, -0.006, 0)))],
}
# ---- REMAKE 18/12: mudanças por personagem (Ferramentas/personagens_remake.py)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'personagens_remake.py'), encoding='utf-8').read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'personagens_novos4.py'), encoding='utf-8').read())   # 24/12: Makene, Vaz., Tiago e Dyaze
for _cid, (_fn, _nome) in RK_NOVOS.items():   # personagens novas do remake (corpo copiado de outra)
    chars[_cid] = dict(fn='C%d_%s' % (_cid, _fn), nome=_fn, body='\n            var raiz = ITMKit.Raiz("%s");' % _nome)
for _cid, _src in RK_BASE_DE.items():
    _raiz = re.search(r'var raiz = ITMKit\.Raiz\([^)]*\);', chars[_cid]['body']).group(0)
    chars[_cid]['body'] = re.sub(r'var raiz = ITMKit\.Raiz\([^)]*\);', lambda _m: _raiz, chars[_src]['body'])
for _cid, _l in RK_RECOR.items(): RECOR[_cid] = _l + RECOR.get(_cid, [])
for _cid, _rx in RK_REMOVER.items():
    REMOVER[_cid] = re.compile(_rx + ('|' + REMOVER[_cid].pattern if _cid in REMOVER else ''))
for _cid, _l in RK_AJUSTAR.items(): AJUSTAR[_cid] = AJUSTAR.get(_cid, []) + _l
for _s, _b in RK_SKINS.items():   # skins do remake herdam as regras da base
    RECOR[_s] = RECOR.get(_s, []) + RECOR.get(_b, [])
    if _b in REMOVER: REMOVER[_s] = re.compile(REMOVER[_b].pattern + ('|' + REMOVER[_s].pattern if _s in REMOVER else ''))
    AJUSTAR[_s] = AJUSTAR.get(_b, []) + AJUSTAR.get(_s, [])
    RK_AJUSTAR_G[_s] = RK_AJUSTAR_G.get(_b, []) + RK_AJUSTAR_G.get(_s, [])
for _cid, _lst in RK_AJUSTAR_G.items():
    _ls = []
    for l in chars[_cid]['body'].split('\n'):
        g_ = GRUPO.search(l)
        if g_:
            for rx_, aj in _lst:
                if re.match(rx_, g_.group(3)):
                    v = nums(g_.group(4) + ',')
                    if 'mpos' in aj: v[0:3] = [v[i] * aj['mpos'][i] for i in range(3)]
                    l = l.replace(g_.group(4), ', '.join(f(x) for x in v)); break
        _ls.append(l)
    chars[_cid]['body'] = '\n'.join(_ls)
for _cid, _lst in AJUSTAR.items():
    if _cid in chars:
        _ls = []
        for l in chars[_cid]['body'].split('\n'):
            mm_ = PARTE.search(l)
            if mm_:
                for rx_, aj in _lst:
                    if re.match(rx_, mm_.group(2)):
                        v = nums(mm_.group(4) + ',')
                        pos, rot, esc = v[0:3], v[3:6], v[6:9]
                        if 'esc' in aj: esc = [esc[i] * aj['esc'][i] for i in range(3)]
                        if 'pos' in aj: pos = [pos[i] + aj['pos'][i] for i in range(3)]
                        if 'mpos' in aj: pos = [pos[i] * aj['mpos'][i] for i in range(3)]
                        ind = l[:len(l) - len(l.lstrip())]
                        l = ind + linha_parte(dict(g=mm_.group(1), nome=mm_.group(2), forma=mm_.group(3), pos=pos, rot=rot, esc=esc, mat=mm_.group(5), param=float(mm_.group(6)))).strip()
                        break
            _ls.append(l)
        chars[_cid]['body'] = '\n'.join(_ls)
for _cid, _lst in RECOR.items():
    if _cid in chars:
        _ls = []
        for l in chars[_cid]['body'].split('\n'):
            mm_ = PARTE.search(l)
            if mm_:
                for rx_, ve, no in _lst:
                    if re.fullmatch(ve, mm_.group(5)) and re.match(rx_, mm_.group(2)): l = l.replace('"%s", ' % mm_.group(5), '"%s", ' % no); break
            _ls.append(l)
        chars[_cid]['body'] = '\n'.join(_ls)
for _cid, _rx in REMOVER.items():
    if _cid in chars:
        chars[_cid]['body'] = '\n'.join(l for l in chars[_cid]['body'].split('\n')
                                        if not (PARTE.search(l) and _rx.match(PARTE.search(l).group(2))))


EXTRA = {
    0: juntar(_relogio('D'), _paulo_rk),           # Paulo: relógio inteligente + REMAKE
    7: _pulseira('D'),                              # Indian Pride
    8: _team_dino,                                  # v0.9u Team Dino Guy (remodel)
    9: _team_magma,                                 # v0.9u Team Magma Guy (remodel)
    10: _relogio('E'),                              # Mourão
    11: juntar(_corrente, _pulseira('E')),          # Jhonny B.
    12: juntar(_relogio('D'), _santos),             # Santos (V2.1p: fio, brinco, t-shirt branca)
    15: juntar(_brincos, _pestanas),                # MJC
    17: juntar(_pulseira('D'), _joao_sujo),         # João o Sujo (V2.1p: coroa de lata, capa, tampa)
    18: _relogio('E'),                              # Vicente
    19: _santos_gym,                                # Santos Gym (V2.1p: fita, luvas, placa)
    20: _helder,                                    # Hélder (V2.1p: fato de ski)
    22: juntar(_corrente_cria, _pulseira('D')),   # V2.1r: corrente própria          # Cria do Rio
    23: _corrente,                                  # Guna do Porto
    24: juntar(_relogio('E'), _joao_limpo),         # João o Limpo (V2.1p: ceptro de sabonete, patinho)
    25: juntar(_brincos, _pestanas),                # Mentelisa
    26: _dragao,                                    # v0.9v Dragão Azul: asas novas + cabeça
    28: _coxinha,                                   # v0.9v Coxinha: gota, crosta, dentada
    29: juntar(_brincos, _pestanas),                # Paula
}

for _cid, (_modo, _fn) in RK_EXTRA.items():
    EXTRA[_cid] = _fn if _modo == 'trocar' or _cid not in EXTRA else juntar(EXTRA[_cid], _fn)
for _s, _b in RK_SKINS.items():
    EXTRA[_s] = juntar(*[_f for _f in (EXTRA.get(_b), RK_SKIN_EXTRA.get(_s)) if _f])


# ------------------------------------------------------------------ REMAKE: degradês automáticos e peças soltas
NAO_GRAD = re.compile(r'(olho|brilho|boca|dente|pupila|buraco|lingua|estampa|emblema|visor|ecra|lente|bolha|vidro|neon|luz|chama|fogo|aura|olhos)')
def _hls(hexc, kl, ks=1.0):
    h = hexc.lstrip('#'); r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    hh, ll, ss = colorsys.rgb_to_hls(r, g, b)
    r, g, b = colorsys.hls_to_rgb(hh, max(0.03, min(0.97, ll * kl)), max(0, min(1, ss * ks)))
    return '#%02x%02x%02x' % (int(r * 255), int(g * 255), int(b * 255))
def rk_auto(l):
    """troca o material de cada peça de roupa/cabelo pela versão com degradê (rk_auto_<mat>)"""
    mm_ = PARTE.search(l)
    if not mm_: return l
    mat = mm_.group(5)
    if mat.startswith(('rk_', 'hd_')) and not mat.startswith('hd_') or mat.startswith('rk_auto'): return l
    src = mats.get(mat) or novos.get(mat)
    if src is None or src.get('tex') or src.get('em') or src['metal'] >= 0.5 or NAO_GRAD.search(mat) or 'pele' in mat: return l
    if lum(src['cor']) < 0.03: return l
    cab = 'cabelo' in mat or 'barba' in mat
    novo = 'rk_auto_' + mat
    if novo not in novos:
        cima = _hls(src['cor'], 1.32 if cab else 1.1, 1.05)
        baixo = _hls(src['cor'], 0.55 if cab else 0.66, 1.08)
        novos[novo] = dict(cor=cima, liso=src['liso'], metal=src['metal'], em=None, emi=0, tex='grad:' + baixo, rec=False)
    return l.replace('"%s", ' % mat, '"%s", ' % novo, 1)

def detalhes_auto(cid, corpo):
    """REMAKE: detalhes de roupa para todas as personagens com sapatos (calcanhar e faixa da sola com a cor da camisola)"""
    if cid == 0: return []          # o Paulo tem os dele
    partes = [PARTE.search(l) for l in corpo]; partes = [m_ for m_ in partes if m_]
    tronco = next((m_.group(5) for m_ in partes if m_.group(2) in ('Tronco', 'Torso', 'Corpo')), None)
    src = (mats.get(tronco) or novos.get(tronco)) if tronco else None
    if not src or lum(src['cor']) < 0.04: cor = '#d9b35a'
    else: cor = _hls(src['cor'], 0.85, 1.1)
    acento = 'rk_acento_%d' % cid
    novos[acento] = dict(cor=cor, liso=0.45, metal=0, em=None, emi=0, tex=None, rec=False)
    ind = next((l[:len(l) - len(l.lstrip())] for l in corpo if PARTE.search(l)), '        ')
    out = []
    for m_ in partes:
        if not re.match(r'^Sapato(_\d+)?$', m_.group(2)) or m_.group(3) != 'CaixaRedonda': continue
        v = nums(m_.group(4) + ','); pos, esc = v[0:3], v[6:9]
        if esc[0] < 0.12 or esc[2] < 0.18: continue
        out.append(ind + linha_parte(dict(g=m_.group(1), nome='RK_Calcanhar', forma='CaixaRedonda',
            pos=[pos[0], pos[1] + esc[1] * 0.1, pos[2] - esc[2] * 0.47], rot=[0, 0, 0], esc=[esc[0] * 0.82, esc[1] * 0.62, 0.035], mat=acento, param=0.45)).strip())
        out.append(ind + linha_parte(dict(g=m_.group(1), nome='RK_FaixaSapato', forma='CaixaRedonda',
            pos=[pos[0], pos[1] - esc[1] * 0.28, pos[2]], rot=[0, 0, 0], esc=[esc[0] * 1.03, esc[1] * 0.1, esc[2] * 1.02], mat=acento, param=0.3)).strip())
    return out


import math as _mt
def _rot(rx, ry, rz):
    """matriz de rotação do Unity (Z, depois X, depois Y)"""
    a, b, c = (_mt.radians(x) for x in (rx, ry, rz))
    cx, sx, cy, sy, cz, sz = _mt.cos(a), _mt.sin(a), _mt.cos(b), _mt.sin(b), _mt.cos(c), _mt.sin(c)
    Rx = [[1, 0, 0], [0, cx, -sx], [0, sx, cx]]; Ry = [[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]; Rz = [[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]
    mul = lambda A, B: [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    return mul(Ry, mul(Rx, Rz))
def _ap(M, v): return [sum(M[i][k] * v[k] for k in range(3)) for i in range(3)]
def pecas_soltas(linhas):
    """peças novas (HD_/RK_) que não tocam em nenhuma outra (aproximação por esferas, com folga de 1,5 cm)"""
    grupos = {'raiz': ([0, 0, 0], [[1, 0, 0], [0, 1, 0], [0, 0, 1]])}
    pecas = []
    for l in linhas:
        g = GRUPO.search(l)
        if g:
            v = nums(g.group(4)); pp, pr = grupos.get(g.group(2), grupos['raiz'])
            R = _rot(*v[3:6]); Rw = [[sum(pr[i][k] * R[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
            grupos[g.group(1)] = ([pp[i] + _ap(pr, v[0:3])[i] for i in range(3)], Rw)
        p = PARTE.search(l)
        if p:
            v = nums(p.group(4) + ','); gp, gr_ = grupos.get(p.group(1), grupos['raiz'])
            c = [gp[i] + _ap(gr_, v[0:3])[i] for i in range(3)]
            e = v[6:9]; fm = p.group(3)
            r = max(e[0] * 0.5, e[1] if fm in ('Cilindro', 'Capsula') else e[1] * 0.5, e[2] * 0.5)
            rmin = min(e[0] * 0.5, (e[1] if fm in ('Cilindro', 'Capsula') else e[1] * 0.5), e[2] * 0.5) if fm != 'Quad' else 0
            pecas.append((p.group(2), c, r, rmin if fm != 'Quad' else ('quad', e)))
    soltas = []
    for i, (n, c, r, _) in enumerate(pecas):
        if not n.startswith(('HD_', 'RK_')): continue
        perto = False
        for j, (n2, c2, r2, _) in enumerate(pecas):
            if i == j: continue
            dd = _mt.sqrt(sum((c[k] - c2[k]) ** 2 for k in range(3)))
            if dd <= r + r2 + 0.015: perto = True; break
            q = pecas[j][3]
            if isinstance(q, tuple) and abs(c[0] - c2[0]) <= q[1][0] / 2 + r + 0.015 and abs(c[1] - c2[1]) <= q[1][1] / 2 + r + 0.015 and abs(c[2] - c2[2]) <= r + 0.015: perto = True; break
        if not perto: soltas.append(n)
    return soltas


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
    if cid in RK_TIRAR:
        corpo = [l for l in corpo if not (PARTE.search(l) and re.match(RK_TIRAR[cid], PARTE.search(l).group(2)))]
    def _troca(linhas):
        if cid not in RK_TROCA: return linhas
        _c2 = []
        for l in linhas:
            mm_ = PARTE.search(l)
            if mm_:
                for rx_n, rx_m, novo in RK_TROCA[cid]:
                    if re.match(rx_n, mm_.group(2)) and re.fullmatch(rx_m, mm_.group(5)):
                        l = l.replace('"%s", ' % mm_.group(5), '"%s", ' % novo); break
            _c2.append(l)
        return _c2
    corpo = _troca(corpo)
    corpo = corpo + _troca(detalhes_auto(cid, corpo))   # 21/12: a troca também apanha os detalhes HD automáticos
    corpo = [rk_auto(l) for l in corpo]
    soltas = pecas_soltas(corpo)
    if soltas: print('  AVISO %s: peças soltas -> %s' % (ch['nome'], ', '.join(soltas)))
    cs.append('        // %d. %s (+%d peças)' % (cid + 1, ch['nome'], len(extra)))
    cs.append('        static GameObject H%d()' % cid)
    cs.append('        {' + '\n'.join(corpo).rstrip())
    cs.append('        }')
    cs.append('')
    dados_prev[cid] = (ch['fn'], [dict(pai=mm_.group(1), nome=mm_.group(2), forma=mm_.group(3), pos=nums(mm_.group(4) + ',')[0:3], rot=nums(mm_.group(4) + ',')[3:6], esc=nums(mm_.group(4) + ',')[6:9], mat=mm_.group(5), param=float(mm_.group(6))) for mm_ in (PARTE.search(l) for l in corpo) if mm_])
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
    for cid, (fn, partes_finais) in dados_prev.items():
        if str(cid) not in d['chars']:   # personagem nova: copia nós e rig da personagem de onde veio o corpo
            d['chars'][str(cid)] = json.loads(json.dumps(d['chars'][str(RK_BASE_DE[cid])]))
        elif cid in RK_BASE_DE:
            src = json.loads(json.dumps(d['chars'][str(RK_BASE_DE[cid])]))
            d['chars'][str(cid)]['nodes'], d['chars'][str(cid)]['rig'] = src['nodes'], src['rig']
        d['chars'][str(cid)]['parts'] = partes_finais   # REMAKE: a pré-visualização usa exatamente as peças do C#
    json.dump(d, open(sys.argv[1], 'w'))
    print('->', sys.argv[1])

import subprocess as _s, sys as _y, os as _o; _s.run([_y.executable, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), 'arruma_elenco.py')])

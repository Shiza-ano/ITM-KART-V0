# Personagens 26-30 (lote 3): Mentelisa, Dragão Azul, Gavião, Coxinha, Paula.
# Todas com o esqueleto do Paulo (ou próprio, como a Francesinha) para os emotes funcionarem.
import json, math
from personagens_extra import Ch, MATS, esqueleto, olhos

MATS.update({
    # Mentelisa
    'ml_pele': ('#e9c69c', 0.45, 0), 'ml_cabelo': ('#3a2414', 0.35, 0), 'ml_veu': ('#1c140e', 0.3, 0),
    'ml_vestido': ('#3b3a22', 0.3, 0), 'ml_manga': ('#b8862e', 0.4, 0), 'ml_bordado': ('#d9a843', 0.7, 0.5),
    'ml_moldura': ('#c99a2e', 0.85, 0.9), 'ml_moldura_esc': ('#7a5a18', 0.6, 0.6), 'ml_tela': ('#5a6a3a', 0.2, 0),
    # Dragão Azul
    'dr_azul': ('#2468e8', 0.55, 0.1), 'dr_azul_esc': ('#123a8a', 0.5, 0.1), 'dr_barriga': ('#f2f6ff', 0.45, 0),
    'dr_chifre': ('#f2c230', 0.8, 0.6), 'dr_asa': ('#7fb4ff', 0.45, 0), 'dr_garra': ('#f4f4f2', 0.6, 0),
    'dr_olho': ('#ffffff', 0.9, 0, None, '#bfe0ff', 0.8), 'dr_iris': ('#38a0ff', 0.9, 0, None, '#2f8cff', 1.5),
    'dr_narina': ('#0b1e4a', 0.3, 0), 'dr_membrana': ('#2f63c8', 0.4, 0.05), 'dr_barriga_esc': ('#c9d8f2', 0.4, 0),
    # Gavião
    'gv_preto': ('#141416', 0.5, 0.05), 'gv_branco': ('#f6f6f4', 0.5, 0), 'gv_bico': ('#f2b81c', 0.7, 0.1),
    'gv_bico_ponta': ('#3a3a3a', 0.6, 0), 'gv_capuz': ('#3c404a', 0.3, 0), 'gv_pena': ('#1c1c22', 0.45, 0.05),
    'gv_cinza': ('#8a8e98', 0.4, 0), 'gv_lapela': ('#26262c', 0.6, 0.1), 'gv_botao': ('#d8dce4', 0.9, 0.9),
    'gv_sobrolho': ('#6e727c', 0.3, 0), 'gv_unha': ('#2a2a2e', 0.6, 0), 'gv_garra_esc': ('#c98d10', 0.5, 0),
    'gv_bico_esc': ('#d99a10', 0.6, 0.1), 'gv_garra': ('#e6a91a', 0.6, 0), 'gv_iris': ('#ffcf3a', 0.9, 0, None, '#ffb000', 0.6),
    # v0.9q Gavião remodelado: blusão de aviador, cachecol, óculos de aviador
    'gv_castanho': ('#7a4a26', 0.4, 0), 'gv_castanho_esc': ('#40261a', 0.4, 0), 'gv_creme': ('#f2e6d0', 0.4, 0),
    'gv_blusao': ('#6a3e22', 0.55, 0.05), 'gv_blusao_esc': ('#3e2416', 0.5, 0.05), 'gv_pelo': ('#efe2c8', 0.2, 0),
    'gv_cachecol': ('#d4312b', 0.4, 0), 'gv_ouro': ('#e8b019', 0.9, 0.9), 'gv_lente': ('#ffb347', 0.95, 0.3, None, '#ff9a20', 0.4),
    'gv_luva': ('#2a1a12', 0.5, 0), 'gv_metal': ('#c8ccd4', 0.9, 0.9),
    # Coxinha
    'cx_massa': ('#d48a2c', 0.35, 0), 'cx_massa_esc': ('#a8621c', 0.3, 0), 'cx_pao': ('#e6a854', 0.3, 0),
    'cx_frango': ('#f0d7a6', 0.3, 0), 'cx_catupiry': ('#fbf6e8', 0.6, 0), 'cx_perna': ('#e8b06a', 0.35, 0),
    'cx_tenis': ('#2fa84f', 0.4, 0), 'cx_guardanapo': ('#fafafa', 0.3, 0), 'cx_bochecha': ('#f08a6a', 0.3, 0),
    # Paula
    'pa_cabelo': ('#120c08', 0.35, 0), 'pa_batom': ('#c2245a', 0.7, 0), 'pa_bochecha': ('#e57a7a', 0.3, 0),
    'pa_brinco': ('#f2c230', 0.9, 0.9), 'pa_unha': ('#e8306e', 0.8, 0), 'pa_saia': ('#2b4a88', 0.3, 0),
    # v0.9q Espectro IMPONENTE (peças de Ferramentas/imponente.py)
    'imp_obsidiana': ('#140a1e', 0.85, 0.6), 'imp_capa': ('#1c0a2c', 0.3, 0), 'imp_brilho': ('#c060ff', 0.9, 0, None, '#b040ff', 2.5),
    'imp_cristal': ('#d9a0ff', 0.95, 0.2, None, '#c050ff', 1.8), 'imp_nucleo': ('#ffffff', 0.95, 0, None, '#e0b0ff', 4.0),
})

ELENCO = '/home/claude/prev/elenco.json.base.json'   # (o das personagens BASE, nao o das HD)

def copia_de(c, cid, excluir=lambda n: False):
    """Copia as peças de uma personagem existente (mesmo esqueleto do Paulo)."""
    d = json.load(open(ELENCO))['chars'][str(cid)]
    mapa = {'raiz': 'raiz'}
    for k, n in d['nodes'].items():
        nm = n['nome']
        for chave in ('PernaE', 'PernaD', 'CanelaE', 'CanelaD', 'BracoE', 'BracoD', 'AntebracoE', 'AntebracoD', 'Cabeca'):
            if nm == chave: mapa[k] = chave[0].lower() + chave[1:]
        if nm.startswith('Tronco'): mapa[k] = 'tronco'
    for p in d['parts']:
        if excluir(p['nome']) or p['pai'] not in mapa: continue
        c.p(mapa[p['pai']], p['nome'], p['forma'], p['pos'], p['rot'], p['esc'], p['mat'], p['param'])

def membros(c, pele, calca, sapato, sola='sola_escura', manga=None):
    for lado in 'ED':
        c.p('perna' + lado, 'Perna' + lado, 'Capsula', (0, -0.1269, 0), (0, 0, 0), (0.17, 0.1519, 0.17), calca)
        c.p('canela' + lado, 'Canela' + lado, 'Capsula', (0, -0.1081, 0), (0, 0, 0), (0.17, 0.1181, 0.17), calca)
        if sapato:
            c.p('canela' + lado, 'Sapato' + lado, 'CaixaRedonda', (0, -0.2012, 0.045), (0, 0, 0), (0.2, 0.13, 0.31), sapato, 0.35)
            c.p('canela' + lado, 'Sola' + lado, 'CaixaRedonda', (0, -0.2463, 0.045), (0, 0, 0), (0.206, 0.045, 0.316), sola, 0.3)
        m = manga or pele
        c.p('braco' + lado, 'Braco' + lado, 'Capsula', (0, -0.1013, 0), (0, 0, 0), (0.14, 0.1313, 0.14), m)
        c.p('antebraco' + lado, 'Antebraco' + lado, 'Capsula', (0, -0.0587, 0), (0, 0, 0), (0.14, 0.0687, 0.14), m)
        c.p('antebraco' + lado, 'Mao' + lado, 'Esfera', (0, -0.1475, 0.01), (0, 0, 0), (0.15, 0.15, 0.15), pele)

# ------------------------------------------------------------------ 26. Mentelisa (a Mona Lisa mentalista)
def mentelisa():
    c = Ch(25, 'C25_Mentelisa', 'Mentelisa'); esqueleto(c)
    P = 'ml_pele'
    membros(c, P, 'ml_vestido', 'ml_veu', manga='ml_manga')
    for lado in 'ED':
        c.p('braco' + lado, 'Fofo' + lado, 'Esfera', (0, -0.05, 0), (0, 0, 0), (0.2, 0.2, 0.2), 'ml_manga')
        c.p('antebraco' + lado, 'Prega' + lado, 'Cilindro', (0, -0.02, 0), (0, 0, 0), (0.16, 0.012, 0.16), 'ml_bordado')
    # vestido escuro com decote redondo bordado a ouro e saia comprida
    c.p('tronco', 'Vestido', 'CaixaRedonda', (0, 0.17, 0), (0, 0, 0), (0.46, 0.45, 0.3), 'ml_vestido', 0.45)
    c.p('tronco', 'Decote', 'Esfera', (0, 0.33, 0.1), (0, 0, 0), (0.3, 0.14, 0.12), P)
    for k in range(9):
        a = math.radians(-70 + k * 17.5)
        c.p('tronco', 'Bordado%d' % k, 'Esfera', (math.sin(a) * 0.16, 0.3 - math.cos(a) * 0.08, 0.152), (0, 0, 0), (0.035, 0.025, 0.015), 'ml_bordado')
    c.p('raiz', 'Saia', 'Cone', (0, 0.12, 0), (0, 0, 0), (0.6, 0.62, 0.5), 'ml_vestido')
    c.p('raiz', 'Cinta', 'CaixaRedonda', (0, 0.6, 0), (0, 0, 0), (0.44, 0.06, 0.31), 'ml_bordado', 0.5)
    c.p('tronco', 'Pescoco', 'Cilindro', (0, 0.38, 0), (0, 0, 0), (0.13, 0.05, 0.13), P)
    # moldura dourada às costas (é um quadro!)
    for nome, pos, esc in (('MolduraCima', (0, 0.62, -0.22), (0.9, 0.08, 0.06)), ('MolduraBaixo', (0, -0.32, -0.22), (0.9, 0.08, 0.06)),
                           ('MolduraE', (-0.41, 0.15, -0.22), (0.08, 1.02, 0.06)), ('MolduraD', (0.41, 0.15, -0.22), (0.08, 1.02, 0.06))):
        c.p('tronco', nome, 'CaixaRedonda', pos, (0, 0, 0), esc, 'ml_moldura', 0.4)
    c.p('tronco', 'Tela', 'CaixaRedonda', (0, 0.15, -0.24), (0, 0, 0), (0.78, 0.9, 0.02), 'ml_tela', 0.2)
    for x, y in ((-0.41, 0.62), (0.41, 0.62), (-0.41, -0.32), (0.41, -0.32)):
        c.p('tronco', 'Canto%d%d' % (int(x > 0), int(y > 0)), 'Esfera', (x, y, -0.2), (0, 0, 0), (0.12, 0.12, 0.08), 'ml_moldura_esc')
    # cabeça: sem sobrancelhas, olhar meio fechado de quem sabe tudo, sorriso enigmático
    K = 'cabeca'
    c.p(K, 'Cabeca', 'Esfera', (0, 0.33, 0), (0, 0, 0), (0.72, 0.7, 0.66), P)
    for s, lado in ((-1, 'E'), (1, 'D')):
        c.p(K, 'Olho' + lado, 'Esfera', (s * 0.12, 0.36, 0.3), (-4, 19.28 * s, 0), (0.1, 0.12, 0.06), 'olho')
        c.p(K, 'Brilho' + lado, 'Esfera', (s * 0.14 - 0.03, 0.375, 0.315), (0, 0, 0), (0.028, 0.028, 0.02), 'brilho')
        c.p(K, 'Palpebra' + lado, 'Esfera', (s * 0.12, 0.395, 0.298), (-8, 19.28 * s, 0), (0.118, 0.08, 0.07), P)
        c.p(K, 'Pestana' + lado, 'CaixaRedonda', (s * 0.12, 0.36, 0.322), (0, 19.28 * s, -6 * s), (0.11, 0.012, 0.02), 'ml_cabelo', 0.5)
    c.p(K, 'Sorriso', 'MeioDisco', (0.015, 0.24, 0.31), (10, 0, -6), (0.11, 0.035, 0.03), 'boca')
    c.p(K, 'Covinha', 'Esfera', (0.08, 0.255, 0.3), (0, 0, 0), (0.02, 0.02, 0.01), 'ml_vestido')
    c.p(K, 'Nariz', 'Esfera', (0, 0.3, 0.33), (0, 0, 0), (0.06, 0.08, 0.05), P)
    # cabelo comprido com risca ao meio, a cair pelos ombros, e o véu fino por cima
    c.p(K, 'Cabelo', 'Esfera', (0, 0.47, -0.05), (0, 0, 0), (0.76, 0.56, 0.7), 'ml_cabelo')
    c.p(K, 'Risca', 'CaixaRedonda', (0, 0.66, 0.12), (-30, 0, 0), (0.015, 0.02, 0.2), P, 0.4)
    for s, lado in ((-1, 'E'), (1, 'D')):
        c.p(K, 'Franja' + lado, 'Esfera', (s * 0.17, 0.55, 0.2), (0, 0, s * -35), (0.3, 0.14, 0.16), 'ml_cabelo')
        for k in range(4):
            c.p(K, 'Madeixa%d' % k + lado, 'Esfera', (s * (0.33 + 0.02 * (k % 2)), 0.33 - k * 0.14, 0.02 - k * 0.02), (0, 0, s * 6), (0.13, 0.2, 0.17), 'ml_cabelo')
    c.p(K, 'CabeloTras', 'CaixaRedonda', (0, 0.12, -0.2), (0, 0, 0), (0.56, 0.5, 0.14), 'ml_cabelo', 0.5)
    c.p(K, 'Veu', 'Esfera', (0, 0.5, -0.06), (0, 0, 0), (0.79, 0.58, 0.73), 'ml_veu')
    return c

# ------------------------------------------------------------------ 27. Dragão Azul (lendário)
def dragao():
    # v0.7.1: remodelado para ficar como a carta: cabeça grande e redonda, focinho largo com sorriso de dentes,
    # olhos grandes, chifres dourados curvos, barbatanas nas orelhas, crista branca, barriga às placas,
    # asas GRANDES de morcego, braços e pernas fortes com garras brancas e cauda com espinhos
    c = Ch(26, 'C26_Dragao', 'Dragão Azul'); esqueleto(c, abrir=18)
    A, B, M, C = 'dr_azul', 'dr_barriga', 'dr_membrana', 'dr_garra'
    for lado, s_ in (('E', -1), ('D', 1)):
        c.p('perna' + lado, 'Perna' + lado, 'Capsula', (0, -0.11, 0), (0, 0, 0), (0.25, 0.15, 0.25), A)
        c.p('canela' + lado, 'Canela' + lado, 'Capsula', (0, -0.09, 0), (0, 0, 0), (0.22, 0.12, 0.22), A)
        c.p('canela' + lado, 'Pe' + lado, 'CaixaRedonda', (0, -0.205, 0.06), (0, 0, 0), (0.26, 0.13, 0.34), A, 0.55)
        for k in range(3):
            c.p('canela' + lado, 'Unha%d' % k + lado, 'Cone', ((k - 1) * 0.07, -0.235, 0.22), (90, 0, 0), (0.055, 0.08, 0.05), C)
        c.p('braco' + lado, 'Braco' + lado, 'Capsula', (0, -0.1, 0), (0, 0, 0), (0.18, 0.13, 0.18), A)
        c.p('antebraco' + lado, 'Antebraco' + lado, 'Capsula', (0, -0.06, 0), (0, 0, 0), (0.17, 0.08, 0.17), A)
        c.p('antebraco' + lado, 'Mao' + lado, 'Esfera', (0, -0.155, 0.01), (0, 0, 0), (0.19, 0.18, 0.19), A)
        for k in range(3):
            c.p('antebraco' + lado, 'Garra%d' % k + lado, 'Cone', ((k - 1) * 0.05, -0.23, 0.07), (155, 0, (k - 1) * 18), (0.04, 0.08, 0.04), C)
    c.p('raiz', 'Anca', 'CaixaRedonda', (0, 0.55, 0), (0, 0, 0), (0.5, 0.26, 0.36), A, 0.5)
    c.p('tronco', 'Corpo', 'CaixaRedonda', (0, 0.16, 0), (0, 0, 0), (0.58, 0.54, 0.4), A, 0.55)
    c.p('tronco', 'Barriga', 'Esfera', (0, 0.12, 0.1), (0, 0, 0), (0.38, 0.56, 0.22), B)
    for k in range(5):                                   # placas da barriga (como na carta)
        w = 0.3 + 0.05 * math.sin(k / 4 * math.pi)
        c.p('tronco', 'Placa%d' % k, 'CaixaRedonda', (0, 0.33 - k * 0.1, 0.19 - abs(k - 2) * 0.012), (0, 0, 0), (w, 0.085, 0.07), B, 0.45)
        c.p('tronco', 'Junta%d' % k, 'CaixaRedonda', (0, 0.28 - k * 0.1, 0.2 - abs(k - 2) * 0.012), (0, 0, 0), (w * 0.92, 0.012, 0.06), 'dr_barriga_esc', 0.5)
    for k in range(6):                                   # espinhos brancos nas costas
        c.p('tronco', 'Espinho%d' % k, 'Cone', (0, 0.4 - k * 0.1, -0.2 - k * 0.006), (-55, 0, 0), (0.09, 0.15, 0.09), B)
    # ASAS grandes (osso + 3 dedos + membrana mais escura)
    for lado, s_ in (('E', -1), ('D', 1)):
        c.p('tronco', 'AsaBase' + lado, 'Esfera', (s_ * 0.2, 0.36, -0.2), (0, 0, 0), (0.12, 0.12, 0.12), A)
        c.p('tronco', 'AsaOsso' + lado, 'Capsula', (s_ * 0.36, 0.5, -0.24), (0, s_ * -15, s_ * -62), (0.06, 0.2, 0.06), A)
        c.p('tronco', 'AsaPulso' + lado, 'Esfera', (s_ * 0.53, 0.6, -0.28), (0, 0, 0), (0.08, 0.08, 0.08), A)
        c.p('tronco', 'AsaGarra' + lado, 'Cone', (s_ * 0.55, 0.67, -0.28), (0, 0, s_ * -20), (0.045, 0.09, 0.045), C)
        for k, (ang, comp) in enumerate(((-100, 0.36), (-130, 0.42), (-158, 0.36))):
            # dedos da asa a sair do pulso para fora e para baixo
            r = math.radians(ang)
            cx, cy = s_ * (0.53 + math.sin(-r) * comp * 0.5 * 1.0), 0.6 + math.cos(r) * comp * 0.5
            c.p('tronco', 'AsaDedo%d' % k + lado, 'Capsula', (cx, cy, -0.29 - k * 0.01), (0, s_ * -12, s_ * (180 + ang)), (0.035, comp * 0.5, 0.035), A)
        for k, (x, y, sx, sy, rz) in enumerate(((0.48, 0.42, 0.34, 0.42, -18), (0.66, 0.4, 0.3, 0.44, -45), (0.76, 0.5, 0.2, 0.3, -70))):
            c.p('tronco', 'AsaPele%d' % k + lado, 'Esfera', (s_ * x, y, -0.3 - k * 0.012), (0, s_ * -12, s_ * rz), (sx, sy, 0.025), M)
    # cauda grossa com espinhos e ponta em seta
    for k in range(8):
        t = k / 7.0
        y = 0.48 - t * 0.32 + 0.16 * t * t
        c.p('raiz', 'Cauda%d' % k, 'Esfera', (0.07 * math.sin(t * 3), y, -0.24 - t * 0.56), (0, 0, 0), (0.24 - t * 0.15, 0.22 - t * 0.14, 0.24 - t * 0.14), A)
        if k % 2 == 1: c.p('raiz', 'CaudaEsp%d' % k, 'Cone', (0.07 * math.sin(t * 3), y + 0.1 - t * 0.06, -0.24 - t * 0.56), (-50, 0, 0), (0.06, 0.1, 0.06), B)
    c.p('raiz', 'CaudaPonta', 'Cone', (0.07 * math.sin(3), 0.33, -0.84), (-95, 0, 0), (0.16, 0.18, 0.05), B)
    c.p('tronco', 'Pescoco', 'Cilindro', (0, 0.38, 0), (0, 0, 0), (0.2, 0.05, 0.2), A)
    # CABEÇA
    K = 'cabeca'
    c.p(K, 'Cabeca', 'Esfera', (0, 0.35, 0), (0, 0, 0), (0.78, 0.68, 0.7), A)
    for s, lado in ((-1, 'E'), (1, 'D')):
        c.p(K, 'Bochecha' + lado, 'Esfera', (s * 0.21, 0.24, 0.13), (0, 0, 0), (0.3, 0.26, 0.3), A)
    c.p(K, 'Focinho', 'Esfera', (0, 0.22, 0.27), (0, 0, 0), (0.58, 0.3, 0.38), A)
    c.p(K, 'Queixo', 'Esfera', (0, 0.13, 0.25), (0, 0, 0), (0.46, 0.17, 0.32), B)
    c.p(K, 'Boca', 'MeioDisco', (0, 0.17, 0.425), (16, 0, 0), (0.36, 0.11, 0.05), 'boca')
    c.p(K, 'Dentes', 'CaixaRedonda', (0, 0.192, 0.432), (16, 0, 0), (0.32, 0.045, 0.04), C, 0.5)
    for s, lado in ((-1, 'E'), (1, 'D')):
        c.p(K, 'Presa' + lado, 'Cone', (s * 0.1, 0.16, 0.43), (180, 0, 0), (0.04, 0.06, 0.04), C)
        c.p(K, 'Narina' + lado, 'Esfera', (s * 0.085, 0.3, 0.435), (0, 0, 0), (0.06, 0.04, 0.03), 'dr_narina')
        c.p(K, 'Olho' + lado, 'Esfera', (s * 0.15, 0.45, 0.27), (-4, s * 20, 0), (0.17, 0.2, 0.09), 'dr_olho')
        c.p(K, 'Iris' + lado, 'Esfera', (s * 0.145, 0.45, 0.305), (-4, s * 20, 0), (0.1, 0.13, 0.04), 'dr_iris')
        c.p(K, 'Pupila' + lado, 'Esfera', (s * 0.143, 0.45, 0.322), (-4, s * 20, 0), (0.05, 0.08, 0.02), 'olho')
        c.p(K, 'Brilho' + lado, 'Esfera', (s * 0.15 - 0.02, 0.49, 0.33), (0, 0, 0), (0.03, 0.03, 0.015), 'brilho')
        c.p(K, 'Sobrolho' + lado, 'CaixaRedonda', (s * 0.15, 0.57, 0.26), (-10, s * 20, s * 10), (0.2, 0.05, 0.07), 'dr_azul_esc', 0.5)
        # chifres dourados curvos (base + ponta)
        c.p(K, 'Chifre' + lado, 'Cone', (s * 0.2, 0.63, -0.03), (-20, 0, s * -18), (0.13, 0.2, 0.13), 'dr_chifre')
        c.p(K, 'ChifrePonta' + lado, 'Cone', (s * 0.25, 0.8, -0.1), (-50, 0, s * -10), (0.075, 0.17, 0.075), 'dr_chifre')
        # barbatanas das orelhas
        c.p(K, 'Orelha' + lado, 'Cone', (s * 0.37, 0.46, -0.03), (0, s * -20, s * -75), (0.15, 0.24, 0.05), M)
        c.p(K, 'Orelha2' + lado, 'Cone', (s * 0.35, 0.36, -0.06), (0, s * -20, s * -100), (0.1, 0.17, 0.04), M)
    for k in range(5):
        c.p(K, 'Crista%d' % k, 'Cone', (0, 0.7 - k * 0.04, 0.04 - k * 0.1), (-25 - k * 16, 0, 0), (0.08, 0.17 - k * 0.012, 0.08), B)
    c.efeito = 'AuraAzul'
    return c

# ------------------------------------------------------------------ 28. Gavião (preto e branco)
def gaviao():
    # v0.9q REMODELADO DE RAIZ ("ainda fazem bullying com o coitado do gavião"): gavião-piloto a sério —
    # cabeça branca com a coroa de penas castanhas penteada para trás em pontas, sobrolho de rapina, olhos dourados,
    # bico amarelo adunco com ponta escura, óculos de aviador em cima da testa, blusão de aviador castanho com gola
    # de pelo, cachecol vermelho a voar, peito branco às riscas, asas grandes castanhas com pontas brancas,
    # cauda em leque às riscas, calças de penas e garras amarelas.
    c = Ch(27, 'C27_Gaviao', 'Gavião'); esqueleto(c, abrir=16)
    CA, CE, BR, CR, AM = 'gv_castanho', 'gv_castanho_esc', 'gv_branco', 'gv_creme', 'gv_garra'
    for lado, s_ in (('E', -1), ('D', 1)):
        # calças de penas (às camadas) e patas amarelas com garras
        c.p('perna' + lado, 'Calca' + lado, 'Capsula', (0, -0.09, 0), (0, 0, 0), (0.22, 0.13, 0.22), CA)
        for k in range(3):
            c.p('perna' + lado, 'PenaCalca%d' % k + lado, 'Cone', (s_ * 0.03 + (k - 1) * 0.06, -0.2, 0.02), (180, 0, (k - 1) * 10), (0.1, 0.1, 0.08), CE)
        c.p('canela' + lado, 'Canela' + lado, 'Capsula', (0, -0.1, 0), (0, 0, 0), (0.1, 0.12, 0.1), AM)
        for k in range(4):
            c.p('canela' + lado, 'Escama%d' % k + lado, 'Cilindro', (0, -0.04 - k * 0.045, 0), (0, 0, 0), (0.115, 0.006, 0.115), 'gv_garra_esc')
        c.p('canela' + lado, 'Pe' + lado, 'Esfera', (0, -0.22, 0.03), (0, 0, 0), (0.15, 0.08, 0.16), AM)
        for k in range(3):
            c.p('canela' + lado, 'Dedo%d' % k + lado, 'Capsula', ((k - 1) * 0.07, -0.235, 0.11), (82, (k - 1) * 22, 0), (0.06, 0.09, 0.06), AM)
            c.p('canela' + lado, 'Unha%d' % k + lado, 'Cone', ((k - 1) * 0.095, -0.25, 0.22), (105, 0, 0), (0.04, 0.07, 0.04), 'gv_unha')
        c.p('canela' + lado, 'DedoTras' + lado, 'Capsula', (0, -0.235, -0.07), (-80, 0, 0), (0.055, 0.08, 0.055), AM)
        # braços = mangas do blusão + ASAS: 3 camadas de penas (castanho escuro, castanho, pontas brancas)
        c.p('braco' + lado, 'Braco' + lado, 'Capsula', (0, -0.1, 0), (0, 0, 0), (0.18, 0.14, 0.18), CA)
        c.p('braco' + lado, 'Ombro' + lado, 'Esfera', (s_ * 0.02, -0.02, 0), (0, 0, 0), (0.22, 0.2, 0.22), CA)
        c.p('antebraco' + lado, 'Antebraco' + lado, 'Capsula', (0, -0.06, 0), (0, 0, 0), (0.16, 0.08, 0.16), CA)
        c.p('antebraco' + lado, 'Punho' + lado, 'Cilindro', (0, -0.12, 0), (0, 0, 0), (0.17, 0.025, 0.17), 'gv_pelo')
        for k in range(5):
            c.p('braco' + lado, 'PenaAlta%d' % k + lado, 'CaixaRedonda', (s_ * 0.09, -0.1 - k * 0.02, -0.07 + k * 0.012), (0, 0, s_ * (10 + k * 5)), (0.07, 0.3 + k * 0.03, 0.022), CE, 0.5)
        for k in range(6):
            c.p('antebraco' + lado, 'Pena%d' % k + lado, 'CaixaRedonda', (s_ * 0.07, -0.21 - k * 0.012, -0.08 + k * 0.032), (0, 0, s_ * (6 + k * 5)), (0.075, 0.4, 0.022), CA, 0.5)
            c.p('antebraco' + lado, 'PenaPonta%d' % k + lado, 'CaixaRedonda', (s_ * (0.08 + k * 0.005), -0.39 - k * 0.012, -0.08 + k * 0.032), (0, 0, s_ * (6 + k * 5)), (0.072, 0.09, 0.024), BR, 0.5)
        c.p('antebraco' + lado, 'Mao' + lado, 'Esfera', (0, -0.17, 0.04), (0, 0, 0), (0.14, 0.15, 0.14), 'gv_luva')
        for k in range(3):
            c.p('antebraco' + lado, 'Dedo%d' % k + lado, 'Esfera', ((k - 1) * 0.04, -0.25, 0.06), (0, 0, (k - 1) * 12), (0.045, 0.09, 0.045), 'gv_luva')
    c.p('raiz', 'Anca', 'CaixaRedonda', (0, 0.55, 0), (0, 0, 0), (0.44, 0.24, 0.32), CA, 0.45)
    # blusão de aviador castanho, aberto: peito branco às riscas castanhas, fecho, bolsos, gola de pelo
    c.p('tronco', 'Corpo', 'CaixaRedonda', (0, 0.17, 0), (0, 0, 0), (0.52, 0.52, 0.36), 'gv_blusao', 0.5)
    c.p('tronco', 'Peito', 'CaixaRedonda', (0, 0.15, 0.13), (0, 0, 0), (0.27, 0.46, 0.14), BR, 0.45)
    for k in range(4):
        c.p('tronco', 'Risca%d' % k, 'CaixaRedonda', (0, 0.28 - k * 0.1, 0.205), (0, 0, 0), (0.16 - k * 0.015, 0.025, 0.012), CA, 0.5)
    for s, lado in ((-1, 'E'), (1, 'D')):
        c.p('tronco', 'Lapela' + lado, 'CaixaRedonda', (s * 0.155, 0.17, 0.17), (0, s * -12, s * 4), (0.08, 0.44, 0.035), 'gv_blusao_esc', 0.5)
        c.p('tronco', 'Fecho' + lado, 'CaixaRedonda', (s * 0.125, 0.15, 0.19), (0, 0, 0), (0.012, 0.4, 0.012), 'gv_metal', 0.5)
        c.p('tronco', 'Bolso' + lado, 'CaixaRedonda', (s * 0.19, 0.0, 0.18), (0, 0, 0), (0.11, 0.09, 0.02), 'gv_blusao_esc', 0.4)
        c.p('tronco', 'Emblema' + lado, 'Cilindro', (s * 0.2, 0.27, 0.18), (90, 0, 0), (0.07, 0.006, 0.07), 'gv_ouro' if s > 0 else 'gv_cachecol')
    c.p('tronco', 'Bainha', 'CaixaRedonda', (0, -0.08, 0), (0, 0, 0), (0.54, 0.06, 0.38), 'gv_blusao_esc', 0.5)
    for k in range(11):   # gola de pelo de carneiro
        a = math.radians(-140 + k * 28)
        c.p('tronco', 'Gola%d' % k, 'Esfera', (math.sin(a) * 0.19, 0.41, math.cos(a) * 0.13), (0, 0, 0), (0.15, 0.12, 0.13), 'gv_pelo')
    # cachecol vermelho de piloto: à volta do pescoço e duas pontas a voar para trás
    c.p('tronco', 'Cachecol', 'Cilindro', (0, 0.44, 0), (0, 0, 0), (0.26, 0.04, 0.24), 'gv_cachecol')
    c.p('tronco', 'CachecolPonta1', 'CaixaRedonda', (0.08, 0.36, -0.2), (-60, 15, 10), (0.09, 0.32, 0.02), 'gv_cachecol', 0.5)
    c.p('tronco', 'CachecolPonta2', 'CaixaRedonda', (0.16, 0.3, -0.26), (-70, 30, 20), (0.08, 0.26, 0.02), 'gv_cachecol', 0.5)
    # cauda em leque às riscas
    for k in range(7):
        a = (k - 3) * 13
        x = math.sin(math.radians(a)) * 0.14
        c.p('raiz', 'Cauda%d' % k, 'CaixaRedonda', (x, 0.46, -0.3), (-62, a, 0), (0.1, 0.4, 0.03), CA, 0.5)
        c.p('raiz', 'CaudaRisca%d' % k, 'CaixaRedonda', (x * 1.25, 0.32, -0.38), (-62, a, 0), (0.104, 0.05, 0.034), CE, 0.5)
        c.p('raiz', 'CaudaPonta%d' % k, 'CaixaRedonda', (x * 1.55, 0.24, -0.44), (-62, a, 0), (0.104, 0.07, 0.034), BR, 0.5)
    c.p('tronco', 'Pescoco', 'Cilindro', (0, 0.38, 0), (0, 0, 0), (0.18, 0.05, 0.18), BR)
    K = 'cabeca'
    # cabeça branca, bochechas de penas e a coroa castanha penteada para trás em pontas
    c.p(K, 'Cabeca', 'Esfera', (0, 0.34, 0.01), (0, 0, 0), (0.66, 0.62, 0.64), BR)
    c.p(K, 'Coroa', 'Esfera', (0, 0.44, -0.06), (0, 0, 0), (0.7, 0.52, 0.66), CA)
    c.p(K, 'Nuca', 'Esfera', (0, 0.3, -0.16), (0, 0, 0), (0.62, 0.5, 0.42), CA)
    for k in range(5):
        x = (k - 2) * 0.11
        c.p(K, 'PenaCoroa%d' % k, 'Cone', (x, 0.56 - abs(k - 2) * 0.03, -0.24), (-115, (k - 2) * 12, 0), (0.12, 0.3 - abs(k - 2) * 0.04, 0.06), CE if k % 2 else CA)
    for s, lado in ((-1, 'E'), (1, 'D')):
        c.p(K, 'Faixa' + lado, 'CaixaRedonda', (s * 0.27, 0.36, 0.1), (0, s * 30, s * 12), (0.08, 0.06, 0.24), CE, 0.6)   # risca escura atrás do olho
        c.p(K, 'Bochecha' + lado, 'Esfera', (s * 0.22, 0.24, 0.12), (0, 0, s * 18), (0.22, 0.2, 0.22), CR)
        c.p(K, 'BochechaPena' + lado, 'Cone', (s * 0.3, 0.18, 0.08), (0, 0, s * 125), (0.1, 0.13, 0.08), CR)
    # olhos dourados com sobrolho de rapina
    for s, lado in ((-1, 'E'), (1, 'D')):
        c.p(K, 'Olho' + lado, 'Esfera', (s * 0.13, 0.4, 0.27), (0, s * 22, 0), (0.14, 0.13, 0.06), 'gv_iris')
        c.p(K, 'Pupila' + lado, 'Esfera', (s * 0.127, 0.4, 0.298), (0, s * 22, 0), (0.06, 0.08, 0.02), 'olho')
        c.p(K, 'Brilho' + lado, 'Esfera', (s * 0.14 - 0.02, 0.43, 0.31), (0, 0, 0), (0.028, 0.028, 0.015), 'brilho')
        c.p(K, 'Sobrolho' + lado, 'CaixaRedonda', (s * 0.13, 0.475, 0.285), (-12, s * 22, s * -22), (0.21, 0.06, 0.08), CE, 0.5)
    # bico amarelo grande e adunco, com a ponta escura
    c.p(K, 'Cera', 'CaixaRedonda', (0, 0.34, 0.31), (0, 0, 0), (0.17, 0.07, 0.08), 'gv_bico_esc', 0.5)
    c.p(K, 'Bico', 'Esfera', (0, 0.29, 0.36), (0, 0, 0), (0.19, 0.16, 0.24), 'gv_bico')
    c.p(K, 'BicoTopo', 'Capsula', (0, 0.32, 0.4), (78, 0, 0), (0.1, 0.08, 0.1), 'gv_bico')
    c.p(K, 'BicoGancho', 'Cone', (0, 0.25, 0.49), (155, 0, 0), (0.08, 0.13, 0.08), 'gv_bico_ponta')
    c.p(K, 'BicoBaixo', 'Esfera', (0, 0.22, 0.33), (0, 0, 0), (0.12, 0.06, 0.13), 'gv_bico_esc')
    for s, lado in ((-1, 'E'), (1, 'D')):
        c.p(K, 'Narina' + lado, 'Esfera', (s * 0.035, 0.34, 0.355), (0, 0, 0), (0.02, 0.012, 0.02), 'gv_bico_ponta')
    # óculos de aviador em cima da testa (aro dourado, lentes âmbar) e a fita
    c.p(K, 'OculosFita', 'Cilindro', (0, 0.56, -0.04), (8, 0, 0), (0.71, 0.03, 0.68), 'gv_blusao_esc')
    for s, lado in ((-1, 'E'), (1, 'D')):
        c.p(K, 'OculosAro' + lado, 'Cilindro', (s * 0.11, 0.6, 0.25), (62, s * 14, 0), (0.17, 0.035, 0.17), 'gv_ouro')
        c.p(K, 'OculosLente' + lado, 'Cilindro', (s * 0.11, 0.605, 0.262), (62, s * 14, 0), (0.13, 0.04, 0.13), 'gv_lente')
    c.p(K, 'OculosPonte', 'CaixaRedonda', (0, 0.6, 0.27), (62, 0, 0), (0.06, 0.03, 0.025), 'gv_ouro', 0.5)
    return c

# ------------------------------------------------------------------ 29. Coxinha (meme, como a Francesinha)
def coxinha():
    c = Ch(28, 'C28_Coxinha', 'Coxinha')
    c.g('tronco', 'raiz', 'Tronco', (0, 0.5, 0))
    c.g('pernaE', 'raiz', 'PernaE', (-0.14, 0.42, 0)); c.g('canelaE', 'pernaE', 'CanelaE', (0, -0.2, 0))
    c.g('pernaD', 'raiz', 'PernaD', (0.14, 0.42, 0)); c.g('canelaD', 'pernaD', 'CanelaD', (0, -0.2, 0))
    c.g('bracoE', 'tronco', 'BracoE', (-0.36, 0.22, 0), (0, 0, -14)); c.g('antebracoE', 'bracoE', 'AntebracoE', (0, -0.22, 0))
    c.g('bracoD', 'tronco', 'BracoD', (0.36, 0.22, 0), (0, 0, 14)); c.g('antebracoD', 'bracoD', 'AntebracoD', (0, -0.22, 0))
    c.g('cabeca', 'tronco', 'Cabeca', (0, 0.42, 0))
    for lado in 'ED':
        c.p('perna' + lado, 'Perna' + lado, 'Capsula', (0, -0.09, 0), (0, 0, 0), (0.12, 0.12, 0.12), 'cx_perna')
        c.p('canela' + lado, 'Canela' + lado, 'Capsula', (0, -0.08, 0), (0, 0, 0), (0.12, 0.1, 0.12), 'cx_perna')
        c.p('canela' + lado, 'Sapato' + lado, 'CaixaRedonda', (0, -0.19, 0.045), (0, 0, 0), (0.2, 0.12, 0.3), 'cx_tenis', 0.4)
        c.p('canela' + lado, 'Sola' + lado, 'CaixaRedonda', (0, -0.235, 0.045), (0, 0, 0), (0.206, 0.04, 0.306), 'branco', 0.3)
        c.p('braco' + lado, 'Braco' + lado, 'Capsula', (0, -0.09, 0), (0, 0, 0), (0.1, 0.12, 0.1), 'cx_perna')
        c.p('antebraco' + lado, 'Antebraco' + lado, 'Capsula', (0, -0.06, 0), (0, 0, 0), (0.1, 0.07, 0.1), 'cx_perna')
        c.p('antebraco' + lado, 'Luva' + lado, 'Esfera', (0, -0.14, 0.01), (0, 0, 0), (0.15, 0.15, 0.15), 'branco')
    # corpo em gota: base redonda, guardanapo de papel à volta, panado com migalhas
    c.p('tronco', 'Base', 'Esfera', (0, 0.06, 0), (0, 0, 0), (0.72, 0.62, 0.66), 'cx_massa')
    c.p('tronco', 'Guardanapo', 'Cone', (0, -0.27, 0), (0, 0, 0), (0.78, 0.22, 0.72), 'cx_guardanapo')
    for k in range(10):
        a = k * 36
        c.p('tronco', 'Dobra%d' % k, 'CaixaRedonda', (math.sin(math.radians(a)) * 0.36, -0.2, math.cos(math.radians(a)) * 0.33), (0, a, 10), (0.03, 0.14, 0.06), 'cx_guardanapo', 0.4)
    rng = [(0.18, 0.24, 0.27), (-0.22, 0.12, 0.27), (0.27, -0.02, 0.22), (-0.08, 0.3, 0.28), (0.05, -0.12, 0.31), (-0.3, -0.05, 0.18),
           (0.3, 0.2, 0.12), (-0.25, 0.28, 0.1), (0.0, 0.05, -0.33), (0.2, 0.1, -0.28), (-0.2, 0.0, -0.28)]
    for k, (x, y, z) in enumerate(rng):
        c.p('tronco', 'Migalha%d' % k, 'Esfera', (x, y, z), (0, 0, 0), (0.05, 0.035, 0.04), 'cx_massa_esc')
    # cara na barriga
    for s, lado in ((-1, 'E'), (1, 'D')):
        c.p('tronco', 'Olho' + lado, 'Esfera', (s * 0.12, 0.13, 0.31), (0, s * 15, 0), (0.11, 0.15, 0.05), 'olho')
        c.p('tronco', 'Brilho' + lado, 'Esfera', (s * 0.12 - 0.02, 0.165, 0.333), (0, 0, 0), (0.035, 0.035, 0.02), 'brilho')
        c.p('tronco', 'Bochecha' + lado, 'Esfera', (s * 0.2, 0.02, 0.28), (0, 0, 0), (0.08, 0.045, 0.03), 'cx_bochecha')
        c.p('tronco', 'Sobrancelha' + lado, 'CaixaRedonda', (s * 0.12, 0.25, 0.3), (-10, s * 15, s * -8), (0.11, 0.025, 0.03), 'cx_massa_esc', 0.5)
    c.p('tronco', 'Boca', 'MeioDisco', (0, 0.0, 0.322), (10, 0, 0), (0.15, 0.1, 0.04), 'boca')
    c.p('tronco', 'Dentes', 'CaixaRedonda', (0, -0.005, 0.338), (10, 0, 0), (0.12, 0.022, 0.02), 'dente', 0.5)
    # bico da coxinha (a cabeça), com uma dentada a mostrar o frango e o catupiry a escorrer
    K = 'cabeca'
    c.p(K, 'Bico', 'Cone', (0, -0.18, 0), (0, 0, 0), (0.6, 0.62, 0.56), 'cx_massa')
    c.p(K, 'Dentada', 'Esfera', (0.06, 0.2, 0.08), (0, 0, 20), (0.2, 0.12, 0.18), 'cx_frango')
    for k in range(6):
        c.p(K, 'Fio%d' % k, 'Capsula', (0.02 + (k % 3) * 0.04, 0.22, 0.04 + (k // 3) * 0.05), (60, k * 30, 0), (0.025, 0.05, 0.025), 'cx_pao')
    c.p(K, 'Catupiry', 'Esfera', (0.08, 0.25, 0.12), (0, 0, 0), (0.12, 0.07, 0.12), 'cx_catupiry')
    for k, (x, z, l) in enumerate(((0.15, 0.16, 0.12), (0.02, 0.18, 0.08), (0.12, 0.05, 0.1))):
        c.p(K, 'Escorre%d' % k, 'Capsula', (x, 0.17, z), (0, 0, 0), (0.04, l, 0.04), 'cx_catupiry')
    c.p(K, 'Ponta', 'Esfera', (-0.02, 0.38, -0.02), (0, 0, 0), (0.08, 0.06, 0.08), 'cx_massa')
    return c

# ------------------------------------------------------------------ 30. Paula (o Paulo versão feminina)
def paula():
    c = Ch(29, 'C29_Paula', 'Paula'); esqueleto(c)
    # o corpo e a t-shirt do Paulo, a cabeça sem o cabelo nem as sobrancelhas grossas
    copia_de(c, 0, excluir=lambda n: n.startswith('Cabelo') or n.startswith('Onda') or n.startswith('Sobrancelha') or n.startswith('Sorriso') or n.startswith('Dentes')
             or n.startswith('Perna') or n == 'Anca')
    for lado in 'ED':
        c.p('perna' + lado, 'Perna' + lado, 'Capsula', (0, -0.1269, 0), (0, 0, 0), (0.15, 0.1519, 0.15), 'paulo_pele')
        c.p('canela' + lado, 'Canela' + lado, 'Capsula', (0, -0.1081, 0), (0, 0, 0), (0.15, 0.1181, 0.15), 'paulo_pele')
        # v0.9q: a saia continua por cima das coxas (presa às pernas): sentada no kart, as coxas já não saem da saia
        c.p('perna' + lado, 'SaiaCoxa' + lado, 'Capsula', (0, -0.085, 0.005), (0, 0, 0), (0.175, 0.115, 0.175), 'calca_ganga')
        c.p('perna' + lado, 'SaiaBainha' + lado, 'Cilindro', (0, -0.19, 0.005), (0, 0, 0), (0.19, 0.018, 0.19), 'calca_ganga')
    # saia de ganga
    c.p('raiz', 'Saia', 'Cone', (0, 0.36, 0), (0, 0, 0), (0.64, 0.37, 0.52), 'calca_ganga')   # v0.7.1: mais larga e comprida (as pernas e a mão saíam da saia)
    c.p('raiz', 'Cos', 'CaixaRedonda', (0, 0.6, 0), (0, 0, 0), (0.44, 0.08, 0.31), 'calca_ganga', 0.5)
    K = 'cabeca'
    for s, lado in ((-1, 'E'), (1, 'D')):
        c.p(K, 'Sobrancelha' + lado, 'CaixaRedonda', (s * 0.125, 0.48, 0.2873), (-18, 21.3 * s, -14 * s), (0.12, 0.018, 0.03), 'pa_cabelo', 0.5)
        for k in range(3):
            c.p(K, 'Pestana%d' % k + lado, 'CaixaRedonda', (s * (0.08 + k * 0.04), 0.44 + (0.01 if k == 1 else 0), 0.31), (0, 19 * s, s * (-30 + k * 30)), (0.012, 0.05, 0.012), 'pa_cabelo', 0.5)
        c.p(K, 'Bochecha' + lado, 'Esfera', (s * 0.2, 0.27, 0.27), (0, 0, 0), (0.08, 0.045, 0.03), 'pa_bochecha')
        c.p(K, 'Brinco' + lado, 'Cilindro', (s * 0.36, 0.22, 0.0), (0, 0, 90), (0.1, 0.008, 0.1), 'pa_brinco')
    c.p(K, 'Sorriso', 'MeioDisco', (0, 0.235, 0.3025), (14, 0, 0), (0.17, 0.11, 0.07), 'pa_batom')
    c.p(K, 'Dentes', 'CaixaRedonda', (0, 0.223, 0.3167), (14, 0, 0), (0.14, 0.03, 0.04), 'dente', 0.5)
    # cabelo comprido e cacheado, com volume
    c.p(K, 'Cabelo', 'Esfera', (0, 0.46, -0.07), (0, 0, 0), (0.82, 0.68, 0.74), 'pa_cabelo')
    for k in range(7):
        x = -0.27 + k * 0.09
        c.p(K, 'CachoFrente%d' % k, 'Esfera', (x, 0.6 + 0.05 * math.cos(x * 6), 0.2 - abs(x) * 0.3), (0, 0, 0), (0.13, 0.11, 0.13), 'pa_cabelo')
    for s, lado in ((-1, 'E'), (1, 'D')):
        for k in range(5):
            c.p(K, 'Cacho%d' % k + lado, 'Esfera', (s * (0.34 + 0.03 * (k % 2)), 0.42 - k * 0.12, -0.04 - k * 0.03), (0, 0, 0), (0.16, 0.15, 0.16), 'pa_cabelo')
    for k in range(6):
        c.p(K, 'CachoTras%d' % k, 'Esfera', ((k % 3 - 1) * 0.16, 0.25 - (k // 3) * 0.15, -0.28), (0, 0, 0), (0.18, 0.17, 0.16), 'pa_cabelo')
    return c

def lote3():
    return [mentelisa(), dragao(), gaviao(), coxinha(), paula()]

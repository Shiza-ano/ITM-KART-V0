# Personagens novas (16. MJC e 17. Francesinha) -> Assets/ITM_Personagens/Scripts/ITMElencoExtra.cs + ITMMateriaisExtra.cs
# Usa o mesmo esqueleto do Paulo (tronco, braços+antebraços, pernas+canelas, cabeça) para os 15 emotes funcionarem bem.
import os
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SC = os.path.join(RAIZ, 'Ferramentas/personagens_base')   # v0.9o: as personagens antigas já não estão no jogo

MATS = {
    # DT
    'dt_pele': ('#f2c7ad', 0.45, 0), 'dt_cabelo': ('#b8321c', 0.45, 0), 'dt_cabelo_luz': ('#d6472a', 0.5, 0),
    'dt_camisola': ('#25305e', 0.25, 0), 'dt_camisola_escura': ('#1a2248', 0.25, 0), 'dt_calca': ('#2f3542', 0.25, 0),
    'dt_oculos': ('#1f1a1a', 0.7, 0.2), 'dt_lente': ('#cfe3f2', 0.95, 0.3), 'dt_labios': ('#c2615f', 0.5, 0),
    'dt_sapato': ('#2a2a30', 0.4, 0), 'dt_estampa': ('#ffffff', 0.3, 0, 'dt_itm'), 'dt_cordao': ('#e9ecf2', 0.3, 0),
    # Francesinha
    'fr_pao': ('#d9944a', 0.3, 0), 'fr_pao_claro': ('#f0c27a', 0.25, 0), 'fr_fiambre': ('#f09aa2', 0.45, 0),
    'fr_bife': ('#6e3b22', 0.35, 0), 'fr_linguica': ('#a32b22', 0.55, 0), 'fr_linguica_gordura': ('#f2c9b8', 0.4, 0),
    'fr_queijo': ('#ffcc33', 0.65, 0), 'fr_molho': ('#cf3f17', 0.8, 0), 'fr_molho_escuro': ('#a92e0e', 0.8, 0),
    'fr_clara': ('#fbf6ea', 0.7, 0), 'fr_gema': ('#ffad14', 0.92, 0), 'fr_luva': ('#fbfbf7', 0.35, 0),
    'fr_tenis': ('#e63946', 0.45, 0), 'fr_perna': ('#e8b169', 0.3, 0), 'fr_sobrancelha': ('#7a3f18', 0.4, 0),
}

def f(v):
    s = ('%.4f' % v).rstrip('0').rstrip('.')
    if s in ('-0', ''): s = '0'
    return s + 'f'

class Ch:
    def __init__(s, idx, fn, nome):
        s.idx, s.fn, s.nome = idx, fn, nome
        s.lines = ['            var raiz = ITMKit.Raiz("%s");' % nome]
        s.n = 0; s.vars = {'raiz': 'raiz'}
    def g(s, key, pai, nome, pos, rot=(0, 0, 0)):
        v = 'g%d' % s.n; s.n += 1; s.vars[key] = v
        s.lines.append('            var %s = ITMKit.Grupo(%s, "%s", %s);' % (v, s.vars[pai], nome, ', '.join(f(x) for x in tuple(pos) + tuple(rot))))
    def p(s, pai, nome, forma, pos, rot, esc, mat, param=0.0):
        s.lines.append('            ITMKit.Parte(%s, "%s", Forma.%s, %s, "%s", %s);' % (s.vars[pai], nome, forma, ', '.join(f(x) for x in tuple(pos) + tuple(rot) + tuple(esc)), mat, f(param)))
    def sim(s, pai_e, pai_d, nome, forma, pos, rot, esc, mat, param=0.0):
        # par simétrico: pos.x e rot y/z espelhados
        x, y, z = pos; rx, ry, rz = rot
        s.p(pai_e, nome + 'E', forma, (x, y, z), (rx, ry, rz), esc, mat, param)
        s.p(pai_d, nome + 'D', forma, (-x, y, z), (rx, -ry, -rz), esc, mat, param)
    def fim(s):
        V = s.vars
        s.lines.append('            ITMKit.Rig(raiz, %s, %s, %s, %s, %s, null, -82f, -58f, false);' % (V['pernaE'], V['pernaD'], V['bracoE'], V['bracoD'], V['cabeca']))
        s.lines.append('            ITMKit.Articulacoes(raiz, %s, %s, %s, %s, %s);' % (V['antebracoE'], V['antebracoD'], V['canelaE'], V['canelaD'], V['tronco']))
        if getattr(s, 'efeito', None):
            s.lines.append('            raiz.gameObject.AddComponent<ITMEfeitos>().tipo = ITMEfeitos.Tipo.%s;' % s.efeito)
        s.lines.append('            return raiz.gameObject;')
        return '        // %d. %s\n        static GameObject %s()\n        {\n%s\n        }\n' % (s.idx + 1, s.nome, s.fn, '\n'.join(s.lines))

def esqueleto(c, anca=0.56, tronco=0.62, ombro=(0.265, 0.33), canela=-0.2687, antebraco=-0.2225, cabeca=0.4, abrir=12):
    c.g('tronco', 'raiz', 'Tronco', (0, tronco, 0))
    c.g('pernaE', 'raiz', 'PernaE', (-0.115, anca, 0)); c.g('canelaE', 'pernaE', 'CanelaE', (0, canela, 0))
    c.g('pernaD', 'raiz', 'PernaD', (0.115, anca, 0)); c.g('canelaD', 'pernaD', 'CanelaD', (0, canela, 0))
    c.g('bracoE', 'tronco', 'BracoE', (-ombro[0], ombro[1], 0), (0, 0, -abrir)); c.g('antebracoE', 'bracoE', 'AntebracoE', (0, antebraco, 0))
    c.g('bracoD', 'tronco', 'BracoD', (ombro[0], ombro[1], 0), (0, 0, abrir)); c.g('antebracoD', 'bracoD', 'AntebracoD', (0, antebraco, 0))
    c.g('cabeca', 'tronco', 'Cabeca', (0, cabeca, 0))

def olhos(c, y, z, dx=0.125, mat_sob='paulo_cabelo', sob_y=0.475, sob_rz=8, esc=(0.105, 0.15, 0.06)):
    import math
    for s, lado in ((-1, 'E'), (1, 'D')):
        ry = 19.28 * s
        c.p('cabeca', 'Olho' + lado, 'Esfera', (s * dx, y, z), (-4, ry, 0), esc, 'olho')
        c.p('cabeca', 'Brilho' + lado, 'Esfera', (s * (dx + 0.02), y + 0.04, z + 0.0123), (0, 0, 0), (0.032, 0.032, 0.02), 'brilho')
        c.p('cabeca', 'Sobrancelha' + lado, 'CaixaRedonda', (s * dx, sob_y, z - 0.017), (-18, 21.3 * s, -sob_rz * s), (0.13, 0.03, 0.035), mat_sob, 0.5)

# ------------------------------------------------------------------ 16. MJC
def dt():
    c = Ch(15, 'C15_MJC', 'MJC')
    esqueleto(c)
    # pernas (calças) e ténis
    for lado in 'ED':
        c.p('perna' + lado, 'Perna' + lado, 'Capsula', (0, -0.1269, 0), (0, 0, 0), (0.17, 0.1519, 0.17), 'dt_calca')
        c.p('canela' + lado, 'Canela' + lado, 'Capsula', (0, -0.1081, 0), (0, 0, 0), (0.17, 0.1181, 0.17), 'dt_calca')
        c.p('canela' + lado, 'Sapato' + lado, 'CaixaRedonda', (0, -0.2012, 0.045), (0, 0, 0), (0.19, 0.12, 0.3), 'dt_sapato', 0.35)
        c.p('canela' + lado, 'Sola' + lado, 'CaixaRedonda', (0, -0.2463, 0.045), (0, 0, 0), (0.196, 0.045, 0.306), 'branco', 0.3)
    c.p('raiz', 'Anca', 'CaixaRedonda', (0, 0.56, 0), (0, 0, 0), (0.4, 0.22, 0.28), 'dt_calca', 0.4)
    # camisola com capuz ITM
    c.p('tronco', 'Camisola', 'CaixaRedonda', (0, 0.15, 0), (0, 0, 0), (0.47, 0.5, 0.31), 'dt_camisola', 0.4)
    c.p('tronco', 'Bainha', 'CaixaRedonda', (0, -0.08, 0), (0, 0, 0), (0.45, 0.07, 0.3), 'dt_camisola_escura', 0.4)
    c.p('tronco', 'Estampa', 'Quad', (0, 0.15, 0.158), (0, 0, 0), (0.36, 0.18, 1), 'dt_estampa')
    c.p('tronco', 'Bolso', 'CaixaRedonda', (0, 0.0, 0.147), (0, 0, 0), (0.28, 0.1, 0.03), 'dt_camisola_escura', 0.5)
    c.p('tronco', 'Capuz', 'CaixaRedonda', (0, 0.37, -0.1), (12, 0, 0), (0.4, 0.14, 0.2), 'dt_camisola_escura', 0.6)
    c.p('tronco', 'Gola', 'Cilindro', (0, 0.385, 0), (0, 0, 0), (0.22, 0.03, 0.2), 'dt_camisola_escura')
    c.sim('tronco', 'tronco', 'Cordao', 'Capsula', (-0.055, 0.315, 0.158), (0, 0, 4), (0.02, 0.05, 0.02), 'dt_cordao')
    for lado, s in (('E', -1), ('D', 1)):
        c.p('braco' + lado, 'Manga' + lado, 'Capsula', (0, -0.1013, 0), (0, 0, 0), (0.15, 0.1313, 0.15), 'dt_camisola')
        c.p('braco' + lado, 'Ombro' + lado, 'CaixaRedonda', (0, -0.04, 0), (0, 0, 0), (0.18, 0.17, 0.18), 'dt_camisola', 0.5)
        c.p('antebraco' + lado, 'Antebraco' + lado, 'Capsula', (0, -0.0587, 0), (0, 0, 0), (0.15, 0.0687, 0.15), 'dt_camisola')
        c.p('antebraco' + lado, 'Punho' + lado, 'Cilindro', (0, -0.095, 0), (0, 0, 0), (0.155, 0.02, 0.155), 'dt_camisola_escura')
        c.p('antebraco' + lado, 'Mao' + lado, 'Esfera', (0, -0.1475, 0.01), (0, 0, 0), (0.14, 0.14, 0.14), 'dt_pele')
    c.p('tronco', 'Pescoco', 'Cilindro', (0, 0.4, 0), (0, 0, 0), (0.12, 0.05, 0.12), 'dt_pele')
    # cabeça
    c.p('cabeca', 'Cabeca', 'Esfera', (0, 0.33, 0), (0, 0, 0), (0.72, 0.68, 0.66), 'dt_pele')
    c.sim('cabeca', 'cabeca', 'Orelha', 'Esfera', (-0.345, 0.31, -0.01), (0, 0, 0), (0.07, 0.11, 0.08), 'dt_pele')
    olhos(c, 0.35, 0.2946, dx=0.12, mat_sob='dt_cabelo', sob_y=0.462, sob_rz=-4, esc=(0.095, 0.13, 0.055))
    c.p('cabeca', 'Boca', 'MeioDisco', (0, 0.215, 0.299), (14, 0, 0), (0.15, 0.08, 0.06), 'boca')
    c.p('cabeca', 'Labio', 'CaixaRedonda', (0, 0.218, 0.305), (14, 0, 0), (0.16, 0.022, 0.04), 'dt_labios', 0.5)
    c.sim('cabeca', 'cabeca', 'Bochecha', 'Esfera', (-0.2, 0.25, 0.25), (0, 0, 0), (0.09, 0.05, 0.03), 'dt_labios')
    # óculos de massa escuros (retangulares)
    for s, lado in ((-1, 'E'), (1, 'D')):
        x = 0.125 * s; z = 0.315; ry = 17 * s
        c.p('cabeca', 'AroCima' + lado, 'CaixaRedonda', (x, 0.415, z - 0.004), (0, ry, 0), (0.18, 0.03, 0.025), 'dt_oculos', 0.3)
        c.p('cabeca', 'AroBaixo' + lado, 'CaixaRedonda', (x, 0.29, z - 0.004), (0, ry, 0), (0.17, 0.022, 0.025), 'dt_oculos', 0.3)
        c.p('cabeca', 'AroFora' + lado, 'CaixaRedonda', (x + 0.085 * s, 0.352, z - 0.03), (0, ry, 0), (0.022, 0.14, 0.025), 'dt_oculos', 0.3)
        c.p('cabeca', 'AroDentro' + lado, 'CaixaRedonda', (x - 0.083 * s, 0.352, z + 0.022), (0, ry, 0), (0.02, 0.13, 0.025), 'dt_oculos', 0.3)
        c.p('cabeca', 'Haste' + lado, 'CaixaRedonda', (0.235 * s, 0.39, 0.13), (0, 90 + 6 * s, 0), (0.3, 0.025, 0.02), 'dt_oculos', 0.3)
    c.p('cabeca', 'Ponte', 'CaixaRedonda', (0, 0.385, 0.333), (0, 0, 0), (0.06, 0.022, 0.02), 'dt_oculos', 0.3)
    # cabelo ruivo pelos ombros, risca ao lado e franja de lado
    H, L = 'dt_cabelo', 'dt_cabelo_luz'
    c.p('cabeca', 'Cabelo', 'Esfera', (0, 0.43, -0.05), (0, 0, 0), (0.79, 0.68, 0.74), H)
    c.p('cabeca', 'Nuca', 'Esfera', (0, 0.22, -0.13), (0, 0, 0), (0.8, 0.64, 0.5), H)
    c.p('cabeca', 'Franja', 'Esfera', (0.06, 0.6, 0.2), (8, -10, -18), (0.5, 0.15, 0.2), H)
    c.p('cabeca', 'FranjaLado', 'Esfera', (-0.21, 0.55, 0.18), (0, -20, -48), (0.26, 0.13, 0.17), H)
    c.p('cabeca', 'FranjaBrilho', 'Esfera', (0.08, 0.63, 0.24), (8, -10, -18), (0.28, 0.05, 0.1), L)
    for s, lado in ((-1, 'E'), (1, 'D')):
        c.p('cabeca', 'Lado' + lado, 'Esfera', (0.335 * s, 0.21, -0.03), (0, 0, -3 * s), (0.2, 0.56, 0.38), H)
        c.p('cabeca', 'Ponta' + lado, 'Esfera', (0.37 * s, -0.035, -0.03), (0, 0, 55 * s), (0.11, 0.24, 0.32), H)
        c.p('cabeca', 'Madeixa' + lado, 'Esfera', (0.25 * s, 0.1, -0.2), (0, 20 * s, 14 * s), (0.24, 0.36, 0.26), H)
        c.p('cabeca', 'Reflexo' + lado, 'Esfera', (0.36 * s, 0.3, 0.06), (0, 0, -3 * s), (0.09, 0.3, 0.18), L)
    return c

# ------------------------------------------------------------------ 17. Francesinha
def francesinha():
    c = Ch(16, 'C16_Francesinha', 'Francesinha')
    # esqueleto próprio: pernas curtas, corpo-sandes largo
    c.g('tronco', 'raiz', 'Tronco', (0, 0.55, 0))
    c.g('pernaE', 'raiz', 'PernaE', (-0.15, 0.47, 0)); c.g('canelaE', 'pernaE', 'CanelaE', (0, -0.22, 0))
    c.g('pernaD', 'raiz', 'PernaD', (0.15, 0.47, 0)); c.g('canelaD', 'pernaD', 'CanelaD', (0, -0.22, 0))
    c.g('bracoE', 'tronco', 'BracoE', (-0.39, 0.28, 0), (0, 0, -14)); c.g('antebracoE', 'bracoE', 'AntebracoE', (0, -0.25, 0))
    c.g('bracoD', 'tronco', 'BracoD', (0.39, 0.28, 0), (0, 0, 14)); c.g('antebracoD', 'bracoD', 'AntebracoD', (0, -0.25, 0))
    c.g('cabeca', 'tronco', 'Cabeca', (0, 0.455, 0))
    # pernas de "côdea" e ténis vermelhos
    for lado in 'ED':
        c.p('perna' + lado, 'Perna' + lado, 'Capsula', (0, -0.1, 0), (0, 0, 0), (0.13, 0.13, 0.13), 'fr_perna')
        c.p('canela' + lado, 'Canela' + lado, 'Capsula', (0, -0.08, 0), (0, 0, 0), (0.13, 0.1, 0.13), 'fr_perna')
        c.p('canela' + lado, 'Tenis' + lado, 'CaixaRedonda', (0, -0.18, 0.045), (0, 0, 0), (0.2, 0.13, 0.3), 'fr_tenis', 0.35)
        c.p('canela' + lado, 'Sola' + lado, 'CaixaRedonda', (0, -0.228, 0.045), (0, 0, 0), (0.206, 0.045, 0.306), 'branco', 0.3)
        c.p('canela' + lado, 'Atacador' + lado, 'CaixaRedonda', (0, -0.13, 0.13), (30, 0, 0), (0.1, 0.03, 0.06), 'branco', 0.4)
    # fatia de baixo (fica na anca, não roda com o tronco)
    c.p('raiz', 'PaoBase', 'CaixaRedonda', (0, 0.5, 0), (0, 0, 0), (0.72, 0.13, 0.54), 'fr_pao', 0.28)
    c.p('raiz', 'PaoBaseMiolo', 'CaixaRedonda', (0, 0.5, 0), (0, 0, 0), (0.69, 0.1, 0.555), 'fr_pao_claro', 0.22)
    # recheio (tronco): fiambre, bife, linguiça, pão do meio, fiambre
    T = 'tronco'
    c.p(T, 'Fiambre', 'CaixaRedonda', (0, 0.035, 0), (0, 3, 0), (0.71, 0.04, 0.55), 'fr_fiambre', 0.2)
    c.p(T, 'Bife', 'CaixaRedonda', (0, 0.095, 0), (0, -2, 0), (0.66, 0.09, 0.5), 'fr_bife', 0.35)
    for i, x in enumerate((-0.24, -0.08, 0.08, 0.24)):
        c.p(T, 'Linguica%d' % i, 'Cilindro', (x, 0.17, 0.215), (90, 0, 0), (0.15, 0.04, 0.15), 'fr_linguica')
        c.p(T, 'Gordura%d' % i, 'Esfera', (x + 0.03, 0.18, 0.257), (0, 0, 0), (0.035, 0.03, 0.01), 'fr_linguica_gordura')
        c.p(T, 'LinguicaT%d' % i, 'Cilindro', (x, 0.17, -0.215), (90, 0, 0), (0.15, 0.04, 0.15), 'fr_linguica')
    c.p(T, 'LinguicaMeio', 'CaixaRedonda', (0, 0.17, 0), (0, 0, 0), (0.64, 0.07, 0.42), 'fr_linguica', 0.4)
    c.p(T, 'PaoMeio', 'CaixaRedonda', (0, 0.255, 0), (0, 0, 0), (0.72, 0.1, 0.54), 'fr_pao', 0.28)
    c.p(T, 'PaoMeioMiolo', 'CaixaRedonda', (0, 0.255, 0), (0, 0, 0), (0.69, 0.075, 0.555), 'fr_pao_claro', 0.22)
    c.p(T, 'Fiambre2', 'CaixaRedonda', (0, 0.325, 0), (0, -4, 0), (0.71, 0.04, 0.55), 'fr_fiambre', 0.2)
    c.p(T, 'Bife2', 'CaixaRedonda', (0, 0.375, 0), (0, 2, 0), (0.64, 0.07, 0.49), 'fr_bife', 0.35)
    # queijo derretido a escorrer (no tronco, por baixo da cabeça)
    c.p(T, 'Queijo', 'CaixaRedonda', (0, 0.43, 0), (0, 0, 0), (0.78, 0.045, 0.6), 'fr_queijo', 0.15)
    for i, (x, z, h) in enumerate(((-0.3, 0.29, 0.13), (-0.12, 0.3, 0.2), (0.1, 0.3, 0.1), (0.27, 0.29, 0.17), (-0.36, -0.1, 0.12), (0.37, 0.08, 0.16), (0.2, -0.29, 0.14), (-0.15, -0.29, 0.1))):
        c.p(T, 'QueijoPinga%d' % i, 'Capsula', (x, 0.43 - h / 2, z), (0, 0, 0), (0.07, h / 2 + 0.03, 0.05), 'fr_queijo')
    # braços com luvas brancas
    for lado in 'ED':
        c.p('braco' + lado, 'Braco' + lado, 'Capsula', (0, -0.115, 0), (0, 0, 0), (0.12, 0.15, 0.12), 'fr_perna')
        c.p('antebraco' + lado, 'Antebraco' + lado, 'Capsula', (0, -0.055, 0), (0, 0, 0), (0.12, 0.09, 0.12), 'fr_perna')
        c.p('antebraco' + lado, 'Punho' + lado, 'Cilindro', (0, -0.11, 0), (0, 0, 0), (0.15, 0.025, 0.15), 'fr_luva')
        c.p('antebraco' + lado, 'Luva' + lado, 'Esfera', (0, -0.165, 0.01), (0, 0, 0), (0.16, 0.16, 0.16), 'fr_luva')
    c.p('braco' + 'E', 'OmbroE', 'Esfera', (0, -0.02, 0), (0, 0, 0), (0.15, 0.15, 0.15), 'fr_perna')
    c.p('braco' + 'D', 'OmbroD', 'Esfera', (0, -0.02, 0), (0, 0, 0), (0.15, 0.15, 0.15), 'fr_perna')
    # cabeça = fatia de cima com a cara, molho e ovo estrelado
    K = 'cabeca'
    c.p(K, 'PaoTopo', 'CaixaRedonda', (0, 0.14, 0), (0, 0, 0), (0.72, 0.26, 0.54), 'fr_pao', 0.3)
    c.p(K, 'PaoTopoMiolo', 'CaixaRedonda', (0, 0.135, 0), (0, 0, 0), (0.69, 0.22, 0.555), 'fr_pao_claro', 0.25)
    # cara (na côdea da frente)
    for s, lado in ((-1, 'E'), (1, 'D')):
        c.p(K, 'Olho' + lado, 'Esfera', (0.13 * s, 0.16, 0.272), (0, 0, 0), (0.11, 0.15, 0.05), 'olho')
        c.p(K, 'Brilho' + lado, 'Esfera', (0.13 * s - 0.02, 0.195, 0.293), (0, 0, 0), (0.035, 0.035, 0.02), 'brilho')
        c.p(K, 'Sobrancelha' + lado, 'CaixaRedonda', (0.13 * s, 0.255, 0.278), (0, 0, 10 * s), (0.12, 0.03, 0.03), 'fr_sobrancelha', 0.5)
        c.p(K, 'Bochecha' + lado, 'Esfera', (0.24 * s, 0.085, 0.276), (0, 0, 0), (0.08, 0.045, 0.02), 'fr_fiambre')
    c.p(K, 'Boca', 'MeioDisco', (0, 0.07, 0.277), (0, 0, 0), (0.17, 0.11, 0.03), 'boca')
    c.p(K, 'Dentes', 'CaixaRedonda', (0, 0.068, 0.29), (0, 0, 0), (0.14, 0.025, 0.02), 'dente', 0.5)
    # molho por cima, a pingar pelos lados (sem tapar a cara)
    c.p(K, 'Molho', 'CaixaRedonda', (0, 0.275, 0), (0, 0, 0), (0.76, 0.06, 0.58), 'fr_molho', 0.2)
    for i, (x, z, h) in enumerate(((-0.37, 0.12, 0.16), (-0.375, -0.12, 0.22), (0.375, 0.1, 0.24), (0.37, -0.15, 0.13), (-0.25, -0.28, 0.2), (0.05, -0.285, 0.15), (0.27, -0.28, 0.24), (-0.32, 0.27, 0.07), (0.33, 0.27, 0.09))):
        c.p(K, 'MolhoPinga%d' % i, 'Capsula', (x, 0.28 - h / 2, z), (0, 0, 0), (0.07, h / 2 + 0.03, 0.06), 'fr_molho')
    c.p(K, 'MolhoPoca', 'Esfera', (-0.15, 0.3, -0.1), (0, 0, 0), (0.3, 0.03, 0.22), 'fr_molho_escuro')
    # ovo estrelado
    for i, (x, z, sx, sz) in enumerate(((0, 0.02, 0.42, 0.36), (0.12, -0.07, 0.24, 0.22), (-0.14, 0.06, 0.2, 0.2), (0.08, 0.12, 0.2, 0.16))):
        c.p(K, 'Clara%d' % i, 'Esfera', (x, 0.31, z), (0, 0, 0), (sx, 0.045, sz), 'fr_clara')
    c.p(K, 'Gema', 'Esfera', (0.02, 0.335, 0.02), (0, 0, 0), (0.17, 0.1, 0.17), 'fr_gema')
    c.p(K, 'GemaBrilho', 'Esfera', (-0.02, 0.375, 0.05), (0, 0, 0), (0.05, 0.02, 0.04), 'brilho')
    return c

if __name__ == '__main__':
    cs = ['// Personagens acrescentadas depois (feitas com Ferramentas/personagens_extra.py).',
          'using UnityEngine;', '', 'namespace ITMPersonagens', '{', '    public static partial class ITMElenco', '    {']
    import personagens_novas, personagens_lote3, personagens_lote4, personagens_magma, personagens_extra as _pe
    novas = personagens_novas.novas
    MATS.update(_pe.MATS)
    for c in [dt(), francesinha()] + novas() + personagens_lote3.lote3() + personagens_lote4.lote4():
        cs.append(c.fim())
    cs += ['    }', '}', '']
    open(SC + '/ITMElencoExtra.cs', 'w').write('\n'.join(cs))
    personagens_magma.aplicar_no_elenco(SC + '/ITMElenco.cs')     # v0.8d: Magma remodelado
    mm = ['// Materiais das personagens acrescentadas (Ferramentas/personagens_extra.py).', 'using System.Collections.Generic;', '',
          'namespace ITMPersonagens', '{', '    public static class ITMMateriaisExtra', '    {',
          '        public static readonly Dictionary<string, DefMaterial> Defs = new Dictionary<string, DefMaterial>', '        {']
    for k, v in MATS.items():
        cor, liso, metal = v[:3]; tex = v[3] if len(v) > 3 else None
        em = v[4] if len(v) > 4 else None; ei = v[5] if len(v) > 5 else 0
        mm.append('            { "%s", new DefMaterial("%s", %sf, %sf, %s, %sf, %s, %s) },' % (k, cor, liso, metal, '"%s"' % em if em else 'null', ei, '"%s"' % tex if tex else 'null', 'true' if tex else 'false'))
    mm += ['        };', '    }', '}', '']
    open(os.path.join(RAIZ, 'Assets/ITM_Personagens/Scripts/ITMMateriaisExtra.cs'), 'w').write('\n'.join(mm))
    print('ok')

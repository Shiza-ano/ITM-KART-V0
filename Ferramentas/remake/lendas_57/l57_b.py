from chapa import *

# casco-base de desportivo: devolve as estações, com largura/altura/bico a mudar
def desportivo(l=1., h=0., bico=0., cauda=0., cint=0., frente=106, tras=-106):
    return [(tras, 45 * l, 12 + cauda * .3, 51 * l, 26 + cauda * .5, 49 * l, 35 + cauda, 39 * l, 38 + cauda, 39 + cauda), (-90, 48 * l, 8, 53.5 * l, 25, 51 * l, 38 + h, 39 * l, 41 + h, 41 + h), (-68, 49 * l, 7, 54 * l, 26, 51 * l, 39 + h, 38 * l, 40 + h, 40 + h),
            (-40, (47 - cint) * l, 6.5, (50 - cint) * l, 23, (48 - cint) * l, 36 + h, 40 * l, 37 + h, 37 + h), (-6, (47 - cint) * l, 6.5, (49 - cint) * l, 22, (47 - cint) * l, 34 + h, 40 * l, 35.5 + h, 35.5 + h), (28, (48 - cint * .5) * l, 6.5, (50 - cint * .5) * l, 22, (48 - cint * .5) * l, 33 + h, 38 * l, 34 + h, 34.5 + h),
            (58, 49 * l, 6.5, 53 * l, 21, 50 * l, 33 + h * .5, 34 * l, 31 + h * .5, 32 + h * .5), (84, 47 * l, 6, 50 * l, 17, 47 * l, 27 + bico * .5, 32 * l, 26 + bico * .6, 28 + bico * .6), (frente, 42 * l, 7, 45 * l, 13 + bico * .4, 43 * l, 19 + bico, 30 * l, 20 + bico, 21.5 + bico)]

@kart('KART DO COLÉGIO', 'roadsters americanos dos anos 60 com riscas de corrida', corpo='1c2a9e', det='ffc93c', escuro='0c1040', jante='ffc93c', neon='40e0ff')
def k_colegio(s):
    c = s.casco([(-106, 34, 16, 42, 28, 40, 35, 30, 38, 39), (-90, 44, 10, 51, 27, 48, 40, 34, 40, 41), (-68, 47, 7, 54, 27, 50, 43, 34, 40, 41), (-40, 45, 7, 48, 24, 46, 37, 38, 38, 38.5), (-6, 45, 7, 47, 23, 45, 34, 38, 36.5, 37), (28, 46, 7, 48.5, 23, 46, 34.5, 34, 37, 39.5), (58, 47, 7, 53, 24, 49, 38, 30, 36, 40.5), (84, 43, 9, 49, 23, 44, 34, 26, 33, 37), (104, 32, 12, 38, 22, 34, 29, 22, 29.5, 31)], r=(5, 12, 9, 12), arco=(20, 10), re=5)
    s.cavas(); s.habit(larg=42); s.fundo()
    for ax, a in (('f', 6), ('t', 7)): s.flare(ax, 'CORPO', 1.8, a, parafusos=False, borda='DET')
    s.dec(arc(0, 20, 23, 0, 345, 23, 7.6), 'f', 'FENDA', off=.3, aro='CROMO', ra=1.3); [s.junta([(x, 14.5), (x, 25.5)], 'f', .6, 'CROMO', off=.8) for x in (-15, -10, -5, 0, 5, 10, 15)]
    for q in (1, -1):
        p, n = s.proj(q * 34, 26, 'f'); s.farol(p.x, p.y - 1, p.z, 6.6, 'LED', 'CROMO', rot=(-84, 0, -q * 16)); p, n = s.proj(q * 25, 17.5, 'f'); s.farol(p.x + q * 4, p.y - .5, p.z, 2.4, 'LUZ', 'CROMO', rot=(-90, 0, -q * 14), fundo=2)
        p, n = s.proj(q * 30, 29, 't'); s.farol(p.x, p.y + 1, p.z, 3.9, 'FAROLIN', 'CROMO', rot=(90, 0, 0), fundo=2)
    s.df([(4.5, 14), (11, 14), (11, 60), (4.5, 60)], 'FENDA', 'c', off=-3) if False else None
    s.df([(5, 26), (12, 26), (9.5, 103), (4, 103)], 'DET', 'c', off=.25); s.df([(5, -62), (12, -62), (9, -104), (4, -104)], 'DET', 'c', off=.25); s.df([(12.8, 26), (14, 26), (11, 103), (10.2, 103)], 'BRANCO', 'c', off=.3)
    # tomada de ar com lápis lá dentro
    s.corpo2 = s.casco([(48, 12, 34, 13, 38, 12, 43, 9, 45, 45.5), (62, 12, 34, 13, 39, 12, 45, 9, 47, 48), (76, 11, 33, 12, 39, 11, 45, 8, 47, 48)], 'CORPO', (1, 3, 3, 3), (3, 0), re=1, nv=20, corpo=False); s.dec(ret(-9.5, 39, 9.5, 46, 2), 'f', 'FENDA', o=s.corpo2, off=.3, aro='DET')
    # escapes laterais = lápis a sério
    for q in (1, -1):
        for k in range(4): s.tubo([(q * 45, 34 - k * 7, 24), (q * 51, 30 - k * 7, 20), (q * 53.5, 22 - k * 8, 13 + k * .3)], 2.0, 'CROMO', res=5, lados=5)
        L = (q * 54, -9, 13.2); s.p(cil(L, 4.6, 58, rot=(90, 0, 0), v=6), 'DET'); s.p(cil((q * 54, -39.5, 13.2), 4.6, 4, rot=(90, 0, 0), v=16), 'CROMO'); s.p(cil((q * 54, -44, 13.2), 4.4, 5.4, rot=(90, 0, 0), v=16), 'ROSA'); s.p(cil((q * 54, 24, 13.2), 4.6, 9, rot=(-90, 0, 0), v=6, r2=1.4), 'TORT'); s.p(cil((q * 54, 30.2, 13.2), 1.4, 4, rot=(-90, 0, 0), v=8, r2=.1), 'PRETO')
        s.jl([(-30, 34), (-31, 22), (22, 22), (24, 34)]) if q > 0 else None
        s.dl(arc(-54 + 4, 34, 0.1, 0, 1), 'DET') if False else None
        o = s.placa(ret(-41, -2.2, 34, 2.2, .4), 1.1, 'TORT', (q * 50.6, 0, 6.4), (90, 0, 90)); [s.caixa((q * 51.3, -39 + k * 4, 6.4 + (0 if k % 5 == 0 else -.8)), (.5, .5, 3.6 if k % 5 == 0 else 2), .1, 'PRETO', seg=1) for k in range(18)]
    s.lados(lambda q, d: s.dec(arc(-6, 29.5, 6.6, 0, 345, 23), d, 'BRANCO', off=.45, aro='DET')); s.lados(lambda q, d: s.letra('12', d, -6, 29.5, 9.5, 'CORPO', off=.8))
    s.letra('ITM', 't', 0, 31, 9, 'DET', off=.6); s.dec(ret(-12, 18, 12, 24, 1), 't', 'BRANCO', off=.4); s.letra('ITM-12', 't', 0, 21, 5, 'PRETO', off=.7)
    s.tubo([(-34, -110, 20), (-20, -115, 20), (20, -115, 20), (34, -110, 20)], 1.7, 'CROMO', res=6); [s.tubo([(q * 24, -114, 20), tuple(s.proj(q * 23, 21, 't')[0])], 1.4, 'ACO', res=1) for q in (1, -1)]; s.tubo([(-30, 105, 14), (-14, 112, 14), (14, 112, 14), (30, 105, 14)], 1.6, 'CROMO', res=6)
    # mochila no arco + globo
    s.caixa((0, -74, 50), (26, 13, 24), 6, 'VERM'); s.caixa((0, -81.5, 46), (18, 5, 12), 2.4, 'VERM'); s.tubo([(-5, -72, 62), (0, -72, 67), (5, -72, 62)], 1.2, 'DET'); s.caixa((0, -84.2, 50), (14, .8, 1.2), .3, 'DET')
    s.caixa((0, -74, 40.5), (30, 10, 5), 1.5, 'COURO')
    for q in (1, -1): s.caixa((q * 15, -76, 46), (5, 9, 12), 2, 'VERM'); s.p(cil((q * 15, -76, 57), 1.3, 16, v=6), 'DET' if q > 0 else 'AZUL'); s.p(cil((q * 15, -76, 66.5), 1.3, 3.4, v=6, r2=.1), 'TORT')
    s.gaiola(-60, 38, 28, 18, 'CROMO', trave=False); s.parabrisas(16, 50, 13, 58, aro='CROMO'); s.espelhos(12, 44, m='CROMO'); s.banco('COURO', 'DET'); s.volante(m='MAD', d='CROMO'); s.rodas('malha', 'JANTE', 'CROMO', 'VERM', 'DET')

@kart('KART SENNA', 'fórmulas turbo do fim dos anos 80', corpo='ffd21a', det='0f8a3c', escuro='1546b8', jante='ffd21a', neon='3ae06a')
def k_senna(s):
    c = s.casco([(-100, 15, 9, 17, 18, 15, 28, 10, 31, 32), (-80, 22, 7, 24, 20, 21, 36, 15, 40, 41), (-56, 25, 6.5, 27, 22, 25, 38, 18, 41, 42), (-24, 25, 6.5, 27, 22, 25, 36, 20, 37.5, 38), (8, 24, 6.5, 26, 22, 24, 34, 18, 36, 37), (34, 19, 7, 21, 21, 19, 31, 13, 34, 35), (66, 13, 9, 15, 18, 13.5, 25, 9, 27.5, 28.5), (98, 8, 11, 9.5, 15, 8.5, 19, 5, 20.5, 21), (116, 5, 12, 6.5, 14.5, 5.5, 16.5, 3, 17.5, 18)], r=(3, 5, 3, 4), arco=(0, 0), re=2, nv=80)
    s.habit(larg=38, comp=66, rr=13)
    # barrigas com radiadores
    for q in (1, -1):
        L = [(-72, 15, 8, 17, 17, 15, 26, 9, 28, 28.5), (-40, 17, 7, 19, 18, 17, 29, 11, 31, 31.5), (0, 17, 7, 19, 18, 17, 29, 11, 31, 31.5), (26, 14, 8, 16, 18, 14.5, 27, 9, 28.5, 29)]
        o = s.casco(L, 'CORPO', (3, 4, 2, 4), (0, 0), re=1.5, nv=34, corpo=False); o.location.x = q * 34; bpy.context.view_layer.update(); aplicar(o); ativo(o); bpy.ops.object.transform_apply(location=True); s.bvh.clear(); d = 'd' if q > 0 else 'e'
        s.grelha([(q * 34 - 12, 11), (q * 34 + 12, 11), (q * 34 + 11, 25), (q * 34 - 11, 25)], 'f', 5, lam='METAL', aro='DET', o=o)
        s.dec([(-73, 8), (27, 8), (27, 15), (-73, 21)], d, 'DET', off=.2, o=o); s.dec([(-73, 21.6), (27, 15.6), (27, 17.4), (-73, 23.6)], d, 'ESC', off=.22, o=o); s.letra('ITM', d, -8, 23.6, 7.5, 'ESC', off=.5, o=o)
        for k in range(5): s.dec([(-62 + k * 5, 24), (-59.4 + k * 5, 24), (-58 + k * 5, 27.5), (-60.6 + k * 5, 27.5)], d, 'FENDA', off=.3, o=o)
        s.placa([(-73, -1), (30, -1), (30, 1.5), (-73, 3)], 1.6, 'CARB', (q * 53.6, 0, 6.5), (90, 0, 90))
        for yy, zz in ((58.6, 13), (-68, 16)):
            x0 = 13 if yy > 0 else 20
            for dy, dz in ((-13, 5), (12, 5), (-9, -4), (11, -4)): s.tubo([(q * x0, yy + dy, zz + dz), (q * 33, yy + dy * .12, zz + dz * .9)], 1.05, 'CROMO' if dz > 0 else 'CARB', res=1, lados=4)
            s.tubo([(q * x0, yy - 4, zz + 9), (q * 33, yy, zz - 2)], .9, 'DET', res=1)
        s.tubo([(q * 9, -74, 30), (q * 17, -84, 28), (q * 14, -98, 24), (q * 10, -106, 24)], 2.6, 'COBRE', res=6, lados=6); s.saida((q * 10, -110, 24), 3.2, 'COBRE', fogo=True)
    s.caixa((0, -8, 6.4), (70, 130, 2), .6, 'CARB'); s.tubo([(-26, -68, 16), (26, -68, 16)], 2.2, 'ACO', res=1); s.caixa((0, -92, 20), (22, 26, 16), 3, 'ACO'); s.p(cil((0, -108, 25), 2.6, 3, rot=(90, 0, 0), v=14), 'FAROLIN')
    # bico, asas, arco com tomada de ar
    s.dl([(20, 24), (60, 18), (112, 13.4), (112, 15.4), (60, 21.5), (20, 28)], 'DET', off=.2); s.dl([(20, 28.4), (60, 22), (112, 15.7), (112, 16.4), (60, 23.6), (20, 30.4)], 'ESC', off=.22)
    s.letra('1', 'cf', 0, 74, 13, 'ESC', off=.4)
    s.asa(106, 9.5, 104, 22, 'CORPO', 'DET', -6, None, 'DET', 15); s.asa(96, 14.5, 96, 9, 'DET', 'CORPO', -20, None, None, 5); [s.tubo([(q * 5, 104, 15), (q * 6, 106, 10)], 1.5, 'CARB') for q in (1, -1)]
    cx = s.casco([(-84, 6, 38, 7, 42, 6, 46, 4, 47, 47.5), (-64, 9, 38, 11, 48, 10, 60, 6, 66, 67), (-55, 10, 38, 12, 50, 11, 63, 7, 69, 70)], 'CORPO', (2, 3, 3, 3), (0, 0), re=1, nv=24, corpo=False); s.dec(arc(0, 61, 7.6, 0, 345, 20, 5.6), 'f', 'FENDA', o=cx, off=.4, aro='DET', ra=.8)
    s.dl([(-80, 41), (-57, 43), (-56, 49), (-76, 44)], 'DET', o=cx, off=.25); s.dl([(-74, 45), (-56, 50), (-56, 53), (-72, 46.6)], 'ESC', o=cx, off=.25); s.p(cil((0, -62, 76), .5, 12, v=6), 'PRETO')
    for k, (y, z, cr, m) in enumerate(((-104, 70, 17, 'CORPO'), (-110, 77, 8, 'DET'), (-101, 52, 11, 'CORPO'))): s.asa(y, z, 86 if k < 2 else 78, cr, m, 'DET', 14 + k * 5, None, None, .1 if k else .1)
    for q in (1, -1):
        s.placa(redondo([(-120, 38), (-90, 40), (-88, 74), (-94, 84), (-120, 84)], 2.5), 1.6, 'DET', (q * 43.5, 0, 0), (90, 0, 90)); s.placa(redondo([(-117, 60), (-93, 62), (-92, 72), (-96, 80), (-117, 80)], 2), .5, 'CORPO', (q * 44.6, 0, 0), (90, 0, 90)); s.placa([(-101, 28), (-90, 28), (-96, 70), (-106, 70)], 1.8, 'CARB', (q * 7, 0, 0), (90, 0, 90))
    s.parabrisas(14, 34, 9, 45, curva=8); s.espelhos(14, 27, alt=6); s.banco('BANCO', 'DET'); s.volante(m='PRETO'); s.rodas('dupla', 'JANTE', 'JANTE', 'ESC', 'CORPO')

@kart('PESADELO', 'protótipos de Le Mans vestidos de morcego', corpo='101116', det='ff1a1a', escuro='08080a', jante='2b2e36', neon='ff1a1a', metalico=.6)
def k_pesadelo(s):
    c = s.casco([(-112, 44, 14, 51, 24, 49, 30, 24, 28, 28), (-92, 48, 9, 54, 25, 51, 39, 25, 32, 33), (-68, 49, 6.5, 55, 26, 50, 43, 26, 34, 36), (-42, 45, 6.5, 50, 22, 47, 38, 30, 34, 36), (-8, 40, 6.5, 44, 19, 42, 31, 32, 34, 34.5), (24, 40, 6.5, 44, 18, 42, 30, 28, 32, 33), (58, 48, 6.5, 54, 21, 49, 36, 22, 25, 27.5), (86, 47, 6, 52, 15, 46, 27, 18, 17.5, 20), (112, 42, 6, 46, 9.5, 41, 14, 14, 11, 13)], r=(2, 3, 1.2, 4), arco=(9, -4), ang=26)
    s.cavas(); s.habit(larg=40, comp=68); s.fundo('CARB')
    s.flare('f', 'CORPO', 1.6, 6, False, borda='NEON'); s.flare('t', 'CORPO', 1.6, 7, False, borda='NEON')
    s.lip(114, 108, 4.2, 26, 10, vivo='NEON', aletas=True)
    # olhos: rasgos de luz em garra
    s.df([(22, 13.5), (45, 21.5), (46, 26), (40, 24.2), (24, 17)], 'PRETOB', off=.3); s.df([(24, 14.8), (44.4, 22.6), (44.8, 24.6), (38, 22.4)], 'NEON', off=.65); [s.junta([(q * (27 + k * 5), 13 + k * 1.6), (q * (31 + k * 5), 9 + k * 1.6)], 'f', .7, 'NEON', off=.4) for q in (1, -1) for k in range(3)]
    s.dec([(-13, 7), (13, 7), (9, 11.5), (0, 9.5), (-9, 11.5)], 'f', 'FENDA', aro='NEON', ra=.4)
    # morcego na barbatana do capô
    B = [(0, 6), (2, 9), (3.4, 6.4), (12, 9), (18, 14), (16, 5), (19, 0), (12, .5), (9, -4), (5, -1), (0, -9)]; P = [(x, 66 + y * 1.5) for x, y in B]; P += [(-x, y) for x, y in P[::-1][1:-1]]; s.dec(P, 'c', 'NEON', off=.3, passo=2.4)
    s.df([(20, 28), (27, 30), (25, 70), (20, 84)], 'FENDA', 'c', off=.2, aro='CARB'); 
    s.jl([(-40, 12), (24, 9), (30, 20)], r=.6, m='NEON'); s.dl([(-44, 14), (-34, 13), (-28, 30), (-42, 33)], 'FENDA', aro='NEON', ra=.5); [s.jl([(-42 + k * 3.4, 15), (-39 + k * 3, 31)], r=.6, m='CARB', off=.5) for k in range(4)]
    s.saia(47, -46, 38, vivo='NEON')
    # asas de morcego = aileron; espinha central
    for q in (1, -1):
        for u, (e, cor) in enumerate(((0, 'CORPO'), (1.1, 'DET'))):
            P = [(-60, 34), (-76, 74), (-90, 94), (-92, 80), (-101, 76), (-99, 64), (-110, 58), (-106, 47), (-112, 40), (-104, 30)]; k = 1 if u == 0 else .86; cy, cz = -90, 54; o = s.placa([(cy + (y - cy) * k, cz + (z - cz) * k) for y, z in P], 2.0 if u == 0 else 1.2, cor, (q * (41 + (0 if u == 0 else -1.2)), 0, 0), (90, 0, 90), .3)
        for t in ((-76, 72), (-92, 80), (-101, 64), (-107, 47)): s.fio([(q * 42.4, -62, 36), (q * 42.6, (t[0] - 62) / 2, t[1] / 2 + 20), (q * 42.4, t[0], t[1])], .8, 'PRETOB')
    s.placa([(-62, 34), (-70, 62), (-84, 58), (-112, 34), (-112, 26)], 1.8, 'CORPO', (0, 0, 0), (90, 0, 90)); s.fio([(0, -61, 36), (0, -70, 62.6), (0, -84, 58.6), (0, -112, 34)], .7, 'NEON'); s.asa(-104, 64, 82, 13, 'CARB', 'CARB', 12, None, None, .1)
    s.dec([(-46, 25), (46, 25), (44, 29), (-44, 29)], 't', 'PRETOB', off=.3); s.dec([(-45, 26.4), (45, 26.4), (44.6, 27.8), (-44.6, 27.8)], 't', 'NEON', off=.6); s.grelha([(-34, 12), (34, 12), (38, 22), (-38, 22)], 't', 6)
    for x in (-9, 9): s.saida((x, -114, 17), 5.2, 'ACO', fogo=True)
    s.difusor(-112, 84, 7, n=8, vivo='NEON'); s.parabrisas(16, 46, 10, 42, 'VIDRO', 'NEON', curva=13); s.banco('BANCO', 'NEON', cinto='DET'); s.volante(d='NEON'); s.rodas('turbina', 'JANTE', 'PRETOB', 'NEON'); s.gaiola(-58, 34, 28, 18, 'PRETOB', trave=False)

@kart('KART ITM COROA', 'hipercarros de luxo em carbono e ouro', corpo='0c0c0f', det='ffc93c', escuro='1c1c20', jante='e8b43a', neon='ffc93c', metalico=.5)
def k_coroa(s):
    c = s.casco([(-108, 44, 14, 51, 27, 49, 35, 36, 37, 38), (-92, 48, 8, 54, 26, 52, 41, 33, 40, 42), (-68, 49, 7, 55, 26, 52, 43, 31, 41, 43), (-40, 45, 6.5, 48, 21, 47, 38, 36, 38, 39), (-6, 44, 6.5, 46, 20, 45, 34, 38, 36, 36.5), (28, 47, 6.5, 50, 21, 48, 34, 34, 35, 36), (58, 49, 6.5, 54, 22, 51, 36.5, 28, 32, 34.5), (84, 47, 6, 51, 18, 48, 31, 24, 27, 30), (108, 41, 6.5, 45, 13, 42, 22, 18, 21, 23.5)], arco=(13, 6), rake=(-.2, .1), ang=28)
    s.cavas(); s.habit(larg=42, borda='OURO'); s.fundo('CARB'); s.flare('f', 'CORPO', 1.8, 7, False, borda='OURO'); s.flare('t', 'CORPO', 1.8, 8, False, borda='OURO')
    # ferradura dourada com coroa e boca dupla
    fer = arc(0, 17, 8.4, -40, 220, 14, 8.6) + [(-5.6, 7.6), (5.6, 7.6)]; s.dec(fer, 'f', 'FENDA', off=.3, aro='OURO', ra=1.3); [s.junta([(x, 9), (x, 24 - abs(x) * .5)], 'f', .45, 'OURO', off=.6) for x in (-5, -2.5, 0, 2.5, 5)]
    s.df([(12, 8), (42, 8.5), (40, 15.6), (13, 13.4)], 'FENDA', off=.25, aro='CARB', r=1.5); [s.df([(13, 9.6 + k * 2.2), (41, 10 + k * 2.4), (41, 10.7 + k * 2.4), (13, 10.2 + k * 2.2)], 'OURO', off=.6) for k in range(2)]
    s.df([(20, 19), (43, 21), (43.6, 25.4), (24, 22.4)], 'PRETOB', off=.35, aro='OURO', ra=.35); [s.df([(24 + k * 5, 20.2 + k * .5), (27.6 + k * 5, 20.6 + k * .5), (27.8 + k * 5, 23 + k * .6), (24.6 + k * 5, 22.3 + k * .6)], 'LED', off=.8) for k in range(4)]
    s.lip(108, 102, 4.4, 24, 14, vivo='OURO')
    # nervura central dourada e linhas duplas
    s.junta([(0, 27), (0, 107)], 'c', .9, 'OURO', off=.3); s.df([(7, 28), (9, 28), (7.4, 100), (6, 100)], 'OURO', 'c', off=.25); s.junta([(-38, 26), (-29, 64), (-22, 96), (22, 96), (29, 64), (38, 26)], 'c', r=.35)
    for q in (1, -1): [s.dec([(q * (17 + k * .2), 46 + k * 6), (q * (26 - k * .5), 43 + k * 6), (q * (26 - k * .5), 45.4 + k * 6), (q * (17 + k * .2), 48.4 + k * 6)], 'c', 'FENDA', off=.25, aro='OURO', ra=.35) for k in range(4)]
    # curva em C dourada nos lados
    C1 = [(36, 30), (20, 32), (-14, 33), (-34, 32), (-43, 25), (-40, 15), (-24, 10.4), (6, 9.8)]
    def bez(P, n=8): cu = [V((*p, 0)) for p in P]; R = []; [R.append(tuple(((cu[max(0, i - 1)] * (-t + 2 * t * t - t ** 3) + cu[i] * (2 - 5 * t * t + 3 * t ** 3) + cu[i + 1] * (t + 4 * t * t - 3 * t ** 3) + cu[min(len(cu) - 1, i + 2)] * (t ** 3 - t * t)) * .5)[:2])) for i in range(len(cu) - 1) for t in [k / n for k in range(n)]]; return R + [tuple(P[-1])]
    s.jl(bez(C1), r=1.5, m='OURO', off=.3); s.dl([(-41, 15), (-30, 12), (-22, 22), (-26, 31), (-38, 30), (-42, 25)], 'FENDA', off=.25, r=3); [s.jl([(-39 + k * 3.6, 16 - k * .3), (-36 + k * 3, 29)], r=.55, m='OURO', off=.5) for k in range(4)]
    s.jl([(24, 33), (22, 14), (-18, 13)], r=.3); s.saia(49, vivo='OURO'); s.lados(lambda q, d: s.letra('ITM', d, 4, 26, 9, 'OURO', off=.45))
    # traseira: barra de luz, 4 escapes em estrela, asa e coroas
    s.dec([(-47, 28.5), (47, 28.5), (45, 32.4), (-45, 32.4)], 't', 'PRETOB', off=.3, aro='OURO', ra=.35); s.dec([(-46, 29.8), (46, 29.8), (45.4, 31.2), (-45.4, 31.2)], 't', 'FAROLIN', off=.6); s.grelha([(-36, 14), (36, 14), (40, 25.5), (-40, 25.5)], 't', 5, lam='OURO')
    for x, z in ((-5, 22), (5, 22), (-10, 15.4), (0, 14.4), (10, 15.4)): s.saida((x, -112, z), 3.7, 'OURO', c=9)
    s.difusor(-110, 80, 7.4, n=8, vivo='OURO'); s.aileron(-104, 66, 98, 17, 'CORPO', 'OURO', (-96, 40), 30, vivo='OURO', flap=False)
    s.corta(c, s.caixa((0, -84, 58), (38, 28, 44), 5)); s.v8(-84, 36, .82, True, 'OURO'); s.bvh.clear()
    s.gaiola(-60, 38, 30, 19, 'OURO'); s.coroa((0, -60, 68.5), 11, 13, 'OURO', 6); p = s.proj(0, 92, 'c')[0]; s.coroa((0, 92, p.z - .4), 4.6, 6, 'OURO', 5, rot=(-14, 0, 0))
    s.parabrisas(17, 56, 12, 46, aro='OURO', curva=13); s.espelhos(13, 46, m='OURO'); s.banco('VEL', 'OURO', cinto='OURO'); s.volante(d='OURO'); s.rodas('y', 'JANTE', 'PRETOB', 'VERM')

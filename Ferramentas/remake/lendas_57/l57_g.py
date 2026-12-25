from chapa import *
from l57_b import desportivo
from l57_f import lagarta, oval
from lendas56d import blindagem, pistao, tubeira, cruz, mao
import random

@kart('LIMPA-NEVES', 'camiões todo-o-terreno alemães com lâmina', corpo='ff8a10', det='1c1f28', escuro='23262f', jante='2b2e36', neon='ffd84a', metalico=.15)
def k_limpaneves(s):
    c = s.casco([(-106, 42, 20, 47, 30, 46, 41, 40, 43, 43), (-60, 44, 14, 49, 30, 48, 43, 40, 44, 44), (-20, 44, 13, 48, 27, 47, 41, 40, 41, 41), (20, 44, 13, 48, 27, 47, 42, 39, 43, 43.5), (50, 42, 15, 46, 28, 44, 45, 38, 48, 48.5), (76, 40, 17, 43, 29, 42, 45, 35, 47, 47.5), (84, 38, 18, 41, 29, 40, 43, 33, 45.5, 46)], r=(2.4, 2, 1.6, 3), arco=(3, 1), rake=(-.05, 0), ang=22, re=1.4)
    s.cavas(f=5); s.habit(larg=43, borda='PRETO'); s.fundo('CARB', 72); s.flare('f', 'PRETO', 3.4, 7, True); s.flare('t', 'PRETO', 3.4, 7, True)
    s.grelha([(-20, 30), (20, 30), (20, 43), (-20, 43)], 'f', 7, lam='CROMO', aro='PRETOB', ra=.8); s.letra('ITM', 'f', 0, 26, 6, 'BRANCO', off=.6)
    for q in (1, -1): p, n = s.proj(q * 29.5, 36.5, 'f'); s.farol(p.x, p.y + .6, p.z, 5.4, 'LED', 'PRETOB', rot=(-90, 0, 0), fundo=2); s.farol(q * 38, -109, 34, 4.4, 'FAROLIN', 'PRETOB', rot=(90, 0, 0), fundo=3); s.caixa((q * 38, 84.6, 28), (6, 2, 3), .6, 'LARANJA')
    # lâmina em V curvada com riscas, mola e braços hidráulicos
    N, M_ = 40, 12; VV = []
    for i in range(N + 1):
        u = i / N * 2 - 1
        for j in range(M_ + 1): v = j / M_; a = -.75 + 1.9 * v; VV.append((u * 59, 118 - 17 * abs(u) ** 1.25 - 8.5 * math.cos(a) + 8.5 + 3.5 * v * v, 2.2 + v * (30 + 7 * abs(u) ** 2)))
    F_ = [(i * 13 + j, i * 13 + j + 1, i * 13 + 14 + j, i * 13 + 13 + j) for i in range(N) for j in range(M_)]; o = s.malha(VV, F_, None, 50, 'lam', add=False); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = 2; aplicar(o); [o.data.materials.append(s.M[m]) for m in ('CORPO', 'PRETO', 'ACO')]
    for p in o.data.polygons: z = p.center.z; p.material_index = 2 if z < 7 else (1 if (int((p.center.x + 200 + z * .9) // 8.6) % 2 and z > 19) else 0)
    s.p(o, None, 50); s.fio([VV[i * 13 + 12] for i in range(N + 1)], 1.3, 'PRETO')
    for q in (1, -1):
        s.fio([(q * 57, 104, 37), (q * 59, 105, 56)], .7, 'PRETO'); s.esf((q * 59, 105, 57), 2.6, 'NEON', 14, 8); s.caixa((q * 20, 98, 14), (5, 34, 6), 1.2, 'PRETO'); pistao(s, (q * 14, 84, 34), (q * 22, 112, 22), 2.6); [s.caixa((q * x, 113 - 17 * (x / 59) ** 1.25, 18), (2.4, 5, 28), .6, 'PRETO') for x in (12, 34)]
        for (y0, z0, R, W, x) in (RF, RT): s.toro((q * (x + W / 2 + .4), y0, z0), R * .9, .7, 'CROMO', (0, 90, 0), 30, 6); [s.caixa((q * x, y0 + (R + 1.2) * math.cos(k * math.tau / 10), z0 + (R + 1.2) * math.sin(k * math.tau / 10)), (W * .94, 1.4, 2.2), .4, 'CROMO', rot=(math.degrees(k * math.tau / 10), 0, 0), seg=1) for k in range(10)]   # correntes
        s.tubo([(q * 40, 40, 44), (q * 46, 44, 62), (q * 46, 48, 84)], 3, 'PRETO', res=5, lados=8) if q > 0 else s.tubo([(q * 40, 44, 44), (q * 45, 44, 56), (q * 45, 46, 84)], 3.4, 'CROMO', res=5, lados=8); s.p(cil((q * 46, 48.4, 88), 5, 8, v=20), 'PRETOB'); s.torno([(5.4, 0), (5.4, 2), (3, 4.6), (0, 4.8)], 'PRETOB', (q * 46, 48.4, 91), (0, 0, 0), 20)
        s.jl([(-52, 32), (32, 32)], r=.8, m='PRETO', off=.1) if q > 0 else None; s.caixa((q * 54, -5, 15), (9, 44, 3), 1, 'PRETO'); s.caixa((q * 54, -5, 9), (9, 36, 3), 1, 'PRETO')
    s.dl([(-42, 17), (26, 17), (26, 22), (-42, 22)], 'BRANCO', off=.25); [s.dl([(-40 + k * 8, 17), (-36 + k * 8, 17), (-33 + k * 8, 22), (-37 + k * 8, 22)], 'VERM', off=.4) for k in range(8)]; s.lados(lambda q, d: s.letra('NEVE 7', d, -6, 36, 6.4, 'PRETO', off=.5)); s.jl([(28, 41), (27, 14), (-34, 14), (-36, 42)])
    # barra de teto com LEDs e pirilampos, caixa de sal com turbina atrás
    s.tubo([(-23, -58, 42), (-24, -58, 74), (-17, -58, 80), (17, -58, 80), (24, -58, 74), (23, -58, 42)], 2.6, 'PRETO', res=6, lados=7); s.caixa((0, -56, 84), (50, 6, 6), 1.6, 'PRETOB'); [s.caixa((-19.5 + k * 7.8, -52.6, 84), (6.4, 1.4, 4), .5, 'LED', seg=1) for k in range(6)]; [(s.torno([(4.6, 0), (4.6, 2), (4, 7), (2, 8.6), (0, 9)], 'NEON', (q * 20, -58, 87), (0, 0, 0), 22), s.p(cil((q * 20, -58, 87), 5, 2, v=22), 'PRETO')) for q in (1, -1)]
    P = [(-30, 0), (30, 0), (38, 24), (-38, 24)]; o = s.placa(P, 38, 'CORPO', (0, -87, 44), (90, 0, 0), 2); s.placa([(-34, 0), (34, 0), (34, 1.8), (-34, 1.8)], 34, 'ESC', (0, -87, 67), (90, 0, 0), .3); g = random.Random(4); [s.esf((g.uniform(-28, 28), -87 + g.uniform(-13, 13), 68.6), (g.uniform(4, 8), g.uniform(4, 8), g.uniform(3, 7)), 'BRANCO', 14, 8) for _ in range(20)]; [s.caixa((x, -106.6, 56), (2.6, 2, 24), .6, 'PRETO', seg=1) for x in (-20, -7, 7, 20)]
    s.torno([(13, 0), (13.6, 2), (12.4, 3), (11.4, 1), (0, 1)], 'PRETO', (0, -110, 30), (90, 0, 0), 32); [s.placa([(1, -2), (11, -3), (11, 3), (1, 2)], 1.2, 'ACO', (0, -112, 30), (90, k * 60, 0), .3) for k in range(6)]; s.esf((0, -112.4, 30), 3, 'NEON', 16, 8)
    s.parabrisas(19, 50, 15, 70, aro='PRETO', curva=4); s.espelhos(16, 46, m='PRETO', alt=11); s.banco('BANCO', 'NEON', z=21); s.volante(m='PRETO', d='CORPO', z=46); s.rodas('off', 'JANTE', 'PRETOB', 'CORPO')

@kart('MACA DE URGÊNCIA', 'ambulâncias de resposta rápida em supercarro', corpo='f4f8fa', det='e0202c', escuro='0f4f52', jante='1b1c22', neon='38b6ff', metalico=.1)
def k_maca(s):
    c = s.casco(desportivo(h=.5, cauda=3, cint=1.5), arco=(15, 6), rake=(-.2, .1), ang=28); s.cavas(); s.habit(larg=43); s.fundo('CARB'); s.flare('f', 'CORPO', 1.8, 8, False, borda='VERDE' if False else 'DET'); s.flare('t', 'CORPO', 1.8, 9, False, borda='DET')
    s.M['AMF'] = s.cor('amarelo_fluo', 'd8ff1a', 0, .4, .25); s.M['VERDF'] = s.cor('verde_med', '10a88a', 0, .4)
    # xadrez refletor Battenburg nos lados e bico, cruzes
    for j in range(2):
        for k in range(8): s.dl(ret(-41 + k * 9, 11.5 + j * 7, -32 + k * 9, 18.5 + j * 7), 'AMF' if (j + k) % 2 else 'VERDF', off=.25)
    s.jl([(-41, 26), (31, 26)], r=.6, m='DET', off=.1); s.lados(lambda q, d: s.letra('112', d, -4, 30.4, 7, 'DET', off=.6))
    s.df([(4, 28), (30, 28), (24, 60), (4, 68)], 'VERDF', 'c', off=.2) if False else None
    s.dec([(-4, 40), (4, 40), (4, 52), (16, 52), (16, 60), (4, 60), (4, 72), (-4, 72), (-4, 60), (-16, 60), (-16, 52), (-4, 52)], 'c', 'DET', off=.3); s.junta([(-37, 27), (-33, 62), (-26, 96), (26, 96), (33, 62), (37, 27)], 'c'); s.letra('AMBULÂNCIA', 'cf', 0, 83, 7, 'DET', off=.4)
    # coração/ECG a brilhar a atravessar o nariz e os guarda-lamas traseiros
    s.dl([(-104, 29), (-96, 29), (-93, 34), (-89, 24), (-86, 31), (-84, 29), (-78, 29), (-78, 30), (-85, 30), (-86, 33), (-89, 26.6), (-93, 36.6), (-97, 30), (-104, 30)], 'DET', off=.35, passo=1.8)
    s.df([(20, 15.6), (44, 16.6), (43.6, 21), (24, 19.6)], 'PRETOB', off=.35, aro='CROMO', ra=.3); [s.df([(23 + k * 6.6, 16.6 + k * .3), (28.4 + k * 6.6, 16.9 + k * .3), (28.6 + k * 6.6, 19.3 + k * .4), (24 + k * 6.6, 18.9 + k * .4)], 'LED', off=.75) for k in range(3)]; s.grelha([(-17, 9), (17, 9), (14, 16), (-14, 16)], 'f', 5, lam='METAL', aro='PRETOB'); s.df([(21, 8.5), (42, 9.4), (41, 14), (22, 13)], 'FENDA', off=.25, aro='CARB', r=1); s.df(ret(25, 10, 37, 12.4, .6), 'NEON', off=.7); s.lip(106, 98, 4.4, 26, 15, vivo='DET')
    # barra de luzes azul e vermelha no arco
    s.gaiola(-60, 37, 32, 20, 'BRANCO'); s.caixa((0, -60, 72.6), (60, 11, 3), 1, 'PRETOB'); 
    for k in range(8): x = -26 + k * 7.45; s.caixa((x, -60, 76.4), (7, 10, 6), 1.6, 'NEON' if k in (0, 1, 2, 5, 6, 7) and k % 3 != 1 or k in (0, 7) else ('FAROLIN' if k in (1, 6) else 'LED'))
    s.lados(lambda q, d: (s.dec([(-44, 27), (-30, 27), (-27, 33), (-40, 34)], d, 'FENDA', off=.3, r=1, aro='CARB')))
    # maca atrás a fazer de aileron, com almofada, cintos, lençol e soro
    s.caixa((0, -92, 58), (84, 25, 3), 1.2, 'CROMO'); s.caixa((3, -92, 62.6), (74, 21, 6), 2.6, 'VERDF'); s.caixa((-30, -92, 67), (15, 18, 5), 2.2, 'BRANCO', rot=(0, 10, 0)); s.caixa((14, -92, 64), (46, 21.8, 5.6), 2.4, 'BRANCO'); [s.caixa((x, -92, 64.2), (3.4, 22.6, 6.4), 1.2, 'DET') for x in (2, 24)]; [s.caixa((x, -92, 67.6), (4.4, 5, 1), .4, 'CROMO') for x in (2, 24)]
    for q in (1, -1):
        s.tubo([(q * 30, -88, 41), (q * 25, -90, 57)], 1.8, 'CROMO', res=1); s.tubo([(q * 18, -96, 41), (q * 27, -94, 57)], 1.8, 'CROMO', res=1); s.tubo([(q * 40, -104, 59), (q * 46, -104, 64), (q * 46, -80, 64), (q * 40, -80, 59)], 1.3, 'CROMO', res=5); s.placa(redondo([(-106, 53), (-78, 53), (-80, 72), (-108, 76)], 3), 1.6, 'DET', (q * 44, 0, 0), (90, 0, 90)) if False else None
        s.saida((q * 9, -112, 17), 4.6, 'CROMO', fogo=False)
    s.tubo([(38, -92, 60), (38, -92, 106), (32, -92, 109), (28, -92, 106)], 1.1, 'CROMO', res=5); s.p(esfera((27.6, -92, 97), (5, 2.4, 7.4), 18, 12), 'VIDROC'); s.p(esfera((27.6, -92, 95), (4.2, 1.9, 5), 18, 12), 'FAROLIN'); s.tubo([(27.6, -92, 90), (24, -86, 78), (12, -84, 70)], .5, 'FAROLIN', res=5)
    # garrafas de oxigénio e mala
    for q in (1, -1): s.p(cil((q * 28, -76, 45), 5, 24, rot=(90, 0, 0), v=22), 'VERDF' if q > 0 else 'BRANCO'); s.esf((q * 28, -64, 45), 5, 'VERDF' if q > 0 else 'BRANCO', 20, 10); s.p(cil((q * 28, -58, 45), 1.8, 4, rot=(90, 0, 0), v=12), 'OURO')
    s.caixa((0, -76, 48), (24, 16, 13), 2.2, 'DET'); cruz(s, (0, -84.6, 48), 4.6, 'BRANCO', (90, 0, 0), .8); s.tubo([(-5, -76, 54.4), (0, -76, 58), (5, -76, 54.4)], 1.1, 'PRETO')
    s.dec([(-47, 29), (47, 29), (45, 35), (-45, 35)], 't', 'PRETOB', off=.3); s.df([(28, 30.4), (45, 30.4), (44, 33.6), (28, 33.6)], 'FAROLIN', 't', off=.6); s.df([(17, 30.4), (26.6, 30.4), (26.6, 33.6), (17, 33.6)], 'NEON', 't', off=.6); s.letra('SOS', 't', 0, 32, 6, 'BRANCO', off=.7); [s.df([(4 + k * 8, 20), (8 + k * 8, 20), (13 + k * 8, 27), (9 + k * 8, 27)], 'DET', 't', off=.3) for k in range(5)]; s.difusor(-110, 76, 7.4, vivo='DET')
    s.saia(48, vivo='DET'); s.parabrisas(17, 56, 13, 46, curva=13); s.espelhos(13, 45, m='DET'); s.banco('BANCO', 'DET'); s.volante(d='DET'); s.rodas('dupla', 'JANTE', 'PRETOB', 'DET')

@kart('MECHA', 'hipercarros de pista a meio da transformação em robô', corpo='1d3f96', det='ff7a1a', escuro='141a2c', jante='c9d2de', neon='35e6ff', metalico=.55)
def k_mecha(s):
    s.M['BRA'] = s.cor('blind_clara', 'eef2f7', .2, .22); s.M['ACO2'] = s.cor('aco_escuro', '3e4759', .85, .3)
    c = s.casco([(-100, 28, 14, 34, 28, 33, 42, 26, 44, 44), (-76, 32, 9, 38, 26, 36, 45, 28, 46, 46), (-44, 35, 7, 41, 23, 39, 40, 34, 40, 40), (-6, 35, 7, 40, 21, 39, 36, 35, 36, 36), (28, 34, 7, 39, 20, 37, 35, 28, 37, 38), (58, 25, 8, 29, 20, 27, 33, 16, 35, 36), (88, 20, 9, 23, 17, 21, 26, 11, 28, 29.5), (112, 15, 10, 18, 14.6, 16.6, 19, 8, 20.4, 21.4)], r=(1, 1.4, .7, 1), arco=(5, 3), ang=18, re=1.2)
    s.habit(larg=42, rr=6, borda='DET'); s.fundo('ACO2', 60)
    # guarda-lamas = ombros e joelhos em placas sobrepostas por cima das rodas
    for (y0, z0, R, W, x), esc_ in ((RF, 1.), (RT, 1.12)):
        for q in (1, -1):
            def arco_(r0, r1, a0, a1, x0, x1, m, n=5, enc=.93):
                A = [(y0 + r0 * math.cos(rd(a)), z0 + r0 * math.sin(rd(a))) for a in np.linspace(a0, a1, n)]; B = [(y0 + r1 * math.cos(rd(a)), z0 + r1 * math.sin(rd(a))) for a in np.linspace(a0, a1, n)]
                for i in range(n - 1): blindagem(s, [B[i], B[i + 1], A[i + 1], A[i]], x0, x1, m, q, 2, enc, b=.35)
            r = R + 3; X = x + W / 2 + 2.4
            arco_(r, r + 9, -4, 58, 27, X, 'CORPO', 4); arco_(r + 1, r + 12, 62, 122, 27, X + 1.5, 'BRA', 4); arco_(r, r + 9, 126, 186, 27, X, 'CORPO', 4); arco_(r + 8, r + 11, 20, 52, 30, X - 4, 'DET', 3); arco_(r + 8, r + 11, 132, 166, 30, X - 4, 'DET', 3)
            s.fio([(q * (X + .3), y0 + (r + .8) * math.cos(rd(a)), z0 + (r + .8) * math.sin(rd(a))) for a in range(2, 181, 8)], .75, 'NEON'); [s.p(cil((q * (X + .8), y0 + (r + 6.6) * math.cos(rd(a)), z0 + (r + 6.6) * math.sin(rd(a))), 1.3, 1, rot=(0, 90, 0), v=6), 'METAL') for a in (74, 110)]
            pistao(s, (q * 24, y0 - 6, z0 + 14), (q * 34, y0, z0 + 2), 2.2)
    # frente: peito de robô baixo com reator em V, mandíbula e olhos
    for q in (1, -1):
        blindagem(s, [(66, 10), (70, 26), (92, 25), (116, 17), (118, 9), (100, 6)], 17, 40, 'CORPO', q, 5, .8, vivo=None, b=.6); blindagem(s, [(78, 22), (80, 31), (100, 26), (112, 19), (104, 17)], 16, 35, 'BRA', q, 5, .74, b=.6); blindagem(s, [(104, 6), (106, 13), (122, 11), (124, 5)], 12, 45, 'DET', q, 4, .8, b=.4)
        o = s.placa([(q * a, b) for a, b in ((8, 17.6), (30, 22.8), (31, 25.4), (24, 24.6), (9, 20))][::q], 3, 'NEON', (0, 113.4, 0), (90, 0, 0), .3, 20); o.rotation_euler[2] = rd(-q * 18); [s.caixa((q * (22 + k * 5), 118.6 - k * 1.4, 9), (3, 3, 5), .5, 'ACO2', seg=1) for k in range(4)]
        s.placa([(q * a, b) for a, b in ((2, 0), (9, 3), (27, 22), (28, 28), (19, 20), (4, 8))][::q], 2, 'DET', (0, 106, 24), (52, 0, 0), .5, 20)
    s.torno([(9, -2), (9, 2), (7.6, 3.6), (6, 2), (0, 2)], 'ACO2', (0, 76, 33.4), (-14, 0, 0), 6, 20); s.torno([(5.8, 2.2), (4, 4), (0, 5)], 'NEON', (0, 76, 33.4), (-14, 0, 0), 6, 20); s.placa([(-3, 0), (3, 0), (2, 19), (0, 22), (-2, 19)], 3, 'DET', (0, 104, 25), (112, 0, 0), .6, 20)
    for q in (1, -1): s.dec([(q * a, b) for a, b in ((12, 34), (30, 32), (24, 54), (14, 58))], 'c', 'BRA', off=1.4); [s.dec([(q * (15 + k * .2), 37 + k * 4.6), (q * (26 - k), 36 + k * 4.6), (q * (26 - k), 38.4 + k * 4.6), (q * (15 + k * .2), 39.4 + k * 4.6)], 'c', 'FENDA', off=1.7) for k in range(4)]
    # lados: antebraços com punho, painéis e núcleo exposto
    for q in (1, -1):
        blindagem(s, [(-40, 12), (-38, 28), (-22, 35), (18, 33), (32, 22), (30, 11), (10, 8), (-30, 8)], 38, 49, 'CORPO', q, 4, .82, b=.6); blindagem(s, [(-30, 19), (-24, 30), (10, 29), (20, 21), (8, 15), (-24, 15)], 40, 52, 'BRA', q, 3, .8, b=.5); s.caixa((q * 52, -5, 21.6), (1, 22, 2.4), .4, 'NEON'); [s.caixa((q * 50.4, 22 - k * 0 + k * 3, 14 + k * 2), (1.4, 1.6, 6), .3, 'DET', rot=(-40, 0, 0), seg=1) for k in range(3)]
        s.letra
        # punho cerrado à frente da roda traseira? não: propulsores e asas nas costas
        tubeira(s, (q * 19, -106, 46), (90, 0, 0), 11, 13); s.torno([(5, 0), (6.4, 5), (3.4, 14), (0, 24)], 'NEON', (q * 19, -109, 46), (90, 0, 0), 14)
        for k, (l, a) in enumerate(((52, 38), (44, 14), (34, -10))):
            b = V((q * 26, -76 - k * 7, 48 - k * 3)); e = b + V((q * l * math.cos(rd(a)) * .62, -l * .5, l * math.sin(rd(a)) + 14)); d = (e - b); lat = V((0, 1, 0)).cross(d).normalized(); w = V((0, 1, 0)) * 7.4 + V((0, 0, 1)) * 1
            VV = [b - w * .5 , b + w * .8, b.lerp(e, .55) + w * 1.1, e, b.lerp(e, .7) - w * .7]; o = s.malha([v + lat * u for u in (-1.1, 1.1) for v in VV], [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)] + [(i, (i + 1) % 5, 5 + (i + 1) % 5, 5 + i) for i in range(5)], ('CORPO', 'BRA', 'DET')[k], 20); s.fio([VV[1] , VV[2], VV[3]], .7, 'NEON'); s.tubo([b + V((-q * 8, 0, -4)), b], 2.6, 'ACO2', res=1)
        s.saida((q * 9, -106, 24), 4, 'ACO2', rot=(90, 0, 0), fogo=False); pistao(s, (q * 14, -64, 42), (q * 22, -92, 52), 2)
    s.dec([(-32, 28), (32, 28), (30, 32), (-30, 32)], 't', 'PRETOB', off=.3); s.dec([(-31, 29.4), (31, 29.4), (30.6, 30.8), (-30.6, 30.8)], 't', 'NEON', off=.7); s.difusor(-104, 62, 7, 'ACO2', vivo='DET')
    # cabeça de robô no arco, atrás do piloto
    H = V((0, -64, 78)); s.tubo([(-20, -60, 38), (-19, -62, 62), (-10, -64, 69), (10, -64, 69), (19, -62, 62), (20, -60, 38)], 2.6, 'ACO2', res=3, lados=6)
    for q in (1, -1): blindagem(s, [(-74, 70), (-75, 82), (-68, 90), (-58, 90), (-53, 84), (-52, 76), (-55, 70)], -.2, 9.4, 'BRA', q, 4, .74, b=.5); blindagem(s, [(-60, 84), (-58, 89), (-50, 87), (-50, 83)], -.1, 8.6, 'CORPO', q, 3, .8, b=.3); s.placa([(q * a, b) for a, b in ((1, 0), (7, 1.4), (7.4, 3.6), (1, 2))][::q], 1.6, 'NEON', (0, -51.4, 79.4), (90, 0, 0), .2); s.placa([(q * a, b) for a, b in ((0, 0), (5, 1), (19, 17), (20, 22), (12, 14), (0, 5))][::q], 1.8, 'DET', (0, -50.6, 88), (80, 0, 0), .4, 20); s.torno([(4, 0), (4, 2.4), (2.6, 3.4), (0, 3.4)], 'ACO2', (q * 9, -64, 79), (0, 90 * q, 0), 18); s.tubo([(q * 12, -65, 80), (q * 13, -68, 98)], .9, 'METAL', raios=[1, .4], res=1)
    s.placa([(-4.6, 0), (4.6, 0), (3, -7), (-3, -7)], 4, 'DET', (0, -51.4, 77.4), (90, 0, 0), .6, 20)
    s.parabrisas(17, 48, 11, 42, 'VIDROC', 'NEON', curva=8); s.banco('BANCO', 'NEON', cinto='DET'); s.volante(d='NEON'); s.rodas('y', 'JANTE', 'PRETOB', 'DET')

@kart('TRONO DE SOMBRAS', 'carros fúnebres góticos e hot rods de caveira', corpo='150e20', det='8a3cff', escuro='0a0610', jante='2a2036', neon='b04aff', metalico=.6)
def k_sombras(s):
    c = s.casco([(-112, 40, 16, 47, 28, 45, 40, 32, 43, 44), (-88, 46, 9, 53.5, 26, 51, 43, 32, 45, 46), (-64, 48, 7, 54.5, 26, 51, 43, 34, 43, 44), (-34, 44, 6.5, 47, 22, 46, 37, 38, 38, 38), (0, 42, 6.5, 44, 21, 43, 34.5, 37, 36, 36.5), (30, 42, 6.5, 47, 22, 43, 37, 26, 38, 40), (58, 45, 6.5, 53, 22, 48, 39, 18, 38, 42), (88, 40, 8, 48, 20, 42, 33, 13, 35, 39.5), (112, 24, 12, 30, 20, 26, 28, 9, 31, 34)], r=(2, 3, 1, 2), arco=(26, 8), rake=(-.1, 0), ang=24, re=1.6)
    s.cavas(); s.habit(larg=42, borda='NEON'); s.fundo('CARB'); s.flare('f', 'CORPO', 1.8, 8, False, borda='NEON'); s.flare('t', 'CORPO', 1.8, 9, False, borda='NEON')
    # grelha de catedral com caveira em cima
    G = [(-13, 8), (13, 8), (14, 26), (8, 36), (0, 43), (-8, 36), (-14, 26)]; s.placa(G, 6, 'DETESC', (0, 111, 0), (86, 0, 0), .8, 24); s.placa([(x * .8, 10.4 + (z - 8) * .83) for x, z in G], 1.4, 'NEON', (0, 114, 0), (86, 0, 0), .1); [s.caixa((x, 115.4, 9 + (24 - abs(x) * .7) / 2 + 1), (1.3, 1.6, 27 - abs(x) * 1.1), .4, 'PRETOB', seg=1) for x in (-8, -4, 0, 4, 8)]; s.fio([(x, 112.4 - (z - 25) * .07 + 3, z) for x, z in G + G[:1]], .7, 'CROMO')
    K_ = V((0, 105, 48)); s.esf(K_, (8.4, 9, 8), 'LOUCA', 28, 16); s.caixa(K_ + V((0, 5.4, -7.4)), (9.4, 7, 7), 2, 'LOUCA'); [s.esf(K_ + V((q * 3.5, 7.0, -1)), (2.7, 2.6, 2.7), 'FENDA', 14, 9) for q in (1, -1)]; [s.esf(K_ + V((q * 3.5, 9.0, -1)), 1.1, 'NEON', 12, 7) for q in (1, -1)]; s.placa([(-1.2, 0), (1.2, 0), (0, 2.6)], 1.4, 'FENDA', K_ + V((0, 8.8, -5.6)), (90, 0, 0), .1); [s.caixa(K_ + V((-3.6 + k * 1.44, 9, -9)), (1.1, 1, 2.8), .3, 'BRANCO', seg=1) for k in range(6)]; s.coroa(K_ + V((0, -1, 5.6)), 7.4, 8, 'DETESC', 6, rot=(8, 0, 0))
    for q in (1, -1):
        s.tubo([K_ + V((q * 6, -3, 4)), K_ + V((q * 17, -8, 9)), K_ + V((q * 21, -16, 22)), K_ + V((q * 15, -20, 34))], 2.4, 'DETESC', raios=[1.3, 1, .7, .06], res=8, lados=7)
        s.df([(20, 19), (30, 22), (41, 27), (40, 30), (30, 27), (20, 23)], 'PRETOB', off=.35, aro='CROMO', ra=.35) if q > 0 else None; s.df([(22, 20.4), (31, 23.4), (39.6, 28), (30, 25.4)], 'NEON', off=.8) if q > 0 else None
        # janelas ogivais nos lados e espinhos nos guarda-lamas
        d = 'd' if q > 0 else 'e'
        for y in (-32, -18, -4, 10): P = [(y - 4.6, 13), (y + 4.6, 13), (y + 4.6, 23), (y + 2.6, 28), (y, 31.5), (y - 2.6, 28), (y - 4.6, 23)]; s.dec(P, d, 'NEON', off=.3, aro='DETESC', ra=.9); s.junta([(y, 13), (y, 31)], d, .5, 'PRETOB', off=.6); s.junta([(y - 4.6, 21), (y + 4.6, 21)], d, .5, 'PRETOB', off=.6)
        for (yy, zz) in ((74, 0), (62, 0), (50, 0), (-52, 0), (-66, 0), (-80, 0), (-94, 0)): p, n = s.proj(q * 45, yy, 'c'); e = [math.degrees(t) for t in (n + V((q * .3, -.6, .5))).normalized().to_track_quat('Z', 'Y').to_euler()]; s.p(cil(p + n * 3, 2.1, 9, rot=e, v=5, r2=.1), 'DETESC')
        s.saia
        # candelabros
        B = V((q * 37, -92, 44)); s.torno([(5, 0), (3, 2), (1.6, 5), (2.4, 9), (1.4, 14), (1.8, 26), (0, 26)], 'DETESC', B, (0, 0, 0), 18)
        for u, h in ((-1, 0), (0, 5), (1, 0)): t = B + V((q * 0 + u * 7.6, 0, 27 + h)); s.tubo([B + V((0, 0, 17)), B + V((u * 5, 0, 17)), t], 1, 'DETESC', res=5); s.torno([(2.8, 0), (3.2, 1.4), (1.7, 1.6), (1.7, 9), (0, 9.4)], 'LOUCA', t, (0, 0, 0), 16); s.torno([(.8, 0), (1.5, 2.2), (.6, 5), (0, 7)], 'NEON', t + V((0, 0, 9.6)), (0, 0, 0), 12)
        s.saida((q * 25, -117, 14), 4.4, 'DETESC', fogo=False); s.torno([(3, 0), (4, 5), (2, 14), (0, 23)], 'NEON', (q * 25, -118, 14), (90, 0, 0), 14)
    # trono: espaldar ogival com vitral e pináculos, garras a segurar
    P = [(-20, 0), (20, 0), (21, 34), (15, 50), (6, 60), (0, 74), (-6, 60), (-15, 50), (-21, 34)]; s.placa(P, 5, 'CORPO', (0, -62, 38), (90, 0, 0), 1.2, 24); s.fio([(x, -59, 38 + z) for x, z in P[2:]], 1.2, 'DET' if False else 'DETESC')
    s.placa([(x * .72, 32 + (z - 32) * .74) for x, z in P[2:-1] + [P[-1]]], 5.6, 'NEON', (0, -62, 38), (90, 0, 0), .2); [s.tubo([(0, -58.6, 38 + 40), (13.4 * math.sin(a), -58.6, 38 + 42 + 14 * math.cos(a))], .7, 'PRETOB', res=1) for a in np.linspace(-1.9, 1.9, 7)]; s.toro((0, -58.8, 78), 5, 1.1, 'PRETOB', (90, 0, 0)); s.esf((0, -58.6, 78), 2.4, 'GEMA', 14, 8)
    for q in (1, -1): s.torno([(3.4, 0), (2.6, 4), (2.6, 40), (3.8, 43), (3, 47), (1.4, 60), (0, 70)], 'DETESC', (q * 22, -62, 36), (0, 0, 0), 8, 20); [s.p(cil((q * (22 + 3.2 * math.cos(a)), -62 + 3.2 * math.sin(a), 82), .9, 6, v=5, r2=.1), 'DETESC') for a in (0, 1.57, 3.14, 4.71)]
    # capa rasgada de sombras
    g = random.Random(3); VV = []
    for i in range(6):
        t = i / 5
        for k in range(17): u = k / 8 - 1; VV.append((u * (20 + 24 * t), -65 - 58 * t, 76 - 44 * t ** .8 + 2.4 * math.sin(k * 1.9 + i * .5) * t - (g.uniform(0, 11) if i == 5 else 0)))
    o = s.malha(VV, [(i * 17 + j, i * 17 + j + 1, (i + 1) * 17 + j + 1, (i + 1) * 17 + j) for i in range(5) for j in range(16)], None, 60, 'capa', add=False); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = 1.1; aplicar(o); [o.data.materials.append(s.M[m]) for m in ('ESC', 'DET')]
    for p in o.data.polygons: p.material_index = 1 if p.center.y < -108 else 0
    s.p(o, None, 60)
    s.jl([(-44, 10), (34, 10)], r=.8, m='NEON', off=.2); s.junta([(0, 28), (0, 98)], 'c', 1, 'DETESC', off=.2); s.df([(8, 34), (18, 32), (15, 62), (7, 74)], 'FENDA', 'c', off=.25, aro='NEON', ra=.45); s.df([(28, 26), (42, 27), (40, 35), (30, 35)], 'FAROLIN', 't', off=.5, aro='DETESC'); s.difusor(-114, 76, 7, vivo='NEON'); s.lip(106, 92, 4.4, 24, 26, vivo='NEON'); s.saia(47, vivo='NEON')
    s.parabrisas(17, 48, 12, 48, 'VIDRO', 'DETESC', curva=11); s.banco('BANCO', 'NEON'); s.volante(m='DETESC', d='NEON'); s.rodas('y', 'JANTE', 'PRETOB', 'NEON')

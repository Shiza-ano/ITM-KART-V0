from chapa import *

@kart('JDM 09', 'coupés japoneses dos anos 90 com kit largo de Time Attack', corpo='d8141f', det='f4f6f8', escuro='14151a', jante='e8b43a', neon='ff3060')
def k_jdm(s):
    c = s.casco([(-106, 46, 12, 51, 26, 50, 36, 40, 40, 41), (-92, 48, 9, 53, 25, 51, 38, 40, 41, 41.5), (-68, 49, 8, 54, 26, 51, 39, 39, 41, 41), (-40, 47, 7, 50, 24, 48, 36, 40, 38, 38), (-5, 47, 7, 49, 23, 47, 34, 40, 36, 36), (28, 48, 7, 50, 23, 48, 34, 40, 36.5, 37),
                 (58, 49, 7, 53, 22, 51, 33, 38, 33, 34.5), (84, 47, 7, 51, 18, 49, 28, 36, 28.5, 30.5), (100, 44, 8, 48, 16, 46, 24, 34, 25, 26.5)], arco=(17, 5), rake=(-.15, .12))
    s.cavas(); s.habit(); s.fundo()
    s.flare('f', 'CORPO', 2.2, 9); s.flare('t', 'CORPO', 2.4, 10)
    # frente: boca enorme com intercooler, faróis rasgados com 2 projetores
    s.grelha([(-31, 9), (31, 9), (27, 19.5), (-27, 19.5)], 'f', 6, lam='METAL', aro='PRETOB'); s.df([(35, 9.5), (45, 10.5), (44.5, 17), (36, 18.5)], 'FENDA', r=1.5, aro='PRETOB')
    s.df([(20, 22.4), (45.5, 19.6), (46.6, 23), (43, 25.2), (23, 25.4)], 'PRETOB', off=.35, r=1, aro='CROMO', ra=.3)
    for q in (1, -1):
        for x in (28, 37): p, n = s.proj(q * x, 23 - (x - 28) * .07, 'f'); s.farol(p.x, p.y - .6, p.z, 1.75, 'LED', 'CROMO', rot=(-86, 0, -q * 14), fundo=1)
        p, n = s.proj(q * 9, 22.4, 'f')
    s.df([(20.5, 21.6), (45.6, 18.8), (45.8, 19.5), (20.6, 22.3)], 'LED', off=.6)
    s.lip(103, 104, 4.6, 26, 16, vivo='DET'); 
    # capô com saída em V, riscas e juntas
    s.dec([(-15, 52), (15, 52), (11, 70), (-11, 70)], 'c', 'FENDA', r=2, aro='CARB', ra=.8); [s.junta([(-13 + k * .8, 55.5 + k * 4), (13 - k * .8, 55.5 + k * 4)], 'c', .9, 'CARB', off=.6) for k in range(4)]
    s.junta([(-36, 27), (-33, 60), (-29, 88), (0, 95), (29, 88), (33, 60), (36, 27)], 'c'); [s.p(cil(s.proj(q * 24, 84, 'c')[0], 1.6, .8, rot=(-8, 0, 0), v=16), 'CROMO') for q in (1, -1)]
    s.df([(20, 24), (30, 24), (25, 92), (17, 95)], 'DET', 'c', off=.2)
    # lados: porta, puxador, friso, saia e número
    s.jl([(26, 34), (24, 20), (22, 10), (-36, 10), (-39, 22), (-38, 35)]); s.jl([(-46, 30), (26, 27.5)], r=.45, m='PRETOB'); s.dl(ret(-31, 25.4, -23, 28, 1), 'PRETOB', off=.6)
    s.dl([(-44, 12), (30, 12), (38, 17), (-44, 21)], 'DET', off=.2); s.dl(arc(-6, 22, 9.5, 0, 345, 23), 'PRETOB', off=.45); s.dl(arc(-6, 22, 8.6, 0, 345, 23), 'BRANCO', off=.6)
    s.lados(lambda q, d: s.letra('09', d, -6, 22, 13, 'PRETOB', off=.85)); s.saia(50, vivo='DET')
    # traseira: 4 farolins redondos, difusor, escapes, aileron pescoço de cisne
    s.dec(ret(-44, 24.5, 44, 35, 3), 't', 'PRETOB', off=.3, r=2)
    for q in (1, -1):
        for x, rr in ((36, 4.7), (25, 4.3)):
            p, n = s.proj(q * x, 30, 't'); s.torno([(rr, 0), (rr, 1.6), (rr * .84, 1.8), (rr * .8, .9)], 'CROMO', p, (90, 0, 0), 32); s.torno([(rr * .82, .9), (rr * .5, 1.5), (0, 1.6)], 'FAROLIN', p, (90, 0, 0), 28); s.torno([(rr * .36, 1.4), (rr * .3, 2), (0, 2.1)], 'LUZ', p, (90, 0, 0), 20)
        s.saida((q * 20, -112, 13), 4.2, 'CROMO', c=12)
    s.letra('ITM', 't', 0, 30, 9, 'CROMO', off=.7); s.saida((q * 29, -111, 13), 3.4, c=12); s.dec(ret(-13, 14, 13, 20, 1), 't', 'BRANCO', off=.4); s.letra('JDM-09', 't', 0, 17, 5, 'PRETOB', off=.6)
    s.difusor(-110, 78, 8, vivo='DET'); s.aileron(-100, 72, 100, 18, 'CARB', 'CORPO', (-90, 40), 27, vivo='DET')
    s.junta([(-38, -72), (-36, -100), (36, -100), (38, -72)], 'c'); s.dec(ret(-16, -92, 16, -70, 3), 'c', 'FENDA', aro='CARB', r=2); [s.junta([(-14, -89 + k * 4), (14, -89 + k * 4)], 'c', .9, 'CARB', off=.6) for k in range(5)]
    s.parabrisas(17, 58, 12, 48); s.espelhos(12, 45); s.gaiola(-60, 36, 28, 21, 'DET'); s.banco('BANCO', 'DET'); s.volante(); s.rodas('te', 'JANTE', 'JANTE', 'DET')

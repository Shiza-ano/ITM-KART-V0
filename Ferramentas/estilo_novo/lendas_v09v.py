# v0.9v · LENDAS REFEITOS por nós (sem malhas da IA): TACO (melhorado), PIZZA, JDM 09, TRONO (mais detalhe),
# PESADELO (jato imponente) e KART ITM COROA (o LENDA mais trabalhado do jogo).
# Usa as ajudas do karts_garagem.py (registar(globals()) chamado lá no fim). Medidas em cm, X direita, Y frente, Z cima.
# Rodas (pivôs): frente y 58,6 r 13,75 · trás y -68,1 r 16,3 · x ±40,4. No jogo os LENDA têm rodas 20% maiores.
import math, random
from mathutils import Vector, Quaternion


def registar(g):
    globals().update({k: v for k, v in g.items() if not k.startswith('__')})


# ------------------------------------------------------------------ ajudas
def orientar(o, n, extra_rot=None):
    """roda o objeto (já com a escala aplicada) para o eixo Z local apontar para n"""
    o.rotation_mode = 'QUATERNION'
    q = Vector((0, 0, 1)).rotation_difference(Vector(n).normalized())
    if extra_rot is not None: q = q @ Quaternion((0, 0, 1), extra_rot)
    o.rotation_quaternion = q
    ativo(o); bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    return o


def placa_lado(pts, esp, loc, nome='placaLado'):
    """v0.9x: placa vertical virada para os lados: pts = (u ao longo do kart, v para cima); igual dos dois lados"""
    o = placa(pts, esp, nome); o.rotation_euler = (math.radians(90), 0, math.radians(90)); ativo(o)
    bpy.ops.object.transform_apply(rotation=True); o.location = loc; ativo(o); bpy.ops.object.transform_apply(location=True)
    return o


def malha(nome, vs, fs):
    me = bpy.data.meshes.new(nome); me.from_pydata(vs, [], fs); me.update()
    o = bpy.data.objects.new(nome, me); bpy.context.collection.objects.link(o)
    return o


def solidificar(o, esp, off=0.0):
    md = o.modifiers.new('sol', 'SOLIDIFY'); md.thickness = esp; md.offset = off; md.use_even_offset = True
    aplicar(o); return o


def grelha(nome, nu, nv, f):
    """superfície a partir de f(i/nu, j/nv) -> (x, y, z)"""
    vs = [f(i / nu, j / nv) for i in range(nu + 1) for j in range(nv + 1)]
    fs = [(i * (nv + 1) + j, (i + 1) * (nv + 1) + j, (i + 1) * (nv + 1) + j + 1, i * (nv + 1) + j + 1) for i in range(nu) for j in range(nv)]
    return malha(nome, vs, fs)


def pino(M, P, a, b, r, m, r2=None):
    """cilindro (ou cone) de a até b"""
    a, b = Vector(a), Vector(b); d = b - a
    o = cil((a + b) / 2, r, d.length, v=16, r2=r2)
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    ativo(o); bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    return P(o, m, 30)


def espiral(M, P, c, r0, voltas, raio, m, plano='XZ', s=1, nome='voluta'):
    """voluta (espiral) de ouro no plano indicado"""
    pts = []
    n = int(voltas * 14)
    for k in range(n + 1):
        t = k / n; a = t * voltas * 2 * math.pi; r = r0 * (1 - 0.8 * t)
        u, v = math.cos(a) * r * s, math.sin(a) * r
        pts.append((c[0] + u, c[1], c[2] + v) if plano == 'XZ' else ((c[0], c[1] + u, c[2] + v) if plano == 'YZ' else (c[0] + u, c[1] + v, c[2])))
    P(tubo(pts, raio, nome, raios=[1.0 - 0.6 * k / n for k in range(n + 1)]), m, 40)


def pintas(M, P, pts_normais, tam, m, achatar=0.25, seed=1):
    random.seed(seed)
    for (p, n) in pts_normais:
        s = tam * random.uniform(0.6, 1.2)
        o = esfera((0, 0, 0), (s, s * random.uniform(0.6, 1.0), s * achatar), 10, 6)
        orientar(o, n, random.uniform(0, 3.14)); o.location = p; P(o, m, 30)


# ================================================================== TACO LENDA (melhorado)
def taco_ponto(u, v, yc, Rd, Rf, z0, fmax):
    """tortilha dobrada: u ao longo do kart, v de lado a lado (|v| <= Rd); devolve ponto e normal de fora"""
    f = fmax * v / Rd
    p = Vector((Rf * math.sin(f), yc + u, z0 + Rf * (1 - math.cos(f))))
    n = Vector((math.sin(f), 0, -math.cos(f)))
    return p, n


def k_taco_lenda(M, P):
    """v0.9v TACO LENDA: tortilha a sério (dobrada em U, mais alta ao meio, borda ondulada e pintas tostadas dos dois
    lados), o piloto vai SENTADO DENTRO do taco; recheio à frente e atrás (carne, alface aos folhos a sair pela borda,
    tomate aos cubos, queijo ralado, natas e rodelas de jalapeño), sombreiro com faixa aos ziguezagues e pompons,
    faróis de lima, escapes em malagueta com chamas, molho picante como nitro, asa em nacho com salsa e néon."""
    yc, Rd, Rf, z0, fm = 10.0, 102.0, 28.0, 11.0, math.radians(100)
    chassis_preto(M, P)
    # --- a tortilha (superfície ondulada na borda, com espessura)
    def sup(a, b):
        u = (a * 2 - 1) * Rd * 0.995
        vm = math.sqrt(max(0.0, Rd * Rd - u * u))
        th = math.atan2(b * 2 - 1, a * 2 - 1)
        vm *= 1 + 0.03 * math.sin(16 * th)
        v = (b * 2 - 1) * vm
        p, n = taco_ponto(u, v, yc, Rd, Rf, z0, fm)
        return tuple(p)
    t = grelha('tortilha', 90, 40, sup); solidificar(t, 2.8, 0)
    P(t, M['TORT'], 60)
    random.seed(11)
    fora, dentro = [], []
    for k in range(70):
        u = random.uniform(-Rd * 0.85, Rd * 0.85); vm = math.sqrt(Rd * Rd - u * u)
        v = random.uniform(-vm * 0.92, vm * 0.92)
        if abs(v) < vm * 0.12: continue
        p, n = taco_ponto(u, v, yc, Rd, Rf, z0, fm)
        fora.append((p + n * 1.45, n))
        if k % 2: dentro.append((p - n * 1.45, -n))
    pintas(M, P, fora, 2.6, M['TORT_ESC'], 0.25, 3)
    pintas(M, P, dentro, 2.2, M['TORT_ESC'], 0.25, 4)
    # --- banco (com pedestal) e volante dentro do taco
    P(caixa((0, -38, 15), (26, 26, 8), 2), M['PRETO'])
    banco(M, P, -38, 21.5, larg=36); volante(M, P, 4, 47)
    P(caixa((0, 10, 30), (22, 10, 10), 3, rot=(-20, 0, 0)), M['PRETO'])
    # --- recheio (zona da frente e de trás)
    def recheio(u0, u1, seed, chapeu=False):
        random.seed(seed)
        for k in range(int((u1 - u0) / 7)):
            u = u0 + (k + 0.5) * (u1 - u0) / int((u1 - u0) / 7)
            fe = fm * math.sqrt(max(0, 1 - (u / Rd) ** 2))
            zt = z0 + Rf * (1 - math.cos(fe * 0.8))
            w = Rf * math.sin(fe * 0.8) * 0.92
            P(esfera((0, yc + u, (zt + z0) / 2 + 2), (w, 5.5, (zt - z0) / 2 + 1), 16, 8), M['CARNE'], 30)
            # alface aos folhos a sair por cima da borda (dos dois lados)
            for s in (1, -1):
                pe, ne = taco_ponto(u, s * Rd * math.sqrt(max(0, 1 - (u / Rd) ** 2)) * 0.9, yc, Rd, Rf, z0, fm)
                for j in range(2):
                    q = esfera((0, 0, 0), (random.uniform(3.5, 5), random.uniform(4, 5.5), 1.3), 10, 6)
                    orientar(q, (s * 0.6, 0, 0.8), random.uniform(0, 3)); q.location = pe - ne * 3 + Vector((0, j * 3.5 - 1.7, 2.2 + j))
                    P(q, M['ALF'], 30)
            for j in range(3):
                x = random.uniform(-w * 0.7, w * 0.7); y = yc + u + random.uniform(-3, 3); z = zt + random.uniform(0.5, 2.5)
                r_ = random.random()
                if r_ < 0.4: P(caixa((x, y, z), (3.4, 3.4, 3.0), 0.8, rot=(random.uniform(0, 40), random.uniform(0, 40), random.uniform(0, 90)), seg=2), M['VERM'])
                elif r_ < 0.75: P(esfera((x, y, z + 0.5), (0.9, 5, 0.9), 8, 6, rot=(random.uniform(-20, 20), 0, random.uniform(0, 180))), M['MOST'])
                else: P(toro((x, y, z + 0.6), 2.4, 0.9, rot=(random.uniform(-15, 15), random.uniform(-15, 15), 0), seg=16, mseg=6), M['PIMENTO'])
        # natas em espiral
        u = (u0 + u1) / 2 + (8 if not chapeu else -14); fe = fm * math.sqrt(max(0, 1 - (u / Rd) ** 2)); zt = z0 + Rf * (1 - math.cos(fe * 0.8))
        for j, (r_, h) in enumerate(((5.5, 0), (4.2, 2.6), (2.8, 4.8), (1.4, 6.5))):
            P(esfera((2, yc + u, zt + 2 + h), (r_, r_, 2.2), 16, 8), M['BRANCO'], 30)
    recheio(14, 92, 5, True)
    recheio(-92, -66, 6)
    # --- sombreiro no recheio da frente
    sy, sz = 66, 46
    aba = cil((0, sy, sz), 24, 1.6, v=56, rot=(-8, 0, 0)); P(aba, M['PALHA'])
    P(toro((0, sy - 0.4, sz + 2.4), 24, 2.2, rot=(-8, 0, 0), seg=56, mseg=10), M['PALHA'])
    P(cil((0, sy + 0.9, sz + 8.5), 9.5, 13, v=40, r2=5.8, rot=(-8, 0, 0)), M['PALHA'])
    P(cil((0, sy + 1.8, sz + 15.2), 5.9, 1.4, v=40, rot=(-8, 0, 0)), M['PALHA'])
    for k in range(18):   # faixa aos ziguezagues (vermelho / verde / amarelo)
        a = k / 18 * 2 * math.pi
        x, y = math.cos(a) * 9.6, math.sin(a) * 9.6
        m_ = (M['VERM'], M['PIMENTO'], M['MOST'])[k % 3]
        P(caixa((x, sy + y * math.cos(math.radians(8)), sz + 3.6 - y * math.sin(math.radians(8)) * 0.15), (3.6, 1.6, 3.2), 0.5, rot=(-8, 0, math.degrees(a) + 90), seg=2), m_)
    for k in range(10):   # pompons pendurados na aba
        a = k / 10 * 2 * math.pi
        x, y = math.cos(a) * 25.5, math.sin(a) * 25.5
        zz = sz + 1.5 - y * math.sin(math.radians(8))
        P(cil((x, sy + y, zz - 2.2), 0.3, 3.6, v=6), M['PALHA'])
        P(esfera((x, sy + y, zz - 4.6), (1.6, 1.6, 1.6), 10, 6), (M['VERM'], M['PIMENTO'], M['MOST'])[k % 3])
    # --- frente: para-choques de ouro, faróis de lima, splitter
    P(caixa((0, 113, 12), (78, 6, 6), 2.5, seg=3), M['OURO'])
    P(caixa((0, 111, 7.5), (70, 12, 2), 0.8, seg=2), M['CARB'])
    for s in (1, -1):
        P(cil((s * 30, 116.5, 14), 6.2, 3.2, rot=(90, 0, 0), v=32), M['PIMENTO'])
        P(cil((s * 30, 118.3, 14), 5.2, 0.6, rot=(90, 0, 0), v=32), M['LUZ'])
        for k in range(4):
            P(cubo((s * 30, 118.7, 14), (0.5, 0.3, 9.6), rot=(0, k * 45, 0)), M['BRANCO'])
        P(caixa((s * 18, 103, 9), (5, 22, 4), 1.2, seg=2), M['PRETO'])
    # --- traseira: malaguetas como escapes (com chamas), para-choques, farolins
    for s in (1, -1):
        mal = tubo([(s * 18, -86, 16), (s * 20, -96, 15), (s * 19, -106, 17), (s * 16, -114, 21)], 4.0, 'malagueta', raios=[1.0, 0.95, 0.7, 0.15])
        P(mal, M['VERM'], 40)
        P(cil((s * 18, -84, 16.5), 3, 4, rot=(90, 0, 0), v=12), M['PIMENTO'])
        P(tubo([(s * 18, -82, 16.5), (s * 18, -79, 19), (s * 16, -77, 22)], 0.9, 'pe'), M['PIMENTO'])
        chama(M, P, (s * 16, -115, 21.5), 16, 3.2, (0, -1, 0.35))
    P(caixa((0, -100, 10), (74, 8, 6), 2), M['OURO'])
    farolins(M, P, -103, 13.5, 30)
    # --- molho picante (nitro) atrás do banco
    for s in (1, -1):
        x = s * 13
        P(cil((x, -60, 34), 4.2, 18, v=24), M['VERM']); P(cil((x, -60, 34), 4.35, 6, v=24), M['BRANCO'])
        P(cil((x, -60, 45), 4.2, 4, v=24, r2=1.8), M['VERM']); P(cil((x, -60, 48.5), 2.0, 3.5, v=16), M['PIMENTO'])
        P(tubo([(x, -60, 25), (x * 0.6, -50, 22)], 0.8, 'mang'), M['METAL'])
    # --- asa em NACHO: chip triangular tostado, com salsa, jalapeños e bordas de ouro
    nacho = placa([(-42, 11), (42, 11), (0, -17)], 2.4, 'nacho')
    nacho.rotation_euler = (math.radians(-6), 0, 0); nacho.location = (0, -104, 63); ativo(nacho)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bevel(nacho, 1.2, 3, 30); P(nacho, M['TORT'], 30)
    random.seed(21)
    for k in range(9):
        x = random.uniform(-22, 22); y = -104 + random.uniform(-8, 8)
        P(esfera((x, y, 64.4 + (y + 104) * 0.1), (random.uniform(2, 3.4),) * 2 + (0.8,), 10, 6), M['TORT_ESC'] if k % 3 else M['KET'])
    for x in (-14, 0, 14): P(toro((x, -100, 65), 2.6, 0.9, rot=(-6, 0, 0), seg=16, mseg=6), M['PIMENTO'])
    for s in (1, -1):
        P(caixa((s * 40, -103, 60), (2.4, 20, 12), 1, seg=2), M['OURO'])
        P(tubo([(s * 15, -82, 28), (s * 15, -92, 46), (s * 15, -102, 62)], 1.6, 'apoio'), M['OURO'])
    neon_baixo(M, P, 26, 170)
    return 'gorda'





# ================================================================== PIZZA LENDA (refeito de raiz)
def k_pizza_lenda(M, P):
    """v0.9v PIZZA LENDA (feito por nós, no espírito do da IA): a carroçaria é uma FATIA grossa com o bico à frente
    — massa, molho e queijo em camadas, queijo a escorrer pelos lados com pingos, pepperoni, azeitonas, manjericão e
    pimento — com a BORDA fofa e tostada atrás (partida ao meio onde o piloto se senta). A fatia sai da CAIXA DA PIZZA
    (cartão com faixa vermelha e toalha aos quadrados), e a tampa aberta da caixa é a ASA, com a fatia desenhada.
    Corta-pizzas no capô, faróis na massa, escapes de ouro com chamas e néon por baixo."""
    chassis_preto(M, P)
    A, B, C = Vector((0, 124, 0)), Vector((-40, -36, 0)), Vector((40, -36, 0))
    cen = (A + B + C) / 3

    def tri(k):
        return [tuple(cen + (q - cen) * k)[:2] for q in (A, B, C)]
    massa = placa(tri(1.0), 10, 'massa'); massa.location.z = 14; ativo(massa); bpy.ops.object.transform_apply(location=True)
    molho = placa(tri(0.975), 1.8, 'molho'); molho.location.z = 19.6; ativo(molho); bpy.ops.object.transform_apply(location=True)
    queijo = placa(tri(0.955), 3.4, 'queijo'); queijo.location.z = 21.6; ativo(queijo); bpy.ops.object.transform_apply(location=True)
    for o in (massa, molho, queijo):
        boole(o, caixa((0, -24, 24), (34, 40, 34), 6), 'DIFFERENCE')     # lugar do piloto
    bevel(massa, 2.4, 3, 40); bevel(molho, 0.8, 2, 40); bevel(queijo, 1.4, 3, 40)
    P(massa, M['PAO'], 40); P(molho, M['KET'], 40); P(queijo, M['MOST'], 40)
    # borda fofa e tostada (duas metades, de cada lado do piloto)
    random.seed(31)
    for s in (1, -1):
        P(tubo([(s * 18, -37.5, 23), (s * 30, -37, 24), (s * 41, -35, 22.5)], 8, 'borda', raios=[0.9, 1.05, 0.9]), M['PAO'], 40)
        P(esfera((s * 18, -37.5, 23), (7.2, 7.2, 7.2), 20, 10), M['PAO']); P(esfera((s * 41.5, -35, 22.5), (7.2, 7.2, 7.2), 20, 10), M['PAO'])
        for k in range(5):
            x = s * (19 + k * 5.4); a = random.uniform(-0.9, 1.1)
            n = Vector((0, -math.cos(a) * 0.7, math.sin(a) + 0.5)).normalized()
            o = esfera((0, 0, 0), (2.2, 1.5, 0.5), 10, 6); orientar(o, n, random.uniform(0, 3)); o.location = (x, -37 + n.y * 8.2, 23.5 + n.z * 8.0); P(o, M['TORT_ESC'])
    # coberturas: pepperoni (com pintas), azeitonas, manjericão, pimento
    for (x, y) in ((0, 100), (-7, 78), (8, 74), (-15, 50), (15, 50), (0, 34), (-24, 18), (24, 16), (-30, -18), (30, -20)):
        P(cil((x, y, 23.9), 6.2, 1.6, v=32), M['SALS'])
        for j in range(3):
            a = j * 2.1 + x
            P(esfera((x + math.cos(a) * 3, y + math.sin(a) * 3, 24.75), (0.9, 0.9, 0.2), 8, 4), M['CARNE'])
    for (x, y) in ((-3, 88), (5, 60), (-10, 28), (13, 34), (-18, 2), (20, 0)):
        P(toro((x, y, 24.0), 2.2, 0.9, seg=16, mseg=6), M['PRETO'])
    for (x, y, r) in ((5, 90, 30), (-9, 62, 120), (17, 4, 60), (-16, 8, 160), (-2, 46, 10)):
        P(esfera((x, y, 24.1), (2.2, 4.6, 0.5), 10, 6, rot=(0, 0, r)), M['ALF'])
        P(cubo((x, y, 24.4), (0.3, 7, 0.3), rot=(0, 0, r)), M['PIMENTO'])
    for (x, y) in ((-5, 42), (9, 20), (-26, -2), (26, -6)):
        P(toro((x, y, 24.0), 2.6, 0.7, seg=16, mseg=6), M['PIMENTO'])
    # queijo a escorrer pelos lados (pingos de tamanhos diferentes)
    for k in range(7):
        t = (k + 0.6) / 7.6
        for s in (1, -1):
            q = A + (Vector((s * 40, -36, 0)) - A) * t
            x, y = q.x + s * 1.0, q.y
            comp = (4, 9, 6, 12, 5, 8, 10)[(k + (s > 0) * 3) % 7]
            P(tubo([(x, y, 23.2), (x + s * 1.4, y, 20.5), (x + s * 1.6, y, 22 - comp)], 2.0, 'pingo', raios=[1.3, 1.0, 0.85]), M['MOST'], 40)
            P(esfera((x + s * 1.6, y, 22 - comp - 1.0), (2.4, 2.4, 2.9), 14, 8), M['MOST'])
    for k in range(4):   # fios de queijo esticados na beira do buraco do piloto
        x = -11 + k * 7.3
        P(tubo([(x, -3.6, 23.4), (x + 1, -6, 17.5), (x, -8.5, 22)], 0.6, 'fio'), M['MOST'])
    # frente: faróis na massa, splitter de ouro e o CORTA-PIZZAS no capô
    for s in (1, -1):
        q = A + (Vector((s * 40, -36, 0)) - A) * 0.16
        P(esfera((q.x + s * 1.2, q.y, 14), (2.6, 4.2, 2.6), 16, 8), M['LUZ'])
    P(caixa((0, 114, 8), (44, 20, 2), 0.8, seg=2), M['OURO'])
    for s in (1, -1): P(caixa((s * 22, 110, 10.5), (2, 14, 5), 0.6, seg=2), M['OURO'])
    P(cil((0, 92, 33.5), 8, 1.2, rot=(0, 90, 0), v=40), M['INOX']); P(cil((0, 92, 33.5), 2.4, 3, rot=(0, 90, 0), v=16), M['OURO'])
    P(tubo([(0, 88, 30), (0, 80, 26.5), (0, 72, 25)], 1.8, 'cabo'), M['VERM'])
    for s in (1, -1): P(tubo([(s * 1.6, 92, 33.5), (s * 1.6, 89, 28), (s * 1.6, 86, 24.5)], 0.7, 'garfo'), M['OURO'])
    # piloto: banco e volante
    banco(M, P, -26, 18, larg=32); volante(M, P, 10, 44)
    P(caixa((0, 14, 28), (20, 8, 8), 3, rot=(-20, 0, 0)), M['PRETO'])
    # CAIXA DA PIZZA atrás (de onde sai a fatia), com toalha aos quadrados à volta e faixa vermelha
    P(caixa((0, -74, 16), (46, 54, 12), 1.2, seg=2), M['CART'])
    P(caixa((0, -74, 22.4), (46.6, 54.6, 1.2), 0.5, seg=2), M['VERM'])
    for s in (1, -1):
        for i in range(9):
            P(cubo((s * 23.6, -50 - i * 6, 13), (0.8, 6, 6)), M['VERM'] if i % 2 == 0 else M['BRANCO'])
    for i in range(8):
        P(cubo((-21 + i * 6, -101.6, 13), (6, 0.8, 6)), M['VERM'] if i % 2 else M['BRANCO'])
    # tampa aberta = ASA (dobradiça na beira de trás, quase de pé), com moldura vermelha e a fatia desenhada por fora
    ang = math.radians(74)
    dobr = Vector((0, -101, 23))
    d = Vector((0, math.cos(ang) * -1, math.sin(ang)))          # da dobradiça para cima e um pouco para trás
    nrm = Vector((0, -math.sin(ang), -math.cos(ang))) * -1      # face de fora (virada para trás)
    nrm = Vector((0, -math.sin(ang), math.cos(ang) * -1))
    nrm = Vector((0, -math.sin(ang), -math.cos(ang)))
    nrm = -nrm if nrm.y > 0 else nrm
    cen_t = dobr + d * 28
    rx = -(90 - 74)
    P(caixa(tuple(cen_t), (74, 56, 2.6), 1, rot=(90 - 74 + 90, 0, 0), seg=2), M['CART'])
    for s in (1, -1): P(caixa(tuple(cen_t + Vector((s * 37.5, 0, 0))), (2, 56, 6), 0.6, rot=(90 - 74 + 90, 0, 0), seg=2), M['OURO'])
    fora = cen_t + nrm * 1.4
    P(caixa(tuple(fora), (66, 48, 0.6), 0.3, rot=(90 - 74 + 90, 0, 0), seg=1), M['VERM'])
    P(caixa(tuple(fora + nrm * 0.4), (58, 40, 0.6), 0.3, rot=(90 - 74 + 90, 0, 0), seg=1), M['BRANCO'])
    ic = malha('icone', [(0, -14, 0), (-12, 12, 0), (12, 12, 0)], [(0, 1, 2)]); solidificar(ic, 0.8)
    orientar(ic, nrm); ic.location = fora + nrm * 0.9; P(ic, M['MOST'], 20)
    up = d.normalized()
    P(tubo([tuple(fora + nrm * 1.3 + up * 12 + Vector((-12, 0, 0))), tuple(fora + nrm * 1.8 + up * 13.4), tuple(fora + nrm * 1.3 + up * 12 + Vector((12, 0, 0)))], 1.6, 'bordaIcone'), M['PAO'])
    for (dx, du) in ((0, 4), (-4, -4), (5, -2)):
        o = cil((0, 0, 0), 2.2, 0.6, v=16); orientar(o, nrm); o.location = fora + nrm * 1.5 + Vector((dx, 0, 0)) + up * du; P(o, M['SALS'])
    for s in (1, -1):   # braços da tampa (para não abanar)
        P(tubo([(s * 22, -84, 22.5), (s * 22, -96, 40), tuple(cen_t + Vector((s * 22, 0, 0)) + nrm * 1.2)], 1.2, 'braco'), M['OURO'])
    escapes_tras(M, P, -104, 12, 16, 3.0, M['OURO'])
    for s in (1, -1): chama(M, P, (s * 16, -112, 12), 12, 2.6)
    farolins(M, P, -102.4, 18.5, 14)
    neon_baixo(M, P, 26, 170)
    return 'gorda'


# ================================================================== JDM 09 LENDA (refeito de raiz)
def secao_jdm(w, z0, zs, zt, wt, n=6):
    """secção de carro desportivo: fundo, flanco a "barriga" para fora, ombro redondo e tejadilho/capô quase plano"""
    lado = []
    for k in range(n + 1):
        t = k / n
        a = t * math.pi / 2
        x = wt + (w - wt) * math.cos(a) ** 0.6
        z = zs + (zt - zs) * math.sin(a) ** 1.4
        lado.append((x, z))
    lado = [(w * 0.97, z0 + 1), (w, z0 + (zs - z0) * 0.5)] + lado
    return [(-w * 0.85, z0), (w * 0.85, z0)] + lado + [(-x, z) for (x, z) in reversed(lado)]


def k_jdm_lenda(M, P):
    """v0.9v JDM 09 LENDA: desportivo japonês dos anos 90 em ponto pequeno — carroçaria esculpida e baixa (loft), FARÓIS
    ESCAMOTEÁVEIS levantados, lábio e canards de carbono, gancho de reboque, capô com respiros, alargadores
    aparafusados, saias, riscas brancas, número 09 nas portas, para-brisas e meia gaiola, garrafas de nitro, asa GT em
    pescoço de cisne, farolins redondos (4), difusor e um escape grande em titânio queimado (sem coroa no capô)."""
    pele, D, carb = M['CORPO'], M['DET'], M['CARB']
    tit = mat('titanio', hexc('6a5acd'), 0.9, 0.3)
    chassis_preto(M, P, 200)
    est = [(117, 24, 9, 12.5, 17.5, 16), (112, 36, 8, 13.5, 20, 26), (102, 40, 8, 14.5, 23, 30), (86, 41, 8, 15.5, 25, 31),
           (66, 41, 8, 16, 26, 31), (46, 40, 8, 16.5, 27, 30), (28, 39, 8, 17, 28.5, 29), (8, 38.5, 8, 17, 29, 28),
           (-14, 38.5, 8, 17.5, 29.5, 28), (-36, 39.5, 8, 18, 30.5, 29), (-56, 41, 8, 18.5, 31.5, 31), (-76, 41.5, 8, 18.5, 32, 31.5),
           (-94, 40.5, 8.5, 18.5, 31.5, 30.5), (-106, 37, 9.5, 18.5, 30, 28), (-113, 31, 11, 18, 28, 24)]
    c = loft([(y, secao_jdm(w, z0, zs, zt, wt)) for (y, w, z0, zs, zt, wt) in est], 'carrocaria')
    arcos(c, 4.5, 40)
    boole(c, caixa((0, -26, 40), (40, 64, 30), 7), 'DIFFERENCE')                          # habitáculo descapotável
    bevel(c, 1.0, 3, 40); P(c, pele, 35)
    # alargadores aparafusados (frente e trás)
    for s in (1, -1):
        for (y, R) in ((58.6, 19.5), (-68.1, 22.5)):
            f = cil((s * 42, y, 15), R + 3.2, 12, rot=(0, 90, 0), v=48); boole(f, cil((s * 42, y, 15), R + 0.5, 16, rot=(0, 90, 0), v=48), 'DIFFERENCE')
            boole(f, cubo((s * 42, y, 15 - R - 10), (30, 80, 40)), 'DIFFERENCE'); bevel(f, 0.8, 2, 40); P(f, pele, 35)
            for k in range(7):
                a = math.radians(15 + k * 25)
                P(esfera((s * 48.2, y + math.cos(a) * (R + 1.8), 15 + math.sin(a) * (R + 1.8)), (1.0, 1.0, 1.0), 8, 6), M['METAL'])
        P(caixa((s * 41, -5, 9.5), (6, 86, 5), 1.5, seg=2), carb)                          # saias
        P(caixa((s * 40.2, -5, 22), (1.2, 90, 2.2), 0.5, seg=2), D)                        # risca branca de lado
        # número 09 na porta: disco branco com os algarismos a preto
        o = cil((s * 40.2, -14, 22), 7, 0.8, rot=(0, 90, 0), v=32); P(o, M['BRANCO'])
        P(toro((s * 40.8, -11.4, 22), 2.6, 0.8, rot=(0, 90, 0), seg=20, mseg=6), M['PRETO'])
        P(toro((s * 40.8, -16.6, 23.2), 1.8, 0.8, rot=(0, 90, 0), seg=20, mseg=6), M['PRETO'])
        P(tubo([(s * 40.9, -15.0 + 0.5 * s * 0, 23.0), (s * 40.9, -15.1, 19.0)], 0.8, 'nove'), M['PRETO'])
    # riscas brancas duplas no capô e na tampa de trás (acompanham o tejadilho)
    for x in (-5, 5):
        P(tubo([(x, 116, 18.0), (x, 102, 23.4), (x, 86, 25.4), (x, 66, 26.4), (x, 46, 27.4), (x, 30, 28.6)], 1.6, 'risca'), D)
        P(tubo([(x, -60, 31.9), (x, -76, 32.4), (x, -94, 31.9), (x, -106, 30.4)], 1.6, 'risca'), D)
    # FARÓIS ESCAMOTEÁVEIS levantados
    for s in (1, -1):
        P(caixa((s * 22, 97, 26.5), (15, 10, 5), 1.5, rot=(32, 0, 0)), pele)
        P(caixa((s * 22, 101.4, 27.8), (13, 0.8, 4), 1, rot=(32 - 90 + 90, 0, 0), seg=2), M['PRETO'])
        o = caixa((s * 22, 102.0, 27.7), (12, 1.0, 3.4), 0.8, rot=(-58 + 90, 0, 0), seg=2); P(o, M['LUZ'])
        P(caixa((s * 30, 113, 15), (9, 2, 3), 0.8, seg=2), M['LARANJA'] if 'LARANJA' in M else M['MOST'])   # piscas
    # frente: grelha, lábio de carbono, canards, gancho de reboque, coroa no capô e respiros
    P(caixa((0, 115.6, 13), (30, 2, 5), 1, seg=2), M['PRETO'])
    for k in range(5): P(cubo((-12 + k * 6, 116.4, 13), (0.8, 0.6, 4.4)), M['METAL'])
    P(caixa((0, 117, 7.5), (84, 12, 1.8), 0.6, seg=2), carb)
    for s in (1, -1):
        P(caixa((s * 38, 112, 14), (10, 6, 1.2), 0.4, rot=(0, s * 12, 0), seg=2), carb)
        P(caixa((s * 38, 112, 18), (8, 5, 1.2), 0.4, rot=(0, s * 12, 0), seg=2), carb)
    P(toro((12, 117.5, 10), 2.2, 0.8, rot=(90, 0, 0), seg=16, mseg=6), M['VERM'])
    for s in (1, -1):
        P(caixa((s * 16, 58, 26.6), (10, 16, 1.2), 0.6, rot=(-4, 0, 0), seg=2), M['PRETO'])
        for k in range(4): P(cubo((s * 16, 52 + k * 4, 27.3), (9, 0.6, 0.6)), carb)
    # para-brisas, pilares e meia gaiola
    P(caixa((0, 10, 37), (54, 1.6, 15), 0.8, rot=(-28, 0, 0), seg=2), M['VIDRO'])
    for s in (1, -1):
        P(tubo([(s * 28, 14, 29), (s * 27, 8, 40), (s * 25, 4, 44)], 1.0, 'pilar'), M['PRETO'])
        P(caixa((s * 31, 8, 37), (6, 3, 4), 1, seg=2), D)                                    # espelhos
        P(tubo([(s * 18, -54, 31), (s * 17, -54, 54), (s * 10, -54, 60)], 1.6, 'gaiola'), M['METAL'])
        P(tubo([(s * 17, -54, 54), (s * 18, -76, 32)], 1.3, 'gaiola'), M['METAL'])
    P(tubo([(-10, -54, 60), (10, -54, 60)], 1.6, 'gaiola'), M['METAL'])
    banco(M, P, -30, 20, larg=34); volante(M, P, 6, 44)
    P(caixa((0, 14, 29), (40, 10, 8), 3, rot=(-15, 0, 0)), carb)
    # nitro (2 garrafas azuis) atrás do banco
    for s in (1, -1):
        P(cil((s * 8, -64, 38), 3.4, 16, rot=(-70, 0, 0), v=20), M['AZUL'])
        P(cil((s * 8, -57, 40.5), 1.8, 3, rot=(-70, 0, 0), v=12), M['METAL'])
    # asa GT em pescoço de cisne
    P(caixa((0, -102, 62), (98, 20, 2.6), 1.2, rot=(-8, 0, 0), seg=3), carb)
    P(caixa((0, -110, 64), (98, 6, 1.6), 0.6, rot=(-30, 0, 0), seg=2), carb)
    for s in (1, -1):
        P(caixa((s * 49.5, -104, 58), (2, 26, 16), 0.8, seg=2), pele)
        P(tubo([(s * 16, -88, 32), (s * 16, -96, 48), (s * 16, -102, 66), (s * 16, -98, 64)], 1.4, 'cisne'), M['METAL'])
    # traseira: 4 farolins redondos, difusor e escape grande de titânio
    for s in (1, -1):
        for dx in (14, 26):
            P(cil((s * dx, -113.6, 22), 4.2, 1.6, rot=(90, 0, 0), v=32), M['FAROLIN'])
            P(toro((s * dx, -114.4, 22), 4.4, 0.6, rot=(90, 0, 0), seg=32, mseg=6), M['METAL'])
    P(caixa((0, -112, 9), (70, 12, 3), 1, seg=2), carb)
    for k in range(6): P(caixa((-20 + k * 8, -114, 12), (1.2, 10, 6), 0.4, seg=2), carb)
    P(cil((22, -116, 12), 4.6, 12, rot=(90, 0, 0), v=32, r2=5.4), tit)
    P(cil((22, -122, 12), 4.0, 0.6, rot=(90, 0, 0), v=32), M['PRETO'])
    chama(M, P, (22, -123, 12), 16, 3.8)
    neon_baixo(M, P, 30, 180)
    return 'gorda'


# ================================================================== TRONO LENDA (mais detalhe)
def k_trono_lenda2(M, P):
    """v0.9v TRONO LENDA: o da v0.9r com muito mais detalhe — CAPA real de veludo com pregas e arminho (branco com
    pintas pretas) a cair do trono até ao baú, encosto capitonado (losangos), volutas de ouro nos cantos do trono,
    TROMBETAS de ouro como escapes (com estandartes e chamas), cetro e orbe nos braços do trono, brasões nos lados,
    coroa no capô e tapete vermelho com franja de ouro no habitáculo."""
    k_trono_lenda(M, P)
    O, V, G = M['OURO'], M['VERM'], M['GEMA']
    # capitonado: losangos entre os botões do encosto
    for i in range(-1, 2):
        for j in range(4):
            a = (i * 11, -62.3, 37 + j * 11); b = ((i + 1) * 11 - 5.5, -62.3, 42.5 + j * 11)
            if i < 1: P(tubo([a, b], 0.35, 'prega'), M['VEL'])
            b2 = ((i - 1) * 11 + 5.5, -62.3, 42.5 + j * 11)
            if i > -1: P(tubo([a, b2], 0.35, 'prega'), M['VEL'])
    # volutas no alto da moldura do trono
    for s in (1, -1):
        espiral(M, P, (s * 30, -57, 82), 6, 1.6, 1.1, O, 'XZ', s)
        espiral(M, P, (s * 30, -57, 34), 5, 1.4, 1.0, O, 'XZ', s)
    # CAPA de veludo com pregas (do alto do trono até ao baú), gola e barra de arminho
    def capa(a, b):
        y = -62.5 - b * 30; z = 96 - b * 42
        w = 22 + b * 12
        x = (a * 2 - 1) * w
        y += math.sin(a * math.pi * 7) * (0.8 + 2.2 * b)
        return (x, y, z)
    cp = grelha('capa', 28, 10, capa); solidificar(cp, 1.4); P(cp, M['VEL'], 50)
    gola = [((a * 2 - 1) * 23, -63, 96.5) for a in (0, 0.25, 0.5, 0.75, 1)]
    P(tubo(gola, 3.0, 'gola'), M['BRANCO'])
    barra = [((a * 2 - 1) * 34.5, -92.5 + math.sin(a * math.pi * 7) * 3.0, 54) for a in [k / 14 for k in range(15)]]
    P(tubo(barra, 3.0, 'arminho'), M['BRANCO'])
    random.seed(41)
    for (x, y, z) in [gola[1], gola[3]] + [barra[k] for k in range(1, 15, 2)]:
        P(esfera((x + random.uniform(-2, 2), y - 2.8, z + random.uniform(-1, 1)), (0.8, 0.5, 1.4), 8, 6), M['PRETO'])
    P(tubo([(-8, -64.5, 94), (0, -66, 92), (8, -64.5, 94)], 0.8, 'fecho'), O); gema(M, P, (0, -66.6, 92), 1.8, rot=(90, 0, 0))
    # TROMBETAS de ouro (escapes) com estandartes e chamas
    for s in (1, -1):
        P(tubo([(s * 30, -84, 26), (s * 38, -96, 28), (s * 42, -108, 32)], 1.6, 'trombeta'), O)
        for k in range(2): P(toro((s * (33 + k * 5), -88 - k * 9, 26.8 + k * 1.5), 2.0, 0.6, rot=(70, 0, s * 30), seg=16, mseg=6), O)
        pino(M, P, (s * 42, -108, 32), (s * 44.5, -118, 35.5), 1.8, O, r2=7.5)
        P(toro((s * 44.6, -118.2, 35.6), 7.5, 0.7, rot=(74, 0, s * 14), seg=32, mseg=6), O)
        chama(M, P, (s * 45, -120, 36), 14, 4, (s * 0.25, -1, 0.3))
        band = grelha('estandarte', 8, 4, lambda a, b, s=s: (s * (36 + a * 2), -92 - a * 12 + math.sin(a * 6) * 1.5, 26 - b * 14 - a * 1.5))
        solidificar(band, 0.6); P(band, V, 40)
        P(tubo([(s * 36, -92, 12), (s * 38, -104, 10.5)], 0.6, 'franja'), O)
        coroa(M, P, (s * 37.4, -98, 19), 2.2, 2.4, O, pontas=3, rot=(0, s * 90, 0))
    # cetro (braço direito) e orbe (braço esquerdo) do trono
    pino(M, P, (25, -24, 40), (27, -40, 76), 1.0, O)
    P(esfera((27.2, -41, 78), (2.6, 2.6, 2.6), 16, 10), O); gema(M, P, (27.4, -41.3, 81.5), 1.8)
    for k in range(3): P(toro((25.8 + k * 0.5, -30 - k * 4, 52 + k * 8), 1.5, 0.45, rot=(-25, 0, 0), seg=14, mseg=4), O)
    P(esfera((-25, -22, 44), (4.2, 4.2, 4.2), 20, 12), O)
    P(toro((-25, -22, 44), 4.3, 0.5, rot=(90, 0, 0), seg=24, mseg=6), G)
    P(cubo((-25, -22, 50), (0.9, 0.9, 4)), O); P(cubo((-25, -22, 50.6), (3, 0.9, 0.9)), O)
    # brasões nos lados (escudo de ouro, fundo vermelho, coroa) e coroa no capô
    for s in (1, -1):
        esc_ = placa([(-6, 6), (6, 6), (6, -1), (0, -8), (-6, -1)], 1.2, 'brasao'); orientar(esc_, (s, 0, 0)); esc_.location = (s * 32.8, 22, 25); P(esc_, O, 20)
        dentro = placa([(-4.6, 4.6), (4.6, 4.6), (4.6, -0.8), (0, -6.2), (-4.6, -0.8)], 0.6, 'brasaoV'); orientar(dentro, (s, 0, 0)); dentro.location = (s * 33.6, 22, 25); P(dentro, V, 20)
        coroa(M, P, (s * 34.2, 22, 25.4), 2.2, 2.4, O, pontas=3, rot=(0, s * 90, 0))
    coroa(M, P, (0, 84, 33), 4.4, 5, O, pontas=5, rot=(-7, 0, 0))
    # tapete vermelho com franja de ouro no habitáculo
    P(caixa((0, -6, 15.2), (34, 34, 0.8), 0.3, seg=1), V)
    for x in (-17.6, 17.6): P(tubo([(x, 10, 15.4), (x, -22, 15.4)], 0.5, 'franja'), O)
    return 'gorda'


# ================================================================== PESADELO LENDA (jato imponente, refeito do zero)
def k_pesadelo_lenda2(M, P):
    """v0.9v PESADELO LENDA: carro-jato preto, comprido e imponente (desenho nosso) — capô muito comprido com espinha
    central e respiros a brilhar a vermelho, TURBINA de jato no nariz (aro cromado, pás, núcleo vermelho), cápsulas
    blindadas por cima das rodas da frente com olhos-LED vermelhos rasgados, ancas largas atrás com entradas de ar,
    habitáculo recuado com para-brisas envolvente fumado, DUAS ASAS DE MORCEGO altas (v0.9v: mistura com o Pesadelo
    antigo: borda recortada, nervuras, aresta vermelha e garras), chifres nas cápsulas, dentes de metal no nariz, reator traseiro enorme com chama, placas de blindagem aparafusadas, néon vermelho dos lados e por baixo."""
    pele, R, carb, laca = M['CORPO'], M['DET'], M['CARB'], M['LACA']
    neon = M['NEON']
    chassis_preto(M, P, 204)
    # --- casco comprido e baixo (loft): nariz alto (para a turbina), capô comprido a descer até ao habitáculo
    est = [(122, 15, 10, 15, 28, 10), (116, 19, 9, 15, 30, 13), (104, 22, 8, 15, 30, 15), (86, 24, 8, 15, 29, 16),
           (66, 25, 8, 15.5, 28.5, 17), (46, 26, 8, 16, 28, 17.5), (26, 28, 8, 16, 27.5, 18), (6, 30, 8, 16.5, 27, 19),
           (-14, 32, 8, 17, 27, 20), (-34, 33, 8, 17.5, 28, 21), (-54, 32, 8, 18, 31, 20), (-74, 30, 8, 18, 33, 19),
           (-94, 28, 8.5, 18, 33, 18), (-108, 26, 9, 18, 31, 17), (-116, 23, 10, 18, 29, 15)]
    c = loft([(y, secao_jdm(w, z0, zs, zt, wt)) for (y, w, z0, zs, zt, wt) in est], 'casco')
    boole(c, cil((0, 124, 20), 10.5, 30, rot=(90, 0, 0), v=40), 'DIFFERENCE')                  # boca da turbina
    boole(c, caixa((0, -34, 40), (34, 56, 30), 7), 'DIFFERENCE')                               # habitáculo
    bevel(c, 1.0, 3, 40); P(c, laca, 35)
    # espinha central no capô com respiros vermelhos
    P(tubo([(0, 112, 30.6), (0, 86, 29.8), (0, 56, 28.8), (0, 26, 28.2), (0, 6, 27.8)], 2.6, 'espinha'), pele)
    for s in (1, -1):
        for k in range(4):
            y = 84 - k * 12
            P(caixa((s * 9, y, 29.0 - k * 0.3), (6, 8, 1.6), 0.6, rot=(-3, 0, s * -8), seg=2), M['PRETO'])
            P(caixa((s * 9, y, 29.4 - k * 0.3), (4.6, 6.4, 0.8), 0.3, rot=(-3, 0, s * -8), seg=1), M['OLHO'])
    # --- TURBINA no nariz
    P(toro((0, 122.5, 20), 10.6, 1.8, rot=(90, 0, 0), seg=48, mseg=10), M['METAL'])
    P(cil((0, 114, 20), 9.4, 2, rot=(90, 0, 0), v=40), M['PRETO'])
    for k in range(12):
        a = k * math.pi / 6
        P(cubo((math.cos(a) * 5.2, 116, 20 + math.sin(a) * 5.2), (2.6, 0.6, 8.6), rot=(30, math.degrees(a) + 90, 0)), M['METAL'])
    P(cil((0, 118.5, 20), 3.6, 7, rot=(-90, 0, 0), v=24, r2=0.6), M['OLHO'])
    P(toro((0, 123.5, 20), 12.4, 0.6, rot=(90, 0, 0), seg=48, mseg=6), neon)
    # --- cápsulas blindadas sobre as rodas da frente, com olhos-LED vermelhos
    for s in (1, -1):
        g = esfera((s * 40.5, 58.6, 24), (15, 30, 13), 40, 16); boole(g, cubo((s * 40.5, 58.6, 6), (40, 70, 26)), 'DIFFERENCE')
        boole(g, esfera((s * 40.5, 58.6, 22), (13.5, 28, 11), 40, 16), 'DIFFERENCE'); bevel(g, 0.5, 2); P(g, laca, 35)
        P(caixa((s * 40.5, 86.5, 21), (16, 4, 3.2), 1.2, rot=(10, 0, s * 8)), M['PRETO'])
        P(caixa((s * 40.5, 88.0, 21.4), (13, 1.6, 1.6), 0.6, rot=(10, 0, s * 8), seg=2), M['OLHO'])
        P(tubo([(s * 30, 64, 22), (s * 34, 54, 30), (s * 34, 40, 30)], 1.6, 'braco'), carb)           # ligação ao casco
        P(tubo([(s * 55.2, 76, 22), (s * 55.8, 58.6, 24.5), (s * 55.2, 41, 22)], 0.6, 'neon'), neon)
        for k in range(5):
            a = math.radians(20 + k * 35)
            P(esfera((s * 40.5 + s * math.sin(a) * 0.5, 58.6 + math.cos(a) * 26, 24 + math.sin(a) * 11.6), (1.0, 1.0, 1.0), 8, 6), M['METAL'])
    # --- ancas largas sobre as rodas de trás (com entradas de ar) e placas de blindagem
    for s in (1, -1):
        a_ = esfera((s * 40, -68, 27), (17, 34, 14), 40, 16); boole(a_, cubo((s * 40, -68, 7), (44, 80, 26)), 'DIFFERENCE')
        boole(a_, esfera((s * 40, -68, 25), (15.5, 32, 12), 40, 16), 'DIFFERENCE'); bevel(a_, 0.5, 2); P(a_, laca, 35)
        P(caixa((s * 30, -40, 26), (8, 10, 7), 2, rot=(0, 0, s * 15)), M['PRETO'])
        P(caixa((s * 30.5, -39, 26), (6, 8, 1.2), 0.4, rot=(0, 0, s * 15), seg=1), R)
        P(tubo([(s * 56.6, -44, 24), (s * 57.4, -68, 27), (s * 56.6, -92, 24)], 0.6, 'neon'), neon)
        for (y, z) in ((20, 19), (-4, 19.5), (-28, 20)):
            P(caixa((s * (30.5 + (y + 30) * 0.03), y, z), (2, 18, 8), 0.8, rot=(0, 0, 0), seg=2), carb)
            for dy in (-7, 7):
                for dz in (-2.6, 2.6): P(esfera((s * (31.6 + (y + 30) * 0.03), y + dy, z + dz), (0.7, 0.7, 0.7), 8, 6), M['METAL'])
        P(tubo([(s * 30, 104, 14), (s * 32, 40, 17.5), (s * 34, -30, 18.5)], 0.6, 'neonLado'), neon)
    # --- habitáculo recuado, para-brisas envolvente fumado
    banco(M, P, -40, 18, larg=30); volante(M, P, 0, 42)
    P(caixa((0, -2, 30), (26, 10, 8), 3, rot=(-18, 0, 0)), carb)
    vd = esfera((0, -10, 29), (20, 16, 11), 40, 14); boole(vd, cubo((0, -10, 18), (50, 50, 22)), 'DIFFERENCE')
    boole(vd, cubo((0, -28, 30), (50, 30, 40)), 'DIFFERENCE'); boole(vd, esfera((0, -10, 29), (18.6, 14.6, 9.6), 40, 14), 'DIFFERENCE')
    P(vd, M['VIDRO'], 40)
    # --- DUAS ASAS DE MORCEGO (junta o Pesadelo antigo com o novo): barbatanas altas para trás com a borda de trás
    #     recortada, nervuras de carbono, aresta da frente em néon vermelho e garras nas pontas
    asa = [(0, 0), (-24, 20), (-50, 44), (-74, 62), (-69, 47), (-73, 37), (-63, 31), (-67, 20), (-58, 14), (-62, 4), (-55, 0)]
    for s in (1, -1):
        inc = math.radians(s * 12)
        bar = placa(asa, 2.4, 'asaMorcego')
        bar.rotation_euler = (math.radians(90), 0, math.radians(90))
        ativo(bar); bpy.ops.object.transform_apply(rotation=True)
        bar.rotation_euler = (0, inc, 0); bar.location = (s * 22, -46, 30); ativo(bar)
        bpy.ops.object.transform_apply(location=True, rotation=True); bevel(bar, 0.6, 2); P(bar, laca, 30)
        tp = lambda y, z, s=s: (s * (22 + z * math.sin(math.radians(12))) + s * 1.6, -46 + y, 30 + z * math.cos(math.radians(12)))
        P(tubo([tp(0, 1), tp(-24, 20), tp(-50, 44), tp(-74, 62)], 0.8, 'aresta'), neon)
        for (y, z) in ((-73, 37), (-67, 20), (-62, 4)):
            P(tubo([tp(-6, 3), tp(y, z)], 0.9, 'nervura', raios=[1.3, 0.5]), carb, 30)
        P(tubo([tp(-74, 62), tp(-69, 47), tp(-73, 37), tp(-63, 31), tp(-67, 20), tp(-58, 14), tp(-62, 4)], 0.45, 'bordaTras'), R)
        pino(M, P, tp(-74, 62), tp(-82, 70), 1.6, R, r2=0.15)                                   # garra na ponta
    # chifres curvos em cima das cápsulas da frente (do Pesadelo antigo) e dentes de metal por baixo da turbina
    for s in (1, -1):
        P(tubo([(s * 38, 68, 35), (s * 43, 63, 43), (s * 47, 55, 49), (s * 45, 46, 53)], 3.0, 'chifre', raios=[1.0, 0.8, 0.5, 0.08]), laca, 35)
        P(toro((s * 38.5, 67.5, 36), 3.4, 0.7, rot=(0, 30 * s, 0), seg=20, mseg=6), R)
    P(caixa((0, 117, 9.5), (26, 6, 4), 1.5), M['PRETO'])
    for k in range(7):
        x = -9 + k * 3; h = 4.2 - abs(x) * 0.12
        P(cil((x, 119.5, 9.5 - (4.2 - h) / 2), 1.0, h, v=4, r2=0.15, rot=(180, 0, 45)), M['METAL'], 20)
    # --- traseira: reator enorme com chama, difusor, farolins rasgados
    tb = cil((0, -116, 24), 13, 12, rot=(90, 0, 0), v=48); boole(tb, cil((0, -116, 24), 10.6, 20, rot=(90, 0, 0), v=48), 'DIFFERENCE'); P(tb, M['METAL'], 35)
    P(toro((0, -122.2, 24), 11.8, 1.2, rot=(90, 0, 0), seg=48, mseg=8), neon)
    for r_ in (8.5, 5.5): P(toro((0, -114 - (8.5 - r_), 24), r_, 0.8, rot=(90, 0, 0), seg=40, mseg=6), M['PRETO'])
    P(cil((0, -112, 24), 8, 3, rot=(90, 0, 0), v=40), M['OLHO'])
    chama(M, P, (0, -124, 24), 30, 8)
    P(caixa((0, -114, 8.5), (60, 12, 3), 1), carb)
    for k in range(7): P(caixa((-21 + k * 7, -117, 11.5), (1.4, 8, 6), 0.4), carb)
    for s in (1, -1):
        P(caixa((s * 21, -114.4, 30.5), (14, 2, 2), 0.8, rot=(0, s * -14, 0)), M['FAROLIN'])
        P(cil((s * 22, -116, 13.5), 2.4, 8, rot=(90, 0, 0), v=20), M['METAL'])
        chama(M, P, (s * 22, -120.5, 13.5), 11, 2.2)
    neon_baixo(M, P, 28, 190)
    return 'gorda'


# ================================================================== KART ITM COROA LENDA (o melhor LENDA do jogo)
def k_coroa_lenda2(M, P):
    """v0.9v KART ITM COROA LENDA, refeito de raiz e o mais trabalhado de todos: monolugar em laca preta com nariz
    afiado de ponta de ouro, ASA DA FRENTE em dois andares com placas laterais em forma de coroa, pontões com entradas
    de ar vermelhas emolduradas a ouro e LOUROS de ouro dos lados, frisos de ouro por todo o casco, faróis-diamante,
    HALO de ouro por cima do piloto, banco de veludo capitonado com coroa no encosto, volante de ouro, barbatana com o
    brasão da coroa, compressor cromado com cornetas de ouro, 4 escapes de ouro com chamas, e a ASA DE TRÁS com uma
    COROA REAL grande (veludo, arminho, gemas e cruz) em cima. Néon dourado por baixo."""
    L, D, O, V, G = M['LACA'], M['DET'], M['OURO'], M['VERM'], M['GEMA']
    chassis_preto(M, P, 200)
    # --- casco (loft): nariz fino e comprido, alarga nos pontões, afina atrás
    est = [(122, 6, 13, 15, 18, 4), (114, 9, 12, 15, 20, 6), (100, 12, 11, 15, 22.5, 8), (84, 14, 10, 15.5, 25, 10),
           (66, 16, 9, 16, 27, 12), (46, 19, 8.5, 16.5, 28.5, 14), (28, 21, 8, 17, 30, 15), (10, 22, 8, 17, 31, 16),
           (-10, 22, 8, 17, 31.5, 16), (-30, 21, 8, 17.5, 33, 15), (-50, 20, 8, 18, 35, 14), (-70, 19, 8, 18, 36, 13),
           (-88, 17, 8.5, 18, 35, 12), (-102, 15, 9.5, 18, 32, 11), (-112, 12, 11, 18, 28, 8)]
    c = loft([(y, secao_jdm(w, z0, zs, zt, wt)) for (y, w, z0, zs, zt, wt) in est], 'casco')
    boole(c, caixa((0, -28, 42), (30, 56, 30), 7), 'DIFFERENCE')
    bevel(c, 0.8, 3, 40); P(c, L, 35)
    # pontões laterais (entre as rodas) com entradas de ar vermelhas emolduradas a ouro e louros
    for s in (1, -1):
        p_ = esfera((s * 26, -10, 21), (10, 44, 10), 40, 16); P(p_, L, 35)
        P(caixa((s * 26, 31, 22), (12, 4, 11), 3), M['PRETO'])
        P(caixa((s * 26, 32.6, 22), (9, 1.2, 8), 2, seg=2), V)
        P(toro((s * 26, 33.2, 22), 6.4, 0.9, rot=(90, 0, 0), seg=32, mseg=6), O)
        # louros: dois ramos de folhas de ouro em arco na ilharga do pontão
        for lado in (1, -1):
            for k in range(7):
                a = math.radians(-60 + k * 20)
                y = -10 + lado * (math.cos(a) * 14 - 2)
                z = 21 + math.sin(a) * 6
                o = esfera((s * 35.9, y, z), (0.6, 2.6, 1.2), 10, 6, rot=(lado * (40 - k * 12), 0, 0)); P(o, O)
        coroa(M, P, (s * 36.2, -10, 25.5), 2.6, 3, O, pontas=5, rot=(0, s * 90, 0))
        P(tubo([(s * 36.2, 24, 19), (s * 36.2, -40, 19.5)], 0.6, 'frisoPontao'), O)
        P(tubo([(s * 16, 22, 21.5), (s * 34.2, 20, 26.5), (s * 35.5, -44, 27), (s * 26, -56, 24)], 0.7, 'frisoTopo'), O)
    # frisos de ouro do casco
    for s in (1, -1):
        P(tubo([(s * 4, 121, 18.5), (s * 7.6, 100, 23), (s * 11, 66, 27.6), (s * 14.4, 30, 30.6)], 0.7, 'friso'), O)
        P(tubo([(s * 13, -58, 35.6), (s * 11.5, -86, 35.4), (s * 9, -106, 32.2)], 0.7, 'friso'), O)
    # nariz: ponta de ouro, coroa e faróis-diamante
    P(cil((0, 124, 16), 3.8, 7, rot=(-90, 0, 0), v=24, r2=1.2), O)
    coroa(M, P, (0, 86, 25.6), 4.4, 5, O, pontas=5, rot=(-8, 0, 0))
    gema(M, P, (0, 90.4, 28.4), 1.8, rot=(90, 0, 0))
    for s in (1, -1):
        P(esfera((s * 9.5, 106, 18.5), (3.2, 4.2, 2.6), 8, 4), M['LUZ'], 5)
        P(toro((s * 9.5, 106, 18.5), 3.4, 0.5, rot=(70, 0, s * 10), seg=24, mseg=6), O)
    # ASA DA FRENTE em dois andares, placas em forma de coroa
    P(caixa((0, 116, 8.5), (100, 14, 2.4), 1, rot=(4, 0, 0), seg=2), L)
    P(caixa((0, 109, 12.5), (92, 9, 2), 0.8, rot=(14, 0, 0), seg=2), V)
    P(tubo([(-50, 123, 8.4), (0, 123.4, 8.4), (50, 123, 8.4)], 0.6, 'labio'), O)
    for s in (1, -1):
        pl = placa_lado([(0, 0), (16, 0), (16, 10), (12, 14), (10, 9), (8, 15), (6, 9), (4, 14), (0, 10)], 1.4, (s * 50.6, 107, 7.5), 'placaCoroa')
        P(pl, O, 20)
        P(tubo([(s * 4, 112, 13), (s * 4, 106, 16)], 1.0, 'pilar'), O)
    # habitáculo: banco de veludo capitonado com coroa, volante de ouro, HALO de ouro
    banco(M, P, -36, 19, m=M['VEL'], larg=30)
    for i in range(3):
        for j in range(4): P(esfera(((i - 1) * 8.5, -58.2 - j * 0.2, 28 + j * 8), (0.9, 0.9, 0.9), 10, 6), O)
    coroa(M, P, (0, -61, 63), 5, 5, O, pontas=5)
    volante(M, P, 4, 44, m=O)
    P(caixa((0, 12, 31), (24, 10, 8), 3, rot=(-20, 0, 0)), M['CARB'])
    P(tubo([(-14, -48, 34), (-13, -30, 52), (-6, -6, 58), (0, 4, 57), (6, -6, 58), (13, -30, 52), (14, -48, 34)], 1.4, 'halo'), O)
    P(tubo([(0, 4, 57), (0, 12, 44), (0, 16, 33)], 1.4, 'haloPe'), O)
    # barbatana atrás com o brasão da coroa
    bar = placa([(0, 0), (-50, 0), (-56, 18), (-10, 18)], 1.8, 'barbatana')
    bar.rotation_euler = (math.radians(90), 0, math.radians(90)); ativo(bar); bpy.ops.object.transform_apply(rotation=True)
    bar.location = (0, -56, 34); ativo(bar); bpy.ops.object.transform_apply(location=True); bevel(bar, 0.5, 2); P(bar, L, 30)
    P(tubo([(0, -56, 52.6), (0, -102, 52.6), (0, -112, 35)], 0.7, 'frisoBarb'), O)
    for s in (1, -1): coroa(M, P, (s * 1.6, -84, 44), 3.4, 3.8, O, pontas=5, rot=(0, s * 90, 0))
    # compressor cromado com tampa e cornetas de ouro
    P(caixa((0, -74, 38), (20, 18, 8), 2.4), M['METAL'])
    for k in range(3): P(caixa((0, -68 - k * 5, 38), (21, 1, 7), 0.3, seg=2), O)
    for x in (-5, 5):
        P(cil((x, -74, 45), 3.2, 8, v=24, r2=4.4), O); P(cil((x, -74, 49.1), 3.6, 0.4, v=24), M['PRETO'])
    # 4 escapes de ouro com chamas
    for s in (1, -1):
        for k in range(2):
            x = s * (7 + k * 6)
            P(cil((x, -112, 22 - k * 2), 2.6, 10, rot=(90, 0, 0), v=20, r2=3.2), O)
            P(cil((x, -117.2, 22 - k * 2), 2.4, 0.5, rot=(90, 0, 0), v=20), M['PRETO'])
            chama(M, P, (x, -118, 22 - k * 2), 13, 2.4)
    farolins(M, P, -110.5, 29, 16)
    P(caixa((0, -110, 9), (56, 12, 3), 1), M['CARB'])
    # ASA DE TRÁS: laca preta, flap vermelho, placas de ouro e a COROA REAL grande
    P(caixa((0, -108, 66), (92, 20, 2.8), 1.2, rot=(-8, 0, 0), seg=3), L)
    P(caixa((0, -117, 68.5), (90, 7, 1.8), 0.6, rot=(-30, 0, 0), seg=2), V)
    P(tubo([(-46, -98.2, 67.3), (0, -97.8, 67.6), (46, -98.2, 67.3)], 0.8, 'bordaAsa'), O)
    for s in (1, -1):
        pl = placa_lado([(0, 0), (28, 0), (28, 14), (22, 20), (19, 13), (14, 21), (9, 13), (6, 20), (0, 14)], 1.8, (s * 47, -122, 56), 'placaAsa')
        P(pl, O, 20)
        gema(M, P, (s * 48.2, -108, 64), 2.2, rot=(0, 0, 90))
        P(tubo([(s * 13, -96, 36), (s * 13, -104, 52), (s * 13, -108, 64.5)], 1.6, 'pescoco'), O)
    # coroa real: aro de ouro com gemas, 8 arcos, barrete de veludo, arminho por baixo, orbe e cruz no topo
    cx, cy, cz = 0, -108, 70
    P(toro((cx, cy, cz + 1.5), 12, 2.4, seg=48, mseg=10), M['BRANCO'])
    random.seed(51)
    for k in range(10):
        a = k * math.pi / 5
        P(esfera((cx + math.cos(a) * 12.5, cy + math.sin(a) * 12.5, cz + 1.5), (0.7, 0.7, 1.1), 8, 6), M['PRETO'])
    P(cil((cx, cy, cz + 5.6), 11.2, 5, v=48), O)
    for k in range(8):
        a = k * math.pi / 4
        gema(M, P, (cx + math.cos(a) * 11.4, cy + math.sin(a) * 11.4, cz + 5.6), 1.6, rot=(0, 0, math.degrees(a) + 90)) if k % 2 == 0 else \
            P(esfera((cx + math.cos(a) * 11.5, cy + math.sin(a) * 11.5, cz + 5.6), (1.2, 1.2, 1.2), 10, 6), M['AZUL'])
        P(cil((cx + math.cos(a) * 10.6, cy + math.sin(a) * 10.6, cz + 10), 1.6, 4.2, v=4, r2=0.3), O)
        P(esfera((cx + math.cos(a) * 10.6, cy + math.sin(a) * 10.6, cz + 12.6), (0.9, 0.9, 0.9), 8, 6), M['BRANCO'])
    P(esfera((cx, cy, cz + 10), (10, 10, 8.5), 32, 14), M['VEL'])
    for k in range(4):
        a = k * math.pi / 4
        P(tubo([(cx + math.cos(a) * 10.6, cy + math.sin(a) * 10.6, cz + 8), (cx + math.cos(a) * 7.6, cy + math.sin(a) * 7.6, cz + 16.5),
                (cx, cy, cz + 19), (cx - math.cos(a) * 7.6, cy - math.sin(a) * 7.6, cz + 16.5), (cx - math.cos(a) * 10.6, cy - math.sin(a) * 10.6, cz + 8)], 0.9, 'arco'), O)
    P(esfera((cx, cy, cz + 21), (2.6, 2.6, 2.6), 20, 10), O)
    P(cubo((cx, cy, cz + 25.2), (1.1, 1.1, 5)), O); P(cubo((cx, cy, cz + 25.8), (4, 1.1, 1.1)), O)
    gema(M, P, (cx, cy - 1.0, cz + 25.8), 0.9, rot=(90, 0, 0))
    P(caixa((0, -4, 4.6), (60, 196, 1.2), 0.5, seg=2), M['NEON'])
    return 'gorda'


# ================================================================== NINJA LENDA (novo; o da IA fica guardado e desligado)
def estrela4(r, ri, esp, nome='shuriken'):
    pts = []
    for k in range(8):
        a = math.pi / 2 + k * math.pi / 4; rr = r if k % 2 == 0 else ri
        pts.append((math.cos(a) * rr, math.sin(a) * rr))
    return placa(pts, esp, nome)


def k_ninja_lenda(M, P):
    """v0.9x NINJA LENDA ("Shinobi"): flecha baixa roxa com MÁSCARA preta no nariz e olhos rasgados a brilhar, faixa
    na testa (hachimaki) com o nó atrás e as pontas a esvoaçar, duas KATANAS cruzadas nas costas (bainha preta, guarda
    de ouro, cabo entrançado), KUNAIS como barbatanas nos pontões, bombas de fumo com rastilho, SHURIKEN gigante de
    metal como barbatana traseira, lâmina de espada no splitter, néon violeta e escapes de bambu."""
    R, D, E, neon, laca = M['CORPO'], M['DET'], M['ESC'], M['NEON'], M['LACA']
    chassis_preto(M, P)
    est = [(122, 5, 12, 14, 17, 3), (112, 12, 10, 14, 20, 8), (96, 18, 9, 14.5, 23, 12), (76, 22, 8.5, 15, 25, 14),
           (56, 25, 8, 15.5, 26.5, 16), (36, 28, 8, 16, 27.5, 17), (16, 30, 8, 16.5, 28, 18), (-6, 31, 8, 17, 28.5, 18.5),
           (-28, 31, 8, 17.5, 29.5, 18.5), (-50, 30, 8, 18, 31, 18), (-72, 28, 8, 18, 32, 17), (-92, 26, 8.5, 18, 31, 16),
           (-106, 23, 9.5, 18, 29, 14), (-114, 18, 11, 18, 26, 10)]
    c = loft([(y, secao_jdm(w, z0, zs, zt, wt)) for (y, w, z0, zs, zt, wt) in est], 'casco')
    boole(c, caixa((0, -30, 40), (30, 54, 30), 7), 'DIFFERENCE')
    bevel(c, 0.8, 3, 40); P(c, R, 35)
    # máscara preta no nariz com os olhos rasgados a brilhar
    m_ = loft([(y, secao_jdm(w + 0.6, z0, zs, zt + 0.6, wt + 0.4)) for (y, w, z0, zs, zt, wt) in est[1:5]], 'mascara')
    boole(m_, cubo((0, 90, 6), (80, 80, 18)), 'DIFFERENCE'); bevel(m_, 0.6, 2, 40); P(m_, E, 35)
    for s in (1, -1):
        P(caixa((s * 8, 101, 22.6), (9, 3, 1.4), 0.6, rot=(-12, s * 10, s * -16), seg=2), neon)
        P(caixa((s * 8, 103, 23.6), (11, 1.6, 1.2), 0.5, rot=(-12, s * 10, s * -22), seg=2), D)          # sobrolho zangado
    # faixa na testa (hachimaki) a dar a volta ao casco, nó atrás do banco e as pontas ao vento
    P(caixa((0, 64, 21), (53, 6, 12.5), 2, seg=2), D)
    for s in (1, -1): P(caixa((s * 26.4, 64, 21), (1.6, 6.2, 10.5), 0.6, seg=2), D)
    P(esfera((0, -58, 40), (4, 3, 3.4), 16, 8), D)
    for s in (1, -1):
        fita = grelha('pontaFita', 10, 2, lambda a, b, s=s: (s * (2 + a * 14) + math.sin(a * 6) * 2 * s, -60 - a * 46, 40 - a * 12 + math.sin(a * 9) * 3 + (b - 0.5) * 6))
        solidificar(fita, 0.8); P(fita, D, 40)
    # KATANAS cruzadas nas costas
    for s in (1, -1):
        a = Vector((s * 12, -68, 30)); d = Vector((-s * 0.42, -0.2, 1)).normalized()
        P(tubo([tuple(a), tuple(a + d * 46)], 1.9, 'bainha'), M['PRETO'])
        P(toro(tuple(a + d * 46.5), 1.95, 0.4, seg=12, mseg=4), M['OURO'])
        g = cil(tuple(a + d * 48), 4.6, 1.2, v=8); g.rotation_mode = 'QUATERNION'; g.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d); P(g, M['OURO'])
        P(tubo([tuple(a + d * 49), tuple(a + d * 64)], 1.6, 'cabo'), R)
        for k in range(6): P(toro(tuple(a + d * (50 + k * 2.4)), 1.7, 0.45, seg=10, mseg=4), E)
        P(esfera(tuple(a + d * 65), (1.9, 1.9, 1.9), 10, 6), M['OURO'])
    # KUNAIS nos pontões (barbatanas) e bombas de fumo com rastilho
    for s in (1, -1):
        for k, y in enumerate((-6, -26)):
            base = Vector((s * 30, y, 26)); d = Vector((s * 0.25, -1, 0.35)).normalized()
            l = placa([(0, 0), (3.2, 4), (0, 18), (-3.2, 4)], 0.9, 'kunai'); l.rotation_mode = 'QUATERNION'
            l.rotation_quaternion = Vector((0, 1, 0)).rotation_difference(d) @ Quaternion((0, 1, 0), math.radians(90 * s))
            l.location = base; ativo(l); bpy.ops.object.transform_apply(location=True, rotation=True); P(l, M['METAL'], 20)
            P(tubo([tuple(base), tuple(base - d * 8)], 0.9, 'cabo'), E)
            P(toro(tuple(base - d * 9.5), 1.6, 0.45, rot=(0, 90, 0), seg=12, mseg=4), M['OURO'])
        P(esfera((s * 14, -96, 33), (4.2, 4.2, 4.2), 16, 10), M['PRETO'])
        P(tubo([(s * 14, -96, 37), (s * 15, -98, 41), (s * 13, -100, 43)], 0.45, 'rastilho'), M['CORDA'])
        P(esfera((s * 13, -100, 43.4), (0.9, 0.9, 0.9), 8, 6), M['CHAMA2'])
    # SHURIKEN gigante como barbatana traseira (de pé, num mastro)
    sh = estrela4(22, 6, 1.6); sh.rotation_euler = (0, math.radians(90), math.radians(90)); ativo(sh)
    bpy.ops.object.transform_apply(rotation=True); sh.location = (0, -104, 62); ativo(sh); bpy.ops.object.transform_apply(location=True); bevel(sh, 0.4, 2); P(sh, M['METAL'], 20)
    P(cil((0, -104, 62), 5, 2.4, rot=(0, 90, 0), v=24), E); P(toro((0, -104, 62), 5, 0.6, rot=(0, 90, 0), seg=24, mseg=6), neon)
    P(caixa((0, -100, 42), (3, 10, 26), 1, rot=(-10, 0, 0)), E)
    P(caixa((0, -104, 41), (60, 14, 2.4), 1, rot=(-6, 0, 0), seg=2), E)                                     # asa baixa
    for s in (1, -1): P(caixa((s * 30, -104, 38), (2, 16, 8), 0.6, seg=2), D)
    # lâmina de espada no splitter, néon e escapes de bambu
    P(placa([(-36, 0), (36, 0), (0, 14)], 1.4, 'lamina'), M['METAL']) if False else None
    lam = placa([(-34, -2), (34, -2), (0, 12)], 1.4, 'lamina'); lam.location = (0, 112, 8); ativo(lam); bpy.ops.object.transform_apply(location=True); P(lam, M['METAL'], 20)
    for s in (1, -1):
        P(tubo([(s * 30, 100, 14), (s * 33, 40, 20), (s * 33, -60, 22), (s * 26, -108, 22)], 0.6, 'neon'), neon)
        for k in range(2):
            x = s * (10 + k * 6); P(cil((x, -112, 15), 2.6, 12, rot=(90, 0, 0), v=16), M['PALHA'])
            for yy in (-108, -114): P(toro((x, yy, 15), 2.7, 0.5, rot=(90, 0, 0), seg=16, mseg=4), M['TORT_ESC'])
            chama(M, P, (x, -118.5, 15), 11, 2.2)
    banco(M, P, -36, 18, larg=30); volante(M, P, 2, 42)
    P(caixa((0, 10, 28), (22, 8, 8), 3, rot=(-20, 0, 0)), E)
    neon_baixo(M, P, 26, 180)
    return 'gorda'


# ================================================================== TANQUE LENDA (remodelado)
def k_tanque_lenda(M, P):
    """v0.9x TANQUE LENDA ("Rei dos Blindados"): carro de combate moderno e anguloso — casco com glacis inclinado e
    blindagem reativa em blocos, saias com rebites, lagartas com rodas de apoio e rodas dentadas de ouro, torre
    hexagonal com canhão comprido (extrator de fumos e travão de boca de ouro), cúpula do comandante com metralhadora,
    lança-fumos, elos de lagarta sobresselentes, jerricãs, grelha do motor, 2 antenas com bandeira, faróis com grade,
    estrela e coroa de ouro. Camuflado e néon verde."""
    pele, E, O, camo = M['CORPO'], M['ESC'], M['OURO'], M['CAMO']
    chassis_preto(M, P, 190)
    # lagartas: correia, 6 rodas de apoio, roda dentada de ouro à frente e roda tensora atrás
    for s in (1, -1):
        P(caixa((s * 40, -4, 15), (20, 200, 26), 11, seg=6), M['PNEU'])
        for k in range(26): P(caixa((s * 40, -98 + k * 7.7, 27.2), (21, 3.2, 1.6), 0.4, seg=1), M['METAL'])
        for k in range(6):
            y = -66 + k * 25
            P(cil((s * 50.6, y, 13), 8.4, 2.8, rot=(0, 90, 0), v=28), M['METAL']); P(cil((s * 51.6, y, 13), 3, 1.2, rot=(0, 90, 0), v=16), E)
        dt = cil((s * 50.8, 90, 17), 8, 3.4, rot=(0, 90, 0), v=12); P(dt, O, 20)
        P(cil((s * 50.8, -96, 17), 7, 3.4, rot=(0, 90, 0), v=24), pele)
    # casco: parte de baixo entre as lagartas + parte de cima larga com glacis
    P(caixa((0, -4, 22), (58, 186, 16), 3), E)
    est = [(108, 50, 26, 27, 30, 40), (96, 52, 26, 30, 38, 44), (60, 52, 26, 31, 42, 46), (0, 52, 26, 31, 43, 46),
           (-60, 52, 26, 31, 43, 46), (-96, 52, 26, 31, 41, 45), (-106, 50, 26, 30, 38, 42)]
    sec = lambda w, z0, zs, zt, wt: [(-w, z0), (w, z0), (w, zs), (wt, zt), (-wt, zt), (-w, zs)]
    c = loft([(y, sec(*v)) for (y, *v) in est], 'casco'); bevel(c, 0.8, 2, 30); P(c, pele, 25)
    # blindagem reativa (blocos) no glacis e nas saias com rebites
    for i in range(5):
        for j in range(2):
            x = -24 + i * 12; y = 94 - j * 10
            P(caixa((x, y, 36 + (94 - y) * 0.2 - 2), (10.4, 8.6, 2.6), 0.6, rot=(-38, 0, 0), seg=1), camo if (i + j) % 2 else pele)
    for s in (1, -1):
        P(caixa((s * 52.4, -4, 24), (2.4, 170, 12), 0.8, seg=2), pele)
        for k in range(8): P(esfera((s * 53.8, -76 + k * 21, 27.5), (0.9, 0.9, 0.9), 8, 6), M['METAL'])
        for k in range(4): P(caixa((s * 53.8, -66 + k * 40, 21.5), (1.2, 16, 6), 0.4, seg=1), camo)
    for (x, y, r) in ((18, 46, 9), (-22, 20, 11), (20, -40, 10), (-16, -76, 8), (0, 74, 6), (34, -10, 7), (-36, 50, 7)):
        P(esfera((x, y, 43.3), (r, r * 1.4, 0.6), 16, 6), camo)
    # grelha do motor atrás e jerricãs
    P(caixa((0, -84, 43.4), (40, 26, 1.2), 0.4, seg=1), M['PRETO'])
    for k in range(7): P(caixa((-15 + k * 5, -84, 44.2), (1.4, 24, 1.2), 0.3, seg=1), M['METAL'])
    for s in (1, -1):
        P(caixa((s * 34, -102, 36), (10, 6, 14), 1.2), pele); P(caixa((s * 34, -102, 43.6), (3, 2, 2), 0.5), E)
    # TORRE hexagonal
    hexa = [(math.cos(math.radians(30 + k * 60)) * 36, math.sin(math.radians(30 + k * 60)) * 30) for k in range(6)]
    t = placa([(x * 1.0, y * 1.25) for (x, y) in hexa], 18, 'torre'); t.location = (0, -10, 52.5); ativo(t); bpy.ops.object.transform_apply(location=True)
    bevel(t, 1.6, 2, 30); P(t, pele, 25)
    t2 = placa([(x * 0.86, y * 1.08) for (x, y) in hexa], 3, 'torreTopo'); t2.location = (0, -12, 63); ativo(t2); bpy.ops.object.transform_apply(location=True); bevel(t2, 0.8, 2, 30); P(t2, pele, 25)
    for s in (1, -1):
        for k in range(3): P(caixa((s * 34, -24 + k * 9, 52), (2, 7.6, 10), 0.5, seg=1), M['METAL'])      # elos sobresselentes
        for k in range(4): pino(M, P, (s * 26, -46 + k * 4.5, 61), (s * 32, -48 + k * 4.5, 66), 1.6, E)      # lança-fumos
    # canhão: mantelete, cano com extrator de fumos e travão de boca de ouro
    P(caixa((0, 30, 52), (24, 10, 14), 3), E)
    P(cil((0, 72, 52), 4.4, 80, rot=(-90, 0, 0), v=24), pele)
    P(cil((0, 64, 52), 6.4, 14, rot=(-90, 0, 0), v=24), E)
    for y in (46, 90): P(toro((0, y, 52), 4.7, 0.9, rot=(90, 0, 0), seg=24, mseg=6), O)
    P(caixa((0, 114, 52), (13, 9, 9), 1.5), O)
    for s in (1, -1): P(caixa((s * 6.8, 114, 52), (0.6, 6, 6.5), 0.2, seg=1), M['PRETO'])
    # cúpula do comandante com metralhadora, antenas com bandeira, estrela e coroa
    P(cil((-12, -26, 67), 7, 5, v=24), pele); P(cil((-12, -26, 69.9), 7.4, 1.2, v=24), E)
    P(caixa((-12, -26, 72.5), (10, 10, 1.4), 2, rot=(-30, 0, 0), seg=2), pele)
    pino(M, P, (-6, -24, 71.5), (-6, 0, 72.5), 0.9, M['PRETO']); P(caixa((-6, -24, 71.5), (3, 6, 3), 0.6), M['PRETO'])
    for (x, y, h) in ((16, -30, 46), (20, -36, 36)):
        P(cil((x, y, 64.5 + h / 2), 0.5, h, v=6), M['METAL'])
    band = grelha('bandeira', 6, 2, lambda a, b: (16 + a * 14, -30 + math.sin(a * 5) * 1.6, 107.5 - b * 9))
    solidificar(band, 0.5); P(band, M['DET'], 30)
    estrela(M, P, (0, 8, 65), 6, O)
    coroa(M, P, (12, -8, 65.5), 4.6, 5, O, pontas=5)
    # faróis com grade, farolins, escapes e néon
    for s in (1, -1):
        P(cil((s * 30, 106, 32), 4, 4, rot=(90, 0, 0), v=20), M['METAL']); P(cil((s * 30, 108.2, 32), 3.2, 0.5, rot=(90, 0, 0), v=20), M['LUZ'])
        for k in range(3): P(cubo((s * 30 - 2.4 + k * 2.4, 109, 32), (0.4, 0.4, 8)), M['PRETO'])
    farolins(M, P, -107.8, 36, 22)
    escapes_tras(M, P, -108, 30, 14, 3)
    neon_baixo(M, P, 30, 180)
    return ''


# ================================================================== CHUVEIRO LENDA (remodelado: já não é só dourado)
def k_chuveiro_lenda(M, P):
    """v0.9x CHUVEIRO LENDA ("Jacuzzi Real"): banheira de porcelana branca com pés de garra de ouro, água azul a
    borbulhar com espuma, CHUVEIRO cromado em arco por cima do piloto com o chuveirinho grande e jatos de água,
    torneiras de ouro (quente/fria), PATO CAPITÃO à frente com boné, toalha às riscas enrolada, sabonete num pires de
    ouro, frascos de champô como nitro, azulejos aos quadrados na base, jatos de água como escapes e néon azul."""
    L, A, B, O = M['LOUCA'], M['AGUA'], M['BOLHA'], M['OURO']
    chassis_preto(M, P)
    top = banheira(M, P, L)
    P(tubo([(-30, 69, top - 1), (0, 70.6, top - 0.6), (30, 69, top - 1)], 1.4, 'borda'), O)
    for s in (1, -1): P(tubo([(s * 30.4, 64, top - 1), (s * 30.8, -6, top - 0.4), (s * 30.4, -76, top - 1)], 1.4, 'borda'), O)
    # pés de garra
    for (x, y) in ((22, 50), (-22, 50), (22, -62), (-22, -62)):
        P(esfera((x, y, 12), (5.4, 5.4, 4.6), 16, 8), O)
        for k in range(3):
            a = math.radians(-40 + k * 40 + (0 if y > 0 else 180))
            P(cil((x + math.sin(a) * 4, y + math.cos(a) * 4, 8.5), 1.4, 4, v=8, r2=0.3, rot=(180, 0, 0)), O)
    # azulejos aos quadrados na base
    for s in (1, -1):
        for i in range(12):
            for j in range(2):
                P(cubo((s * 31.2, 58 - i * 11, 10.5 + j * 5), (0.8, 10.6, 4.8)), M['AZUL'] if (i + j) % 2 == 0 else M['BRANCO'])
    # água a borbulhar e espuma
    random.seed(61)
    for k in range(40):
        x = random.uniform(-22, 22); y = random.uniform(-60, 62); r = random.uniform(0.8, 2.4)
        if -48 < y < -12 and abs(x) < 18: continue      # lugar do piloto
        P(esfera((x, y, top - 5.6 + r * 0.4), (r, r, r), 10, 6), B)
    for (x, y, r) in ((-18, 56, 5), (-12, 60, 4), (18, 58, 4.5), (22, 44, 3.6), (-22, -60, 4.2), (20, -64, 3.8), (-24, 10, 3.4), (24, -20, 3.2)):
        for j in range(3): P(esfera((x + j * 1.6, y - j, top - 5 + j * 1.4), (r - j, r - j, (r - j) * 0.7), 14, 8), M['BRANCO'])
    # chuveiro em arco por cima do piloto, chuveirinho grande e jatos
    P(tubo([(0, -78, top - 4), (0, -82, 66), (0, -76, 90), (0, -56, 98), (0, -34, 96), (0, -24, 90)], 2.0, 'chuveiro'), M['INOX'])
    P(cil((0, -22, 88), 11, 4, v=36, r2=7), M['INOX']); P(cil((0, -22, 85.8), 10.6, 0.6, v=36), M['PRETO'])
    for k in range(19):
        a = k * 2.4; r = 2 + (k % 4) * 2.2
        x, y = math.cos(a) * r, -22 + math.sin(a) * r
        P(cil((x, y, 85.4 - 6), 0.35, 12, v=6), A)
        P(esfera((x * 1.1, y, 85.4 - 14 - (k % 3) * 4), (0.6, 0.6, 1.1), 8, 6), A)
    for s in (1, -1):   # torneiras de ouro (quente/fria)
        P(tubo([(s * 9, -74, top - 2), (s * 9, -72, top + 7), (s * 9, -66, top + 7), (s * 9, -63, top + 4)], 1.3, 'torneira'), O)
        P(esfera((s * 9, -74, top + 9), (2.2, 2.2, 1.4), 12, 6), M['VERM'] if s > 0 else M['AZUL'])
    # pato capitão com boné
    pato(M, P, (16, 52, top - 5), 1.4)
    P(cil((16, 56.9, top + 13.4), 4.4, 2, v=24), M['ESC']); P(cil((16, 59.6, top + 12.6), 3.4, 0.6, v=24, rot=(-12, 0, 0)), M['PRETO'])
    P(cil((16, 56.9, top + 14.5), 1.4, 0.4, v=12), O)
    # toalha às riscas enrolada atrás, sabonete no pires, frascos de champô (nitro)
    P(cil((0, -84, top + 2), 5, 40, rot=(0, 90, 0), v=24), M['BRANCO'])
    for x in (-14, -4, 6, 16): P(cil((x, -84, top + 2), 5.1, 2.2, rot=(0, 90, 0), v=24), M['AZUL'])
    P(cil((-31.5, 20, top - 2), 5, 1.2, rot=(0, 90, 0), v=24), O); P(caixa((-33.6, 20, top - 2), (2.4, 7, 4), 1.2), M['ROSA'])
    for s, m in ((1, M['ROSA']), (-1, M['AZUL'])):
        P(cil((s * 38, -40, 26), 4, 18, v=20), m); P(cil((s * 38, -40, 36.5), 2, 3, v=12), M['BRANCO']); P(cil((s * 38, -40, 39), 2.8, 2, v=12), m)
    # volante de torneira em ouro, faróis, para-choques cromado
    volante(M, P, 30, top + 14, m=O)
    farois(M, P, 70, 22, 14, 4.5)
    P(tubo([(-40, 76, 14), (-30, 90, 14), (0, 94, 14), (30, 90, 14), (40, 76, 14)], 3, 'pc'), M['INOX'])
    # jatos de água como escapes e néon azul
    for s in (1, -1):
        P(cil((s * 14, -86, 18), 3, 8, rot=(90, 0, 0), v=16), M['INOX'])
        o = cil((s * 14, -98, 18), 2.6, 18, rot=(90, 0, 0), v=16, r2=6); P(o, A, 30)
    neon_baixo(M, P, 26)
    return 'gorda'


# kart -> função do LENDA (karts_garagem.py junta isto ao LENDA5)
# ================================================================== NINJA LENDA 2 (V2, "SHINOBI GT")
def k_ninja_lenda2(M, P):
    """V2 NINJA LENDA "SHINOBI GT": hipercarro em CUNHA (referência: Lamborghini Countach/Aventador e Sián) — nariz em
    lâmina, capô com vincos, guarda-lamas largos e angulosos sobre as rodas, entradas de ar HEXAGONAIS nos flancos,
    faróis em "Y" de néon, aileron enorme com placas em forma de ponta de KATANA, difusor com aletas e 4 escapes
    hexagonais com chama violeta. KATANAS: uma desembainhada de cada lado ao longo do flanco (lâmina de aço com fio
    claro, tsuba de ouro, cabo entrançado) e duas cruzadas atrás do banco. Máscara ninja nos faróis e shuriken no capô."""
    R, D, E, neon = M['CORPO'], M['DET'], M['ESC'], M['NEON']
    MET, OURO, PRETO = M['METAL'], M['OURO'], M['PRETO']
    chassis_preto(M, P)
    # casco central em cunha (baixo à frente, sobe para trás até ao motor)
    est = [(128, 10, 7, 9, 10, 6), (118, 30, 7, 10.5, 12.5, 20), (104, 46, 7, 12, 15, 32), (84, 53, 7, 14, 18, 36),
           (60, 54, 7, 15, 20, 36), (38, 47, 7, 15.5, 21.5, 33), (16, 41, 7, 16, 23, 29), (-12, 42, 7, 17, 26, 29),
           (-38, 50, 7, 18.5, 29, 33), (-62, 56, 7.5, 20, 31, 37), (-86, 56, 8, 20, 31, 37), (-106, 52, 9, 19.5, 29, 34),
           (-120, 44, 11, 18.5, 26, 28)]
    c = loft([(y, secao_jdm(w, z0, zs, zt, wt)) for (y, w, z0, zs, zt, wt) in est], 'casco')
    boole(c, caixa((0, -26, 44), (32, 58, 34), 8), 'DIFFERENCE')            # cockpit aberto para o piloto
    # cavas das rodas (o casco largo passa POR CIMA das rodas, como num hipercarro)
    for (y, z, r) in ((58.6, 13.35, 19.5), (-68.1, 15.9, 22.5)):
        for sx in (1, -1): boole(c, cil((sx * 44, y, z), r, 34, rot=(0, 90, 0), v=40), 'DIFFERENCE')
    bevel(c, 0.7, 3, 35); P(c, R, 35)
    # vincos do capô (duas arestas em V) e shuriken pintado no capô
    for s in (1, -1):
        P(caixa((s * 9, 84, 17.6), (2.2, 70, 1.6), 0.6, rot=(-6, 0, s * 5), seg=2), D)
    sh = estrela4(9, 2.6, 0.8); sh.location = (0, 70, 20.6); ativo(sh); bpy.ops.object.transform_apply(location=True); P(sh, MET, 20)
    # arestas das cavas (friso escuro à volta de cada roda)
    for s in (1, -1):
        for (y, z, r) in ((58.6, 13.35, 19.8), (-68.1, 15.9, 22.8)):
            P(toro((s * 46, y, z), r, 1.0, rot=(0, 90, 0), seg=40, mseg=6), E)
    # metade de baixo PRETA (saia lateral e lábio da frente): o carro fica bicolor e mais baixo à vista
    for s in (1, -1):
        P(caixa((s * 42.5, -6, 9.5), (6, 46, 7), 2, seg=2), PRETO)
    # "sobrancelhas" angulosas por cima das cavas (lâminas a seguir a roda) e respiros pretos atrás de cada roda
    for s in (1, -1):
        for (y, z, r) in ((58.6, 13.35, 19.8), (-68.1, 15.9, 22.8)):
            for k in range(3): P(caixa((s * 50.5, y - r - 4 - k * 3.6, 18 - k * 0.6), (3, 1.6, 9 - k * 2), 0.3, seg=1), PRETO)
    # espinha do motor atrás do cockpit (rampa angulosa à Countach) com respiros
    P(caixa((0, -74, 36), (30, 54, 8), 2.5, rot=(-6, 0, 0), seg=2), R)
    P(caixa((0, -74, 40.4), (22, 50, 1.6), 0.6, rot=(-6, 0, 0), seg=1), D)
    for s in (1, -1): P(caixa((s * 15.6, -74, 36.5), (1.6, 52, 7), 0.4, rot=(-6, 0, 0), seg=1), E)
    # flancos com entradas de ar HEXAGONAIS (atrás das rodas da frente e à frente das de trás)
    for s in (1, -1):
        for (y, tam, x) in ((28, 6.5, 44.2), (-30, 8.5, 45.2)):
            hx = cil((s * x, y, 15), tam, 3, rot=(0, 90, 0), v=6); P(hx, PRETO)
            P(toro((s * (x + 0.6), y, 15), tam, 0.9, rot=(0, 90, 0), seg=6, mseg=4), D)
            for k in range(3): P(caixa((s * (x + 0.8), y, 15 - tam * 0.5 + k * tam * 0.5), (1, tam * 1.5, 0.7), 0.2, seg=1), E)
    # nariz: lâmina (splitter) de aço com fio claro e máscara ninja com faróis em Y de néon
    lam = placa([(-34, 0), (34, 0), (24, 9), (0, 17), (-24, 9)], 1.6, 'lamina'); lam.location = (0, 116, 6.5); ativo(lam)
    bpy.ops.object.transform_apply(location=True); P(lam, MET, 20)
    P(caixa((0, 131.6, 7.3), (14, 1.2, 1.4), 0.4, seg=1), M['BRANCO'])
    mask = caixa((0, 112, 12.6), (40, 12, 4), 2, rot=(-14, 0, 0), seg=3); P(mask, PRETO)
    for s in (1, -1):
        P(caixa((s * 12, 116, 13.8), (10, 1.6, 1.4), 0.4, rot=(-14, 0, s * -18), seg=1), neon)    # traço do Y
        P(caixa((s * 17.5, 112.5, 13.2), (1.4, 7, 1.4), 0.4, rot=(-14, 0, s * 35), seg=1), neon)  # perna do Y
        P(caixa((s * 9, 117.6, 14.6), (9, 1.4, 1.2), 0.3, rot=(-14, 0, s * -10), seg=1), D)       # "sobrolho"
    # KATANAS desembainhadas ao longo dos flancos (ponta virada para a frente)
    for s in (1, -1):
        y0, x, z = -30, 44.6, 7.6   # na soleira, entre as rodas, ponta para a frente
        bl = placa([(0, 0), (40, 0.2), (56, 1.8), (66, 3.8), (63, 5.4), (50, 4.0), (34, 2.6), (0, 2.4)], 0.8, 'lamina')
        bl.rotation_euler = (math.radians(90), 0, math.radians(90)); bl.location = (s * x, y0 + 6, z); ativo(bl)
        bpy.ops.object.transform_apply(location=True, rotation=True); P(bl, MET, 15)
        P(tubo([(s * (x + 0.2), y0 + 10, z + 2.0), (s * (x + 0.2), y0 + 64, z + 4.2)], 0.3, 'fio'), M['BRANCO'])
        P(cil((s * x, y0 + 5, z + 1.2), 3.6, 1.2, rot=(90, 0, 0), v=10), OURO)                              # tsuba
        P(tubo([(s * x, y0 + 4, z + 1.2), (s * x, y0 - 9, z + 1.0)], 1.3, 'cabo'), D)
        for k in range(4): P(toro((s * x, y0 + 2 - k * 3, z + 1.1), 1.4, 0.35, rot=(90, 0, 0), seg=10, mseg=4), PRETO)
    # KATANAS cruzadas atrás do banco (bainha preta, guarda de ouro, cabo roxo)
    for s in (1, -1):
        a = Vector((s * 13, -66, 31)); d = Vector((-s * 0.45, -0.18, 1)).normalized()
        P(tubo([tuple(a), tuple(a + d * 44)], 1.9, 'bainha'), PRETO)
        P(toro(tuple(a + d * 44.5), 1.95, 0.45, seg=12, mseg=4), OURO)
        g = cil(tuple(a + d * 46), 4.6, 1.2, v=8); g.rotation_mode = 'QUATERNION'; g.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d); P(g, OURO)
        P(tubo([tuple(a + d * 47), tuple(a + d * 61)], 1.6, 'cabo'), D)
        for k in range(5): P(toro(tuple(a + d * (48 + k * 2.6)), 1.7, 0.45, seg=10, mseg=4), PRETO)
        P(esfera(tuple(a + d * 62), (1.9, 1.9, 1.9), 10, 6), OURO)
    # tampa do motor com grelha em lâminas e AILERON enorme com placas em ponta de katana
    for k in range(6): P(caixa((0, -58 - k * 6.5, 41.6 - k * 0.7), (20, 2.2, 1.2), 0.4, rot=(8, 0, 0), seg=1), PRETO)
    for s in (1, -1): P(caixa((s * 16, -104, 40), (3, 8, 18), 1, rot=(-12, 0, 0), seg=2), E)      # pilares
    P(caixa((0, -110, 49), (94, 20, 2.6), 1, rot=(-8, 0, 0), seg=3), PRETO)
    P(caixa((0, -117, 50.6), (92, 4, 3.6), 1, rot=(-8, 0, 0), seg=2), D)                                 # gurney
    for s in (1, -1):
        pl = placa_lado([(-14, -6), (12, -6), (18, 4), (6, 16), (-10, 12)], 1.4, (s * 47, -110, 47), 'placaKatana'); P(pl, MET, 20)
        P(caixa((s * 47.6, -110, 47), (1, 22, 1), 0.3, seg=1), neon)
        P(caixa((s * 56.6, -68.1, 27), (1.2, 30, 1.2), 0.3, seg=1), neon)
    # difusor com aletas, 4 escapes hexagonais com chama violeta, farolins em lâmina
    P(caixa((0, -119, 12), (58, 10, 8), 2, rot=(12, 0, 0), seg=2), PRETO)
    for k in range(5): P(caixa((-20 + k * 10, -121, 11), (1.2, 12, 9), 0.3, rot=(12, 0, 0), seg=1), E)
    for s in (1, -1):
        for k in range(2):
            x = s * (8 + k * 9); P(cil((x, -121, 21), 3.2, 8, rot=(90, 0, 0), v=6), MET)
            P(cil((x, -125.2, 21), 2.2, 1, rot=(90, 0, 0), v=6), PRETO); chama(M, P, (x, -126, 21), 10, 2.2)
        P(caixa((s * 20, -121.5, 27.5), (22, 1.4, 2), 0.5, rot=(0, 0, s * 8), seg=1), M['FAROLIN'])
    banco(M, P, -38, 18, larg=30); volante(M, P, 2, 42)
    P(caixa((0, 8, 28), (22, 8, 8), 3, rot=(-20, 0, 0)), E)
    
    neon_baixo(M, P, 26, 180)
    return 'gorda'


# ================================================================== NINJA LENDA 3 (V2, "SHINOBI SS" = CAMARO)
def k_ninja_lenda3(M, P):
    """V2 NINJA LENDA "SHINOBI SS": muscle car americano à CHEVROLET CAMARO SS (5.ª geração) em roxo, descapotável para o
    piloto: frente alta e quadrada com grelha estreita preta e faróis rasgados com anéis (halo), para-choques com
    entrada grande e faróis de nevoeiro redondos, capô comprido com POWER DOME e duas riscas pretas largas (capô e
    tampa da mala), "guelras" atrás das rodas da frente, ancas musculadas por cima das rodas de trás, linha de cintura
    alta, para-brisas com moldura, spoiler "ducktail", 4 farolins retangulares, difusor e 2 escapes duplos redondos.
    Toque ninja discreto: duas katanas cruzadas atrás do banco e o emblema shuriken na grelha."""
    pele, D, PRETO, MET = M['CORPO'], M['DET'], M['PRETO'], M['METAL']
    chassis_preto(M, P, 200)
    #            y    w   z0   zs    zt   wt
    est = [(122, 30, 9, 16, 21, 24), (116, 39, 8, 18, 24, 31), (104, 41, 8, 19.5, 26.5, 33), (86, 41.5, 8, 20, 27.5, 33),
           (66, 41.5, 8, 20.5, 28, 33), (46, 41, 8, 21, 28.5, 33), (26, 40.5, 8, 21.5, 29, 32), (6, 40.5, 8, 22, 29.5, 32),
           (-16, 41, 8, 22.5, 30, 32.5), (-38, 43, 8, 23, 31, 34), (-58, 44.5, 8, 23.5, 32, 35.5), (-78, 44.5, 8, 23.5, 32.5, 35.5),
           (-96, 43, 8.5, 23, 32.5, 34), (-110, 40, 9.5, 22.5, 32, 32), (-118, 35, 11, 22, 31, 28)]
    c = loft([(y, secao_jdm(w, z0, zs, zt, wt)) for (y, w, z0, zs, zt, wt) in est], 'carrocaria')
    arcos(c, 4.5, 40)
    boole(c, caixa((0, -26, 42), (42, 62, 30), 7), 'DIFFERENCE')                          # descapotável (o piloto senta-se)
    bevel(c, 1.0, 3, 40); P(c, pele, 35)
    # POWER DOME no capô e as duas riscas pretas largas (capô, tejadilho aberto e mala)
    P(caixa((0, 96, 29.6), (16, 2.2, 1.6), 0.6, seg=1), PRETO)                            # respiro da dome
    # riscas PINTADAS: cópia da chapa cortada numa tira (seguem a forma exata do capô, da dome e da mala)
    dome = caixa((0, 74, 28.6), (26, 56, 3.4), 1.6, rot=(-2, 0, 0), seg=3)
    for x in (-7.5, 7.5):
        for base, zmin in ((c, 23.5), (dome, 28)):
            st = base.copy(); st.data = base.data.copy(); bpy.context.collection.objects.link(st)
            boole(st, cubo((x, 0, zmin + 20), (5.4, 300, 40)), 'INTERSECT')
            boole(st, caixa((0, -26, 42), (44, 64, 32), 7), 'DIFFERENCE')
            solidificar(st, 0.5, off=1.0); P(st, PRETO, 30)
    P(dome, pele, 35)
    # FRENTE: grelha estreita preta, faróis rasgados com halo, para-choques com entrada grande e faróis de nevoeiro
    P(caixa((0, 123.2, 19.5), (52, 2.2, 6), 1.2, seg=2), PRETO)
    for k in range(3): P(caixa((0, 124.4, 17.6 + k * 1.9), (48, 0.6, 0.5), 0.2, seg=1), MET)
    P(cil((0, 124.6, 19.5), 2.6, 0.8, rot=(90, 0, 0), v=4), M['OURO'])                   # emblema (shuriken/gravata)
    for s in (1, -1):
        P(caixa((s * 32, 120.6, 20.6), (12, 3, 4.4), 1.2, rot=(0, s * 14, 0), seg=2), PRETO)
        P(toro((s * 28.6, 122.2, 20.6), 1.7, 0.45, rot=(90, 0, 0), seg=16, mseg=4), M['LUZ'])       # halo
        P(toro((s * 34.8, 121.2, 20.6), 1.7, 0.45, rot=(90, 0, s * 0), seg=16, mseg=4), M['LUZ'])
        P(caixa((s * 32, 121.8, 22.6), (11, 1.2, 0.8), 0.3, rot=(0, s * 14, 0), seg=1), M['FAROLIN'] if False else M['LARANJA'] if 'LARANJA' in M else M['MOST'])
        P(cil((s * 26, 125.2, 11.4), 2.4, 1.4, rot=(90, 0, 0), v=20), M['LUZ'])               # nevoeiro
        P(toro((s * 26, 125.4, 11.4), 2.6, 0.5, rot=(90, 0, 0), seg=20, mseg=4), PRETO)
    P(caixa((0, 124.6, 11.6), (34, 2.4, 6.4), 1.6, seg=2), PRETO)                         # entrada de ar de baixo
    P(caixa((0, 126.4, 7.4), (60, 4, 1.6), 0.8, seg=2), PRETO)                            # lábio
    # flancos: guelras atrás das rodas da frente, friso da cintura, espelhos
    for s in (1, -1):
        for k in range(3): P(caixa((s * 41.6, 34 - k * 3.6, 17 + k * 0.4), (1.4, 1.6, 7 - k), 0.3, rot=(0, 0, 0), seg=1), PRETO)
        P(tubo([(s * 41.4, 40, 21.6), (s * 41.6, -10, 22.4), (s * 44, -40, 23.6), (s * 45.2, -62, 24)], 0.5, 'friso'), D)
        P(caixa((s * 43.5, 18, 31.5), (6, 4, 3.4), 1.2, seg=2), pele); P(caixa((s * 46.4, 18.6, 31.5), (0.6, 2.6, 2.6), 0.3, seg=1), MET)
    # para-brisas com moldura (descapotável)
    ws = caixa((0, 12, 34.5), (60, 1.6, 12), 1.0, rot=(-34, 0, 0), seg=2); P(ws, M['VIDRO'])
    P(caixa((0, 8.5, 39.8), (62, 3, 1.8), 0.8, rot=(-34, 0, 0), seg=2), PRETO)
    for s in (1, -1): P(caixa((s * 30.6, 12, 34.5), (1.8, 2.4, 13), 0.6, rot=(-34, 0, 0), seg=2), PRETO)
    # TRASEIRA: spoiler ducktail, 4 farolins retangulares, difusor e 2 escapes duplos redondos
    P(caixa((0, -116, 33.6), (66, 8, 2.4), 1.2, rot=(10, 0, 0), seg=2), pele)
    P(caixa((0, -119.6, 26), (70, 1.6, 7), 1, seg=2), PRETO)                              # painel preto dos farolins
    for s in (1, -1):
        for x in (12, 26): P(caixa((s * x, -120.6, 26), (11, 1.2, 4.6), 0.6, seg=2), M['FAROLIN'])
        P(caixa((s * 19, -121, 26), (0.8, 1, 5), 0.2, seg=1), PRETO)
    P(caixa((0, -120, 12), (52, 6, 6), 1.6, rot=(14, 0, 0), seg=2), PRETO)
    for s in (1, -1):
        for x in (14, 20):
            P(cil((s * x, -123, 11), 2.4, 6, rot=(90, 0, 0), v=20), MET); P(cil((s * x, -126.2, 11), 1.7, 0.8, rot=(90, 0, 0), v=20), PRETO)
            chama(M, P, (s * x, -127, 11), 8, 1.8)
    # katanas cruzadas atrás do banco (o toque ninja)
    for s in (1, -1):
        a = Vector((s * 13, -62, 31)); d = Vector((-s * 0.45, -0.18, 1)).normalized()
        P(tubo([tuple(a), tuple(a + d * 40)], 1.8, 'bainha'), PRETO)
        P(toro(tuple(a + d * 40.5), 1.9, 0.45, seg=12, mseg=4), M['OURO'])
        g = cil(tuple(a + d * 42), 4.4, 1.2, v=8); g.rotation_mode = 'QUATERNION'; g.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d); P(g, M['OURO'])
        P(tubo([tuple(a + d * 43), tuple(a + d * 56)], 1.5, 'cabo'), D)
        for k in range(5): P(toro(tuple(a + d * (44 + k * 2.4)), 1.6, 0.42, seg=10, mseg=4), PRETO)
    banco(M, P, -36, 18, larg=30); volante(M, P, 2, 42)
    P(caixa((0, 8, 28), (22, 8, 8), 3, rot=(-20, 0, 0)), PRETO)
    neon_baixo(M, P, 26, 180)
    return 'gorda'


def k_ninja_lenda4(M, P):
    """V2.1 NINJA LENDA "SHINOBI SS" refeito: o Camaro SS ficou mais alto, largo e musculado (as rodas já não ficam maiores
    que o carro): guarda-lamas ALARGADOS por cima das rodas, cintura "garrafa de coca-cola", capô alto com power dome e
    respiros, as duas RISCAS PRETAS largas, frente agressiva (faróis rasgados com sobrancelha LED roxa, grelha com
    friso néon, splitter de carbono com canards), saias e difusor de carbono com alhetas, ASA GT em pescoço de cisne
    com placas laterais, barra de farolins de ponta a ponta, 4 escapes, katanas cruzadas atrás do banco."""
    pele, D, PRETO, MET, CARB, NEON = M['CORPO'], M['DET'], M['PRETO'], M['METAL'], M['CARB'], M['NEON']
    chassis_preto(M, P, 200)
    #            y    w   z0   zs    zt   wt
    est = [(124, 34, 9, 18, 24.5, 25), (117, 44, 8, 22, 28.5, 33), (102, 49, 8, 25, 32.5, 34), (84, 49.5, 8, 26, 34, 33),
           (66, 49, 8, 26, 34, 32), (48, 47, 8, 25.5, 33, 31), (28, 44, 8, 24.5, 31.5, 31), (8, 43.5, 8, 24.5, 31.5, 31),
           (-14, 45, 8, 25.5, 32.5, 31), (-36, 49, 8, 27, 35, 33), (-56, 51.5, 8, 28.5, 37, 35), (-78, 51.5, 8, 28.5, 37.5, 35),
           (-96, 49.5, 8.5, 28, 37, 34), (-110, 45, 9.5, 27, 36, 32), (-120, 39, 11, 26, 34.5, 28)]
    c = loft([(y, secao_jdm(w, z0, zs, zt, wt)) for (y, w, z0, zs, zt, wt) in est], 'carrocaria')
    # guarda-lamas alargados (ancas de muscle car) antes de cortar as cavas
    for s in (1, -1):
        boole(c, caixa((s * 47.5, 58.6, 24), (9, 42, 17), 4.5), 'UNION')
        boole(c, caixa((s * 50.5, -68.1, 26.5), (9, 50, 21), 5), 'UNION')
    arcos(c, 4.0, 46)
    boole(c, caixa((0, -26, 44.5), (44, 62, 30), 7), 'DIFFERENCE')                       # descapotável (o piloto senta-se)
    bevel(c, 1.0, 3, 40); P(c, pele, 35)
    # POWER DOME + as duas riscas pretas largas (cópia da chapa cortada numa tira: seguem a forma exata)
    dome = caixa((0, 76, 33.8), (26, 54, 3.6), 1.6, rot=(-2, 0, 0), seg=3)
    for x in (-7.5, 7.5):
        for base, zmin in ((c, 27.5), (dome, 33)):
            st = base.copy(); st.data = base.data.copy(); bpy.context.collection.objects.link(st)
            boole(st, cubo((x, 0, zmin + 20), (5.6, 300, 40)), 'INTERSECT')
            boole(st, caixa((0, -26, 44.5), (46, 64, 32), 7), 'DIFFERENCE')
            solidificar(st, 0.5, off=1.0); P(st, PRETO, 30)
    P(dome, pele, 35)
    P(caixa((0, 98, 35.4), (16, 2.4, 1.8), 0.6, seg=1), PRETO)                              # respiro da dome
    for s in (1, -1):                                                                         # respiros do capô
        P(caixa((s * 22, 100, 33.2), (9, 13, 1.2), 0.5, rot=(-3, 0, 0), seg=1), PRETO)
        for k in range(4): P(caixa((s * 22, 95.5 + k * 3, 33.9), (8, 0.7, 0.5), 0.2, rot=(-3, 0, 0), seg=1), CARB)
    # FRENTE agressiva: grelha baixa e larga com friso néon, faróis rasgados com sobrancelha LED, emblema
    P(caixa((0, 124.8, 21), (50, 2.4, 6.6), 1.2, seg=2), PRETO)
    for k in range(3): P(caixa((0, 126, 19.2 + k * 1.9), (46, 0.6, 0.5), 0.2, seg=1), CARB)
    P(caixa((0, 126.3, 24.4), (44, 0.8, 0.7), 0.3, seg=1), NEON)                             # friso néon por cima da grelha
    P(cil((0, 126.4, 21), 2.8, 0.8, rot=(90, 0, 0), v=4), M['OURO'])                        # emblema shuriken
    for s in (1, -1):
        P(caixa((s * 34, 121.6, 22.6), (14, 3.4, 4.6), 1.2, rot=(0, s * 16, s * -6), seg=2), PRETO)   # caixa do farol
        P(caixa((s * 34, 123.4, 23.4), (12, 1, 2.4), 0.5, rot=(0, s * 16, s * -6), seg=1), M['LUZ'])
        P(caixa((s * 33, 122.8, 25.6), (14, 1.2, 0.9), 0.3, rot=(0, s * 16, s * -10), seg=1), NEON)  # sobrancelha LED
        P(caixa((s * 30, 126.2, 12.6), (10, 1.6, 2.4), 0.6, rot=(0, 0, s * 8), seg=1), NEON)       # luz diurna em baixo
    P(caixa((0, 125.6, 13), (34, 2.6, 6.6), 1.6, seg=2), PRETO)                            # entrada de ar de baixo
    P(caixa((0, 128.6, 7.6), (74, 7, 1.4), 0.6, seg=2), CARB)                               # SPLITTER de carbono
    for s in (1, -1):
        P(caixa((s * 34, 129.6, 8.6), (6, 4, 1.0), 0.4, rot=(0, 0, s * -8), seg=1), CARB)
        P(caixa((s * 44, 124, 14), (10, 5, 1.0), 0.4, rot=(0, 0, s * 18), seg=1), CARB)    # canards
        P(caixa((s * 44, 124, 18.5), (8, 4.6, 0.9), 0.4, rot=(0, 0, s * 14), seg=1), CARB)
    # flancos: guelras atrás das rodas da frente, saias de carbono com néon, friso e espelhos
    for s in (1, -1):
        for k in range(3): P(caixa((s * 45.6, 32 - k * 3.6, 19 + k * 0.4), (1.4, 1.6, 7 - k), 0.3, seg=1), PRETO)
        P(caixa((s * 46.2, -4, 9.2), (5, 92, 3.4), 1.2, seg=2), CARB)
        P(caixa((s * 48.6, -4, 9.2), (0.6, 86, 0.8), 0.2, seg=1), NEON)
        P(tubo([(s * 45, 40, 24), (s * 44.4, 0, 24.6), (s * 46.5, -30, 26.4), (s * 49.5, -50, 27.6)], 0.5, 'friso'), D)
        P(caixa((s * 46.5, 18, 35), (6, 4, 3.4), 1.2, seg=2), pele); P(caixa((s * 49.4, 18.6, 35), (0.6, 2.6, 2.6), 0.3, seg=1), MET)
    # para-brisas com moldura (descapotável)
    P(caixa((0, 12, 37), (62, 1.6, 12), 1.0, rot=(-34, 0, 0), seg=2), M['VIDRO'])
    P(caixa((0, 8.5, 42.3), (64, 3, 1.8), 0.8, rot=(-34, 0, 0), seg=2), PRETO)
    for s in (1, -1): P(caixa((s * 31.6, 12, 37), (1.8, 2.4, 13), 0.6, rot=(-34, 0, 0), seg=2), PRETO)
    # TRASEIRA: ducktail, barra de farolins de ponta a ponta, difusor com alhetas e 4 escapes
    P(caixa((0, -117, 37.6), (68, 8, 2.4), 1.2, rot=(10, 0, 0), seg=2), pele)
    P(caixa((0, -120.4, 29.5), (74, 1.6, 7.4), 1, seg=2), PRETO)
    P(caixa((0, -121.4, 31.4), (70, 1.0, 1.2), 0.3, seg=1), M['FAROLIN'])                  # barra de LED
    for s in (1, -1):
        for x in (13, 27): P(caixa((s * x, -121.4, 28.6), (12, 1.2, 3.6), 0.6, seg=2), M['FAROLIN'])
    P(caixa((0, -121, 13), (60, 7, 7), 1.6, rot=(14, 0, 0), seg=2), CARB)                  # difusor
    for x in (-24, -12, 0, 12, 24): P(caixa((x, -123, 11), (1.2, 8, 7), 0.3, seg=1), CARB)
    for s in (1, -1):
        for x in (16, 22):
            P(cil((s * x, -124, 12.5), 2.4, 6, rot=(90, 0, 0), v=20), MET); P(cil((s * x, -127.2, 12.5), 1.7, 0.8, rot=(90, 0, 0), v=20), PRETO)
            chama(M, P, (s * x, -128, 12.5), 8, 1.8)
    # ASA GT em pescoço de cisne (presa por cima), placas laterais e gurney roxo
    for s in (1, -1):
        P(tubo([(s * 16, -106, 36.5), (s * 16, -112, 44), (s * 16, -116, 50.5)], 1.4, 'cisne'), CARB)
        P(caixa((s * 41, -116, 49), (1.6, 20, 12), 0.6, seg=2), pele)                       # placas laterais
        P(caixa((s * 41.9, -116, 49), (0.5, 16, 1.0), 0.2, seg=1), NEON)
    P(caixa((0, -116, 51.5), (82, 15, 2.0), 0.9, rot=(-6, 0, 0), seg=2), CARB)
    P(caixa((0, -123.4, 53.2), (80, 1.2, 2.2), 0.4, seg=1), pele)                           # gurney
    # katanas cruzadas atrás do banco (o toque ninja)
    for s in (1, -1):
        a = Vector((s * 13, -62, 34)); d = Vector((-s * 0.45, -0.18, 1)).normalized()
        P(tubo([tuple(a), tuple(a + d * 40)], 1.8, 'bainha'), PRETO)
        P(toro(tuple(a + d * 40.5), 1.9, 0.45, seg=12, mseg=4), M['OURO'])
        g = cil(tuple(a + d * 42), 4.4, 1.2, v=8); g.rotation_mode = 'QUATERNION'; g.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d); P(g, M['OURO'])
        P(tubo([tuple(a + d * 43), tuple(a + d * 56)], 1.5, 'cabo'), D)
        for k in range(5): P(toro(tuple(a + d * (44 + k * 2.4)), 1.6, 0.42, seg=10, mseg=4), PRETO)
    banco(M, P, -36, 18, larg=30); volante(M, P, 2, 42)
    P(caixa((0, 8, 29), (22, 8, 8), 3, rot=(-20, 0, 0)), PRETO)
    neon_baixo(M, P, 30, 180)
    return 'gorda'


def secao_quadrada(w, z0, zt, r, n=4):
    """secção de muscle car "caixote": lados quase a direito (um pouco de tumblehome), teto/capô plano e esquina com raio r"""
    lado = [(w * 0.92, z0), (w, z0 + 3)]
    for k in range(n + 1):
        a = (k / n) * math.pi / 2
        lado.append((w - r + r * math.cos(a) - (zt - z0) * 0.025 * (k / n), zt - r + r * math.sin(a)))
    return [(-w * 0.85, z0 - 0.5), (w * 0.85, z0 - 0.5)] + lado + [(-x, z) for (x, z) in reversed(lado)]


def k_ninja_lenda5(M, P):
    """V2.1 NINJA LENDA "SHINOBI SS" com personalidade: muscle car ALTO e QUADRADO (lados direitos, capô plano e alto a
    44 cm, frente vertical), cara de NINJA — uma faixa preta de lado a lado na frente (a máscara) com dois OLHOS rasgados
    em néon roxo, zangados —, entrada de ar RAM-AIR a sair do capô, power dome, riscas pretas largas, guarda-lamas
    alargados, saias/splitter/difusor de carbono, asa GT, e as FITAS do hachimaki (bandana) a esvoaçar atrás."""
    pele, D, PRETO, MET, CARB, NEON = M['CORPO'], M['DET'], M['PRETO'], M['METAL'], M['CARB'], M['NEON']
    chassis_preto(M, P, 200)
    #        y    w   z0   zt   r
    est = [(125, 41, 9, 40, 4), (119, 46.5, 8, 42.5, 5), (102, 49.5, 8, 44, 6), (84, 49.5, 8, 44, 6), (66, 48.5, 8, 43, 6),
           (48, 46, 8, 40.5, 6), (30, 44.5, 8, 37, 6), (8, 44, 8, 35.5, 6), (-14, 46, 8, 36.5, 6), (-36, 50, 8, 39.5, 7),
           (-56, 52.5, 8, 41.5, 7), (-78, 52.5, 8, 42, 7), (-96, 50.5, 8.5, 41.5, 7), (-110, 47.5, 9.5, 40.5, 6), (-121, 44, 11, 39, 5)]
    c = loft([(y, secao_quadrada(w, z0, zt, r)) for (y, w, z0, zt, r) in est], 'carrocaria')
    for s in (1, -1):                                                                       # guarda-lamas alargados
        boole(c, caixa((s * 48.5, 58.6, 27), (8, 42, 22), 4), 'UNION')
        boole(c, caixa((s * 51.5, -68.1, 29), (8, 50, 24), 4.5), 'UNION')
    arcos(c, 6.5, 52)
    cockpit = lambda: caixa((0, -26, 42.5), (44, 62, 31), 6)
    boole(c, cockpit(), 'DIFFERENCE')                                                      # descapotável
    bevel(c, 0.8, 2, 40); P(c, pele, 35)
    # riscas pretas largas (cópia da chapa cortada numa tira: descem também pela cara e pela traseira)
    dome = caixa((0, 74, 44.4), (26, 50, 3.6), 1.4, rot=(-1.5, 0, 0), seg=2)
    for x in (-7.5, 7.5):
        for base, zmin in ((c, 33), (dome, 43.5)):
            st = base.copy(); st.data = base.data.copy(); bpy.context.collection.objects.link(st)
            boole(st, cubo((x, 0, zmin + 20), (5.6, 300, 40)), 'INTERSECT')
            boole(st, caixa((0, -26, 42.5), (46, 64, 33), 6), 'DIFFERENCE')
            solidificar(st, 0.5, off=1.0); P(st, PRETO, 30)
    P(dome, pele, 35)
    # RAM-AIR: tomada de ar a sair do capô, com a boca preta e rede
    P(caixa((0, 92, 46.6), (22, 18, 6), 1.6, rot=(-4, 0, 0), seg=2), pele)
    P(caixa((0, 101.2, 47), (19, 1.6, 4.2), 0.6, seg=1), PRETO)
    for k in range(4): P(caixa((-6.75 + k * 4.5, 101.8, 47), (0.6, 0.6, 4), 0.2, seg=1), CARB)
    for s in (1, -1):                                                                       # respiros e fechos do capô
        P(caixa((s * 26, 104, 43.7), (9, 12, 1.0), 0.4, seg=1), PRETO)
        for k in range(4): P(caixa((s * 26, 99.5 + k * 3, 44.3), (8, 0.7, 0.5), 0.2, seg=1), CARB)
        P(cil((s * 34, 116, 43.6), 1.6, 1.0, v=12), MET)
    # CARA DE NINJA: máscara preta de lado a lado, olhos rasgados em néon (zangados: descem para o meio)
    P(caixa((0, 125.6, 31), (82, 2.6, 10.5), 1.2, seg=2), PRETO)
    for s in (1, -1):
        P(caixa((s * 30, 125.5, 37.2), (24, 2.4, 2.2), 0.6, rot=(0, 0, s * 9), seg=1), PRETO)      # canto da máscara
        P(caixa((s * 19, 126.9, 31.4), (24, 1.2, 5.2), 1.0, rot=(0, 0, s * 15), seg=2), NEON)     # OLHO rasgado
        P(caixa((s * 17, 127.7, 31.0), (14, 0.8, 1.4), 0.4, rot=(0, 0, s * 15), seg=1), M['LUZ'])  # brilho do olho
        P(caixa((s * 18, 126.4, 37.0), (22, 2.2, 2.0), 0.6, rot=(0, 0, s * 20), seg=1), PRETO)     # sobrancelha zangada
        P(caixa((s * 32, 127.0, 32.6), (9, 1.0, 1.8), 0.4, rot=(0, 0, s * 6), seg=1), M['LUZ'])   # farol
    P(cil((0, 127.2, 31), 3.0, 0.8, rot=(90, 0, 0), v=4), M['OURO'])                        # shuriken no meio da máscara
    # grelha baixa larga, nevoeiros, splitter e canards de carbono
    P(caixa((0, 125.8, 17.5), (52, 2.6, 9), 1.4, seg=2), PRETO)
    for k in range(4): P(caixa((0, 127, 14.4 + k * 2.1), (48, 0.6, 0.5), 0.2, seg=1), CARB)
    for s in (1, -1):
        P(cil((s * 33, 126.6, 17.5), 2.4, 1.2, rot=(90, 0, 0), v=16), NEON)
    P(caixa((0, 129.5, 7.6), (80, 8, 1.4), 0.6, seg=2), CARB)
    for s in (1, -1):
        P(caixa((s * 47, 125, 16), (10, 5, 1.0), 0.4, rot=(0, 0, s * 18), seg=1), CARB)
        P(caixa((s * 47, 125, 21), (8, 4.6, 0.9), 0.4, rot=(0, 0, s * 14), seg=1), CARB)
    # V2.1 FLANCOS COM DETALHE (o lado era roxo liso): faixa preta baixa com um corte de katana, linha néon por cima,
    # shuriken dourado na porta, frisos da porta, escape lateral cromado e tampa do depósito
    for s in (1, -1):
        for (zc, alt, mat_, y0, y1) in ((20.5, 8, PRETO, -46, 42), (25.6, 1.0, NEON, -46, 42)):
            fx = c.copy(); fx.data = c.data.copy(); bpy.context.collection.objects.link(fx)
            boole(fx, cubo((s * 58, (y0 + y1) / 2, zc), (40, y1 - y0, alt)), 'INTERSECT')
            if mat_ is PRETO:
                boole(fx, cubo((s * 58, 30, zc + 6), (42, 26, 10), rot=(28, 0, 0)), 'DIFFERENCE')   # corte de katana
            solidificar(fx, 0.4, off=1.0); P(fx, mat_, 30)
        x_porta = s * 45.9
        P(cil((x_porta, -6, 31), 6.4, 0.6, rot=(0, 90, 0), v=24), PRETO)
        P(cil((s * 46.3, -6, 31), 5.2, 0.6, rot=(0, 90, 0), v=4), M['OURO'])
        P(cil((s * 46.4, -6, 31), 5.2, 0.6, rot=(45, 90, 0), v=4), M['OURO'])
        P(cil((s * 46.6, -6, 31), 1.3, 0.6, rot=(0, 90, 0), v=12), PRETO)
        for yl in (16, -28):
            P(caixa((s * 45.6, yl, 25), (0.5, 0.5, 18), 0.1, seg=1), PRETO)               # frisos da porta
        P(caixa((s * 45.8, 9, 33.5), (0.8, 4.5, 1.1), 0.3, seg=1), PRETO)                # puxador
        P(cil((s * 48.2, -3, 14), 1.7, 64, rot=(90, 0, 0), v=16), MET)                    # escape lateral
        P(caixa((s * 48.6, -3, 15.3), (1.2, 40, 2.6), 0.5, seg=1), CARB)                 # proteção de calor
        P(cil((s * 48.2, -35.5, 14), 1.2, 1.2, rot=(90, 0, 0), v=16), PRETO)
        P(cil((s * 48.9, -102, 33), 2.4, 0.6, rot=(0, 90, 0), v=16), MET)                 # tampa do depósito
    # flancos: guelras, saias de carbono com néon, friso, espelhos
    for s in (1, -1):
        for k in range(3): P(caixa((s * 47.8, 32 - k * 3.8, 24 + k * 0.5), (1.4, 1.8, 9 - k), 0.3, seg=1), PRETO)
        P(caixa((s * 47.5, -4, 9.2), (5, 92, 3.6), 1.2, seg=2), CARB)
        P(caixa((s * 50, -4, 9.2), (0.6, 86, 0.8), 0.2, seg=1), NEON)
        P(tubo([(s * 47.6, 44, 33), (s * 45.8, 0, 30.5), (s * 48.6, -34, 33.4), (s * 51.6, -54, 35)], 0.5, 'friso'), D)
        P(caixa((s * 48, 20, 39), (6, 4, 3.4), 1.2, seg=2), pele); P(caixa((s * 51, 20.6, 39), (0.6, 2.6, 2.6), 0.3, seg=1), MET)
    # para-brisas com moldura
    P(caixa((0, 13, 41), (64, 1.6, 12), 1.0, rot=(-34, 0, 0), seg=2), M['VIDRO'])
    P(caixa((0, 9.5, 46.3), (66, 3, 1.8), 0.8, rot=(-34, 0, 0), seg=2), PRETO)
    for s in (1, -1): P(caixa((s * 32.6, 13, 41), (1.8, 2.4, 13), 0.6, rot=(-34, 0, 0), seg=2), PRETO)
    # TRASEIRA alta: ducktail, barra de farolins, difusor com alhetas, 4 escapes
    P(caixa((0, -118.5, 41.6), (72, 8, 2.4), 1.0, rot=(12, 0, 0), seg=2), pele)
    P(caixa((0, -121.6, 31.5), (80, 1.6, 9), 1, seg=2), PRETO)
    P(caixa((0, -122.6, 34.6), (74, 1.0, 1.3), 0.3, seg=1), M['FAROLIN'])
    for s in (1, -1):
        for x in (14, 29): P(caixa((s * x, -122.6, 30.6), (13, 1.2, 4.2), 0.6, seg=2), M['FAROLIN'])
    P(caixa((0, -122, 13.5), (62, 7, 8), 1.6, rot=(14, 0, 0), seg=2), CARB)
    for x in (-24, -12, 0, 12, 24): P(caixa((x, -124, 11.5), (1.2, 8, 8), 0.3, seg=1), CARB)
    for s in (1, -1):
        for x in (17, 23):
            P(cil((s * x, -125, 13), 2.5, 6, rot=(90, 0, 0), v=20), MET); P(cil((s * x, -128.2, 13), 1.8, 0.8, rot=(90, 0, 0), v=20), PRETO)
            chama(M, P, (s * x, -129, 13), 8, 1.8)
    # ASA GT em pescoço de cisne
    for s in (1, -1):
        P(tubo([(s * 17, -106, 40.5), (s * 17, -112, 48), (s * 17, -116, 54.5)], 1.5, 'cisne'), CARB)
        P(caixa((s * 43, -116, 53), (1.6, 20, 13), 0.6, seg=2), pele)
        P(caixa((s * 43.9, -116, 53), (0.5, 16, 1.0), 0.2, seg=1), NEON)
    P(caixa((0, -116, 55.6), (86, 15, 2.0), 0.9, rot=(-6, 0, 0), seg=2), CARB)
    P(caixa((0, -123.4, 57.3), (84, 1.2, 2.2), 0.4, seg=1), pele)
    # FITAS DO HACHIMAKI: nó atrás da asa e duas fitas a esvoaçar para trás (o lenço do ninja)
    P(esfera((0, -124.8, 55.5), (3.4, 2.6, 3.0), 12, 8), D)
    for s, fase in ((1, 0.0), (-1, 1.3)):
        for k in range(7):
            t = k / 6
            y = -127 - k * 6.8
            z = 55 - k * 3.0 + math.sin(k * 1.1 + fase) * 3.0
            x = s * (2.5 + k * 2.0)
            P(caixa((x, y, z), (7.5 - t * 2.5, 7.4, 0.9), 0.3, rot=(math.sin(k * 1.1 + fase) * -22, s * 8, s * (14 + k * 4)), seg=1), D)
    # katanas cruzadas atrás do banco
    for s in (1, -1):
        a = Vector((s * 13, -62, 36)); d = Vector((-s * 0.45, -0.18, 1)).normalized()
        P(tubo([tuple(a), tuple(a + d * 40)], 1.8, 'bainha'), PRETO)
        P(toro(tuple(a + d * 40.5), 1.9, 0.45, seg=12, mseg=4), M['OURO'])
        g = cil(tuple(a + d * 42), 4.4, 1.2, v=8); g.rotation_mode = 'QUATERNION'; g.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d); P(g, M['OURO'])
        P(tubo([tuple(a + d * 43), tuple(a + d * 56)], 1.5, 'cabo'), D)
        for k in range(5): P(toro(tuple(a + d * (44 + k * 2.4)), 1.6, 0.42, seg=10, mseg=4), PRETO)
    banco(M, P, -36, 18, larg=30); volante(M, P, 2, 42)
    P(caixa((0, 8, 29), (22, 8, 8), 3, rot=(-20, 0, 0)), PRETO)
    neon_baixo(M, P, 30, 180)
    return 'gorda'


LENDAS_V09V = dict(ninja='k_ninja_lenda5', tanque='k_tanque_lenda', chuveiro='k_chuveiro_lenda',   # v0.9x
                   taco='k_taco_lenda', pizza='k_pizza_lenda', jdm='k_jdm_lenda', trono='k_trono_lenda2',
                   pesadelo='k_pesadelo_lenda2', coroa='k_coroa_lenda2')

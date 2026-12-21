"""21/12/2026 — FUGA DAS AULAS passa a EXPOCOLGAIA (A-B). Feedback: "o mapa, o sentido e a lógica não funcionaram";
ideia do Augusto: "a fuga do Col nova pode ser tipo uma ExpoColgaia".

A ExpoColgaia (Colégio de Gaia, 3 dias de março — a de 2027 é de 18 a 20) é a feira em que cada curso monta o seu
stand. O mapa passa a ser A CORRIDA DA EXPO: arranca no stand do ITM (3 x 6 m com teto, portão de rolar e os cabos à
vista que a DT faz questão de ter; metade azul da Team Dino, metade vermelha da Team Magma, photobooth, sumos azuis e
vermelhos, o Dino e o Magma insufláveis) e desce pela cidade com a feira espalhada pela estrada: stands dos outros
cursos com faixa, balcão e ecrãs, arcos de balões, bandeirolas com as cores do Colégio, o torneio de FIFA num ecrã
gigante e o arco "EXPOCOLGAIA 2027" na partida e na meta. Corre por cima do JSON (marca 'ex'); gera as faixas em PNG.
Uso: python3 Ferramentas/remake/expocolgaia.py
"""
import json, math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from rio_brasil import Mapa, rodar, BRILHA, METAL, meta, TEX
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONTE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Assets', 'ITM_Jogo', 'Resources', 'ITM_Fonte', 'Bungee.ttf')
CURSOS = [('ITM', (37, 99, 235), (255, 194, 61)), ('CIÊNCIAS', (31, 160, 90), (255, 255, 255)), ('ECONOMIA', (20, 40, 90), (255, 214, 80)),
          ('HUMANIDADES', (150, 40, 60), (255, 255, 255)), ('ARTES', (240, 90, 160), (255, 255, 255)), ('DESPORTO', (230, 110, 30), (255, 255, 255)),
          ('AM', (120, 60, 200), (255, 255, 255)), ('EIA', (0, 150, 170), (255, 255, 255)), ('LÍNGUAS', (200, 160, 30), (20, 20, 40))]


def texturas():
    f = lambda n: ImageFont.truetype(FONTE, n)
    for nome, fundo, cor in CURSOS:
        im = Image.new('RGB', (1024, 256), fundo); d = ImageDraw.Draw(im)
        d.rectangle((12, 12, 1011, 243), outline=cor, width=12)
        t = 'CURSO DE ' + nome if len(nome) < 9 else nome
        fs = 120 if len(t) < 10 else 92 if len(t) < 15 else 74
        d.text((512, 118), t, font=f(fs), fill=cor, anchor='mm')
        d.text((512, 214), 'EXPOCOLGAIA 2027', font=f(30), fill=cor, anchor='mm')
        p = os.path.join(TEX, 'expo_%s.png' % nome.lower().replace('ê', 'e').replace('í', 'i')); im.save(p); meta(p)
    im = Image.new('RGB', (1024, 256), (12, 22, 56)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 1023, 255), outline=(255, 194, 61), width=14)
    d.text((512, 108), 'EXPOCOLGAIA', font=f(118), fill=(255, 194, 61), anchor='mm')
    d.text((512, 212), 'COLÉGIO DE GAIA · 18 A 20 DE MARÇO DE 2027', font=f(32), fill=(255, 255, 255), anchor='mm')
    p = os.path.join(TEX, 'expo_arco.png'); im.save(p); meta(p)
    im = Image.new('RGB', (1024, 512), (37, 99, 235)); d = ImageDraw.Draw(im)
    d.rectangle((512, 0, 1023, 511), fill=(216, 48, 74))
    d.text((256, 200), 'TEAM', font=f(90), fill=(255, 255, 255), anchor='mm'); d.text((256, 310), 'DINO', font=f(150), fill=(255, 194, 61), anchor='mm')
    d.text((768, 200), 'TEAM', font=f(90), fill=(255, 255, 255), anchor='mm'); d.text((768, 310), 'MAGMA', font=f(130), fill=(255, 194, 61), anchor='mm')
    d.text((512, 460), 'QUEM GANHA? VOTA NO STAND DO ITM!', font=f(34), fill=(255, 255, 255), anchor='mm')
    p = os.path.join(TEX, 'expo_dino_magma.png'); im.save(p); meta(p)
    im = Image.new('RGB', (1024, 576), (10, 14, 30)); d = ImageDraw.Draw(im)
    d.rectangle((20, 20, 1003, 555), fill=(30, 120, 60))
    for x in (60, 963): d.rectangle((x - 8, 200, x + 8, 380), fill=(255, 255, 255))
    d.line((512, 20, 512, 555), fill=(255, 255, 255), width=6); d.ellipse((432, 208, 592, 368), outline=(255, 255, 255), width=6)
    d.rectangle((0, 0, 1023, 90), fill=(12, 22, 56)); d.text((512, 46), 'TORNEIO DE FIFA · ITM  2 - 1  AM', font=f(44), fill=(255, 194, 61), anchor='mm')
    p = os.path.join(TEX, 'expo_fifa.png'); im.save(p); meta(p)


def fazer(nome):
    f = Mapa(nome).f; orig = json.load(open(f)); m = Mapa(nome)
    m.d = orig; m.d['objs'] = [o for o in orig['objs'] if not o.get('ex')]
    oc = [(o['p'][0], o['p'][2], 0.5 * math.hypot(o['s'][0], o['s'][2])) for o in m.d['objs']
          if o['t'].split(':')[0] in ('g_caixa', 'g_cil', 'g_esf', 'g_pir', 'carro') and o['s'][1] > 1.2 and 0.8 < 0.5 * math.hypot(o['s'][0], o['s'][2]) < 60]
    m.ocup = np.array(oc) if oc else np.zeros((0, 3))
    rng = random.Random(2027); N, P = m.N, m.P; feitos = dict(stands=0, arcos=0, balões=0)

    def lado(i, d):
        fr = P[(i + 3) % N] - P[i - 3] if i >= 3 else P[i + 3] - P[i]; fr = fr.copy(); fr[1] = 0; fr /= np.linalg.norm(fr) + 1e-9
        return P[i] + np.array([fr[2], 0, -fr[0]]) * d, math.degrees(math.atan2(fr[0], fr[2]))

    def painel(tex, x, y, z, larg, alt, yaw, cor=0x2a2e3a, fl=0):
        m.novos.append(dict(t='painel:' + tex, p=[round(x, 3), round(y, 3), round(z, 3)], r=round(yaw, 2), s=[larg, alt, 0.08], c=cor | fl, br=1))

    def stand(x, z, y, yaw_rua, curso, itm=False):
        """stand de 6 x 3 m virado para a estrada: postes, teto, paredes, balcão, ecrãs, portão de rolar meio aberto e faixa"""
        nome, fundo, _ = curso
        cor = (fundo[0] << 16) | (fundo[1] << 8) | fundo[2]
        def P_(dx, dz): a, b = rodar(dx, dz, yaw_rua); return x + a, z + b
        for dx in (-3, 3):
            for dz in (-1.5, 1.5):
                px, pz = P_(dx, dz); m.g('cil', px, y, pz, 0.15, 3.0, 0.15, 0x9aa0aa, 0, METAL)
        px, pz = P_(0, 0); m.g('caixa', px, y + 3.0, pz, 6.4, 0.18, 3.4, 0xe8e8ec, yaw_rua)                  # teto
        px, pz = P_(0, -1.5); m.g('caixa', px, y, pz, 6.0, 3.0, 0.1, 0xf4f4f4, yaw_rua)                       # parede do fundo
        for dx in (-3, 3):
            px, pz = P_(dx, 0); m.g('caixa', px, y, pz, 0.1, 3.0, 3.0, cor, yaw_rua)                           # paredes dos lados
        px, pz = P_(0, 1.0); m.g('caixa', px, y, pz, 5.0, 1.0, 0.6, cor, yaw_rua)                             # balcão
        px, pz = P_(0, 1.32); m.g('caixa', px, y + 0.3, pz, 4.6, 0.4, 0.04, 0xffffff, yaw_rua, BRILHA)        # risca de luz
        for dx in (-1.6, 1.6):
            px, pz = P_(dx, -1.3); m.g('caixa', px, y + 1.3, pz, 1.3, 0.8, 0.08, 0x2563eb if itm else 0x40c0ff, yaw_rua, BRILHA)   # ecrãs
        px, pz = P_(0, 1.55); m.g('caixa', px, y + 2.45, pz, 6.2, 0.6, 0.12, 0x8a8e96, yaw_rua, METAL)       # portão de rolar (enrolado em cima)
        px, pz = P_(0, 1.75); painel('expo_' + nome.lower().replace('ê', 'e').replace('í', 'i'), px, y + 3.2, pz, 6.0, 1.5, yaw_rua)
        if itm:   # os cabos à vista (a DT faz questão) e as luzes de néon azul e vermelho
            for k in range(6):
                px, pz = P_(-2.6 + k * 1.0, -1.2); m.g('cil', px, y + 2.2, pz, 0.05, 0.8, 0.05, 0x16161a)
            px, pz = P_(-1.5, 1.6); m.g('caixa', px, y + 3.0, pz, 3.0, 0.08, 0.08, 0x2563eb, yaw_rua, BRILHA)
            px, pz = P_(1.5, 1.6); m.g('caixa', px, y + 3.0, pz, 3.0, 0.08, 0.08, 0xd8304a, yaw_rua, BRILHA)
        m.ocupar(x, z, 4.2)

    def arco_baloes(i):
        q0, yw = lado(i, -(m.W[i] + 1.5)); q1, _ = lado(i, m.W[i] + 1.5)
        y = P[i][1]; w = np.linalg.norm(q1 - q0); cores = [0x2563eb, 0xffc23d, 0xd8304a, 0xf4f4f4]
        for k in range(16):
            for q in (q0, q1):
                m.g('esf', q[0] + rng.uniform(-0.3, 0.3), y + k * 0.55, q[2] + rng.uniform(-0.3, 0.3), 0.9, 1.0, 0.9, cores[k % 4], 0, 0)
        for k in range(1, 22):   # arco por cima (sempre acima de 8 m: os karts passam por baixo)
            t = k / 22.0; c = q0 + (q1 - q0) * t
            m.g('esf', c[0], y + 8.6 + math.sin(t * math.pi) * 2.5, c[2], 1.0, 1.1, 1.0, cores[k % 4], 0, 0)
        feitos['arcos'] += 1

    # partida: o stand do ITM em grande + arco da Expo
    i0 = 25; q, yw = lado(i0, m.W[i0] + 6.5); y = m.chao(q[0], q[2]); yr = math.degrees(math.atan2(P[i0][0] - q[0], P[i0][2] - q[2]))
    stand(q[0], q[2], y, yr, CURSOS[0], itm=True)
    a, b = rodar(0, -1.45, yr); painel('expo_dino_magma', q[0] + a, y + 0.4, q[2] + b, 3.6, 1.8, yr)
    for sd, cor, txt in ((-1, 0x3aa85a, 'dino'), (1, 0xb0302a, 'magma')):   # insufláveis do Dino e do Magma
        a, b = rodar(sd * 6.5, 0.5, yr); px, pz = q[0] + a, q[2] + b
        m.g('esf', px, y, pz, 3.0, 4.2, 2.8, cor, 0, 0); m.g('esf', px, y + 4.2, pz, 2.2, 2.0, 2.4, cor, 0, 0)
        if txt == 'magma':
            for k in range(4): m.g('cone', px + rng.uniform(-1, 1), y + 3.4 + k * 0.4, pz + rng.uniform(-1, 1), 0.6, 1.2, 0.6, 0x2a1a1a, 0)
        else:
            for k in range(4): m.g('pir', px, y + 3.8 - k * 0.7, pz - 1.3, 0.5, 0.7, 0.5, 0xffc23d, 0)
    a, b = rodar(-9.5, 1.0, yr); px, pz = q[0] + a, q[2] + b   # photobooth: moldura + anel de luz
    m.g('caixa', px, y, pz, 2.4, 2.6, 0.2, 0x16161a, yr); m.g('cilh', px, y + 1.4, pz + 0.1, 1.2, 1.2, 0.08, 0xffffff, yr, BRILHA)
    for k, c in enumerate((0x2563eb, 0xd8304a)):   # sumos azul e vermelho em cima do balcão
        for j in range(4):
            a, b = rodar(-2 + k * 2.4 + j * 0.3, 1.0, yr); m.g('cil', q[0] + a, y + 1.0, q[2] + b, 0.12, 0.22, 0.12, c, 0, BRILHA)
    for ii in (12, N - 14):   # arcos EXPOCOLGAIA na partida e na meta
        c0, ywa = lado(ii, -(m.W[ii] + 1.2)); c1, _ = lado(ii, m.W[ii] + 1.2); yy = P[ii][1]
        for c in (c0, c1): m.g('caixa', c[0], yy, c[2], 0.8, 9.0, 0.8, 0x0c1638, ywa)
        mid = (c0 + c1) / 2; w = np.linalg.norm(c1 - c0)
        painel('expo_arco', mid[0], yy + 7.0, mid[2], round(w, 2), round(w / 4, 2), ywa, 0x0c1638)
        painel('expo_arco', mid[0], yy + 7.0, mid[2], round(w, 2), round(w / 4, 2), ywa + 180, 0x0c1638)
        feitos['arcos'] += 1
    # a feira pela descida
    k = 0
    for i in range(110, N - 60, 95):
        sd = 1 if (i // 95) % 2 == 0 else -1
        q, yw = lado(i, sd * (m.W[i] + 6.0))
        if not m.livre(q[0], q[2], 4.0, 0.5):
            q, yw = lado(i, -sd * (m.W[i] + 6.0))
            if not m.livre(q[0], q[2], 4.0, 0.5): continue
        y = m.chao(q[0], q[2]); yr = math.degrees(math.atan2(P[i][0] - q[0], P[i][2] - q[2]))
        stand(q[0], q[2], y, yr, CURSOS[1 + k % (len(CURSOS) - 1)]); k += 1; feitos['stands'] += 1
    for i in range(300, N - 80, 380): arco_baloes(i)
    # ecrã gigante com o torneio de FIFA a meio
    im = N // 2; q, yw = lado(im, m.W[im] + 12); y = m.chao(q[0], q[2]); yr = math.degrees(math.atan2(P[im][0] - q[0], P[im][2] - q[2]))
    if m.livre(q[0], q[2], 5, 0.5):
        for dx in (-4.5, 4.5):
            a, b = rodar(dx, 0, yr); m.g('cil', q[0] + a, y, q[2] + b, 0.4, 7.0, 0.4, 0x2a2e36, 0, METAL)
        painel('expo_fifa', q[0], y + 3.0, q[2], 10.0, 5.6, yr, 0x0a0a0e, BRILHA)
    for n in m.novos: n.pop('br', None); n['ex'] = 1
    m.gravar(); print(' ', feitos)


if __name__ == '__main__':
    texturas()
    fazer('ITM_FugaAulas')

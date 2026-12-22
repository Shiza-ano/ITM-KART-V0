"""22/12: chão e estrada de deserto a sério para os dois Canyon (as texturas 'terra'/'areia' tinham erva verde).
Faz rk_deserto (areia avermelhada com pedrinhas) e rk_estrada_deserto (terra batida com dois trilhos) + normal maps, e muda os JSON."""
import cv2, json, os, uuid, numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../Assets/ITM_Jogo'); T = R + '/Favela/Texturas/'; N = 1024; rng = np.random.default_rng(7)
def ruido(b, lo, hi):   # ruído periódico em banda (repete sem costura)
    f = np.fft.fftfreq(N) * N; k = np.hypot(*np.meshgrid(f, f)); s = np.fft.fft2(rng.standard_normal((N, N))); m = (k > lo) * (k < hi) / np.maximum(k, 1) ** b; q = np.real(np.fft.ifft2(s * m)); return (q - q.mean()) / q.std()
def pedras(n, r0, r1):
    a = np.zeros((N, N), 'f4')
    for _ in range(n):
        x, y = rng.integers(0, N, 2); r = rng.uniform(r0, r1); e = rng.uniform(.6, 1); an = rng.uniform(0, 180)
        for dx in (-N, 0, N):
            for dy in (-N, 0, N): cv2.ellipse(a, (int(x + dx), int(y + dy)), (int(r), max(1, int(r * e))), an, 0, 360, float(rng.uniform(.5, 1)), -1, cv2.LINE_AA)
    return a
def guarda(nome, cor, alt, forca, modelo):
    cv2.imwrite(T + nome + '.png', np.clip(cor, 0, 255).astype('u1'))
    gx = (np.roll(alt, -1, 1) - np.roll(alt, 1, 1)) * forca; gy = (np.roll(alt, -1, 0) - np.roll(alt, 1, 0)) * forca; n = np.dstack([-gx, gy, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    cv2.imwrite(T + nome + '_n.png', ((n[..., ::-1] * .5 + .5) * 255).astype('u1'))
    for suf in ('', '_n'):
        m = T + nome + suf + '.png.meta'
        if not os.path.exists(m):
            t = open(T + modelo + suf + '.png.meta').read(); g = t.split('guid: ')[1].split('\n')[0]; open(m, 'w').write(t.replace(g, uuid.uuid4().hex))
A = np.array([96, 142, 206], 'f4'); B = np.array([66, 104, 172], 'f4')   # BGR: areia clara e escura
mix = lambda t: (B + (A - B) * np.clip(t, 0, 1)[..., None])
g1, g2, g3 = ruido(1.4, 1, 60), ruido(.6, 40, 250), ruido(0, 200, 500)
p = pedras(300, 1.5, 6); ond = np.sin((np.arange(N)[:, None] / N * 26 + .35 * ruido(1.8, 1, 12)) * 2 * np.pi)
alt = .5 * g1 + .22 * g2 + .10 * g3 + .22 * ond + 1.6 * cv2.GaussianBlur(p, (0, 0), 1.2)
guarda('rk_deserto', mix(.55 + .16 * g1 + .07 * g2 + .05 * ond) + g3[..., None] * 5 + (p > .05)[..., None] * (60 * (p[..., None] - .8) + 22 * np.roll(p - cv2.GaussianBlur(p, (0, 0), 3), (2, 2), (0, 1))[..., None]), alt, .55, 'rk_terra')
u = np.arange(N) / N; tr = sum(np.exp(-((u - c) / .055) ** 2) for c in (.18, .40, .60, .82))[None, :] * (1 + .12 * ruido(1.6, 1, 14)); p = pedras(260, 2, 6) * (tr < .35)
marcas = np.sin((np.arange(N)[:, None] * 64 / N + np.abs((u[None] * 24) % 1 - .5) * 1.2) * 2 * np.pi) * np.clip(tr, 0, 1)
alt = .30 * g1 + .22 * g2 + .10 * g3 - .55 * tr + .16 * marcas + 1.4 * cv2.GaussianBlur(p.astype('f4'), (0, 0), 1.1)
guarda('rk_estrada_deserto', mix(.42 + .12 * g1 + .07 * g2 - .26 * tr + .035 * marcas) + g3[..., None] * 5 + (p > .05)[..., None] * (56 * (p[..., None] - .8)), alt, .5, 'rk_estrada_terra')
def ex(nome, f):
    c = R + '/Editor/Mapas/' + nome + '.json'; d = json.load(open(c)); s = isinstance(d['extra'], str); e = json.loads(d['extra']) if s else d['extra']; f(e); d['extra'] = json.dumps(e, ensure_ascii=False) if s else e; json.dump(d, open(c, 'w'), ensure_ascii=False, separators=(',', ':'))
def canyon(e): e.update(estrada='rk_estrada_deserto', estradaCor='d8b498', camadas=['rk_deserto', 'rk_deserto', 'rk_rocha', 'rk_deserto'], camadasTam=[14, 9, 24, 11])
ex('ITM_Canyon', canyon); ex('ITM_CanyonAB', lambda e: (canyon(e), e.update(solInt=2.3, estradaCor='c49a80')))
def falesia(e): e['camadas'][2] = 'rk_rocha'; e['camadasTam'] = [0, 0, 20, 0]
for m in ('ITM_Descida', 'ITM_MonacoAB', 'ITM_TemploAura'): ex(m, falesia)
def ev(e): e['camadasTam'] = [0, 0, 22, 0]
ex('ITM_Evereste', ev); ex('ITM_RioLava', ev)

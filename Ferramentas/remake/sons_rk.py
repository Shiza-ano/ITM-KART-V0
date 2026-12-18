"""REMAKE (18/12/2026) — SONS de todos os itens e poderes, sintetizados (sem ficheiros de terceiros).

Cada som tem camadas: um "ataque" (pancada, clique ou estalo), um corpo com tom (varrimento, acorde, zumbido) e uma
cauda (ruído filtrado, eco). Gravados em Resources/ITM_Sons/Poderes/<nome>.ogg (o nome é o do enum ITMItens.Item).
Uso: python3 Ferramentas/remake/sons_rk.py
"""
import os, re, subprocess, uuid
import numpy as np

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
PASTA = os.path.join(R, 'Assets/ITM_Jogo/Resources/ITM_Sons/Poderes')
SR = 44100
rng = np.random.default_rng(7)


def t(d): return np.arange(int(SR * d)) / SR
def env(n, a=0.01, r=None, curva=3.0):
    x = np.arange(n) / SR; d = n / SR; r = r if r is not None else d - a
    e = np.minimum(1, x / max(a, 1e-4)) * np.clip(1 - (x - a) / max(r, 1e-4), 0, 1) ** curva
    return e
def sweep(f0, f1, d, onda='sin', exp=True):
    x = t(d); f = f0 * (f1 / f0) ** (x / d) if exp else f0 + (f1 - f0) * x / d
    ph = 2 * np.pi * np.cumsum(f) / SR
    if onda == 'sin': return np.sin(ph)
    if onda == 'quad': return np.sign(np.sin(ph)) * 0.6
    if onda == 'serra': return 2 * ((ph / (2 * np.pi)) % 1) - 1
    if onda == 'tri': return 2 * np.abs(2 * ((ph / (2 * np.pi)) % 1) - 1) - 1
def ruido(d, lo=200, hi=8000):
    n = int(SR * d); x = rng.standard_normal(n)
    X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR); X[(f < lo) | (f > hi)] = 0
    y = np.fft.irfft(X, n); return y / (np.abs(y).max() + 1e-9)
def tom(fs, d, onda='sin'): return sum(sweep(f, f, d, onda) for f in fs) / len(fs)
def mix(*partes):
    n = max(len(p) + int(ini * SR) for p, ini in partes); out = np.zeros(n)
    for p, ini in partes:
        i = int(ini * SR); out[i:i + len(p)] += p[:n - i]
    return out
def eco(x, atraso=0.09, k=0.35, n=3):
    out = np.concatenate([x, np.zeros(int(SR * atraso * n))])
    for j in range(1, n + 1): i = int(SR * atraso * j); out[i:i + len(x)] += x * (k ** j)
    return out
def ataque(d=0.04, lo=1500, hi=9000): r = ruido(d, lo, hi); return r * env(len(r), 0.001, d, 4)
def baque(f=70, d=0.35): s = sweep(f * 2.2, f, d); return s * env(len(s), 0.002, d, 3)


def S(nome):
    if nome == 'turbo': a = sweep(180, 900, 0.7, 'serra') * env(int(SR * 0.7), 0.05, 0.65, 2) * 0.5; return mix((a, 0), (ruido(0.7, 400, 5000) * env(int(SR * .7), .02, .68, 2) * .5, 0))
    if nome == 'triploturbo': return mix(*[(sweep(260 + 60 * k, 1000, 0.3, 'serra') * env(int(SR * .3), .01, .29, 2) * .5, k * 0.12) for k in range(3)])
    if nome == 'escudo': c = tom([523, 659, 784, 1046], 0.9); return eco(c * env(len(c), 0.01, 0.89, 2) * 0.6, 0.07, 0.3)
    if nome == 'oleo': s = sweep(500, 90, 0.45) * env(int(SR * .45), .005, .44, 3); return mix((s * .6, 0), (ruido(.35, 300, 2500) * env(int(SR * .35), .01, .34, 3) * .5, .05))
    if nome == 'nata': return mix((ataque(), 0), (sweep(700, 1400, .25, 'tri') * env(int(SR * .25), .01, .24, 2) * .5, .02), (ruido(.3, 2000, 9000) * env(int(SR * .3), .01, .29, 4) * .2, .05))
    if nome == 'moedas': return mix(*[(tom([1318, 1975], .25) * env(int(SR * .25), .002, .24, 3) * .5, k * .07) for k in range(4)])
    if nome == 'bola': return mix((baque(110, .25) * .9, 0), (ataque(.03, 800, 5000), 0), (ruido(.4, 300, 3000) * env(int(SR * .4), .01, .39, 3) * .25, .02))
    if nome == 'muro': return mix((baque(60, .5), 0), (ruido(.5, 100, 1200) * env(int(SR * .5), .005, .49, 2) * .6, 0))
    if nome == 'lenda': c = tom([392, 523, 659, 784], 1.2, 'tri'); return mix((c * env(len(c), .02, 1.18, 1.5) * .5, 0), (sweep(300, 1600, 1.0, 'serra') * env(int(SR * 1), .1, .9, 2) * .25, .1))
    if nome == 'trovoada': return mix((ataque(.05, 3000, 12000), 0), (ruido(1.4, 30, 400) * env(int(SR * 1.4), .02, 1.38, 1.6), 0.03), (baque(45, .8) * .7, 0))
    if nome == 'fumo': return ruido(.8, 150, 2500) * env(int(SR * .8), .06, .74, 2) * .6
    if nome == 'picos': return mix((sweep(220, 330, .5, 'quad') * env(int(SR * .5), .01, .49, 2) * .4, 0), (tom([1760], .5, 'quad') * env(int(SR * .5), .005, .2, 4) * .2, 0))
    if nome == 'onda': return mix((baque(80, .5), 0), (ruido(.6, 200, 3000) * env(int(SR * .6), .01, .59, 2) * .5, 0), (sweep(1200, 300, .5) * env(int(SR * .5), .01, .49, 2) * .3, 0))
    if nome == 'intangivel': g = np.concatenate([tom([440 * 2 ** rng.integers(0, 12) / 12 * 2], .05, 'quad') for _ in range(12)]); return g * env(len(g), .01, len(g) / SR, 1) * .4
    if nome == 'bolhaima': return mix(*[(sweep(400 + 120 * k, 900 + 200 * k, .12) * env(int(SR * .12), .005, .11, 3) * .5, k * .08) for k in range(5)])
    if nome == 'bomba': return mix((ataque(.06, 2000, 10000), 0), (baque(55, .9), 0), (ruido(.9, 40, 900) * env(int(SR * .9), .01, .89, 2) * .8, 0))
    if nome == 'tornado': r = ruido(1.2, 200, 2000); return r * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * t(1.2))) * env(len(r), .2, 1.0, 1.5) * .6
    if nome == 'bolarolante': return ruido(1.0, 40, 400) * (0.7 + 0.3 * np.sin(2 * np.pi * 9 * t(1.0))) * env(int(SR * 1.0), .05, .95, 1.5)
    if nome == 'orbita': return mix(*[(tom([880 * 1.5 ** k], .4, 'tri') * env(int(SR * .4), .01, .39, 3) * .4, k * .1) for k in range(3)])
    if nome == 'laser': return mix((sweep(2400, 200, .5, 'serra') * env(int(SR * .5), .002, .49, 2) * .5, 0), (sweep(1200, 100, .5, 'quad') * env(int(SR * .5), .002, .49, 2) * .2, 0))
    if nome == 'lava': return mix((ruido(1.0, 60, 600) * env(int(SR * 1), .05, .95, 1.5) * .7, 0), *[(sweep(200, 600, .08) * env(int(SR * .08), .005, .07, 3) * .3, .1 + k * .13) for k in range(6)])
    if nome == 'hipnose': x = t(1.0); s = np.sin(2 * np.pi * (440 + 60 * np.sin(2 * np.pi * 5 * x)) * x); return s * env(len(s), .05, .95, 1.5) * .5
    if nome == 'nuvem': return S('trovoada') * 0.8
    if nome == 'tempoparado': return eco(sweep(900, 110, 1.1, 'tri') * env(int(SR * 1.1), .01, 1.09, 1.5) * .6, .12, .4)
    if nome == 'voo': return mix((ruido(1.2, 300, 3000) * env(int(SR * 1.2), .3, .9, 1.5) * .6, 0), (sweep(300, 800, 1.2) * env(int(SR * 1.2), .2, 1.0, 2) * .3, 0))
    if nome == 'mergulho': return mix((sweep(1800, 300, .7) * env(int(SR * .7), .01, .69, 2) * .5, 0), (ruido(.7, 1000, 6000) * env(int(SR * .7), .3, .4, 2) * .3, 0))
    if nome == 'ippon': return mix((ruido(.25, 1500, 6000) * env(int(SR * .25), .1, .15, 2) * .4, 0), (baque(55, .5), .25), (ruido(.4, 60, 600) * env(int(SR * .4), .005, .39, 3) * .6, .25))
    # ---- poderes novos
    if nome == 'refletir': c = tom([659, 988, 1318], .7); return mix((c * env(len(c), .005, .69, 2) * .5, 0), (sweep(1318, 2637, .2) * env(int(SR * .2), .005, .19, 2) * .3, .25))
    if nome == 'fornada': return mix(*[(S('nata'), k * .14) for k in range(3)])
    if nome == 'troca': return mix((sweep(300, 1500, .25, 'tri') * env(int(SR * .25), .01, .24, 2) * .5, 0), (sweep(1500, 300, .25, 'tri') * env(int(SR * .25), .01, .24, 2) * .5, .25))
    if nome == 'falta': return mix((baque(90, .3), 0), (tom([220, 233], .5, 'quad') * env(int(SR * .5), .005, .49, 2) * .35, .05))
    if nome == 'compra': return mix((tom([1046, 1318, 1568], .12, 'quad') * env(int(SR * .12), .002, .11, 2) * .3, 0), (S('moedas'), .12))
    if nome == 'ricochete': return mix(*[(mix((ataque(.04, 600, 4000), 0), (sweep(600, 300, .12) * env(int(SR * .12), .002, .11, 3) * .4, 0)), k * .22) for k in range(3)])
    if nome == 'martelada': return mix((sweep(1400, 900, .18, 'tri') * env(int(SR * .18), .002, .17, 2) * .5, 0), (ataque(.05, 1200, 6000), 0), (sweep(2200, 1700, .15) * env(int(SR * .15), .002, .14, 3) * .3, .05))
    if nome == 'grito': x = t(0.9); s = np.sign(np.sin(2 * np.pi * (1046 + 40 * np.sin(2 * np.pi * 6 * x)) * x)) * .4; return mix((s * env(len(s), .02, .88, 1.5), 0), (S('onda') * .5, 0))
    if nome == 'pitstop': return mix((ruido(.5, 800, 6000) * (np.sin(2 * np.pi * 40 * t(.5)) > 0) * env(int(SR * .5), .005, .49, 1) * .5, 0), (S('turbo') * .7, .45))
    if nome == 'zonatonta': c = tom([392, 494, 587], .9, 'tri'); return eco(c * env(len(c), .02, .88, 2) * .4, .1, .4)
    if nome == 'abanao': return mix(*[(ruido(.08, 3000, 9000) * env(int(SR * .08), .002, .07, 3) * .5, k * .11) for k in range(8)] + [(baque(40, .9) * .8, 0)])
    if nome == 'aura': c = tom([261, 392, 523, 784], 1.4); return mix((c * env(len(c), .3, 1.1, 1.2) * .5, 0), (ruido(1.4, 2000, 9000) * env(int(SR * 1.4), .3, 1.1, 1.5) * .15, 0))
    if nome == 'moedasfalsas': return mix((S('moedas'), 0), (tom([1318, 1396], .3, 'quad') * env(int(SR * .3), .002, .29, 2) * .25, .3))
    if nome == 'apagar': return mix(*[(ruido(.12, 2500, 9000) * env(int(SR * .12), .01, .11, 2) * .5, k * .09) for k in range(5)] + [(sweep(800, 200, .4) * env(int(SR * .4), .01, .39, 2) * .3, .3)])
    return None


NOMES = ['turbo', 'escudo', 'oleo', 'nata', 'moedas', 'triploturbo', 'bola', 'muro', 'lenda', 'trovoada', 'fumo', 'picos', 'onda', 'intangivel',
         'bolhaima', 'bomba', 'tornado', 'bolarolante', 'orbita', 'laser', 'lava', 'hipnose', 'nuvem', 'tempoparado', 'voo', 'mergulho', 'ippon',
         'refletir', 'fornada', 'troca', 'falta', 'compra', 'ricochete', 'martelada', 'grito', 'pitstop', 'zonatonta', 'abanao', 'aura',
         'moedasfalsas', 'apagar']

if __name__ == '__main__':
    ref = open(os.path.join(PASTA, 'turbo.ogg.meta')).read()
    for n in NOMES:
        x = S(n); x = x / (np.abs(x).max() + 1e-9) * 0.89
        fade = int(SR * 0.01); x[-fade:] *= np.linspace(1, 0, fade)
        wav = '/tmp/som_%s.wav' % n
        import wave
        with wave.open(wav, 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
        out = os.path.join(PASTA, n + '.ogg')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-c:a', 'libvorbis', '-q:a', '5', out], check=True)
        if not os.path.exists(out + '.meta'):
            open(out + '.meta', 'w').write(re.sub(r'guid: \w+', 'guid: ' + uuid.uuid5(uuid.NAMESPACE_URL, 'itm-rk/som/' + n).hex, ref, count=1))
    print(len(NOMES), 'sons')

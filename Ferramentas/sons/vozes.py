# Constrói as falas de cada personagem: corta cada ficheiro "mãe" em pedaços (pelos silêncios; os pedaços compridos
# nas quebras de energia), tira roncos, sons de pássaro (menos no Gavião) e pedaços demasiado curtos, escolhe para cada
# momento (escolher / corrida / atingido / vitória) e aplica o efeito da personagem (robô, maromba, mais agudo...).
import numpy as np, json, os, subprocess, re, shutil, random
exec(open('/home/claude/asr/seg2.py').read().split('res={}')[0])
F = json.load(open('/home/claude/asr/falas2.json'))
SR = 16000
OUT = '/home/claude/itm-kart-v0/Assets/ITM_Jogo/Resources/ITM_Vozes/'
TMP = '/tmp/vozes_tmp/'
os.makedirs(TMP, exist_ok=True)

MAES = {
    'dragao_dino_magma': 'Drag#U00e3o Azul - Dino - Magma Voice Lines.mp3',
    'espectro': 'Espectro Voice Lines.mp3',
    'francesinha_coxinha': 'Francesinha - Coxinha Voice Lines.mp3',
    'gaviao': 'Gavi#U00e3o Voice Lines.mp3',
    'helder_rui': 'H#U00e9lder - Rui Turbo Voice Lines.mp3',
    'joao_limpo': 'Jo#U00e3o o Limpo Voice Lines.mp3',
    'mentelisa_mjc': 'Mentelisa - MJC Voice Lines.mp3',
    'mourao_guna_sujo': 'Mour#U00e3o - Guna do Porto - Jo#U00e3o o Sujo Voice Lines.mp3',
    'png': 'PNG Guy Voice Lines.mp3',
    'paula_mei': 'Paula Voice - Mei Vox Lines.mp3',
    'animatronic': 'Paulo Animatronic Voice Lines.mp3',
    'paulo': "Paulos's Voice Lines.mp3",
    'santos_vicente_cria': 'Santos - Vicente - Cria do Rio Voice Lines.mp3',
    'teamdino_magma_jhonny': 'Team Dino - Team Magma - Jhonny B Voice Lines.mp3',
}
# pedaços a tirar à mão (vistos nos espectrogramas): roncos e ruídos que não são falas
TIRAR = {'helder_rui': [6, 7, 8], 'teamdino_magma_jhonny': [17, 18, 19, 20, 21], 'santos_vicente_cria': [17, 24], 'png': [4]}   # png 4: o Whisper ouviu 'pássaro'

# efeitos (cadeias de filtros do ffmpeg) por variante de voz
NORM = 'highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,alimiter=limit=0.89'
ROBO = ("afftfilt=real='hypot(re,im)':imag='0':win_size=512:overlap=0.75,flanger=delay=3:depth=2:regen=40:speed=6,"
        "acrusher=bits=9:mode=log:aa=1:mix=0.35,highpass=f=180,equalizer=f=2200:t=q:w=1.2:g=5")
EFEITOS = {
    'normal': '',
    'robo': ROBO,
    'maromba': 'rubberband=pitch=0.82:tempo=0.94,equalizer=f=110:t=q:w=1:g=7,equalizer=f=3500:t=q:w=1:g=-3,acompressor=threshold=-24dB:ratio=6:attack=3:release=60',
    'agudo_fofo': 'rubberband=pitch=1.25:tempo=1.08:formant=preserved',
    'jovem': 'rubberband=pitch=1.1:tempo=1.04:formant=preserved,equalizer=f=4000:t=q:w=1:g=2',
    'rio': 'rubberband=pitch=0.92,equalizer=f=120:t=q:w=1:g=5,aecho=0.8:0.5:35:0.25,acompressor=threshold=-22dB:ratio=4',
    'celestial': 'rubberband=pitch=1.12,chorus=0.6:0.9:50|60:0.4|0.32:0.25|0.4:2|1.3,aecho=0.8:0.7:90|160:0.35|0.22',
    'lava': 'rubberband=pitch=0.76,equalizer=f=90:t=q:w=1:g=8,acrusher=bits=12:mode=log:aa=1:mix=0.3,lowpass=f=6500',
    'hiper': 'rubberband=pitch=1.07:tempo=1.12:formant=preserved,equalizer=f=5000:t=q:w=1:g=3',
    'madura': 'rubberband=pitch=0.9:formant=preserved,equalizer=f=250:t=q:w=1:g=2',
    'rua': 'rubberband=pitch=0.9,equalizer=f=140:t=q:w=1:g=5,acompressor=threshold=-22dB:ratio=5',
    'sujo': 'rubberband=pitch=0.95,lowpass=f=3200,acrusher=bits=11:mode=log:aa=1:mix=0.25,equalizer=f=300:t=q:w=1:g=3',
    'vocaloid': 'rubberband=pitch=1.16:formant=preserved,chorus=0.6:0.9:40|55:0.4|0.35:0.3|0.45:2.5|1.8,vibrato=f=6:d=0.12',
    'grave': 'rubberband=pitch=0.88,equalizer=f=120:t=q:w=1:g=5',
    'brilhante': 'rubberband=pitch=1.06:tempo=1.04,equalizer=f=4500:t=q:w=1:g=3',
}
# voz (pasta) -> (ficheiro mãe, efeito)
VOZES = {
    'paulo': ('paulo', 'normal'), 'mecha_paulo': ('paulo', 'robo'), 'kuma': ('paulo', 'agudo_fofo'),   # V2.1n (feita à parte com pitch=1.38)
    'animatronic': ('animatronic', 'normal'),
    'dino': ('dragao_dino_magma', 'normal'), 'mecha_dino': ('dragao_dino_magma', 'robo'),
    'dragao': ('dragao_dino_magma', 'celestial'), 'magma': ('dragao_dino_magma', 'lava'),
    'team_dino': ('teamdino_magma_jhonny', 'normal'), 'team_magma': ('teamdino_magma_jhonny', 'grave'), 'jhonny': ('teamdino_magma_jhonny', 'brilhante'),
    'mourao': ('mourao_guna_sujo', 'normal'), 'guna': ('mourao_guna_sujo', 'rua'), 'joao_sujo': ('mourao_guna_sujo', 'sujo'),
    'santos': ('santos_vicente_cria', 'normal'), 'santos_gym': ('santos_vicente_cria', 'maromba'),
    'vicente': ('santos_vicente_cria', 'jovem'), 'cria': ('santos_vicente_cria', 'rio'),
    'png': ('png', 'normal'), 'espectro': ('espectro', 'normal'), 'gaviao': ('gaviao', 'normal'), 'joao_limpo': ('joao_limpo', 'normal'),
    'mentelisa': ('mentelisa_mjc', 'normal'), 'mjc': ('mentelisa_mjc', 'madura'),
    'francesinha': ('francesinha_coxinha', 'normal'), 'coxinha': ('francesinha_coxinha', 'agudo_fofo'),
    'helder': ('helder_rui', 'normal'), 'rui': ('helder_rui', 'hiper'),
    'paula': ('paula_mei', 'normal'), 'mei': ('paula_mei', 'vocaloid'),
}


def subdividir(x, a, b, lo=1.0, hi=3.2):
    """parte um pedaço comprido nas quebras de energia (pedaços entre lo e hi segundos)"""
    if b - a <= hi: return [(a, b)]
    y = x[int(a * SR):int(b * SR)]; w = int(0.02 * SR); n = len(y) // w
    e = np.array([np.sqrt(np.mean(y[i * w:(i + 1) * w] ** 2)) for i in range(n)])
    e = np.convolve(e, np.ones(5) / 5, 'same')
    out = []; ini = 0
    while (n - ini) * 0.02 > hi:
        j0, j1 = ini + int(lo / 0.02), min(n - 1, ini + int(hi / 0.02))
        j = j0 + int(np.argmin(e[j0:j1]))
        out.append((a + ini * 0.02, a + j * 0.02)); ini = j
    if (n - ini) * 0.02 >= 0.5: out.append((a + ini * 0.02, b))
    return out


def tipo_de(txt):
    t = txt.lower()
    if re.search(r'ris|haha|hehe|he he|ahah|rarar|wehe', t): return 'riso'
    if re.search(r'grunh|grito|\bah\b|\bai\b|não|ui!|oh!|hã|uh oh|hmm|hum', t): return 'dor'
    if re.search(r'[a-zà-ú]{2,}', re.sub(r'\[.*?\]|\*.*?\*', '', t)): return 'fala'
    return 'som'


def clips_da(chave):
    nome = MAES[chave]; x = ler(PASTA + nome)
    tirar = set(TIRAR.get(chave, []))
    cl = []
    for r in F[nome]:
        if r['k'] in tirar: continue
        if r['fim'] - r['ini'] < 0.35: continue
        if r.get('ronco', 0) > 0.5 and r['f0'] < 150: continue
        if r.get('passaro', 0) > 0.3 and chave != 'gaviao': continue
        tp = tipo_de(r['txt'])
        for (a, b) in subdividir(x, r['ini'], r['fim']):
            y = x[int(a * SR):int(b * SR)]
            cl.append(dict(a=a, b=b, d=b - a, tipo=tp, e=float(np.sqrt(np.mean(y ** 2))), txt=r['txt'], k=r['k']))
    return x, cl


def escolher(cl):
    """distribui os pedaços pelos momentos do jogo"""
    usados = set(); res = {'esc': [], 'cor': [], 'dan': [], 'vit': []}
    def pega(cat, filtro, chave, n):
        cands = [i for i, c in enumerate(cl) if i not in usados and filtro(c)]
        cands.sort(key=lambda i: chave(cl[i]))
        for i in cands[:n]: usados.add(i); res[cat].append(cl[i])
    pega('esc', lambda c: c['tipo'] == 'fala' and 0.5 <= c['d'] <= 2.6, lambda c: -c['e'], 3)
    pega('vit', lambda c: c['tipo'] == 'riso' and 1.0 <= c['d'] <= 3.4, lambda c: -(c['d'] * c['e']), 3)
    pega('dan', lambda c: c['tipo'] == 'dor' and c['d'] <= 2.0, lambda c: -c['e'], 3)
    pega('cor', lambda c: c['d'] <= 1.8, lambda c: -c['e'], 4)
    # o que faltar: preenche com os pedaços que sobram (os mais fortes)
    for cat, n, dmax in (('esc', 2, 2.6), ('vit', 2, 3.4), ('dan', 2, 2.4), ('cor', 3, 1.8)):
        if len(res[cat]) < n:   # no "atingido" evita risos
            pega(cat, lambda c, dmax=dmax, cat=cat: c['d'] <= dmax and not (cat == 'dan' and c['tipo'] == 'riso'), lambda c: -c['e'], n - len(res[cat]))
        if len(res[cat]) < n: pega(cat, lambda c, dmax=dmax: c['d'] <= dmax, lambda c: -c['e'], n - len(res[cat]))
    return res


def exportar(x, c, efeito, dest):
    a, b = c['a'], c['b']
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '%.3f' % max(0, a - 0.02), '-t', '%.3f' % (b - a + 0.06), '-i', ORIG, '-ac', '1', '-ar', '44100', '-f', 'wav', '-'], capture_output=True).stdout
    fil = ','.join(f for f in (EFEITOS[efeito], NORM, 'afade=t=in:d=0.012', 'areverse,afade=t=in:d=0.06,areverse') if f)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'wav', '-i', '-', '-af', fil, '-ac', '1', '-ar', '44100', '-c:a', 'libvorbis', '-q:a', '5', dest], input=raw, check=True)


if __name__ == '__main__':
    if os.path.isdir(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT)
    escolhas = {}
    for chave in MAES:
        x, cl = clips_da(chave); escolhas[chave] = escolher(cl)
        print('\n##', chave, len(cl), 'pedaços')
        for cat, lst in escolhas[chave].items():
            print('  %-3s' % cat, ' | '.join('%.1f-%.1f %s(%s)' % (c['a'], c['b'], c['tipo'], c['txt'][:14]) for c in lst))
    for voz, (mae, ef) in VOZES.items():
        ORIG = PASTA + MAES[mae]; os.makedirs(OUT + voz, exist_ok=True)
        for cat, lst in escolhas[mae].items():
            for n, c in enumerate(lst): exportar(None, c, ef, OUT + voz + '/%s_%d.ogg' % (cat, n))
        print('voz', voz, 'feita', flush=True)
    json.dump({k: {cat: [(round(c['a'], 2), round(c['b'], 2), c['tipo']) for c in v] for cat, v in e.items()} for k, e in escolhas.items()},
              open('/home/claude/asr/escolhas.json', 'w'), indent=1)

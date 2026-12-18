# REMAKE: texturas dos mapas a partir dos materiais Poly Haven (Assets/Textures/<set>).
#  - estradas "rk_estrada_*": u = largura da estrada (0..1 ~ 15 m), v = 10 m; asfalto com linhas pintadas e marcas de pneus
#  - chão/terreno "rk_*": cor + normal (<nome>_n.png), 1024 px
# Correr: python3 Ferramentas/remake/texturas_mapas.py
import os, re, uuid
import numpy as np, cv2
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
TX = os.path.join(R, 'Assets/Textures'); OUT = os.path.join(R, 'Assets/ITM_Jogo/Favela/Texturas')
META = open(os.path.join(OUT, 'asfalto.png.meta')).read()

def ler(s, tipo):
    for ext in ('.jpg', '.png'):
        p = os.path.join(TX, s, '%s_%s%s' % (s, tipo, ext))
        if os.path.exists(p): return cv2.imread(p, cv2.IMREAD_UNCHANGED)
    raise FileNotFoundError(s + tipo)

def gravar(nome, img, normal=False):
    p = os.path.join(OUT, nome + '.png'); cv2.imwrite(p, img)
    m = re.sub(r'guid: [0-9a-f]+', 'guid: ' + uuid.uuid5(uuid.NAMESPACE_URL, 'itm-remake/tex/' + nome).hex, META, 1)
    if normal:
        m = m.replace('sRGBTexture: 1', 'sRGBTexture: 0').replace('textureType: 0', 'textureType: 1')
    open(p + '.meta', 'w').write(m)

def repetir(img, nx, ny, W, H):
    """repete a textura nx x ny vezes numa imagem W x H"""
    t = cv2.resize(img, (max(8, int(W / nx)), max(8, int(H / ny))), interpolation=cv2.INTER_AREA)
    rx, ry = int(np.ceil(nx)) + 1, int(np.ceil(ny)) + 1
    g = np.tile(t, (ry, rx, 1) if t.ndim == 3 else (ry, rx))
    return g[:H, :W].copy()

def estrada(nome, s, tile_m, linhas=True, gasto=0.18, tinta=(235, 235, 235)):
    W, H = 1024, 1024                     # 15 m de largura x 10 m de comprido
    nx, ny = max(1, round(15.0 / tile_m)), max(1, round(10.0 / tile_m))   # nº inteiro de repetições (sem costuras)                # repete certo ao longo da estrada (v)
    c = repetir(ler(s, 'Color')[..., :3], nx, ny, W, H).astype(np.float32)
    n = repetir(ler(s, 'Normal')[..., :3], nx, ny, W, H)
    u = np.linspace(0, 1, W)[None, :]
    # marcas de pneus (mais escuras) nas duas faixas de rodagem
    for cx in (0.3, 0.7):
        c *= (1 - gasto * np.exp(-((u - cx) / 0.06) ** 2))[..., None]
    if linhas:
        lin = np.zeros((H, W), np.float32)
        for cx in (0.035, 0.965): lin = np.maximum(lin, (np.abs(u - cx) < 0.011).astype(np.float32).repeat(H, 0))
        tr = (np.abs(u - 0.5) < 0.007).astype(np.float32).repeat(H, 0)
        tr[int(H * 0.35):, :] = 0         # tracejado: 3,5 m pintados em cada 10 m
        lin = np.maximum(lin, tr)
        rng = np.random.default_rng(3)
        lin *= (0.75 + 0.25 * cv2.GaussianBlur(rng.random((H, W)).astype(np.float32), (0, 0), 3) * 1.6).clip(0, 1)   # tinta gasta
        c = c * (1 - lin[..., None]) + np.array(tinta[::-1], np.float32) * lin[..., None]
    gravar(nome, np.clip(c, 0, 255).astype(np.uint8)); gravar(nome + '_n', n, True)

def chao(nome, s, lado=1024):
    c = cv2.resize(ler(s, 'Color')[..., :3], (lado, lado), interpolation=cv2.INTER_AREA)
    n = cv2.resize(ler(s, 'Normal')[..., :3], (lado, lado), interpolation=cv2.INTER_AREA)
    gravar(nome, c); gravar(nome + '_n', n, True)

if __name__ == '__main__':
    estrada('rk_estrada_asfalto', 'asphalt_02', 5.0)
    estrada('rk_estrada_pit', 'asphalt_pit_lane', 2.0, gasto=0.1)
    estrada('rk_estrada_calcada', 'cobblestone_color', 2.4, linhas=False, gasto=0.08)
    estrada('rk_estrada_betao', 'concrete_tiles', 1.85, linhas=False, gasto=0.06)
    estrada('rk_estrada_fissurado', 'cracked_concrete', 3.0, gasto=0.12)
    estrada('rk_estrada_terra', 'brown_mud_leaves_01', 3.4, linhas=False, gasto=0.12)
    estrada('rk_estrada_areia', 'coast_sand_rocks_02', 6.0, linhas=False, gasto=0.1)
    for nome, s in (('rk_rocha', 'cliff_side'), ('rk_areia', 'coast_sand_rocks_02'), ('rk_terra', 'brown_mud_leaves_01'),
                    ('rk_calcada', 'cobblestone_color'), ('rk_betao', 'cracked_concrete'), ('rk_ladrilho', 'concrete_tiles'), ('rk_asfalto', 'asphalt_02')):
        chao(nome, s)
    print('ok')

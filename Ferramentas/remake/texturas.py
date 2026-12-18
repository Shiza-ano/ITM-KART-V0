import os, glob, uuid, json
os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'
import cv2, numpy as np
R = '/home/claude/itm-kart-v0/Assets/Textures'
X = '/tmp/rec/x'
PEQ = {'barrel_03', 'rock_09', 'shrub_03', 'cheiridopsis_succulent', 'wild_rooibos_bush'}   # props pequenos: 1K chega
CHAO = {'asphalt_02': 3.0, 'asphalt_pit_lane': 2.0, 'brown_mud_leaves_01': 1.3, 'cliff_side': 1.83, 'coast_sand_rocks_02': 15.0,
        'cobblestone_color': 2.4, 'concrete_tiles': 1.85, 'cracked_concrete': 2.0}   # tamanho real (m) de 1 repetição
info = {}
import OpenEXR
def rd(p, flags=cv2.IMREAD_UNCHANGED):
    if p.endswith('.exr'):
        ch = OpenEXR.File(p).parts[0].channels
        k = 'RGB' if 'RGB' in ch else ('RGBA' if 'RGBA' in ch else list(ch.keys())[0])
        im = ch[k].pixels.astype(np.float32)
        if im.ndim == 3 and im.shape[2] >= 3: im = im[:, :, [2, 1, 0] + ([3] if im.shape[2] == 4 else [])]   # RGB -> BGR (OpenCV)
        return im
    im = cv2.imread(p, flags)
    assert im is not None, p
    return im
def fit(im, n): return cv2.resize(im, (n, n), interpolation=cv2.INTER_AREA) if im.shape[0] != n else im
def to8(im):
    if im.dtype == np.uint8: return im
    if im.dtype == np.uint16: return (im / 257).astype(np.uint8)
    return np.clip(im * 255 + 0.5, 0, 255).astype(np.uint8)
def gray(im):
    if im.ndim == 3: im = im[:, :, 1] if im.shape[2] >= 3 else im[:, :, 0]
    return im
for d in sorted(os.listdir(X)):
    t = os.path.join(X, d, 'textures'); f = lambda k: (glob.glob(os.path.join(t, '*_%s_4k.*' % k)) or [None])[0]
    n = 1024 if d in PEQ else 2048
    out = os.path.join(R, d); os.makedirs(out, exist_ok=True)
    cor = fit(rd(f('diff'), cv2.IMREAD_COLOR), n)
    alfa = f('alpha')
    if alfa:
        a = fit(to8(gray(rd(alfa))), n); cor = np.dstack([cor, a]); cv2.imwrite(os.path.join(out, d + '_Color.png'), cor)
    else:
        cv2.imwrite(os.path.join(out, d + '_Color.jpg'), cor, [cv2.IMWRITE_JPEG_QUALITY, 92])
    nor = fit(to8(rd(f('nor_gl'))[:, :, :3]), n)
    cv2.imwrite(os.path.join(out, d + '_Normal.png'), nor)
    rough = fit(to8(gray(rd(f('rough')))), n)
    met = f('metal'); m = fit(to8(gray(rd(met))), n) if met else np.zeros_like(rough)
    smooth = 255 - rough                       # suavidade = 1 - rugosidade
    mask = np.dstack([np.zeros_like(m), np.zeros_like(m), m, smooth])   # BGRA: R=metálico, A=suavidade
    cv2.imwrite(os.path.join(out, d + '_MetalSmooth.png'), mask)
    disp = f('disp')
    if disp:
        h = fit(to8(gray(rd(disp))), 1024); cv2.imwrite(os.path.join(out, d + '_Height.png'), h)
    info[d] = dict(res=n, alfa=bool(alfa), metal=bool(met), altura=bool(disp), tamanho_m=CHAO.get(d),
                   suav_media=round(float(smooth.mean()) / 255, 3))
    print(d, info[d])
json.dump(info, open('/tmp/rec/info.json', 'w'), indent=1)

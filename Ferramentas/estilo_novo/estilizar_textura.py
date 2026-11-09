# Põe a textura de um kart da IA no estilo do ITM Kart, sem mexer no modelo:
#   - tira a luz/sombra "pintada" pela IA e os degradês (o ar de render realista)
#   - reduz as cores a uma paleta curta e chapada, como os nossos karts (vermelhos, preto, laranja, ouro...)
#   - o sombreado passa a vir só do toon do jogo (2 tons + contorno), igual ao resto dos karts
# Uso: python3 Ferramentas/estilo_novo/estilizar_textura.py <tex.png> [cores=12]
import sys, colorsys
import numpy as np, cv2
from PIL import Image
f = sys.argv[1]; K = int(sys.argv[2]) if len(sys.argv) > 2 else 12
im = np.array(Image.open(f).convert('RGBA')).astype(np.float32) / 255
rgb = im[..., :3]
lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB)
amostra = lab.reshape(-1, 3)[::37]
crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 40, 0.5)
_, _, cen = cv2.kmeans(amostra.astype(np.float32), K, None, crit, 4, cv2.KMEANS_PP_CENTERS)
d = ((lab.reshape(-1, 1, 3) - cen.reshape(1, K, 3)) ** 2).sum(-1) if lab.size < 0 else None
# atribuição por blocos (2048² x K)
flat = lab.reshape(-1, 3); rot = np.empty(len(flat), np.int32)
for i in range(0, len(flat), 1 << 20):
    b = flat[i:i + (1 << 20)]; rot[i:i + len(b)] = ((b[:, None, :] - cen[None]) ** 2).sum(-1).argmin(1)
rot = cv2.medianBlur(rot.reshape(lab.shape[:2]).astype(np.uint8), 7)   # fronteiras limpas (sem salpicos)
# cor de cada grupo: média do grupo em RGB, depois "chapada" ao estilo dos nossos karts
cores = []
for k in range(K):
    m = rgb.reshape(-1, 3)[rot.reshape(-1) == k]
    c = m.mean(0) if len(m) else np.zeros(3)
    h, s, v = colorsys.rgb_to_hsv(*c)
    vermelho = (h < 0.035 or h > 0.95) and s > 0.45
    if v < 0.16: v, s = 0.17, min(s, 0.15)                 # pretos: preto do jogo, um pouco aberto (via-se mal)
    elif vermelho:                                          # vermelhos: só 3 tons (escuro, base, claro), como na pintura dos nossos karts
        h, s, v = 0.995, 0.86, (0.5 if v < 0.28 else 0.8)     # só 2 tons: os brilhos pintados pela IA desaparecem
    elif s < 0.18 and v < 0.38: v, s = 0.17, min(s, 0.15)   # cinzentos escuros = brilhos pintados em cima do preto -> preto
    elif s < 0.18: v = 0.3 + v * 0.6                        # cinzentos/metal: mais claros e limpos
    else: s = min(1.0, s * 1.25 + 0.05); v = 0.42 + v * 0.58   # cores: mais vivas, sem a sombra pintada
    cores.append(colorsys.hsv_to_rgb(h, s, v))
    print('grupo %2d  %6d px  #%02x%02x%02x -> #%02x%02x%02x' % ((k, len(m)) + tuple(int(x * 255) for x in c) + tuple(int(x * 255) for x in cores[-1])))
out = np.array(cores, np.float32)[rot]
res = np.concatenate([out, im[..., 3:]], -1)
Image.fromarray((res * 255).clip(0, 255).astype(np.uint8)).resize((1024, 1024), Image.NEAREST).save(f, optimize=True)   # cores chapadas: 1024 chega
print('ok', f)
# nível 4 (PINTURA a meio): as mesmas cores, meio desbotadas para o cinzento do primário
cinza = np.full_like(out, 0.62)
meio = out * 0.5 + cinza * 0.5
Image.fromarray((np.concatenate([meio, im[..., 3:]], -1) * 255).clip(0, 255).astype(np.uint8)).resize((512, 512), Image.NEAREST).save(f.replace('.png', '_meio.png'), optimize=True)

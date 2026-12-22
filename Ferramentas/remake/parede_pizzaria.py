"""22/12: parede da Pizzaria (era uma textura de manchas repetida de 4 em 4 m): lambril de madeira, friso vermelho e branco, reboco creme gasto. Uma textura = a altura toda."""
import numpy as np, cv2, os
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../Assets/ITM_Jogo/Favela/Texturas/parede_pizzaria.png'); N = 1024; rng = np.random.default_rng(3)
f = np.fft.fftfreq(N) * N; k = np.hypot(*np.meshgrid(f, f))
def ruido(b, lo, hi): q = np.real(np.fft.ifft2(np.fft.fft2(rng.standard_normal((N, N))) * (k > lo) * (k < hi) / np.maximum(k, 1) ** b)); return (q - q.mean()) / q.std()
g, h, m = ruido(1.5, 1, 40), ruido(.7, 30, 200), ruido(1.2, 2, 24); y, x = np.mgrid[0:N, 0:N].astype('f4')
im = np.array([168, 206, 232], 'f4') * (1 + .05 * g + .03 * h)[..., None]                       # reboco creme (BGR)
s = np.clip((m - 1.05) * 2.2, 0, 1)[..., None]; im = im * (1 - s) + np.array([92, 112, 150], 'f4') * (1 + .10 * h[..., None]) * s      # reboco caído, tijolo por baixo
j = ((y % 36 < 4) | ((x + (y // 36 % 2) * 48) % 96 < 4))[..., None]; im = np.where((s > .9) & j, np.array([120, 140, 160], 'f4'), im)
im *= (1 - .22 * np.clip(1 - y / 200, 0, 1))[..., None]                                        # sujo perto do teto
a = 640; fr = (y > a) & (y < a + 74); q = ((x // 64).astype(int) % 2 == 0)[..., None]; im = np.where(fr[..., None], np.where(q, np.array([40, 34, 196], 'f4'), np.array([222, 236, 244], 'f4')) * (1 + .05 * g)[..., None], im)
for yy in (a, a + 74): im[yy - 5:yy + 5] = (50, 170, 236)
lb = y >= a + 79; v = ruido(.4, 60, 500) * .5; t = (x // 64); w = np.array([44, 78, 138], 'f4') * (1 + .10 * np.sin(t * 12.9 + 1) + .05 * np.sin(x * .9 + 4 * g) + .04 * v)[..., None]; w = np.where(((x % 64) < 5)[..., None], w * .5, w); im = np.where(lb[..., None], w, im); im[-60:] *= .62
cv2.imwrite(T, np.clip(im, 0, 255).astype('u1'))

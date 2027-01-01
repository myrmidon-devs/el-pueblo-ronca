"""El pueblo dormido: sale de la lámina base/pueblo.png, separada en capas para poder animarla.
Uso: python3 pueblo.py -> ../img/pueblo.png (fondo), pueblo-lobo.png, pueblo-z.png y luna.png"""
import numpy as np
from PIL import Image
from scipy import ndimage as N

A = np.asarray(Image.open('base/pueblo.png').convert('RGB')).astype(int)
H, W = A.shape[:2]
yy, xx = np.mgrid[:H, :W]


# el cielo y la ladera tiran a verde azulado (G > R); el lobo, la luna y sus contornos, no
CALIDO = N.uniform_filter((A[..., 1] - A[..., 0]).astype(float), 3) < 5


def suelto(caja):
    """La pieza más grande y cálida de la caja, sin huecos."""
    y0, y1, x0, x1 = caja
    r = np.zeros((H, W), bool)
    r[y0:y1, x0:x1] = CALIDO[y0:y1, x0:x1]
    r = N.binary_opening(N.binary_fill_holes(r), np.ones((3, 3)))
    l, n = N.label(r)
    t = N.sum(r, l, range(1, n + 1))
    return N.binary_dilation(np.isin(l, 1 + np.where(t > 1500)[0]), iterations=2)


def capa(m, caja, nombre):
    y0, y1, x0, x1 = caja
    o = np.dstack([A, m * 255]).astype('uint8')[y0:y1, x0:x1]
    o[o[..., 3] == 0] = 0
    Image.fromarray(o).save(f'../img/{nombre}.png', optimize=True)


if __name__ == '__main__':
    lum = A.mean(2)
    # --- luna
    d = np.hypot(xx - 796, yy - 194)
    luna = suelto((44, 344, 646, 946))
    capa(luna, (52, 336, 654, 938), 'luna')
    # --- zetas
    z = (lum > 150) & (xx > 528) & (xx < 656) & (yy > 70) & (yy < 264) & ~((xx < 570) & (yy > 200)) & (d > 142)
    l, n = N.label(z); t = N.sum(z, l, range(1, n + 1)); z = np.isin(l, 1 + np.where(t > 120)[0])
    capa(N.binary_dilation(z), (70, 266, 528, 656), 'pueblo-z')
    # --- lobo: asomado a la cresta
    lobo = suelto((226, 506, 30, 384))
    capa(lobo, (226, 506, 30, 384), 'pueblo-lobo')
    # --- fondo sin nada de eso
    F = A.astype(float).copy()
    cielo = np.stack([np.median(A[:440, 384:462, k], 1) for k in range(3)], 1).astype(float)
    cielo = N.gaussian_filter1d(cielo, 9, axis=0, mode='nearest')
    cielo = np.vstack([cielo, np.repeat(cielo[-1:], H - 440, 0)])
    C = np.repeat(cielo[:, None], W, 1)
    halo = np.clip((262 - d) / 40, 0, 1) * (yy < 428)
    estrella = N.binary_dilation((np.abs(A - C).sum(2) > 170) & (d > 160), iterations=2)
    halo[estrella] = 0
    torre = (xx < 622) & (yy > 250)
    halo[torre & (d > 200)] *= 0
    F = F * (1 - halo[..., None]) + C * halo[..., None]
    zz = N.binary_dilation(z, iterations=4)
    F[zz] = C[zz]
    # ladera detrás del lobo: la línea de la cresta y, debajo, monte
    hueco = N.binary_dilation(lobo, iterations=5)
    cresta = np.interp(np.arange(W), [0, 20, 60, 110, 150, 215, 290, 350, 385, 470], [486, 478, 465, 452, 440, 446, 456, 452, 451, 490])
    cresta = (np.round(cresta / 4) * 4).astype(int)
    monte = np.zeros_like(C)
    for x in range(W):
        for k in range(3):
            monte[:, x, k] = np.interp(np.arange(H), [430, 520], [(36, 62, 88)[k], (44, 76, 96)[k]])
    vet = ((xx // 4 + 2 * (yy // 4)) % 23 < 9) & ((xx // 4) % 31 > 8)
    monte[vet] *= 1.12
    G = np.where((yy < cresta[xx])[..., None], C, monte)
    G[np.abs(yy - cresta[xx] - 1) <= 2] = (24, 32, 58)
    F[hueco] = G[hueco]
    im = Image.fromarray(np.clip(F, 0, 255).astype('uint8'))
    im.save('/tmp/pueblo-24.png')
    im.quantize(256, kmeans=2, dither=0).save('../img/pueblo.png', optimize=True)

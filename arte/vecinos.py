"""Los 24 vecinos: salen de la lámina base/vecinos.png, recortados y limpios, y cada uno con su fantasma.
Uso: python3 vecinos.py  ->  ../img/vecinos.png (24 columnas de 224x272; fila 0 vecinos, fila 1 fantasmas)"""
import numpy as np
from PIL import Image
from scipy import ndimage as N

W, H, PIE = 224, 272, 252
BORDE = np.array((20, 17, 28))
REF = np.asarray(Image.open('base/vecinos.png').convert('RGB')).astype(int)


def recortes():
    fondo = np.abs(REF - REF[5, 5]).sum(2) < 40
    l, _ = N.label(fondo)
    fuera = l == l[5, 5]
    L, _ = N.label(N.binary_dilation(~fuera))
    r = [(k + 1, s) for k, s in enumerate(N.find_objects(L)) if s[0].stop - s[0].start > 150]
    r.sort(key=lambda q: (round(q[1][0].stop / 270), q[1][1].start))
    for k, s in r:
        y0, y1, x0, x1 = s[0].start - 4, s[0].stop + 4, s[1].start - 4, s[1].stop + 4
        yield REF[y0:y1, x0:x1], fuera[y0:y1, x0:x1] | ((L[y0:y1, x0:x1] != k))


def limpia(c, fuera):
    """Quita el halo claro, aplana los colores y deja el contorno entero y oscuro."""
    lum = c.mean(2)
    for _ in range(4):                                         # el halo entra hasta tocar el trazo oscuro
        fuera = fuera | (N.binary_dilation(fuera) & (lum > 92))
    m = ~fuera
    l, n = N.label(m)
    m = l == 1 + np.argmax(N.sum(m, l, range(1, n + 1)))
    m = N.binary_opening(m, np.ones((3, 3)))
    f = np.stack([N.median_filter(c[..., i], 3) for i in range(3)], 2)
    p = Image.fromarray(f.astype('uint8')).quantize(110, method=Image.Quantize.MEDIANCUT, kmeans=3, dither=0)
    f = np.asarray(p.convert('RGB')).astype(int).copy()
    e = N.distance_transform_edt(m)
    f[m & (e <= 3) & (lum < 150)] = BORDE                      # el trazo, siempre entero
    f[m & (e <= 1.5)] = BORDE
    f[f.mean(2) < 30] = BORDE
    return f, m


# centro de cada ojo en su celda: x izquierdo, x derecho, y
OJOS = [(122, 149, 120), (126, 153, 122), (122, 149, 121), (117, 143, 115), (123, 149, 122), (123, 149, 115), (119, 148, 119), (119, 145, 117),
        (115, 145, 119), (125, 152, 118), (128, 155, 116), (120, 146, 115), (125, 149, 118), (122, 148, 121), (123, 149, 120), (115, 144, 121),
        (126, 152, 121), (115, 141, 117), (115, 141, 114), (118, 144, 113), (122, 148, 109), (121, 148, 112), (116, 142, 115), (115, 143, 112)]


def celda(f, m):
    o = np.zeros((H, W, 4), 'uint8')
    y = np.where(m.any(1))[0]
    pies = np.where(m[y[-1] - 24:y[-1] - 4].any(0))[0]
    cx = int((np.median(np.where(m)[1]) + (pies[0] + pies[-1]) / 2) / 2)
    xs = np.where(m.any(0))[0]
    dx = min(max(W // 2 - cx, 2 - xs[0]), W - 3 - xs[-1])
    dy = PIE - y[-1]
    yy, xx = np.where(m)
    o[yy + dy, xx + dx, :3] = f[yy, xx]
    o[yy + dy, xx + dx, 3] = 255
    return o, dx, dy


U = 7
SABANA, SOMBRA, LUZ, TINTA = (207, 230, 238), (150, 192, 214), (240, 250, 253), (42, 60, 98)


def fantasma(o, ej, i=0, gafas=None):
    """Una sábana en bloques de 7 px con el gorro o el peinado del vecino."""
    (ya, yb, xa, _), (_, _, _, xb) = ej[0], ej[-1]
    cx, cy = (xa + xb) // 2, (ya + yb) // 2
    r = np.zeros_like(o)
    x0, y0 = cx - 9 * U - 10, cy - 7 * U                            # esquina de la rejilla del cuerpo
    filas = ['', '', '     ########     ', '    ##########    ', '   ############   ', '   ############   ', '   ############   ', '   ############   ',
             '   ############   ', '   ############   ', '   ############ ##', '## ###############', '################# ', '################  ', ' ##############   ',
             '   ############   ', '   ############   ', '   ############   ', '   #############  ', '  ##############  ', '  ##############  ', '  ##############  ', '  #### #### ####  ', '  ###   ##   ##   ', '   #         #    ']
    g = np.array([[ch == '#' for ch in f.ljust(18)] for f in filas])
    M = np.zeros((H, W), bool)
    C = np.zeros((H, W, 3), int)
    for q in range(g.shape[0]):
        for k in range(18):
            if g[q, k]:
                ys, xs = slice(max(0, y0 + q * U), y0 + q * U + U), slice(x0 + k * U, x0 + k * U + U)
                M[ys, xs] = True
                C[ys, xs] = SOMBRA if (k >= 14 and q < 22 and q > 13) or (q > 15 and k in (6, 11)) or (q in (13, 14) and k < 3) else LUZ if k == 4 and 4 < q < 17 else SABANA
    borde = N.binary_dilation(M, np.ones((3, 3)), iterations=5) & ~M
    r[M, :3], r[borde, :3] = C[M], TINTA
    r[M | borde, 3] = 255
    # gorro o pelo: lo que hay por encima de los ojos y no es piel
    piel = np.median(o[yb + 3:yb + 8, xa:xb, :3].reshape(-1, 3), 0)
    c = o[..., :3].astype(int)
    a = o[..., 3] > 0
    yy, xx = np.mgrid[:H, :W]
    es_piel = N.binary_opening(np.abs(c - piel).sum(2) < 60, np.ones((3, 3))) & a & (yy > ya - 24)
    l, _ = N.label(es_piel)
    v = l[ya:yb, xa + 12:xb - 12]
    es_piel = N.binary_dilation((l == np.bincount(v[v > 0]).argmax()) if v.any() else l < 0, np.ones((3, 3)), iterations=2)
    es_piel |= (np.abs(c - piel).sum(2) < 110) & (yy > ya - 24) & (yy < yb + 4) & (xx > xa - 24) & (i in (0, 5, 17, 19, 23))
    if i == 0:                                                 # la horca no es parte de la boina
        a = a & ~((xx < 93) & (yy > 84)) & ~((xx < 62) & (yy > 72))
    if i == 19:
        a = a & ~((xx > xa - 14) & (yy > ya - 16))
    if i == 11:                                                # calvo: solo le queda el pelo del lado
        a = a & (xx < 101) & (yy > 88)
    z = a & ~es_piel & ((yy < ya - 5) | ((yy < yb + 4) & (xx < xa - 22)))
    z = N.binary_opening(z, np.ones((5, 5)))
    l, n = N.label(z)
    if n:
        z = N.binary_fill_holes(z)
        l, n = N.label(z)
        t = N.sum(z, l, range(1, n + 1))
        z = np.isin(l, [k + 1 for k in range(n) if t[k] > 400])
    b = z & ~N.binary_erosion(z, np.ones((3, 3)), iterations=4)
    r[z, :3], r[z, 3] = c[z], 255
    r[b, :3] = BORDE
    for p in ((xa + ej[0][3]) // 2, (ej[-1][2] + xb) // 2):
        if gafas:
            r[cy - 13:cy + 14, p - 12:p + 13, :3], r[cy - 9:cy + 10, p - 8:p + 9, :3] = gafas, LUZ
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                if abs(i) == abs(j):
                    r[cy + i * 5 - 2:cy + i * 5 + 3, p + j * 5 - 2:p + j * 5 + 3, :3] = TINTA
    r[cy + 20:cy + 34, cx - 5:cx + 6, :3] = TINTA
    for p in (xa - 13, xb - 1):
        r[cy + 18:cy + 24, p:p + 9, :3] = (240, 170, 186)
    return r


if __name__ == '__main__':
    hoja = np.zeros((2 * H, 24 * W, 4), 'uint8')
    for i, (c, fuera) in enumerate(recortes()):
        f, m = limpia(c, fuera)
        o, dx, dy = celda(f, m)
        a, b, y = OJOS[i]
        ej = [(y - 9, y + 10, x - 4, x + 5) for x in (a, b)]
        hoja[:H, i * W:i * W + W] = o
        hoja[H:, i * W:i * W + W] = fantasma(o, ej, i, {4: (226, 160, 52), 12: tuple(BORDE)}.get(i))
    im = Image.fromarray(hoja)
    im.save('../img/vecinos.png', optimize=True)
    for k in (0, 1):
        t = Image.new('RGBA', (W * 8, H * 3), (44, 56, 98, 255))
        for i in range(24):
            t.alpha_composite(im.crop((i * W, k * H, i * W + W, k * H + H)), (i % 8 * W, i // 8 * H))
        t.save(f'/tmp/v{k}.png')

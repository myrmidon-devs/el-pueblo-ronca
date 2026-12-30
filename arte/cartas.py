"""Monta las cartas: la ilustración, su versión apaisada y los tres marcos."""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from chibi import GW, T, hx
from vecindario import TODOS, REF, ORIG, AW, AH
from escenarios import fondo

ANCHO = 113
MW, MH = 474, 714
MX, MY = 27, 26                                               # esquina del marco dentro de la referencia


def carta(r):
    if r in ORIG:                                             # las de la referencia, tal cual
        x, y = ORIG[r]
        return REF.crop((x, y, x + AW, y + AH))
    b = fondo(r)
    b.alpha_composite(TODOS[r]())
    return b.convert('RGB')


def apaisada(r):
    b = fondo(r, ANCHO)
    b.alpha_composite(TODOS[r](), ((ANCHO - GW) // 2 * T, 0))
    return b.convert('RGB')


def marco(k):
    """El marco de la referencia, con el hueco vacío y la placa sin letras."""
    dy = 741 if k == 'chuchos' else 0
    dx = 498 if k == 'chuchos' else 0
    a = np.asarray(REF.crop((MX + dx, MY + dy, MX + dx + MW, MY + dy + MH))).astype(int).copy()
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    azul = (b > r + 18) & (b > g + 12) & (r < 60)             # el fondo de la hoja, por fuera
    l, n = nd.label(azul)
    fuera = np.isin(l, [i for i in set(l[0]) | set(l[-1]) | set(l[:, 0]) | set(l[:, -1]) if i])
    fuera = nd.binary_dilation(fuera, iterations=1)
    al = np.where(fuera, 0, 255)
    X, Y = 57 - MX, 72 - MY
    yy, xx = np.mgrid[0:MH, 0:MW]
    hueco = (xx >= X) & (xx < X + AW) & (yy >= Y) & (yy < Y + 503)
    med = ((xx - 237) ** 2 + (yy - 44) ** 2) < 46 ** 2
    placa = (xx > 50) & (xx < 424) & (yy > 566) & (yy < 674)  # la placa se limpia entera, conservando su borde
    q = a[570:672, 56:418].reshape(-1, 3)
    c = np.median(q[q.sum(1) > np.percentile(q.sum(1), 60)], 0)
    ruido = np.repeat(np.repeat(np.random.default_rng(2).normal(0, 1.4, (MH // 7 + 1, MW // 7 + 1, 1)), 7, 0), 7, 1)[:MH, :MW]
    a[placa] = (c + ruido)[placa]
    if k == 'libre':
        v = (g > r + 12) & (g > b + 12)
        l_ = a.astype(float) @ np.array([.3, .59, .11])
        t = np.array(hx('#8a4fc0'), float)
        m = np.clip(l_ / 118, 0, 2)[..., None]
        n_ = np.where(m <= 1, t * m, t + (255 - t) * (m - 1) * .8)
        a[v] = n_[v]
    al[hueco & ~med] = 0
    im = np.dstack([np.clip(a, 0, 255), al]).astype(np.uint8)
    if k == 'libre':                                          # corona en el medallón
        from chibi import Cel
        L = Cel(14, 14)
        L.pon(L.pol([(2, 11), (1, 4), (4.4, 7), (7, 2), (9.6, 7), (13, 4), (12, 11)]), '#fff0c8'), L.pon(L.rec(2, 10, 10, 1.4), '#f0b83c')
        c_ = np.array(hx('#6a3a9a'))
        d = ((xx - 237) ** 2 + (yy - 42) ** 2) < 30 ** 2
        im[d, :3] = c_
        o = Image.fromarray(im, 'RGBA')
        o.alpha_composite(L.img().resize((50, 50), 0), (212, 17))
        return o
    return Image.fromarray(im, 'RGBA')


if __name__ == '__main__':
    D = '../img/'
    M = {k: marco(k) for k in ('pueblo', 'chuchos', 'libre')}
    for k, m in M.items():
        m.quantize(128, dither=0).save(f'{D}marco-{k}.png', optimize=True)
    R = ['cotilla', 'mistica', 'escopetas', 'celestino', 'segurata', 'yayo', 'insomne', 'alcalde'] + ['cazurro'] + [f'cazurro-{i}' for i in range(1, 8)] + ['lobo', 'lobo-1', 'lobo-2', 'lobo-3', 'albino']
    h = Image.new('RGB', (MW * 7, MH * 3), (24, 31, 60))
    u = Image.new('RGB', (ANCHO * T * 4 // 2, AH * 3 // 2))
    for i, r in enumerate(R):
        c = carta(r)
        c.quantize(96 if r in ORIG else 160, dither=0).save(f'{D}{r}.png', optimize=True)
        q = Image.new('RGBA', (MW, MH), (24, 31, 60, 255))
        q.paste(c, (57 - MX, 72 - MY)), q.alpha_composite(M['chuchos' if r[:4] == 'lobo' else 'libre' if r == 'albino' else 'pueblo'])
        h.paste(q, (i % 7 * MW, i // 7 * MH))
        if '-' not in r:
            w = apaisada(r)
            w.quantize(128, dither=0).save(f'{D}{r}-ancha.png', optimize=True)
            j = ['cazurro', 'cotilla', 'escopetas', 'lobo', 'mistica', 'celestino', 'segurata', 'yayo', 'insomne', 'alcalde', 'albino'].index(r)
            u.paste(w.resize((w.width // 2, w.height // 2), 1), (j % 4 * (ANCHO * T // 2), j // 4 * (AH // 2)))
    h.resize((h.width // 2, h.height // 2), 1).save('/tmp/cartas.png'), u.save('/tmp/anchas.png')

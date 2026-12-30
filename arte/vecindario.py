"""Los personajes de las cartas. Los cuatro de la referencia se recortan de ella; los demás siguen su molde."""
import colorsys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from chibi import *

REF = Image.open(__file__.rsplit('/', 1)[0] + '/base/referencia.png').convert('RGB')
ORIG = {'cazurro': (57, 72), 'cotilla': (555, 72), 'escopetas': (57, 813), 'lobo': (555, 813)}
AW, AH = GW * T, GH * T
C = PIEL['clara']
BOTA = '#92572e'


# ---------- los cuatro de la referencia
def recorte(k):
    x, y = ORIG[k]
    a = np.asarray(REF.crop((x, y, x + AW, y + AH))).astype(int)
    neg = nd.binary_closing((a.max(2) < 62) & (a[..., 2] - a[..., 0] < 14))
    if k == 'cotilla':                                        # cuadro y rodapié no son suyos
        neg[:98, :127] = False
        neg[:160, :94] = False
        neg[384:404, :128] = False
        neg[380:425, 270:] = False
    if k == 'lobo':
        neg[:178, 303:] = False
    lab, n = nd.label(~neg)
    b = set(lab[0]) | set(lab[-1]) | set(lab[:, 0]) | set(lab[:, -1])
    b.discard(0)
    m = nd.binary_opening(~np.isin(lab, list(b)), iterations=2)
    l, n = nd.label(m)
    m = l == 1 + int(np.argmax(nd.sum(m, l, range(1, n + 1))))
    if k == 'lobo':                                           # huecos por los que se ve la noche
        h = (a[..., 0] < 62) & (a[..., 2] > a[..., 0] + 14) & m
        l, n = nd.label(h)
        for i in range(1, n + 1):
            if (l == i).sum() > 70:
                m &= ~nd.binary_dilation(l == i)
    return Image.fromarray(np.dstack([a, m * 255]).astype(np.uint8), 'RGBA')


def une(*c):
    o = Image.new('RGBA', (AW, AH))
    for i in c:
        o.alpha_composite(i.img() if isinstance(i, Cel) else i)
    return o


# ---------- la manada, a partir del chucho de la referencia
def muslo(x, y):
    L = Cel()
    L.pieza(L.rec(x - 1, y - 2, 2, 5), '#fff3de', None)
    L.pieza(L.pol([(x - 2, y), (x - 5.4, y - 5), (x - 5, y - 10), (x - 2, y - 13), (x + 2.6, y - 13), (x + 5.4, y - 9.6), (x + 5, y - 5), (x + 2, y)]), '#c06a30', (2, 2), (1, 1))
    L.px(x - 3, y - 10, '#f0b070', 1, 3)
    return L


def hueso(x, y):
    L = Cel()
    m = L.rec(x - 1.2, y - 12, 2.4, 14)
    for s in (-1, 1):
        m |= L.eli(x + s * 2, y - 13, 2.2, 2.2)
    L.pieza(m, '#fff3de', (1, 1), k=.84)
    return L

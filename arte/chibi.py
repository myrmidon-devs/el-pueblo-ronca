"""Muñecos de las cartas, en la rejilla de la referencia: 59 x 72 cuadros de 7 píxeles."""
import colorsys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

GW, GH, T = 59, 72, 7
NEG = (24, 14, 20)


def hx(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(c, str) else tuple(c)


def osc(c, k=.68):
    r, g, b = (v / 255 for v in hx(c))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    d = ((.78 - h + .5) % 1) - .5
    r, g, b = colorsys.hls_to_rgb((h + d * .1) % 1, l * k, min(1, s * 1.02))
    return tuple(int(v * 255) for v in (r, g, b))


def cla(c, k=.28):
    return tuple(int(v + (255 - v) * k) for v in hx(c))


PIEL = dict(clara='#ffcfa2', media='#e9ab78', oscura='#b97d55', tostada='#cf9160')


class Cel:
    """Lienzo de cuadros. ox mueve el dibujo para las versiones apaisadas."""

    def __init__(s, w=GW, h=GH, ox=0):
        s.w, s.h, s.ox = w, h, ox
        s.a = np.zeros((h, w, 4), np.uint8)
        s.extra = []                                          # rectángulos en medios cuadros, para los ojos

    def pol(s, p, q=8):
        im = Image.new('L', (s.w * q, s.h * q))
        ImageDraw.Draw(im).polygon([((x + s.ox) * q, y * q) for x, y in p], fill=255)
        return np.asarray(im, float).reshape(s.h, q, s.w, q).mean((1, 3)) > 127

    def eli(s, x, y, rx, ry):
        t = np.linspace(0, 2 * np.pi, 40, endpoint=False)
        return s.pol([(x + rx * np.cos(k), y + ry * np.sin(k)) for k in t])

    def rec(s, x, y, w, h):
        return s.pol([(x, y), (x + w, y), (x + w, y + h), (x, y + h)])

    def oct(s, x, y, w, h, c=1):
        return s.pol([(x + c, y), (x + w - c, y), (x + w, y + c), (x + w, y + h - c), (x + w - c, y + h), (x + c, y + h), (x, y + h - c), (x, y + c)])

    def lin(s, p, g):
        q = 8
        im = Image.new('L', (s.w * q, s.h * q))
        d = ImageDraw.Draw(im)
        P = [((x + s.ox) * q, y * q) for x, y in p]
        d.line(P, fill=255, width=int(g * q), joint='curve')
        for x, y in P:
            d.ellipse([x - g * q / 2, y - g * q / 2, x + g * q / 2, y + g * q / 2], fill=255)
        return np.asarray(im, float).reshape(s.h, q, s.w, q).mean((1, 3)) > 127

    def pon(s, m, c, a=1.0):
        c = np.array(hx(c))
        if a >= 1:
            s.a[m, :3] = c
            s.a[m, 3] = 255
        else:
            m = m & (s.a[..., 3] > 0)
            s.a[m, :3] = (s.a[m, :3] * (1 - a) + c * a).astype(np.uint8)
        return m

    def pieza(s, m, c, som=(1, 2), luz=None, borde=True, k=.68):
        """Pieza con contorno negro y sombra plana abajo a la derecha."""
        if borde:
            s.pon(nd.binary_dilation(m, np.ones((3, 3))) & ~m, NEG)
        s.pon(m, c)
        if som:
            v = np.zeros_like(m)
            dx, dy = som
            v[:s.h - dy, :s.w - dx] = m[dy:, dx:]
            s.pon(m & ~v, osc(c, k))
        if luz:
            v = np.zeros_like(m)
            v[luz[1]:, luz[0]:] = m[:s.h - luz[1], :s.w - luz[0]]
            s.pon(m & ~v, cla(c))
        return m

    def px(s, x, y, c, w=1, h=1):
        x, y = int(x + s.ox), int(y)
        w, h = int(max(1, w)), int(max(1, h))
        s.a[max(0, y):max(0, y + h), max(0, x):max(0, x + w)] = (*hx(c), 255)

    def ojo(s, x, y, w=1.5, h=4.5, c=NEG):
        s.extra.append((x + s.ox, y, w, h, hx(c)))

    def img(s, T=T):
        a = s.a.repeat(T, 0).repeat(T, 1).copy()
        for x, y, w, h, c in s.extra:
            a[round(y * T):round((y + h) * T), round(x * T):round((x + w) * T)] = (*c, 255)
        return Image.fromarray(a, 'RGBA')


# ---------- piezas del cuerpo
def piernas(L, pant, bota='#92572e', cana=None, corto=False):
    m = L.pieza(L.pol([(27, 48), (37, 48), (40.6, 52), (41, 59.6), (35.4, 59.6), (34.4, 54), (32.6, 54), (32.2, 59.6), (26, 59.6), (26.6, 52)]), pant, (1, 1))
    L.pon(L.pol([(36, 50), (41, 52), (41, 60), (38.6, 60)]) & m, osc(pant, .84))
    botas(L, bota, cana)


def botas(L, c, cana=None):
    for p, q in (([(35.8, 60), (42, 60), (42, 63.6), (44, 65), (44, 68), (36.6, 68), (35.8, 64)], (35.8, 60, 6.3, 2)), ([(26, 60), (32, 60), (32.2, 67.6), (23, 67.6), (23, 64.4), (26, 63.6)], (26, 60, 6.2, 2))):
        m = L.pieza(L.pol(p), c, (1, 1))
        if cana is not False:
            L.pon(L.rec(*q) & m, cana or cla(c, .22)), L.pon(L.rec(q[0], 62, 6.3, 1) & m, osc(c, .6))


def torso(L, c, an=0):
    return L.pieza(L.pol([(27 - an, 38), (37 + an, 38), (39 + an, 41), (38 + an, 48.6), (27 - an, 48.6), (26 - an, 42)]), c, (1, 1))


def cuadros(L, m, c, a=.45):
    yy, xx = np.nonzero(m)
    z = np.zeros_like(m)
    z[:, ::4] = 1
    z[::4, :] = 1
    L.pon(m & z.astype(bool), osc(c, .55), a)


def jarra(L, c, p, an=0):
    """Brazo de la derecha, con la mano en la cadera."""
    m = L.pieza(L.pol([(37.6 + an, 38.4), (41 + an, 38.8), (45.4 + an, 43), (45.4 + an, 46), (43 + an, 49), (40 + an, 47.6), (41.6 + an, 45), (39.6 + an, 43.4), (38 + an, 44)]), c, (1, 2))
    mano(L, 38.6 + an, 47, p)
    return m


def mano(L, x, y, p, w=5, h=5, raya=None):
    m = L.pieza(L.oct(x, y, w, h), p, (1, 1), k=.86)
    if raya:
        L.pon(L.rec(x + (1 if raya > 0 else 1.6), y + 2, 2.4, 1) | L.rec(x + (3 if raya > 0 else 1.2), y + 2, 1, 2), osc(p, .8))
    return m


def alza(L, c, p, x=17, y=41):
    """Brazo de la izquierda, doblado y con la mano en alto."""
    m = L.pieza(L.lin([(27.6, 40.4), (x + 6.6, y + 4)], 3.9), c, (1, 1))
    return m


def cara(L, p, ojos='rayas', oreja=True):
    if oreja:
        L.pieza(L.oct(38.6, 29.6, 3.6, 4.6), p, (1, 1), k=.86)
    m = L.pieza(L.pol([(23, 24), (38, 23), (39.4, 29), (39, 34), (36.6, 37), (27.6, 37), (24.4, 35), (22.8, 32)]), p, None)
    L.pon(m & L.pol([(37, 31), (41, 30), (40, 38), (34, 38), (37, 35)]), osc(p, .86))
    if ojos == 'rayas':
        L.ojo(25.6, 28), L.ojo(33, 28)
    if ojos == 'dormido':
        for x in (25, 32.4):
            L.ojo(x, 31, 3.2, 1), L.ojo(x - .5, 30.2, 1, 1), L.ojo(x + 2.8, 30.2, 1, 1)
    return m


def flequillo(L, c, y=22):
    """Pelo que asoma por debajo de un sombrero."""
    m = L.pieza(L.pol([(21.6, y), (40.6, y), (42.4, y + 5), (41.6, y + 9.6), (39.4, y + 8.4), (38.6, y + 5), (36, y + 3), (32, y + 3.4), (30, y + 5.4), (28, y + 3), (25.4, y + 3.4), (23.4, y + 6), (21.6, y + 7)]), c, (1, 1))
    return m


# ---------- objetos
def palo(L, a, b, c='#93562c', g=2):
    return L.pieza(L.lin([a, b], g), c, (1, 0))


def corazon(L, x, y, e, c='#e8456a'):
    m = L.pieza(L.eli(x - 1.6 * e, y, 1.9 * e, 1.8 * e) | L.eli(x + 1.6 * e, y, 1.9 * e, 1.8 * e) | L.pol([(x - 3.4 * e, y + .5 * e), (x + 3.4 * e, y + .5 * e), (x, y + 4 * e)]), c, (1, 1))
    L.px(x - 2 * e, y - .8 * e, cla(c, .6))
    return m

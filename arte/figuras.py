"""Personajes de las cartas. Rejilla de 198 x 247 píxeles; x=0 es el centro, los pies van en y=229."""
import math
import numpy as np
from scipy import ndimage as nd
from pixel import Lienzo
from pixel import rampa as rampa0

W, H = 198, 247
OSC = (40, 24, 38)


def rampa(c):
    """Como la del motor, pero los colores claros dan sombra malva en vez de naranja."""
    r = rampa0(c)
    b = np.array(r[2], float)
    k = min(1, max(0, (b.min() - 120) / 70))
    if k <= 0:
        return r
    m = lambda t, a: b * (1 - a) + np.array(t) * a
    s0, s1 = m((112, 84, 124), .72), m((178, 150, 188), .5)
    return [tuple(int(v) for v in np.array(r[0]) * (1 - k) + s0 * k), tuple(int(v) for v in np.array(r[1]) * (1 - k) + s1 * k)] + r[2:]


def hexa(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(c, str) else c


PIEL = dict(clara=('#ffd3b0', '#e9a585', '#b96a5c'), palida=('#ffe0c6', '#efb59a', '#c07a6c'), media=('#eeb286', '#cb8262', '#94514a'),
            tostada=('#d99a6a', '#b06c4a', '#7a4038'), oscura=('#a56a48', '#7d4836', '#50292c'))


def piel(n):
    a, b, c = (hexa(x) for x in PIEL[n])
    luz = tuple(int(v + (255 - v) * .35) for v in a)
    return [c, b, a, luz, luz]


def tr(x, y, a=0, e=1, s=1):
    """Pasa de coordenadas propias de una pieza (girada a grados) a las del dibujo."""
    c, n = math.cos(math.radians(a)), math.sin(math.radians(a))
    return lambda p: [(x + (u * c - v * s * n) * e, y + (u * n + v * s * c) * e) for u, v in p]


class Fig(Lienzo):
    ox = W // 2

    def __init__(s):
        super().__init__(W, H, 1)

    def pinta(s, m, c, vol=1.0, sig=4.0, base=2, linea=True, sombra=True, brillo=False):
        r = c if isinstance(c, list) else rampa('#%02x%02x%02x' % tuple(c) if isinstance(c, tuple) else c)
        if not m.any():
            return m
        hay = s.a[..., 3] > 0
        if sombra:
            so = np.zeros_like(m)
            so[3:, 1:] = m[:-3, :-1]
            so &= ~m & hay
            s.a[so, :3] = (s.a[so, :3] * np.array([.8, .73, .82])).astype(np.uint8)
        q = np.pad(m.astype(float), 12)
        gy, gx = np.gradient(nd.gaussian_filter(q, sig))
        l = ((gx * .5 + gy * .86) * sig * 2.5 * vol)[12:-12, 12:-12]
        i = base + (l > .5).astype(int) - (l < -.34) - (l < -.85)
        if brillo:
            i += l > .86
        if linea:
            e = nd.binary_dilation(m) & ~m & hay
            s.a[e, :3] = tuple(int(v * .72) for v in r[0])
        s.a[m, :3] = np.array(r)[np.clip(i, 0, 4)[m]]
        s.a[m, 3] = 255
        return m

    def raya(s, p, c, g=1.0, a=1.0, dentro=None):
        m = s.lin(p, g)
        if dentro is not None:
            m &= dentro
        if a >= 1:
            s.plano(m, c)
        else:
            s.mezcla(m, hexa(c), a)

    def limbo(s, p, g0, g1):
        """Brazo o pierna que se estrecha."""
        P = np.array(p, float)
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
        t = np.linspace(0, d[-1], 40)
        xs, ys = np.interp(t, d, P[:, 0]), np.interp(t, d, P[:, 1])

        def f(dr, tt, k):
            for (x, y), u in zip(tt(list(zip(xs, ys))), t / d[-1]):
                r = (g0 + (g1 - g0) * u) * k / 2
                dr.ellipse([x - r, y - r, x + r, y + r], fill=255)
        return s._m(f)

    def contorno(s, c=OSC):
        o = s.a[..., 3] > 0
        e = nd.binary_dilation(o, iterations=1) & ~o
        s.a[e] = (*c, 255)
        return s


# ---------- manos
def palma(L, x, y, p, e=1.0):
    L.pinta(L.eli(x, y, 8.6 * e, 8.6 * e), p, sig=3)


def agarra(L, x, y, a, p, s=1, e=1.0):
    """Cuatro dedos cerrados alrededor de algo que sigue la dirección a, y el pulgar por encima."""
    t = tr(x, y, a, e, s)
    for i in range(4):
        u = -6.9 + i * 4.6
        l = (.6, 0, 0, .6)[i]
        L.pinta(L.lin(t([(u, -5.4 + l), (u, 4.6 - l)]), 5 * e), p, sig=1.6, vol=.8, sombra=i == 0)
    L.pinta(L.lin(t([(8.6, -6.4), (9.6, -1), (6.4, 3)]), 5 * e), p, sig=1.6, vol=.8)


def abierta(L, x, y, a, p, s=1, e=1.0, largo=10, abre=2.2, pulgar=True, dorso=False):
    """Mano abierta; a es hacia dónde apuntan los dedos y s el lado del pulgar."""
    t = tr(x, y, a, e, s)
    for i, k in enumerate((1.5, .5, -.5, -1.5)):
        f = (.74, .96, 1, .86)[i]
        L.pinta(L.lin(t([(3, k * 4.3), (6 + largo * f, k * (4.3 + abre))]), 5 * e), p, sig=1.6, vol=.7, sombra=False)
    if pulgar:
        L.pinta(L.lin(t([(-3, -5), (2, -10), (7, -12.4)]), 5.2 * e), p, sig=1.6, vol=.7, sombra=False)
    m = L.cur(t([(-7, -6), (0, -8.4), (6.6, -8), (7.6, 0), (6.6, 8), (0, 8), (-7, 6)]))
    L.pinta(m, p, sig=2.6, vol=.5, linea=False, sombra=False)
    if not dorso:
        L.raya(t([(-4, -3), (1, -4.4), (5, -7)]), p[1], .9), L.raya(t([(2, 6), (3.4, 1), (3, -3)]), p[1], .9)


def reposo(L, x, y, p, s=1, e=1.0):
    """Mano relajada junto al cuerpo, dedos hacia abajo."""
    t = tr(x, y, 90, e, s)
    for i, k in enumerate((1.4, .5, -.45, -1.35)):
        L.pinta(L.lin(t([(2, k * 4), (8.6 + (.4, 1.6, 1.8, .6)[i], k * 3.7)]), 4.7 * e), p, sig=1.6, vol=.7, sombra=False)
    L.pinta(L.cur(t([(-6, -5.4), (0, -7), (5, -6.4), (6, 0), (5, 6.4), (0, 7), (-6, 5.4)])), p, sig=2.6, vol=.6, linea=False, sombra=False)
    L.pinta(L.lin(t([(-3, -5), (3, -7.4), (7, -5.6)]), 4.6 * e), p, sig=1.6, vol=.7)


# ---------- cuerpo
def piernas(L, d):
    p, b = d.get('pant', '#4a5470'), d.get('botas', '#6b4630')
    for s, x in ((1, 12.5), (-1, -12.5)):
        k = d.get('ancho', 0) * .5
        x += s * k
        m = L.pinta(L.cur([(x - 11 - k, 156), (x + 11 + k, 156), (x + 10.4, 184), (x + 9, 214), (x - 9, 214), (x - 10.4, 184)]), p, sig=5, base=2 if s < 0 else 1)
        for q in ([(x - 9, 196), (x - 2, 199)], [(x + 8, 188), (x + 2, 191)], [(x - 7, 207), (x + 1, 208)]):
            L.raya(q, rampa(p)[0], 1, .55, m)
        if d.get('remiendo') and s < 0:
            L.pinta(L.rec(x - 6, 182, 11, 11), d['remiendo'], vol=.3)
            for i in range(3):
                L.px(x - 7, 184 + i * 3.4, '#f4e2b8', 2, 1), L.px(x + 4, 184 + i * 3.4, '#f4e2b8', 2, 1)
        c = L.pinta(L.cur([(x - 10, 206), (x + 10, 206), (x + 10.6, 216), (x + 13 + s * 1.5, 223), (x + 12 + s * 1.5, 229), (x - 12 + s * 1.5, 229), (x - 13 + s * 1.5, 223), (x - 10.6, 216)]), b, sig=4, base=2 if s < 0 else 1)
        L.plano(L.rec(x - 16, 226, 34, 4) & c, rampa(b)[0])
        if d.get('cordones', True):
            L.pinta(L.lin([(x - 9.4, 207), (x + 9.4, 207)], 5), rampa(b)[3 if s < 0 else 2], sig=2)
            for y in (213, 217):
                L.raya([(x - 3, y), (x + 4, y)], '#f0d8a0')


def falda(L, d):
    f, k = d['falda'], d.get('vuelo', 0)
    y1 = d.get('falda_y', 206)
    for s, x in ((1, 11), (-1, -11)):
        L.pinta(L.limbo([(x, 190), (x, 218)], 14, 12), d.get('medias') or piel(d.get('piel', 'clara')), base=2 if s < 0 else 1)
        c = L.pinta(L.cur([(x - 9, 213), (x + 9, 213), (x + 12 + s, 222), (x + 11 + s, 229), (x - 11 + s, 229), (x - 12 + s, 222)]), d.get('botas', '#6b4630'), base=2 if s < 0 else 1)
        L.plano(L.rec(x - 16, 226, 34, 4) & c, rampa(d.get('botas', '#6b4630'))[0])
    m = L.pinta(L.cur([(-21, 146), (0, 149), (21, 146), (28 + k, 176), (33 + k, y1 - 3), (18, y1 + 1), (0, y1 + 3), (-18, y1 + 1), (-33 - k, y1 - 3), (-28 - k, 176)]), f, sig=7)
    for x in (-18, -6, 7, 19):
        L.raya([(x * .7, 160), (x * 1.05, y1)], rampa(f)[1], 2, 1, m)
    if d.get('ribete'):
        L.pinta((L.rec(-60, y1 - 9, 120, 20) & m), d['ribete'], vol=.5)
    return m


def torso(L, d):
    c, a = d.get('ropa', '#c23b30'), d.get('ancho', 0)
    p = piel(d.get('piel', 'clara'))
    L.pinta(L.cur([(-9, 92), (9, 92), (10, 106), (0, 112), (-10, 106)]), p, base=1, sombra=False)
    m = L.cur([(-12, 104), (0, 107), (12, 104), (25 + a, 109), (29 + a, 118), (24.6 + a, 136), (25 + a, 160), (12, 164), (-12, 164), (-25 - a, 160), (-24.6 - a, 136), (-29 - a, 118), (-25 - a, 109)])
    L.pinta(m, c, sig=7)
    L.raya([(-22, 146), (-13, 149)], rampa(c)[1], 1.4, 1, m), L.raya([(21, 142), (14, 146)], rampa(c)[1], 1.4, 1, m)
    if 'cuadros' in d:
        for y in range(108, 166, 11):
            L.mezcla(L.rec(-60, y, 120, 3) & m, hexa(d['cuadros']), .55)
        for x in range(-38, 40, 11):
            L.mezcla(L.rec(x, 100, 3, 70) & m, hexa(d['cuadros']), .55)
    if 'camisa' in d:                                         # chaqueta abierta
        k = L.cur([(-9, 104), (0, 109), (9, 104), (12, 124), (10, 164), (-10, 164), (-12, 124)]) & m
        L.pinta(k, d['camisa'], vol=.6)
        for y in (124, 134, 144):
            L.px(-1, y, d.get('botones', '#8a6a4a'), 2, 2)
        for s in (-1, 1):
            L.pinta(L.pol([(s * 8, 103), (s * 17, 105), (s * 19, 122), (s * 9, 136)]), c, vol=.6, base=3 if s < 0 else 2)
    if d.get('cuello'):
        for s in (-1, 1):
            L.pinta(L.pol([(s * 1, 109), (s * 9, 102), (s * 17, 107), (s * 10, 117)]), d['cuello'], vol=.5, sig=2)
    if d.get('tirantes'):
        for s in (-1, 1):
            L.pinta(L.lin([(s * 17, 106), (s * 15, 162)], 5.4) & m, d['tirantes'], vol=.4)
            L.px(s * 15.4 - 1.5, 150, '#f0c04e', 4, 4)
    if d.get('banda'):
        L.pinta(L.lin([(-26 - a, 110), (22 + a, 160)], 10) & m, d['banda'], vol=.6)
    if d.get('cinto'):
        z = L.pinta(L.rec(-60, 153, 120, 8) & m, d['cinto'], vol=.5)
        L.pinta(L.rec(-5, 152, 10, 10), '#f0c04e', sig=2), L.plano(L.rec(-2.4, 155, 5, 4), rampa(d['cinto'])[1])
    if d.get('panuelo'):
        L.pinta(L.cur([(-16, 101), (0, 108), (16, 101), (17, 109), (0, 118), (-17, 109)]), d['panuelo'], sig=3)
        L.pinta(L.pol([(-3, 114), (6, 114), (9, 130), (1, 126), (-5, 131)]), d['panuelo'], sig=3, base=1)
    return m


def manga(L, d, q, hasta=None, base=2, puno=True):
    """Manga con hombro redondo y puño; q = hombro, codo y muñeca."""
    c = d.get('manga', d.get('ropa', '#c23b30'))
    (x0, y0), z = q[0], 1 if q[0][0] > 0 else -1
    q = [(x0 - z * 2.4, y0 + 1.4)] + list(q[1:])
    m = L.pinta(L.limbo(q, 14.6, 12.4), c, sig=4, base=base)
    if 'cuadros' in d and 'manga' not in d:
        for u in np.linspace(.2, .85, 4):
            i = 0 if u < .5 else 1
            f = u * 2 - i
            a, b = np.array(q[i], float), np.array(q[i + 1], float)
            n = (b - a) / np.hypot(*(b - a))
            o = a + (b - a) * f
            L.mezcla(L.lin([tuple(o + np.array([-n[1], n[0]]) * 10), tuple(o - np.array([-n[1], n[0]]) * 10)], 2.6) & m, hexa(d['cuadros']), .55)
    a, b = np.array(q[-2], float), np.array(q[-1], float)
    n = (b - a) / np.hypot(*(b - a))
    k = np.array([-n[1], n[0]])
    x, y = q[1]
    L.raya([(x - 4, y - 3), (x + 2, y - 1)], rampa(c)[1], 1.4, 1, m)
    if puno:
        L.pinta(L.lin([tuple(b + k * 5), tuple(b - k * 5)], 6), d.get('puno') or rampa(c)[3 if base == 2 else 2], sig=2)
    return m


# ---------- cabeza
def cara(L, d):
    p = piel(d.get('piel', 'clara'))
    for s in (-1, 1):
        L.pinta(L.eli(s * 31, 73, 5.4, 7.4), p, sig=3, base=2 if s < 0 else 1)
        L.plano(L.eli(s * 31.4, 74, 2, 3.4), p[1])
    m = L.cur([(-29, 50), (0, 38), (29, 50), (31.6, 70), (27.4, 86), (14, 97.6), (0, 101), (-14, 97.6), (-27.4, 86), (-31.6, 70)])
    L.pinta(m, p, vol=0)                                      # la cara, de un solo tono limpio
    L.plano(L.cur([(28, 58), (40, 50), (40, 100), (8, 106), (22, 93), (27, 78)]) & m, p[1])
    L.mezcla(L.eli(-19.6, 86, 5.4, 3.2) | L.eli(20, 86, 5, 3.2), (240, 96, 84), .34)
    return m, p


def ojo(L, x, s, tipo, iris, cil=False):
    y = 73
    T = '#2a1a28'
    if tipo in ('feliz', 'dormido'):
        k = -1 if tipo == 'feliz' else 1
        L.raya([(x - 6, y + 1), (x - 3, y + 1 + k * 3.4), (x, y + 1 + k * 4.4), (x + 3, y + 1 + k * 3.4), (x + 6, y + 1)], T, 2.4)
        return
    al = {'grande': 9.4, 'enfado': 6.6, 'medio': 5.4}.get(tipo, 7.6)
    f = L.eli(x, y, 6.4 if tipo != 'grande' else 8, al)
    if tipo == 'enfado':
        f &= L.pol([(x - s * 9, y - 1.4), (x + s * 9, y - 7), (x + s * 9, y + 12), (x - s * 9, y + 12)])
    if tipo == 'medio':
        f &= L.rec(x - 10, y - 2, 20, 20)
    L.plano(f, '#fffaf2')
    c = rampa(iris)
    o = L.eli(x - s * .8, y + .6, 4.6, min(al - .6, 7)) & f
    L.plano(o, c[1]), L.plano(o & L.rec(x - 10, y + 2.6, 20, 12), c[3]), L.plano(L.eli(x - s * .8, y + .4, 2.3, 3.8) & f, T)
    e = nd.binary_dilation(f, iterations=2) & ~f              # párpado: grueso arriba, fino abajo
    yy, xx = np.mgrid[0:L.h, 0:L.w]
    borde = yy < y - (0 if tipo == 'enfado' else 1.4)
    if tipo == 'medio':
        borde = yy < y - 1
    L.plano(e & borde, T)
    L.plano(nd.binary_dilation(f) & ~f & ~borde & (yy > y + 3), '#8a5a5c')
    L.px(x - 3.4, y - al * .5 if tipo != 'medio' else y - 1, '#ffffff', 3, 3), L.px(x + 1.6, y + 3, '#ffffff', 2, 1.6)
    if cil:
        L.raya([(x + s * 6, y - 5), (x + s * 10, y - 8)], T, 1.8), L.raya([(x + s * 7, y - 2), (x + s * 10.4, y - 3.6)], T, 1.4)


def boca(L, t, p):
    T = '#7a2a34'
    if t == 'sonrisa':
        L.raya([(-6, 89), (-2.6, 91.4), (2.6, 91.4), (6, 89)], T, 1.5)
    if t == 'ladeada':
        L.raya([(-5, 91), (1, 91.4), (7, 87.6)], T, 1.6)
    if t == 'risa':
        m = L.cur([(-8.6, 86.6), (0, 88), (8.6, 86.6), (5.6, 93.6), (0, 95.6), (-5.6, 93.6)])
        L.plano(nd.binary_dilation(m), T), L.plano(m, '#8c2434'), L.plano(m & L.rec(-10, 85, 20, 4.4), '#ffffff'), L.plano(m & L.eli(0, 96, 5, 3.4), '#f07a7e')
    if t == 'hueco':                                         # sonrisa con un diente menos
        boca(L, 'risa', p), L.px(1, 87.6, '#8c2434', 3, 2)
    if t == 'o':
        L.plano(L.eli(0, 91, 4.4, 5), T), L.plano(L.eli(0, 93, 2.6, 2.4), '#d8606c')
    if t == 'recta':
        L.raya([(-5, 90), (5, 90)], T, 1.5)
    if t == 'triste':
        L.raya([(-6, 91.6), (-2, 89.6), (2, 89.6), (6, 91.6)], T, 1.5)
    if t == 'labios':
        L.plano(L.cur([(-7, 90), (-2.6, 87.4), (0, 88.4), (2.6, 87.4), (7, 90), (0, 94.6)]), '#c8344e'), L.raya([(-6, 90), (0, 90.8), (6, 90)], '#7a1a34', 1), L.px(-3, 92, '#f08a98', 3, 1)


def rasgos(L, d, p):
    c = d.get('ceja', '#4a2e1c')
    g = d.get('ceja_g', 2.6)
    ti = d.get('ojos', 'normal')
    ti = ti if isinstance(ti, tuple) else (ti, ti)
    if d.get('gafas') != 'sol':
        for s, t in zip((-1, 1), ti):
            ojo(L, s * 14, s, t, d.get('iris', '#7a4a2c'), d.get('cil'))
    if d.get('nariz', True):                                 # la nariz, solo insinuada
        L.raya([(1.4, 80), (3, 83), (.4, 83.6)], p[1], 1.4)
    boca(L, d.get('boca', 'sonrisa'), p)
    for s, t in zip((-1, 1), ti):
        if t == 'enfado':
            q = [(s * 6, 66.4), (s * 13, 61), (s * 21, 58.6)]
        elif t == 'grande':
            q = [(s * 8, 57), (s * 14, 54), (s * 21, 57)]
        else:
            h = d.get('ceja_y', 60)
            q = [(s * 8, h + .6), (s * 14, h - 1.4), (s * 21, h + 1.6)]
        L.raya(q, c, g)
    if d.get('pecas'):
        for x, y in ((-22, 83), (-18, 85), (-15, 82.6), (16, 82.6), (19, 85), (23, 83)):
            L.px(x, y, p[1], 1.5, 1.5)
    if d.get('gafas') == 'sol':
        for s in (-1, 1):
            m = L.cur([(s * 4, 66), (s * 24, 65), (s * 24.6, 74), (s * 18, 81), (s * 9, 80), (s * 4, 73)])
            L.plano(m, '#1c1826'), L.raya([(s * 14 - 6, 75), (s * 14 + 1, 68)], '#6d7c9c', 2.4, 1, m), L.raya([(s * 14 - 1, 77), (s * 14 + 5, 70)], '#4a5674', 1.4, 1, m)
        L.raya([(-6, 67), (6, 67)], '#1c1826', 2.4), L.raya([(-24, 67), (-31, 70)], '#1c1826', 2), L.raya([(24, 67), (31, 70)], '#1c1826', 2)
    elif d.get('gafas'):
        for s in (-1, 1):
            m = L.eli(s * 14, 74, 11, 11)
            L.plano(m & ~L.eli(s * 14, 74, 9.4, 9.4), d['gafas'])
            L.mezcla(L.lin([(s * 14 - 6, 78), (s * 14 + 2, 68)], 2) & m, (255, 255, 255), .3)
        L.raya([(-3, 73), (0, 71.6), (3, 73)], d['gafas'], 1.6), L.raya([(-25, 73), (-30, 71)], d['gafas'], 1.6), L.raya([(25, 73), (30, 71)], d['gafas'], 1.6)


def bigote(L, c, t=1.0):
    for s in (1, -1):
        L.pinta(L.cur([(0, 84.4), (s * 8, 82.6), (s * 17 * t, 86), (s * 24 * t, 82), (s * 21 * t, 91), (s * 11, 94), (s * 2, 90)]), c, sig=3)


def barba(L, c, l=0, abre=True):
    m = L.cur([(-31, 74), (-27, 82), (-15, 84), (0, 82), (15, 84), (27, 82), (31, 74), (31, 90), (24, 104 + l * .4), (10, 113 + l), (0, 117 + l * 1.2), (-10, 113 + l), (-24, 104 + l * .4), (-31, 90)])
    if abre:
        m &= ~L.cur([(-7, 88), (0, 86.6), (7, 88), (4, 93.6), (-4, 93.6)])
    L.pinta(m, c, sig=5)
    r = rampa(c)
    for x, y in ((-20, 88), (-10, 98), (3, 100), (13, 96), (22, 88), (-4, 108), (9, 107)):
        L.raya([(x, y), (x * .86 - 1, y + 7), (x * .7, y + 11 + l * .3)], r[1], 1.3, 1, m)


# ---------- pelo: mechones sueltos, cada uno con su luz
def mechon(L, a, b, punta, c, curva=0.0, base=2):
    a, b, z = (np.array(q, float) for q in (a, b, punta))
    n = z - (a + b) / 2
    n = np.array([-n[1], n[0]]) * curva
    f = lambda q, u, k: tuple(q + (z - q) * u + n * math.sin(math.pi * u) + (((a + b) / 2) - q) * -.22 * math.sin(math.pi * u) * k)
    pts = [f(a, u, 1) for u in np.linspace(0, 1, 9)] + [f(b, u, 1) for u in np.linspace(1, 0, 9)[1:]]
    return L.pinta(L.pol(pts), c, sig=2.8, base=base)


def casco(L, c, alto=28, ancho=35, abajo=78):
    """Volumen del pelo por detrás de la cara."""
    return L.pinta(L.cur([(-ancho, 62), (-ancho + 4, 42), (-16, alto + 2), (0, alto - 1), (16, alto + 2), (ancho - 4, 42), (ancho, 62), (ancho - 1, abajo), (0, abajo - 6), (-ancho + 1, abajo)]), c, sig=7, sombra=False)


def flequillo(L, c, t='raya'):
    r = c
    if t == 'raya':
        L.pinta(L.cur([(-34, 66), (-33, 44), (-18, 29), (2, 26), (20, 30), (33, 44), (34, 64), (28, 54), (10, 46), (-12, 47), (-28, 56)]), c, sig=6)
        for q in (((-34, 50), (-24, 44), (-31, 78), .1), ((-28, 44), (-14, 38), (-24, 64), .12), ((-18, 38), (0, 36), (-11, 60), .12), ((-4, 36), (14, 36), (6, 59), .1), ((10, 36), (26, 42), (21, 60), -.05), ((22, 42), (34, 52), (31, 77), -.1)):
            mechon(L, *q[:3], c, q[3])
    if t == 'cortina':                                       # raya en medio
        L.pinta(L.cur([(-35, 70), (-34, 44), (-18, 28), (0, 25), (18, 28), (34, 44), (35, 70), (24, 50), (0, 38), (-24, 50)]), c, sig=6)
        for s in (-1, 1):
            for q in (((s * 0, 34), (s * 16, 36), (s * 22, 63), s * .16), ((s * 12, 36), (s * 27, 44), (s * 30, 74), s * .1), ((s * 24, 44), (s * 35, 54), (s * 34, 92), s * .06)):
                mechon(L, *q[:3], c, q[3], base=2 if s < 0 else 1)
    if t == 'pinchos':
        for q in (((-34, 66), (-26, 44), (-47, 58)), ((-32, 54), (-20, 36), (-46, 32)), ((-24, 42), (-6, 32), (-28, 10)), ((-10, 36), (10, 34), (-2, 4)), ((6, 34), (24, 42), (28, 10)), ((18, 38), (33, 54), (46, 32)), ((26, 46), (34, 68), (47, 60))):
            mechon(L, *q, c, .06 if q[2][0] < 0 else -.06, base=2 if q[2][0] < 10 else 1)
        L.pinta(L.cur([(-33, 62), (-31, 44), (-14, 32), (6, 31), (24, 36), (33, 50), (33, 62), (22, 50), (0, 45), (-22, 50)]), c, sig=5, linea=False, sombra=False)
        for q in (((-33, 48), (-22, 42), (-30, 77)), ((-26, 42), (-12, 38), (-19, 65)), ((-14, 38), (2, 36), (-4, 64)), ((0, 36), (16, 38), (10, 61)), ((14, 38), (28, 44), (24, 65)), ((24, 44), (34, 52), (31, 77))):
            mechon(L, *q, c, .1 if q[2][0] < 0 else -.1)
    if t == 'tupe':
        L.pinta(L.cur([(-34, 68), (-34, 46), (-20, 32), (0, 28), (20, 32), (34, 46), (34, 68), (28, 54), (0, 48), (-28, 54)]), c, sig=6)
        for q, v in ((((-34, 58), (-22, 34), (-38, 20)), 0), (((-30, 46), (-12, 32), (-22, 8)), 0), (((22, 46), (34, 54), (45, 30)), 1), (((6, 40), (30, 46), (44, 14)), 1), (((-14, 42), (16, 42), (26, 4)), 0), (((-28, 48), (-4, 46), (4, 6)), 0)):
            mechon(L, *q, c, -.16 if q[2][0] > 0 else -.1, base=2 - v)
        L.pinta(L.cur([(-33, 54), (-24, 42), (0, 38), (24, 42), (33, 54), (20, 50), (0, 50), (-20, 52)]), c, sig=4, linea=False, sombra=False)
        for s in (-1, 1):
            mechon(L, (s * 27, 46), (s * 34, 54), (s * 31, 82), c)
    if t == 'rizos':
        for x, y, r_ in ((-33, 72, 7), (33, 72, 7), (-36, 58, 9), (36, 58, 9), (-32, 42, 10), (32, 42, 10), (-22, 29, 11), (22, 29, 11), (0, 23, 12), (-11, 35, 9), (11, 35, 9), (-22, 47, 8), (22, 47, 8), (-8, 48, 7), (7, 49, 7)):
            L.pinta(L.eli(x, y, r_, r_), c, sig=3, brillo=True)
            L.raya([(x + r_ * .5, y - r_ * .1), (x + r_ * .2, y + r_ * .5), (x - r_ * .4, y + r_ * .4), (x - r_ * .3, y - r_ * .1)], rampa(c)[1], 1.3)


def melena(L, c, largo=150, ancho=40):
    L.pinta(L.cur([(-ancho + 4, 46), (-18, 28), (0, 25), (18, 28), (ancho - 4, 46), (ancho, 90), (ancho + 3, largo - 10), (ancho - 12, largo), (0, largo - 14), (-ancho + 12, largo), (-ancho - 3, largo - 10), (-ancho, 90)]), c, sig=8, sombra=False)
    for s in (-1, 1):
        for x, y in ((ancho - 2, largo + 4), (ancho - 12, largo + 8), (ancho + 4, largo - 10)):
            mechon(L, (s * (x - 9), largo - 34), (s * (x + 1), largo - 36), (s * x, y), c, s * .06, base=1)


# ---------- sombreros
def boina(L, c):
    L.pinta(L.lin([(2, 20), (5, 12)], 4.6), c, sig=2)
    L.pinta(L.cur([(-32, 48), (-46, 38), (-40, 24), (-18, 16), (12, 15), (36, 22), (42, 36), (31, 48), (0, 42)]), c, sig=8)
    L.pinta(L.cur([(-32, 44), (0, 37), (32, 44), (32, 51), (0, 44.6), (-32, 51)]), c, base=1, vol=.4, sig=3)


def paja(L, c):
    L.pinta(L.cur([(-26, 46), (-24, 20), (-10, 11), (10, 11), (24, 20), (26, 46), (0, 42)]), '#ecc46a', sig=6)
    L.pinta(L.cur([(-26, 38), (0, 34), (26, 38), (26, 48), (0, 44), (-26, 48)]), c, vol=.5, sig=3)
    m = L.pinta(L.cur([(-60, 52), (-30, 44), (0, 42), (30, 44), (60, 52), (34, 60), (0, 55), (-34, 60)]), '#ecc46a', sig=4)
    for x in range(-54, 56, 9):
        L.raya([(x, 42), (x * 1.06, 62)], '#c8923c', 1, .7, m)
    for q in ([(-18, 32), (-12, 16)], [(-6, 30), (-4, 13)], [(8, 30), (6, 13)], [(19, 32), (14, 17)]):
        L.raya(q, '#c8923c', 1, .7)


def gorra(L, c, placa=False):
    L.pinta(L.cur([(-33, 50), (-34, 30), (-16, 16), (8, 15), (28, 26), (33, 50), (0, 44)]), c, sig=7)
    L.raya([(-2, 15), (-1, 42)], rampa(c)[1], 1.4), L.pinta(L.eli(-1, 15, 4, 2.4), c, sig=2)
    L.pinta(L.cur([(-28, 46), (0, 40), (28, 46), (34, 57), (0, 53), (-34, 57)]), rampa(c)[1:] + [rampa(c)[4]], sig=3, vol=.8)


def visor(L, c):
    """Gorra de plato con visera de charol."""
    L.pinta(L.cur([(-38, 30), (-28, 16), (0, 10), (28, 16), (38, 30), (32, 42), (-32, 42)]), c, sig=6)
    L.pinta(L.cur([(-33, 36), (0, 32), (33, 36), (33, 47), (0, 43), (-33, 47)]), '#232a44', vol=.4, sig=3)
    L.pinta(L.cur([(-29, 45), (0, 41), (29, 45), (26, 56), (0, 58), (-26, 56)]), '#262334', sig=3, brillo=True)
    L.raya([(-18, 49), (4, 47)], '#7a86ac', 2)
    L.pinta(L.pol([(0, 17), (9, 21), (8, 31), (0, 36), (-8, 31), (-9, 21)]), '#f6c23e', sig=2.4, brillo=True), L.plano(L.pol([(0, 22), (4, 26), (0, 31), (-4, 26)]), '#c23b30')


def chistera(L, c, cinta):
    L.pinta(L.cur([(-27, 46), (-30, 10), (-14, 6), (14, 6), (30, 10), (27, 46), (0, 42)]), c, sig=6)
    L.raya([(-20, 14), (-18, 28)], rampa(c)[4], 2.6)
    L.pinta(L.cur([(-28, 32), (0, 29), (28, 32), (27, 45), (0, 41), (-27, 45)]), cinta, vol=.5, sig=3)
    L.pinta(L.cur([(-47, 44), (-28, 43), (0, 39), (28, 43), (47, 44), (32, 56), (0, 51), (-32, 56)]), c, sig=4)


# ---------- lobos
def lobo_cuerpo(L, c, pecho):
    r = c
    L.pinta(L.cur([(18, 172), (34, 176), (48, 164), (50, 144), (62, 124), (76, 112), (84, 128), (87, 152), (80, 176), (62, 194), (40, 198), (20, 190)]), c, sig=6, base=1)
    for q in (((74, 176), (84, 158), (95, 172)), ((62, 190), (76, 178), (80, 198)), ((44, 196), (60, 192), (56, 208))):
        mechon(L, *q, c, .08, base=1)
    p = L.cur([(63, 124), (77, 109), (86, 128), (87, 142), (80, 136), (75, 145), (69, 135), (61, 141)], 5)
    L.pinta(p, pecho, sig=4, sombra=False)
    for s, b in ((1, 1), (-1, 2)):
        L.pinta(L.cur([(s * 3, 158), (s * 26, 160), (s * 27, 184), (s * 20, 200), (s * 21, 220), (s * 6, 220), (s * 5, 196)]), c, sig=5, base=b)
        L.pinta(L.cur([(s * 4, 214), (s * 22, 214), (s * 29, 224), (s * 27, 229), (s * 3, 229), (s * 2, 222)]), pecho, sig=3, base=b)
        for x in (10, 17):
            L.raya([(s * x, 222), (s * (x + .6), 228)], rampa(pecho)[0], 1.2)
    m = L.pinta(L.cur([(-14, 100), (14, 100), (31, 110), (32, 134), (28, 162), (12, 172), (-12, 172), (-28, 162), (-32, 134), (-31, 110)]), c, sig=8)
    L.pinta(L.cur([(-13, 104), (13, 104), (18, 130), (13, 160), (0, 166), (-13, 160), (-18, 130)]), pecho, sig=5)


def lobo_brazo(L, c, q, base=2):
    L.pinta(L.limbo(q, 19, 14), c, sig=4, base=base)


def lobo_orejas(L, c):
    for s in (-1, 1):
        L.pinta(L.pol([(s * 8, 42), (s * 14, 26), (s * 29, 5), (s * 37, 24), (s * 38, 52)]), c, sig=4, base=2 if s < 0 else 1)
        L.pinta(L.pol([(s * 18, 36), (s * 28, 14), (s * 33, 42)]), '#e8948c', sig=3, sombra=False)


def lobo_cabeza(L, c, claro, gesto='malo', orejas=True):
    r = rampa(c)
    if orejas:
        lobo_orejas(L, c)
    for s in (-1, 1):                                        # gola de pelo
        for q in (((s * 24, 50), (s * 32, 68), (s * 53, 62)), ((s * 24, 60), (s * 32, 80), (s * 56, 79)), ((s * 20, 72), (s * 32, 90), (s * 51, 96)), ((s * 8, 82), (s * 28, 92), (s * 36, 110))):
            mechon(L, *q, c, s * .05, base=2 if s < 0 else 1)
    L.pinta(L.cur([(-37, 62), (-30, 38), (-11, 28), (11, 28), (30, 38), (37, 62), (34, 82), (20, 96), (0, 99), (-20, 96), (-34, 82)]), c, sig=8, sombra=False, linea=False)
    for q in (((-13, 34), (-2, 29), (-10, 15)), ((-5, 31), (7, 31), (3, 10)), ((2, 30), (14, 35), (15, 18))):
        mechon(L, *q, c, .05)
    L.pinta(L.pol([(-5, 36), (5, 36), (7, 58), (0, 68), (-7, 58)]), r[1], vol=.2, linea=False, sombra=False)
    for s in (-1, 1):                                        # antifaz claro que acaba en picos
        L.pinta(L.pol([(s * 5, 68), (s * 9, 56), (s * 24, 51), (s * 33, 60), (s * 30, 68), (s * 38, 76), (s * 30, 80), (s * 32, 90), (s * 20, 91), (s * 8, 84)]), claro, sig=5, linea=False, sombra=False, vol=.6)
    if gesto != 'gafas':
        for s in (-1, 1):
            f = L.eli(s * 15, 63, 7.6, 6.6) & L.pol([(s * 2, 64), (s * 27, 53), (s * 27, 76), (s * 2, 76)])
            L.plano(nd.binary_dilation(f, iterations=2), OSC), L.plano(f, '#ffd84e'), L.plano(f & L.rec(-40, 66, 80, 9), '#f0a030')
            L.plano(L.eli(s * 13.4, 64, 2.4, 3.4) & f, '#1c1220'), L.px(s * 13.4 - 3, 61, '#ffffff', 2, 2)
            L.pinta(L.pol([(s * 4, 61), (s * 5, 54), (s * 27, 44), (s * 30, 50)]), r[0:1] * 5, vol=0)
    # hocico: ancho, saliente y con carrillos
    b = L.cur([(-19, 91), (-9, 94), (0, 91), (9, 94), (19, 91), (15, 103), (0, 109), (-15, 103)])
    L.pinta(nd.binary_dilation(b, iterations=3), claro, vol=.8, sig=3, base=1)
    L.plano(nd.binary_dilation(b), OSC), L.plano(b, '#7c1f30')
    L.pinta(L.cur([(-9, 66), (0, 63), (9, 66), (15, 76), (23, 84), (21, 93), (10, 96), (0, 92), (-10, 96), (-21, 93), (-23, 84), (-15, 76)]), claro, sig=5)
    for x, h in ((-17, 6), (-11, 9), (7, 9), (13, 6)):
        L.plano(L.pol([(x, 94), (x + 5, 94), (x + 2.5, 94 + h)]), OSC), L.plano(L.pol([(x + .7, 93), (x + 4.3, 93), (x + 2.5, 92 + h)]), '#fffaf0')
    for s in (-1, 1):
        for x, y in ((11, 85), (15, 88), (9, 89)):
            L.px(s * x - .8, y, rampa(claro)[1], 1.6, 1.6)
    L.pinta(L.cur([(-9.6, 69), (0, 65.6), (9.6, 69), (6.6, 77), (0, 80.6), (-6.6, 77)]), '#33263a', sig=3, brillo=True), L.px(-5, 69.4, '#b4a6c8', 4.4, 2)
    L.raya([(0, 80), (0, 91)], OSC, 1.4)


def zarpa(L, x, y, a, c, s=1, e=1.05):
    r = rampa(c)
    agarra(L, x, y, a, [r[0], r[1], r[2], r[3], r[3]], s, e)

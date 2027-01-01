"""Motor de pixel art: formas con volumen, paletas de 5 tonos y contorno oscuro."""
import colorsys, math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

NEGRO = (26, 18, 30)


def rampa(h, n=5, ab=1.0):
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
    H, L, S = colorsys.rgb_to_hls(r, g, b)
    out = []
    for k in (-2, -1, 0, 1, 2):
        l = min(.97, max(.05, L * (1 + .25 * k * ab) if k < 0 else L + (1 - L) * .2 * k * ab))
        destino = .70 if k < 0 else .13                       # sombras hacia el azul, luces hacia el amarillo
        d = ((destino - H + .5) % 1) - .5
        hh = (H + d * .09 * abs(k)) % 1
        out.append(tuple(int(round(c * 255)) for c in colorsys.hls_to_rgb(hh, l, min(1, S * (1.05 if k < 0 else .95)))))
    return out


class Lienzo:
    SS = 6

    ox = 0                                                    # desplazamiento, para la versión apaisada

    def __init__(s, w, h, S=1):
        s.S, s.w, s.h = S, int(w * S), int(h * S)
        s.a = np.zeros((s.h, s.w, 4), np.uint8)

    # --- máscaras
    def _m(s, f):
        k = s.SS * s.S
        im = Image.new('L', (s.w * s.SS, s.h * s.SS))
        f(ImageDraw.Draw(im), lambda p: [((x + s.ox) * k, y * k) for x, y in p], k)
        a = np.asarray(im, float).reshape(s.h, s.SS, s.w, s.SS).mean((1, 3)) / 255
        return a >= .5

    def pol(s, p):
        return s._m(lambda d, t, k: d.polygon(t(p), fill=255))

    def cur(s, p, n=10):
        """Curva cerrada suave que pasa por los puntos."""
        q, N = [], len(p)
        for i in range(N):
            a, b, c, e = (np.array(p[(i + j) % N], float) for j in (-1, 0, 1, 2))
            for u in np.linspace(0, 1, n, endpoint=False):
                q.append(tuple(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - e) * u * u + (3 * b - a - 3 * c + e) * u ** 3)))
        return s.pol(q)

    def eli(s, cx, cy, rx, ry, g=0):
        c, n = math.cos(math.radians(g)), math.sin(math.radians(g))
        return s.pol([(cx + rx * math.cos(t) * c - ry * math.sin(t) * n, cy + rx * math.cos(t) * n + ry * math.sin(t) * c)
                      for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)])

    def lin(s, p, g):
        def f(d, t, k):
            q = t(p)
            d.line(q, fill=255, width=max(1, int(g * k)), joint='curve')
            for x, y in q:
                d.ellipse([x - g * k / 2, y - g * k / 2, x + g * k / 2, y + g * k / 2], fill=255)
        return s._m(f)

    def rec(s, x, y, w, h):
        return s.pol([(x, y), (x + w, y), (x + w, y + h), (x, y + h)])

    # --- pintura
    prof = False                                              # sombras de contacto y contorno teñido, para las cartas

    def pinta(s, m, r, vol=1.0, sig=1.7, base=2, borde=True, pelo=None, sesgo=0.0, tex=0.0):
        if isinstance(r, tuple) and not isinstance(r[0], tuple):
            r = '#%02x%02x%02x' % r
        if isinstance(r, str):
            r = rampa(r)
        if not m.any():
            return m
        if s.prof and borde:                                  # cada pieza hace sombra sobre lo que tiene detrás
            d = max(1, int(round(s.S * .9)))
            so = np.zeros_like(m)
            so[d:, d // 2:] = m[:-d, :m.shape[1] - d // 2]
            so = nd.binary_dilation(so, iterations=max(1, d // 2)) & ~m & (s.a[..., 3] > 0)
            s.a[so, :3] = (s.a[so, :3] * np.array([.74, .68, .8])).astype(np.uint8)
        g = nd.gaussian_filter(m.astype(float), sig * s.S)
        gy, gx = np.gradient(g)
        lum = (gx * .62 + gy * .85) * 5.2 * vol * s.S
        yy, xx = np.mgrid[0:s.h, 0:s.w]
        ys, xs = np.nonzero(m)
        lum = lum - (yy - ys.mean()) / max(6 * s.S, np.ptp(ys) + 1) * .7 * vol + sesgo
        if pelo:
            cx, cy = pelo[0] * s.S, pelo[1] * s.S
            an = np.arctan2(yy - cy, xx - cx)
            rr = np.hypot(yy - cy, xx - cx) / s.S
            f = pelo[2] if len(pelo) > 2 else 13
            lum += .75 * np.sin(an * f + np.sin(rr * .9) * .8) * np.clip(rr / 6, 0, 1)
        if tex:
            lum += tex * (np.random.default_rng(int(ys.sum()) % 9999).random(m.shape) - .5)
        idx = np.clip(np.round(base + lum), 0, 4).astype(int)
        if borde:
            e = nd.binary_dilation(m) & ~m & (s.a[..., 3] > 0)
            s.a[e, :3] = tuple(int(c * .62) for c in r[0])
        s.a[m, :3] = np.array(r)[idx[m]]
        s.a[m, 3] = 255
        return m

    def plano(s, m, c, dentro=None):
        if isinstance(c, str):
            c = tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
        if dentro is not None:
            m = m & dentro
        s.a[m, :3] = c
        s.a[m, 3] = 255
        return m

    def px(s, x, y, c, w=1, h=1):
        """Bloque de píxeles en coordenadas de la rejilla base."""
        if isinstance(c, str):
            c = tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
        S = s.S
        x0, y0 = int(round((x + s.ox) * S)), int(round(y * S))
        x1, y1 = x0 + max(1, int(round(w * S))), y0 + max(1, int(round(h * S)))
        if x1 > 0 and y1 > 0:
            s.a[max(0, y0):y1, max(0, x0):x1] = (*c, 255)

    def mezcla(s, m, c, a):
        m = m & (s.a[..., 3] > 0)
        c = tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(c, str) else c
        s.a[m, :3] = (s.a[m, :3] * (1 - a) + np.array(c) * a).astype(np.uint8)

    def filo(s, c, f=.6):
        """Luz de contra: un hilo de color del escenario por el lado derecho."""
        o = s.a[..., 3] > 0
        q = np.zeros_like(o)
        q[:, :-1] = o[:, 1:]
        q2 = np.zeros_like(o)
        q2[1:, :] = o[:-1, :]
        b = o & (~q)
        b |= o & nd.binary_dilation(b, np.array([[0, 0, 0], [0, 1, 1], [0, 0, 0]])[:, ::-1])
        s.a[b, :3] = (s.a[b, :3] * (1 - f) + np.array(c) * f).astype(np.uint8)
        return s

    def contorno(s, c=NEGRO):
        o = s.a[..., 3] > 0
        if s.prof:                                            # contorno con el tono de lo que rodea, no negro puro
            e = nd.binary_dilation(o) & ~o
            i = nd.distance_transform_edt(~o, return_distances=False, return_indices=True)
            col = s.a[i[0], i[1], :3][e] * np.array([.26, .2, .34]) + np.array(c) * .35
            s.a[e, :3] = col.astype(np.uint8)
            s.a[e, 3] = 255
            return s
        e = nd.binary_dilation(o, iterations=1) & ~o
        s.a[e] = (*c, 255)
        return s

    def img(s):
        return Image.fromarray(s.a, 'RGBA')

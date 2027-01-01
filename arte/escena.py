"""Piezas de escenario y luz nocturna por focos."""
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from pixel import Lienzo, rampa

LETRA = {'A': '010101111101101', 'B': '110101110101110', 'D': '110101101101110', 'E': '111100110100111', 'C': '011100100100011', 'I': '111010010010111', 'L': '100100100100111',
         'M': '101111111101101', 'N': '110101101101101', 'O': '010101101101010', 'P': '110101110100100', 'R': '110101110101101', 'S': '011100010001110', 'T': '111010010010010',
         'U': '101101101101111', 'V': '101101101101010', 'Y': '101101010010010', 'Ñ': '111000110101101', ' ': '0' * 15}


def texto(L, x, y, t, c, e=1):
    e, x, y = max(1, round(e * L.S)) / L.S, round(x * L.S) / L.S, round(y * L.S) / L.S
    for ch in t:
        if ch == 'Ñ':
            L.px(x, y - 2 * e, c, 3 * e, e)
            ch = 'N'
        for i, b in enumerate(LETRA[ch]):
            if b == '1':
                L.px(x + i % 3 * e, y + i // 3 * e, c, e, e)
        x += 4 * e
    return x


def ancho(t, e=1):
    return (len(t) * 4 - 1) * e


class Escena(Lienzo):
    def __init__(s, w, h, S=1):
        super().__init__(w, h, S)
        s.luces, s.brillo = [], np.zeros((s.h, s.w), bool)

    def luz(s, x, y, r, f=1.0, c=(1.0, .72, .38)):
        s.luces.append(((x + s.ox) * s.S, y * s.S, r * s.S, f, c))

    def emite(s, m, c):
        s.plano(m, c)
        s.brillo |= m

    def iluminar(s, amb=(.45, .52, .76), pasos=8):
        yy, xx = np.mgrid[0:s.h, 0:s.w]
        T = np.zeros((s.h, s.w, 3)) + np.array(amb)
        for x, y, r, f, c in s.luces:
            d = np.hypot(xx - x, (yy - y) * 1.25) / r
            v = np.clip(1 - d, 0, 1) ** 1.15 * f * 1.25
            bayer = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])[yy % 4, xx % 4] / 16 - .5
            v = np.clip(np.round(v * pasos + bayer * .55) / pasos, 0, 2)
            T += v[..., None] * np.array(c)
        q = s.a[..., :3] * np.clip(T, 0, 1.3)
        k = ~s.brillo
        s.a[k, :3] = np.clip(q, 0, 255).astype(np.uint8)[k]

    # ---------- materiales
    def adoquin(s, m, c='#7d86a0', t=8.5, semilla=2):
        r = np.random.default_rng(semilla)
        P = [(x + r.uniform(-2.6, 2.6) + (j % 2) * t / 2, y + r.uniform(-1.6, 1.6)) for j, y in enumerate(np.arange(-t, s.h + t, t * .68)) for x in np.arange(-t, s.w + t, t)]
        yy, xx = np.mgrid[0:s.h, 0:s.w]
        k = np.array([1, 1.35])
        d, i = cKDTree(np.array(P) * k).query(np.stack([xx, yy], -1) * k, k=2)
        R = np.array(rampa(c))
        tono = r.integers(0, 3, len(P))[i[..., 0]]
        idx = np.clip(1 + (tono > 0) + ((d[..., 0] < 1.6) & (tono == 2)), 0, 4)
        px_ = np.array(P)[i[..., 0]]
        idx = np.where((yy - px_[..., 1] > 1.4) & (d[..., 1] - d[..., 0] < 2.8), np.maximum(idx - 1, 0), idx)
        idx = np.where(d[..., 1] - d[..., 0] < 1.25, 0, idx)
        s.a[m, :3] = R[idx][m]
        s.a[m, 3] = 255

    def tejado(s, m, c, paso=5, inc=0.0):
        s.pinta(m, c, sig=2.4, vol=.55)
        r = rampa(c)
        yy, xx = np.mgrid[0:s.h, 0:s.w]
        y = yy + xx * inc
        f = (y // paso).astype(int)
        of = np.where(f % 2, 3, 0)
        ondas = ((y % paso).astype(int) == paso - 1) | (((xx + of) % 6 == 0) & (y % paso > paso * .45))
        s.a[m & ondas, :3] = (s.a[m & ondas, :3] * .66).astype(np.uint8)
        cl = m & ((y % paso).astype(int) == 0) & ((xx + of) % 6 > 2) & (np.random.default_rng(5).random(m.shape) > .35)
        s.a[cl, :3] = np.minimum(255, s.a[cl, :3] * 1.18 + 8).astype(np.uint8)
        b = m & ~nd.binary_erosion(m)
        s.a[b, :3] = (s.a[b, :3] * .5).astype(np.uint8)

    def madera(s, p, g=2.4, c='#7a4a2c'):
        return s.pinta(s.lin(p, g) if len(p) == 2 else s.pol(p), c, vol=.6, sig=1)

    def tablas(s, m, c='#8a5733', paso=6, vert=True):
        s.pinta(m, c, vol=.35, tex=.7)
        yy, xx = np.mgrid[0:s.h, 0:s.w]
        k = (xx if vert else yy) % paso == 0
        s.a[m & k, :3] = (s.a[m & k, :3] * .6).astype(np.uint8)

    def ventana(s, x, y, w, h, on=True, arco=False, luz=26):
        m = s.rec(x, y, w, h) | (s.eli(x + w / 2, y, w / 2, w / 2) if arco else s.rec(x, y, w, h))
        s.pinta(nd.binary_dilation(m, iterations=2), '#6b4028', vol=.5)
        if on:
            s.emite(m, '#ffc95a')
            s.emite(m & s.rec(x, y + h * .5, w, h * .5), '#ffb03e')
            s.emite(m & s.rec(x + 1, y + 1, w * .3, h * .4), '#fff0b0')
            s.luz(x + w / 2, y + h / 2, luz, .55)
        else:
            s.plano(m, '#2c3a56')
            s.plano(m & s.rec(x + 1, y + 1, w * .3, 2), '#54688c')
        b = s.rec(x + w / 2 - .5, y - w, 1, h + w) | s.rec(x, y + h * .45, w, 1)
        s.plano(m & b, '#5a3320')
        s.brillo[m & b] = False

    def flores(s, x, y, w):
        s.pinta(s.rec(x, y, w, 4), '#7a4a2c')
        r = np.random.default_rng(int(x * 7 + y))
        for i in np.arange(x, x + w, 3):
            s.pinta(s.eli(i + 1, y - 1, 2.4, 2.2), '#4f8a4a', borde=False)
        for i in np.arange(x + 1, x + w, 4):
            s.px(i, y - 2 + r.integers(-1, 2), ['#ff7a6a', '#ffd35c', '#f29ab0'][r.integers(3)], 2, 2)

    def puerta(s, x, y, w, h, on=False):
        m = s.rec(x, y + w * .4, w, h - w * .4) | s.eli(x + w / 2, y + w * .5, w / 2, w * .5)
        s.pinta(nd.binary_dilation(m, iterations=3) & ~s.rec(x - 9, y + h, w + 18, 9), '#a09a94', tex=1.4)
        if on:
            s.emite(m, '#e8923c')
            s.emite(m & s.rec(x, y + h * .5, w, h), '#ffc45c')
        else:
            s.tablas(m, '#7a4526', 4)
            s.px(x + w - 4, y + h * .58, '#f0c04e', 2, 2)

    def casa(s, x, y, w, h, techo, muro='#d9c4a0', on=(1, 1), alero=8, alto=None, puerta=True, inv=False):
        """Fachada con entramado de madera; y es el suelo."""
        a = alto or h * .8
        t = y - h
        s.pinta(s.rec(x, t, w, h), muro, vol=.35, tex=.5)
        s.pinta(s.pol([(x, t + 1), (x + w / 2, t - a + 6), (x + w, t + 1)]), muro, vol=.3, tex=.5, borde=False)
        z = s.rec(x, y - 9, w, 9)
        s.adoquin(z, '#8f8a94', 7, int(x) % 50 + 3)
        for k in (x + 1, x + w - 1):
            s.madera([(k, t), (k, y - 9)], 3)
        s.madera([(x, t + 1), (x + w, t + 1)], 3.2)
        s.madera([(x + w / 2, t - a + 10), (x + w / 2, t)], 2.6)
        s.madera([(x + w * .3, t), (x + w * .42, t - a * .32)], 2)
        s.madera([(x + w * .7, t), (x + w * .58, t - a * .32)], 2)
        s.madera([(x + 1, t + h * .46), (x + w * .16, t + 2)], 2)
        s.madera([(x + w - 1, t + h * .46), (x + w * .84, t + 2)], 2)
        p, v = (x + w * .58, x + w * .14) if not inv else (x + w * .14, x + w * .58)
        if puerta:
            s.puerta(p, y - h * .62, w * .26, h * .62)
        s.ventana(v, t + h * .26, w * .24, h * .27, on[0])
        s.flores(v - 2, t + h * .26 + h * .27 + 2, w * .24 + 4)
        s.ventana(x + w / 2 - 4, t - a * .44, 8, a * .2, on[1], luz=20)
        izq = s.pol([(x - alero, t + 5), (x + w / 2 - 1, t - a - 4), (x + w / 2 + 1, t - a + 6), (x - alero + 9, t + 9)])
        der = s.pol([(x + w + alero, t + 5), (x + w / 2 + 1, t - a - 4), (x + w / 2 - 1, t - a + 6), (x + w + alero - 9, t + 9)])
        s.tejado(izq, techo), s.tejado(der, techo)
        s.sombra(s.rec(x, t + 3, w, 4), .25)

    def sombra(s, m, a):
        s.mezcla(m, (22, 16, 44), a)

    def humo(s, x, y):
        for i, r in enumerate((3, 4.4, 6)):
            s.pinta(s.eli(x + i * 3, y - i * 8, r, r * .85), '#9aa3bc', borde=False)

    def arbol(s, x, y, e=1.0, c='#2f7f86', semilla=1):
        r = np.random.default_rng(semilla)
        s.pinta(s.pol([(x - 4 * e, y), (x - 2.4 * e, y - 26 * e), (x + 3 * e, y - 26 * e), (x + 5 * e, y)]), '#5d4036', tex=1.2)
        for dx, dy, q in ((0, -56, 15), (-14, -45, 13), (14, -47, 13), (-8, -33, 13), (10, -33, 12), (1, -43, 14)):
            for k in range(9):                                # racimos de hojas, no globos
                an = k * .698 + dx
                rr = 0 if k == 8 else q * .62
                m = s.eli(x + (dx + rr * np.cos(an)) * e, y + (dy + rr * .8 * np.sin(an)) * e, q * .5 * e, q * .4 * e)
                s.pinta(m, c, tex=1.1, sig=1.5, vol=1.0, borde=False, base=2 if np.sin(an) < .2 else 1)
        z = r.uniform(-1, 1, (60, 2))
        for a, b in z:
            xx, yy = int(x + a * 24 * e), int(y + (-44 + b * 24) * e)
            if 1 < (xx + s.ox) * s.S < s.w - 3 and 1 < yy * s.S < s.h - 2 and s.a[int(yy * s.S), int((xx + s.ox) * s.S), 3]:
                s.px(xx, yy, rampa(c)[4 if b < 0 else 0], 2, 1)

    def mata(s, x, y, c='#3a8a8c', n=6):
        for i in range(n):
            a = (i - n / 2 + .5) * 2
            s.pinta(s.lin([(x, y), (x + a * 1.2, y - 7 + abs(a) * .7)], 1.4), c, borde=False)

    def farolillo(s, x, y, c='#ff9a3c', r=30, f=.9, g=1.0):
        s.px(x, y - 5 * g, '#3a2a28', 1, 3 * g)
        s.pinta(s.rec(x - 3 * g, y - 3 * g, 6 * g + 1, 8 * g), '#4a3028')
        cl = rampa(c)
        s.emite(s.rec(x - 2 * g, y - 1.6 * g, 4 * g + 1, 5.4 * g), cl[3])
        s.emite(s.rec(x - .6 * g, y - .6 * g, 1.6 * g + 1, 3 * g), cl[4])
        k = np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)]) / 255
        s.luz(x, y + 2, r, f, tuple(k * .95))

    def farola(s, x, y, h=58):
        s.sombra(s.eli(x, y, 9, 3), .5)
        s.pinta(s.lin([(x, y - 2), (x, y - h + 10)], 2.6), '#4a4658')
        s.pinta(s.rec(x - 4, y - 4, 9, 4), '#4a4658')
        s.pinta(s.pol([(x - 6, y - h), (x + 7, y - h), (x + 5, y - h + 12), (x - 4, y - h + 12)]), '#4a4658')
        s.emite(s.pol([(x - 4, y - h + 1.6), (x + 5, y - h + 1.6), (x + 3.4, y - h + 10.6), (x - 2.6, y - h + 10.6)]), '#ffc95a')
        s.emite(s.rec(x - 1, y - h + 3, 3, 6), '#fff3c0')
        s.pinta(s.pol([(x - 8, y - h), (x + .5, y - h - 7), (x + 9, y - h)]), '#4a4658')
        s.luz(x, y - h + 8, 62, 1.0)
        s.luz(x, y, 34, .5)

    def puesto(s, x, y, w, c, cosas, luz='#ff9a3c'):
        s.sombra(s.eli(x + w / 2, y + 1, w * .6, 5), .5)
        for k in (x + 2, x + w - 3):
            s.madera([(k, y), (k, y - 44)], 3)
        s.sombra(s.rec(x + 4, y - 38, w - 8, 24), .0)
        s.pinta(s.rec(x + 4, y - 36, w - 9, 22), '#3c2a3a', vol=.2)
        s.tablas(s.rec(x, y - 17, w, 17), '#8a5733', 6)
        s.pinta(s.rec(x - 2, y - 20, w + 4, 4), '#a8703f', vol=.4)
        r = np.random.default_rng(int(x) + 3)
        for i, k in enumerate(np.arange(x + 3, x + w - 3, 5.4)):
            col = cosas[i % len(cosas)]
            if len(cosas) > 3 and i % 2:
                s.pinta(s.rec(k - 1.6, y - 27, 4, 7), col), s.px(k - .6, y - 29, '#c9a77a', 2, 2)
            else:
                s.pinta(s.eli(k, y - 22.4, 2.9, 2.7), col), s.pinta(s.eli(k + 2.6, y - 21.6, 2.5, 2.4), cosas[r.integers(len(cosas))])
        n = max(4, round(w / 9))
        q = (w + 10) / n
        for i in range(n):
            a, b = x - 5 + i * q, x - 5 + (i + 1) * q
            f = lambda v: x + w / 2 + (v - x - w / 2) * .84
            m = s.pol([(f(a), y - 58), (f(b), y - 58), (b, y - 40), (a, y - 40)]) | s.eli((a + b) / 2, y - 40, q / 2 - .2, 4)
            s.pinta(m, c if i % 2 == 0 else '#efe2c8', vol=.55, sig=2.4)
        s.sombra(s.rec(x - 5, y - 43, w + 10, 2), .22)
        s.farolillo(x + w * .3, y - 31, luz, 40, .85), s.farolillo(x + w * .75, y - 32, '#6fe0e0', 26, .5)

    def guirnalda(s, a, b, caida, n, r=24):
        P = [(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u + caida * 4 * u * (1 - u)) for u in np.linspace(0, 1, 40)]
        for p, q in zip(P, P[1:]):
            s.plano(s.lin([p, q], 1), '#2c2230')
        for i in range(n):
            x, y = P[int((i + .7) / (n + .4) * 39)]
            s.farolillo(x, y + 6, ['#ff9a3c', '#6fe0e0', '#ff6f8a', '#ffd35c'][i % 4], r, .5, .8)

    def png(s, f, colores=None):
        im = s.img()
        im.save(f, optimize=True)
        return im


def cielo(E, a, b, h=165):
    a, b = np.array(rampa(a)[2], float), np.array(rampa(b)[2], float)
    yy, xx = np.mgrid[0:E.h, 0:E.w]
    bay = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])[yy % 4, xx % 4] / 16 - .5
    v = np.clip(np.round(yy / h * 8 + bay) / 8, 0, 1)[..., None]
    E.a[..., :3] = a * (1 - v) + b * v
    E.a[..., 3] = 255


def luna(E, x, y, r, dormida=True):
    for k, q in ((1.5, .14), (1.26, .2)):
        E.mezcla(E.eli(x, y, r * k, r * k), (248, 226, 170), q)
    m = E.eli(x, y, r, r)
    E.pinta(m, '#f0dca0', sig=r * .22, vol=1.1, borde=False)
    for a, b, q in ((-.5, -.45, .17), (-.1, -.7, .1), (-.62, .3, .12), (.12, .68, .13), (.55, -.35, .14)):
        E.mezcla(E.eli(x + a * r, y + b * r, q * r, q * r), (190, 150, 90), .5)
    E.brillo |= m
    if dormida:
        for s in (-1, 1):
            E.plano(E.lin([(x + s * r * .36 - r * .17, y - r * .05), (x + s * r * .36, y + r * .05), (x + s * r * .36 + r * .17, y - r * .05)], max(1, r * .06)), '#5a3a30')
        E.plano(E.eli(x, y + r * .36, r * .1, r * .13), '#5a3a30')


def ayuntamiento(E, cx, y):
    """Consistorio de piedra y madera, con torre del reloj, balcón y soportales."""
    w, h = 132, 82
    x, t = cx - w / 2, y - h
    # torre
    E.pinta(E.rec(cx - 17, t - 74, 34, 64), '#cdbb98', vol=.4, tex=.6)
    E.adoquin(E.rec(cx - 17, t - 34, 5, 20), '#a89f98', 7), E.adoquin(E.rec(cx + 12, t - 34, 5, 20), '#a89f98', 7)
    for k in (cx - 16, cx + 16):
        E.madera([(k, t - 74), (k, t - 34)], 3)
    E.madera([(cx - 18, t - 73), (cx + 18, t - 73)], 3)
    E.pinta(E.eli(cx, t - 54, 12, 12), '#6b4028')
    E.emite(E.eli(cx, t - 54, 9.6, 9.6), '#ffe6a6')
    E.brillo |= False
    for a in range(12):
        an = a * np.pi / 6
        E.px(cx - .5 + 7.8 * np.cos(an), t - 54.5 + 7.8 * np.sin(an), '#7a4a2c')
    E.plano(E.lin([(cx, t - 54), (cx, t - 60)], 1.4) | E.lin([(cx, t - 54), (cx + 4, t - 52)], 1.4), '#3a2230')
    E.luz(cx, t - 54, 40, .5)
    E.tejado(E.pol([(cx - 25, t - 72), (cx - 14, t - 84), (cx - 2, t - 106), (cx + 2, t - 106), (cx + 14, t - 84), (cx + 25, t - 72)]), '#a5402f')
    E.pinta(E.lin([(cx, t - 106), (cx, t - 122)], 1.6), '#7a4a2c')
    E.pinta(E.cur([(cx + 1, t - 122), (cx + 8, t - 123), (cx + 18, t - 120), (cx + 18, t - 113), (cx + 9, t - 116), (cx + 1, t - 114)]), '#e8583f')
    # cuerpo
    E.pinta(E.rec(x, t, w, h), '#dfca9f', vol=.3, tex=.55)
    for i, k in enumerate(np.arange(t + 2, y - 10, 8)):
        for a, s in ((x, 1), (x + w, -1)):
            q = 10 if i % 2 else 7
            E.pinta(E.rec(a if s > 0 else a - q, k, q, 6.6), '#aaa09c', vol=.5, tex=.6)
    # balconada
    for k in (-42, 0, 42):
        E.ventana(cx + k - 6, t + 14, 12, 22, True, True, 34)
        for s in (-1, 1):
            E.tablas(E.rec(cx + k + (9 if s > 0 else -15), t + 8, 6, 28), '#3f8f94', 3, False)
    E.pinta(E.rec(cx - 60, t + 38, 120, 5), '#8a5733')
    for k in np.arange(cx - 58, cx + 59, 5):
        E.px(k, t + 27, '#3a2f44', 1, 11)
    E.px(cx - 59, t + 26, '#3a2f44', 118, 2)
    for k in (cx - 58, cx - 30, cx + 14, cx + 42):
        E.flores(k, t + 36, 16)
    for k in (-24, 24):
        E.pinta(E.pol([(cx + k - 5, t + 43), (cx + k + 5, t + 43), (cx + k + 5, t + 60), (cx + k, t + 56), (cx + k - 5, t + 60)]), '#e8583f')
        E.px(cx + k - 1, t + 48, '#ffd35c', 3, 3)
    # soportales
    for k, q in ((-46, 20), (46, 20)):
        E.puerta(cx + k - q / 2, y - 32, q, 32, True)
        E.luz(cx + k, y - 12, 30, .6)
    E.puerta(cx - 14, y - 36, 28, 36, True)
    for s in (-1, 1):
        E.tablas(E.rec(cx + (9 if s > 0 else -14), y - 25, 5, 25), '#7a4526', 3)
        E.brillo[E.rec(cx + (9 if s > 0 else -14), y - 25, 5, 25)] = False
    E.luz(cx, y - 10, 58, .9)
    n = ancho('AYUNTAMIENTO')
    E.pinta(E.rec(cx - n / 2 - 6, t + 42, n + 12, 12), '#6b3f24', vol=.6)
    E.pinta(E.rec(cx - n / 2 - 4, t + 44, n + 8, 8), '#8a5733', vol=.3, borde=False)
    texto(E, cx - n // 2, t + 45, 'AYUNTAMIENTO', '#ffe6a6')
    E.brillo |= E.rec(cx - n / 2 - 1, t + 45, n + 2, 5) & (E.a[..., 0] > 250)
    # tejado
    E.tejado(E.pol([(x - 12, t + 5), (x + 8, t - 24), (x + w - 8, t - 24), (x + w + 12, t + 5)]), '#a5402f')
    E.pinta(E.rec(x + 6, t - 27, w - 12, 4), '#c9604a')
    E.sombra(E.rec(x, t + 5, w, 5), .3)
    for s, k in ((1, 0), (.7, 9)):
        E.pinta(E.rec(cx - 30 * s - 4, y + k * .45 - 1, 60 * s + 8, 4), '#b8b0a8')
    for k in ((x + 2, y - 6), (x + 5, y - 16), (x + 1, y - 26), (x + 5, y - 36), (x + 2, y - 46)):
        E.pinta(E.eli(*k, 6, 5), '#3f7f5a', tex=1.3)


def fuente(E, x, y):
    E.sombra(E.eli(x, y + 3, 30, 7), .5)
    E.pinta(E.cur([(x - 27, y - 11), (x + 27, y - 11), (x + 23, y + 3), (x, y + 6), (x - 23, y + 3)]), '#9aa3b4', tex=.8)
    E.pinta(E.eli(x, y - 11, 27, 6.4), '#b9c0cc')
    E.pinta(E.eli(x, y - 11, 22.6, 4.6), '#4fb4c4', vol=.5)
    E.pinta(E.rec(x - 3, y - 32, 7, 21), '#9aa3b4')
    E.pinta(E.eli(x, y - 32, 11, 3.6), '#b9c0cc')
    for s in (-1, 1):
        for k in range(12):
            E.px(x + s * (1 + k * .95), y - 40 + (k - 3) ** 2 * .34, '#c8f4f6', 1, 2)
    for k in (-14, -5, 7, 15):
        E.px(x + k, y - 11 + (k % 3), '#c8f4f6', 4, 1)


def tablon(E, x, y):
    for k in (x + 2, x + 34):
        E.madera([(k, y), (k, y - 34)], 3)
    E.tablas(E.rec(x, y - 34, 37, 22), '#a8703f', 5, False)
    E.pinta(E.rec(x + 3, y - 32, 16, 19), '#f4ead0', vol=.2)
    E.px(x + 5, y - 30, '#b5321f', 12, 2)
    E.pinta(E.pol([(x + 7, y - 26), (x + 9, y - 23), (x + 13, y - 23), (x + 15, y - 26), (x + 15, y - 20), (x + 11, y - 16), (x + 7, y - 20)]), '#7a8794', borde=False)
    E.pinta(E.rec(x + 22, y - 31, 11, 12), '#ffffff', vol=.1)
    for k in (0, 3, 6):
        E.px(x + 24, y - 29 + k, '#8a93a8', 7, 1)
    E.tejado(E.pol([(x - 5, y - 34), (x + 18.5, y - 47), (x + 42, y - 34)]), '#a5402f', 4)


ALTO = 355                                                   # a partir de aquí, el empedrado va en suelo.png


def plaza(w=320, h=ALTO + 480):
    E = Escena(w, h)
    y = 206
    E.adoquin(E.rec(0, y - 16, w, h), '#8b90a8')
    E.arbol(34, 180, 1.35, '#2f7f86', 3), E.arbol(292, 182, 1.4, '#2f7f86', 4), E.arbol(80, 176, 1, '#2a6f7c', 5), E.arbol(250, 176, 1, '#2a6f7c', 6)
    E.casa(-30, y, 66, 58, '#3f5f94', '#d9c4a0', (1, 1)), E.casa(286, y + 2, 68, 60, '#3f5f94', '#d6b89a', (1, 0), inv=True)
    ayuntamiento(E, 160, y)
    E.guirnalda((26, 112), (132, 84), 22, 5), E.guirnalda((188, 84), (296, 112), 22, 5)
    E.puesto(30, y + 34, 50, '#c04a8a', ['#7fd0a0', '#e86a9a', '#8fd0e8', '#ffd35c']), E.puesto(240, y + 36, 52, '#e07a34', ['#d8453a', '#e8a33c', '#7fae4a'])
    E.farola(100, y + 26), E.farola(221, y + 26)
    fuente(E, 42, y + 74), tablon(E, 262, y + 76)
    for k in ((8, y + 40), (312, y + 44), (90, y + 60), (228, y + 86), (6, y + 96)):
        E.mata(*k)
    for k in ((22, 420), (290, 470), (60, 560), (262, 610), (14, 680), (300, 740), (150, 790)):
        E.mata(*k)
    E.luz(160, y + 44, 170, .42)
    # gato
    x, q = 208, y + 60
    E.sombra(E.eli(x, q + 1, 9, 2.4), .5)
    E.pinta(E.cur([(x - 7, q), (x - 7, q - 8), (x, q - 11), (x + 6, q - 8), (x + 6, q)]), '#4a4460'), E.pinta(E.eli(x + 4, q - 13, 5, 4.4), '#4a4460')
    E.pinta(E.pol([(x, q - 15), (x + 1, q - 21), (x + 4, q - 17)]), '#4a4460'), E.pinta(E.pol([(x + 5, q - 17), (x + 8, q - 21), (x + 9, q - 15)]), '#4a4460')
    E.emite(E.rec(x + 2, q - 14, 1, 2) | E.rec(x + 6, q - 14, 1, 2), '#ffd35c')
    E.pinta(E.lin([(x - 7, q - 2), (x - 11, q - 6), (x - 9, q - 12)], 2.4), '#4a4460')
    E.iluminar()
    return E


def guarda_plaza():
    im = plaza().img()
    a = im.crop((0, 0, im.width, ALTO)); a.save('../img/plaza.png', optimize=True)
    im.crop((0, ALTO, im.width, im.height)).convert('RGB').save('../img/suelo.png', optimize=True)
    return im


def letrero():
    """El cartel con el nombre del pueblo; las letras las pone el juego encima."""
    E = Escena(136, 38)
    for x in (16, 117):
        for k in range(0, 6, 2):
            E.px(x + (k // 2) % 2, k, '#8a93a8', 2, 2)
    E.pinta(E.rec(1, 5, 133, 31), '#5f3620', vol=.7)
    E.pinta(E.rec(4, 8, 127, 25), '#8a5733', vol=.3, tex=.5, borde=False)
    for y, a, b in ((17, 8, 50), (23, 84, 126), (26, 20, 60), (12, 96, 124)):   # vetas
        E.mezcla(E.rec(a, y, b - a, 1), (60, 32, 18), .25)
    for x in (5, 128):
        for y in (9, 30):
            E.px(x, y, '#ffd35c', 2, 2)
    E.img().save('../img/letrero.png', optimize=True)


def pozo(E, x, y):
    E.sombra(E.eli(x, y + 1, 29, 6), .5)
    for k in (x - 18, x + 18):
        E.madera([(k, y - 16), (k, y - 48)], 3.4)
    E.madera([(x - 20, y - 40), (x + 20, y - 40)], 3)
    E.px(x + 22, y - 42, '#4a2b1c', 2, 7), E.px(x + 22, y - 36, '#4a2b1c', 5, 2)
    E.px(x - 1, y - 39, '#d9c08a', 1, 14)
    E.pinta(E.pol([(x - 5, y - 27), (x + 5, y - 27), (x + 4, y - 18), (x - 4, y - 18)]), '#a8703f'), E.px(x - 5, y - 24, '#6d7688', 10, 1)
    E.pinta(E.eli(x, y - 17, 24, 5.6), '#b4b0b6')
    E.pinta(E.eli(x, y - 17, 18.5, 3.6), '#233052', vol=.3)
    m = E.cur([(x - 24, y - 16), (x - 23, y), (x, y + 4), (x + 23, y), (x + 24, y - 16), (x, y - 11)])
    E.pinta(m, '#a39ea6'), E.adoquin(m, '#a8a3ac', 7.5, 4)
    E.tejado(E.pol([(x - 28, y - 44), (x - 14, y - 62), (x + 14, y - 62), (x + 28, y - 44)]), '#a5402f', 4)
    for k in (-26, 25):
        E.mata(x + k, y + 2)


def banco(E, x, y):
    E.sombra(E.eli(x, y + 1, 31, 5), .5)
    f = x + 26
    E.pinta(E.rec(f - 1, y - 44, 3, 44), '#4c4a60'), E.pinta(E.rec(f - 4, y - 3, 9, 4), '#4c4a60')
    E.emite(E.rec(f - 3, y - 55, 7, 9), '#ffc95a'), E.emite(E.rec(f - 1, y - 53, 3, 5), '#fff0b0')
    E.pinta(E.pol([(f - 6, y - 55), (f + .5, y - 62), (f + 7, y - 55)]), '#4c4a60'), E.pinta(E.rec(f - 4, y - 46, 9, 2), '#4c4a60')
    E.luz(f, y - 48, 60, .75)
    for k in (x - 25, x + 13):
        E.pinta(E.rec(k, y - 24, 3, 25), '#5a5870')
    for k in (25, 18):
        E.tablas(E.rec(x - 29, y - k, 48, 5), '#a8703f', 9)
    E.tablas(E.rec(x - 30, y - 11, 50, 5), '#b87a45', 9)
    # perro dormido
    c = '#c98a4e'
    E.pinta(E.eli(x - 7, y - 15, 13, 5.6), c), E.pinta(E.eli(x - 18, y - 14, 6.4, 5), c)
    E.pinta(E.eli(x - 15, y - 14, 3, 4.4), '#8a5733', borde=False), E.pinta(E.eli(x - 23, y - 12, 3, 2.4), '#f0dcc0', borde=False)
    E.px(x - 26, y - 14, '#241a2c', 2, 2), E.px(x - 21, y - 15, '#241a2c', 3, 1)
    E.pinta(E.lin([(x + 4, y - 14), (x + 9, y - 11), (x + 3, y - 10)], 2.4), c)


def barriles(E, x, y):
    E.sombra(E.eli(x, y + 1, 30, 5.6), .5)

    def barril(a, b, w=11, h=25):
        m = E.cur([(a - w + 2, b - h), (a - w - 1, b - h / 2), (a - w + 2, b), (a, b + 2), (a + w - 2, b), (a + w + 1, b - h / 2), (a + w - 2, b - h)])
        E.tablas(m, '#a0683a', 5)
        for k in (h * .78, h * .24):
            E.plano(m & E.rec(a - w - 2, b - k, 2 * w + 4, 2), '#565a72')
        E.pinta(E.eli(a, b - h, w - 2, 3), '#7a4a2c')

    def planta(a, b, cols):
        for dx, dy in ((-6, 0), (0, -3), (6, 0), (-3, -5), (4, -6), (0, 1)):
            E.pinta(E.eli(a + dx, b + dy, 5, 4), '#4f8a4a', borde=False)
        for k, (dx, dy) in enumerate(((-7, -2), (-2, -8), (4, -7), (7, -1), (0, -2), (-4, -4))):
            E.pinta(E.eli(a + dx, b + dy, 2.4, 2.2), cols[k % len(cols)], borde=False), E.px(a + dx, b + dy, '#fff0b0', 1, 1)
    barril(x - 13, y - 5), planta(x - 13, y - 34, ['#f26a8a', '#ffd35c'])
    barril(x + 8, y, 12, 26)
    E.pinta(E.eli(x + 8, y - 27, 8, 2), '#3a6fa0', vol=.3)
    E.pinta(E.pol([(x + 17, y - 11), (x + 32, y - 11), (x + 30, y + 1), (x + 19, y + 1)]), '#b5573a')
    planta(x + 24, y - 14, ['#ffffff', '#f29ab0'])


def adornos():
    """Pozo, banco y barriles: el juego los pone en los huecos que deja la gente."""
    E = Escena(216, 72)
    pozo(E, 36, 65), banco(E, 108, 66), barriles(E, 180, 65)
    E.iluminar((.66, .7, .88))
    im = E.img(); im.save('../img/adornos.png', optimize=True)
    f = Image.new('RGBA', im.size, (52, 60, 104, 255)); f.alpha_composite(im); f.resize((1296, 432), 0).save('/tmp/adornos.png')


if __name__ == '__main__':
    im = guarda_plaza(); letrero(), adornos()
    f = Image.new('RGBA', im.size, (14, 24, 48, 255)); f.alpha_composite(im); f.resize((960, im.height * 3), 0).save('/tmp/plaza.png')

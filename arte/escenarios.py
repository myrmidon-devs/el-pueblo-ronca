"""Fondos de las cartas, en la misma rejilla que los personajes. Con w=113 y ox=27 salen apaisados."""
import numpy as np
from scipy import ndimage as nd
from chibi import *
from escena import texto as _t


class Fondo(Cel):
    def __init__(s, w=GW, semilla=1):
        super().__init__(w, GH, (w - GW) // 2)
        s.r = np.random.default_rng(semilla)
        s.S = 1

    def todo(s, y0=0, y1=GH):
        m = np.zeros((s.h, s.w), bool)
        m[y0:y1] = 1
        return m

    def motas(s, m, c, n, w=(1, 4), h=(1, 2), a=1.0):
        """Salpica bloques de color, como la textura de la referencia."""
        ys, xs = np.nonzero(m)
        if not len(ys):
            return
        for _ in range(int(n * s.w / GW)):
            i = s.r.integers(len(ys))
            q = np.zeros_like(m)
            q[ys[i]:ys[i] + s.r.integers(*h, endpoint=True), xs[i]:xs[i] + s.r.integers(*w, endpoint=True)] = 1
            s.pon(q & m, c, a)

    def bandas(s, y0, y1, cs):
        b = np.linspace(y0, y1, len(cs) + 1).round().astype(int)
        for i, c in enumerate(cs):
            s.pon(s.todo(b[i], b[i + 1]), c)

    def nube(s, x, y, c='#fff3de', d='#c8d4e0', e=1):
        s.pon(s.rec(x, y, 11 * e, 2) | s.rec(x + 2 * e, y - 2, 6 * e, 2) | s.rec(x + 4 * e, y - 3, 3 * e, 1), c), s.pon(s.rec(x + 1, y + 2, 11 * e, 1), d)

    def monte(s, pts, c, n=14):
        m = s.pol(pts)
        s.pon(m, c), s.motas(m, osc(c, .86), n), s.motas(m, cla(c, .12), n)
        return m

    def copa(s, x, y, R, c, n=22):
        """Copa de árbol en tres tonos."""
        m = np.zeros((s.h, s.w), bool)
        for _ in range(9):
            a, d = s.r.uniform(0, 6.3), s.r.uniform(.2, .75) * R
            m |= s.eli(x + np.cos(a) * d * 1.15, y + np.sin(a) * d * .8, R * .5, R * .42)
        m |= s.eli(x, y, R * .9, R * .7)
        s.pon(m, osc(c, .72))
        for k, t in ((.8, c), (.5, cla(c, .22))):
            q = s.eli(x - R * .12, y - R * (1 - k) * .5, R * k * 1.05, R * k * .72) & m
            s.pon(q, t), s.motas(q, osc(c, .84) if t == c else c, n // 2)
        s.motas(m, osc(c, .6), n // 3)
        return m

    def arbol(s, x, y, R, c, tr='#6b4028'):
        m = s.pol([(x - R * .16, y - R), (x + R * .16, y - R), (x + R * .26, y), (x - R * .26, y)])
        s.pon(m, tr), s.pon(m & s.rec(x, 0, 20, 80), osc(tr, .78)), s.copa(x, y - R * 1.5, R, c)

    def pino(s, x, y, e, c):
        for k in range(4):
            w, t = (8 - k * 1.7) * e, y - k * 6 * e
            m = s.pol([(x - w, t), (x, t - 10 * e), (x + w, t)])
            s.pon(m, c), s.pon(m & s.pol([(x, t - 10 * e), (x + w, t), (x + w * .2, t)]), osc(c, .8)), s.motas(m, cla(c, .1), 3)

    def suelo(s, y, cs, n=40):
        s.pon(s.todo(y), cs[0])
        for c in cs[1:]:
            s.motas(s.todo(y), c, n)

    def tablas(s, y, c='#7a4a34', paso=4, vert=False, y1=GH):
        m = s.todo(y, y1)
        s.pon(m, c), s.motas(m, osc(c, .88), 26, (3, 9), (1, 1)), s.motas(m, cla(c, .08), 20, (3, 9), (1, 1))
        q = np.zeros_like(m)
        if vert:
            q[:, (s.ox % paso)::paso] = 1
        else:
            q[y::paso] = 1
        s.pon(q & m, osc(c, .62))

    def piedra(s, m, c, t=5):
        s.pon(m, osc(c, .6))
        for j, y in enumerate(range(0, s.h, t - 1)):
            for x in range(-t, s.w, t + 1):
                k = s.r.uniform(-.1, .1)
                q = np.zeros_like(m)
                q[y:y + t - 2, max(0, x + (j % 2) * 3):max(0, x + (j % 2) * 3 + t)] = 1
                s.pon(q & m, tuple(int(np.clip(v * (1 + k), 0, 255)) for v in hx(c)))

    def casa(s, x, y, w, h, muro='#fbf0da', tejado='#c8502e', puerta=True):
        m = s.rec(x, y - h, w, h)
        s.pon(m, muro), s.pon(s.rec(x + w * .72, y - h, w * .28, h), osc(muro, .86)), s.motas(m, osc(muro, .93), 6)
        t = s.pol([(x - 2, y - h), (x + 2, y - h - w * .32), (x + w - 2, y - h - w * .32), (x + w + 2, y - h)])
        s.pon(t, tejado), s.motas(t, osc(tejado, .8), 10), s.motas(t, cla(tejado, .18), 6), s.pon(s.rec(x - 2, y - h, w + 4, 1), osc(tejado, .6))
        if puerta:
            s.pon(s.rec(x + w * .42, y - 7, 4, 7), '#7a4a2c'), s.px(x + w * .42 + 2, y - 4, '#f0b83c')
        for k in ((.12, .74) if w > 14 else (.12,)):
            s.pon(s.rec(x + w * k, y - h + 3, 3, 4), '#5a7a94'), s.pon(s.rec(x + w * k, y - h + 7, 3, 1), '#e0463c')

    def farol(s, x, y, r=9):
        for k, a in ((r, .16), (r * .6, .22)):
            s.pon(s.eli(x, y, k, k), '#ffd06a', a)
        s.pon(s.rec(x - 1, y - 2, 3, 4), '#ffe08a'), s.pon(s.rec(x - 1, y - 3, 3, 1), '#5a3a28')

    def trigo(s, x, y):
        for a, b in ((0, 0), (-1, 1), (1, 1), (-1, 3), (1, 3), (0, 2)):
            s.px(x + a, y + b, '#ffe07a')
        s.pon(s.rec(x, y + 4, 1, 9), '#d8982e')


def sombra(E, c='#2a1c30'):
    m = E.eli(33, 67, 17, 3.4)
    E.pon(m, c, .55)


def pueblo_cielo(E, montes='#8aa864'):
    E.pon(E.todo(30), osc(montes, .9)), E.bandas(0, 34, ['#5aa8dc', '#6cb4e0', '#84c4e4', '#a4d4e4']), E.nube(5, 9), E.nube(40, 7), E.nube(-20, 12), E.nube(70, 10)
    E.monte([(-40, 34), (-20, 24), (4, 28), (22, 22), (46, 29), (66, 21), (100, 30), (100, 44), (-40, 44)], montes)


def campo(E):
    pueblo_cielo(E)
    E.casa(-1, 31, 14, 7), E.copa(53, 31, 5, '#c8602c')
    E.suelo(34, ['#d8a040', '#c88c34', '#e4b450'], 20)
    E.pon(E.todo(38), '#e8ac38'), E.motas(E.todo(38), '#ffd05a', 90, (1, 2), (1, 3)), E.motas(E.todo(40), '#c07c28', 80, (1, 2), (1, 3))
    for x in range(-27, 88, 5):
        E.trigo(x + E.r.integers(0, 3), 50 + E.r.integers(0, 6))
    E.suelo(63, ['#d8a040', '#c08430', '#ecc058'], 26)


def patio(E):                                                 # botijo: calle encalada al sol
    pueblo_cielo(E)
    E.casa(-26, 52, 24, 24, tejado='#b8482c'), E.casa(36, 52, 26, 27), E.casa(66, 52, 24, 22, tejado='#b8482c'), E.casa(-3, 48, 20, 18, tejado='#d0602e')
    for x in (38, 44, 54, -20, 72, 80):
        E.pon(E.rec(x, 48, 4, 4), '#c06a34'), E.pon(E.rec(x - 1, 45, 6, 3), '#4f8a3c'), E.motas(E.rec(x - 1, 44, 6, 3), '#e8406a', 5, (1, 1), (1, 1))
    E.suelo(52, ['#dcc49a', '#c8ac80', '#ecd8b0'], 36), E.motas(E.todo(54), '#a88a64', 12, (2, 4), (1, 1))


def pajar(E):                                                 # siesta: almiar y sombra de árbol
    pueblo_cielo(E, '#9ab85c')
    E.suelo(36, ['#8cac4c', '#7a9a40', '#a4c060'], 44)
    E.arbol(6, 56, 15, '#5a8a3c')
    m = E.pol([(38, 56), (39, 42), (44, 34), (52, 33), (58, 40), (61, 56)])
    E.pon(m, '#e4b044'), E.motas(m, '#c88c30', 26, (1, 3), (1, 1)), E.motas(m, '#ffd86a', 20, (1, 3), (1, 1))
    E.arbol(76, 56, 12, '#6a9a44'), E.motas(E.todo(56), '#fff3d6', 8, (1, 1), (1, 1)), E.motas(E.todo(56), '#5f8034', 30)


def granja(E):                                                # tractor
    pueblo_cielo(E)
    m = E.pol([(-6, 50), (-6, 28), (0, 20), (12, 15), (22, 21), (24, 28), (24, 50)])
    E.pon(m, '#b03c30'), E.pon(E.pol([(-8, 29), (0, 19), (11, 13), (23, 19), (27, 29), (23, 27), (20, 22), (11, 17), (1, 22), (-5, 29)]), '#6a2a28'), E.pon(E.rec(5, 34, 11, 16), '#7a2c26'), E.pon(E.lin([(5, 34), (16, 50)], 1) | E.lin([(16, 34), (5, 50)], 1), '#f0dcc0')
    E.suelo(48, ['#a8733c', '#946030', '#bc8850'], 44)
    for y in (53, 58, 63):
        E.pon(E.todo(y, y + 1), '#7c4c28')
    E.pon(E.rec(42, 36, 14, 8), '#3f8a4a'), E.pon(E.rec(50, 27, 1, 9) | E.rec(57, 27, 1, 9) | E.rec(49, 26, 10, 1), '#2c4a34'), E.pon(E.rec(43, 30, 1, 6), '#4a4a54')
    for x, y, q in ((45, 46, 3.4), (55, 43, 6)):
        E.pon(E.eli(x, y, q, q), '#2c2838'), E.pon(E.eli(x, y, q * .45, q * .45), '#e8b83c')
    E.copa(82, 40, 9, '#6a9a44'), E.copa(-22, 40, 8, '#6a9a44')


def corral(E):                                                # gallina
    pueblo_cielo(E)
    E.pon(E.rec(36, 28, 21, 22), '#a8683a'), E.pon(E.pol([(33, 29), (46, 17), (60, 29)]), '#7a3a2c')
    for x in range(36, 57, 3):
        E.pon(E.rec(x, 28, 1, 22), '#8a5230')
    E.pon(E.rec(43, 38, 8, 12), '#3a2424'), E.pon(E.rec(44, 24, 5, 4), '#3a2424')
    E.suelo(48, ['#9ab058', '#84984a', '#b0c46c'], 40)
    for x in range(-27, 34, 6):
        E.pon(E.rec(x, 38, 2, 14), '#c89058')
    E.pon(E.rec(-27, 41, 61, 2) | E.rec(-27, 47, 61, 2), '#b47a44')
    for x, y in ((3, 58), (54, 60), (-18, 60), (74, 58)):
        E.pon(E.rec(x, y, 5, 3) | E.rec(x - 1, y - 2, 2, 3), '#fdf6ea'), E.px(x - 1, y - 3, '#e0402e'), E.px(x - 2, y - 1, '#f4a830'), E.pon(E.rec(x + 1, y + 3, 1, 2) | E.rec(x + 3, y + 3, 1, 2), '#e09030')
    E.motas(E.todo(54), '#f0d070', 14, (1, 1), (1, 1))


def bar(E):                                                   # cuñado
    E.pon(E.todo(0, 50), '#e4c48c'), E.motas(E.todo(0, 50), '#d8b478', 40), E.pon(E.todo(30, 50), '#4a9a94')
    for x in range(-27, 88, 4):
        E.pon(E.rec(x, 30, 1, 20), '#3a807c')
    E.pon(E.todo(30, 31) | E.todo(38, 39), '#d8ecd8')
    for x in (-24, 2, 40, 66):
        E.pon(E.rec(x, 8, 16, 1) | E.rec(x, 18, 16, 1), '#7a4a2c')
        for i, c in enumerate(('#3f8a4a', '#c8502e', '#e8b83c', '#5a7ab0', '#8a4a8a')):
            for y in (8, 18):
                E.pon(E.rec(x + 1 + i * 3, y - 5, 2, 5) | E.rec(x + 1.5 + i * 3, y - 7, 1, 2), c)
    E.pon(E.todo(44, 47), '#a8683a'), E.pon(E.todo(47, 58), '#7a4a2c')
    for x in range(-27, 88, 7):
        E.pon(E.rec(x, 47, 1, 11), '#5e3520')
    for x in (4, 50, -14, 74):
        E.pon(E.rec(x, 39, 4, 5), '#f4c03c'), E.pon(E.rec(x, 38, 4, 1), '#fff8e4')
    m = E.pol([(47, 26), (56, 27), (57, 37), (52, 40), (49, 36)])
    E.suelo(58, ['#c8b496', '#b49e80', '#d8c8aa'], 24)
    for x in range(-27, 88, 8):
        for y in range(58, 72, 4):
            if (x // 8 + y // 4) % 2:
                E.pon(E.rec(x, y, 8, 4), '#a85a44', .55)


def cocina(E):                                                # migas
    E.pon(E.todo(0, 54), '#e8d4ac'), E.motas(E.todo(0, 54), '#dcc498', 40)
    E.piedra(E.rec(33, 8, 26, 46), '#b0a094'), E.pon(E.rec(32, 18, 29, 3), '#6b4028'), E.pon(E.rec(38, 28, 16, 26), '#2a1a22')
    for k, c in ((1, '#e8602c'), (.66, '#ffa83c'), (.34, '#ffe58a')):
        E.pon(E.pol([(46 - 7 * k, 54), (46 - 6 * k, 54 - 9 * k), (46 - 2 * k, 54 - 12 * k), (46, 54 - 20 * k), (46 + 4 * k, 54 - 11 * k), (46 + 7 * k, 54)]), c)
    E.pon(E.rec(-27, 12, 50, 1), '#6b4028')
    for x, c in ((-22, '#c06a34'), (-12, '#4a5a64'), (0, '#c06a34'), (9, '#4a5a64'), (17, '#c06a34'), (66, '#4a5a64'), (76, '#c06a34')):
        E.pon(E.rec(x + 1, 13, 1, 4), '#4a3a34'), E.pon(E.eli(x + 1.5, 20, 3, 3.4), c), E.pon(E.rec(x, 18, 1, 2), cla(c, .4))
    for x in (5, 21):
        for k in range(4):
            E.pon(E.eli(x + (k % 2), 28 + k * 3, 1.8, 1.8), '#f0e4d8' if x == 5 else '#c83a2c')
    E.pon(E.rec(-27, 44, 46, 3), '#a8683a'), E.tablas(54, '#a86a44', 4)


def monte(E):                                                 # sin cobertura: en lo alto y con nubarrones
    E.bandas(0, 50, ['#5a6a8c', '#6e80a0', '#8898b0', '#a8b4c0', '#c4ccc8'])
    for x, y in ((2, 9), (26, 6), (44, 11), (-22, 8), (68, 9)):
        E.nube(x, y, '#8c98b0', '#5c6884', 1.3)
    E.monte([(-40, 50), (-20, 34), (-4, 42), (14, 30), (32, 42), (54, 28), (76, 40), (100, 32), (100, 60), (-40, 60)], '#7a8a94')
    E.monte([(-40, 56), (0, 46), (30, 52), (60, 44), (100, 52), (100, 72), (-40, 72)], '#6f8a50', 26)
    E.pon(E.lin([(50, 47), (53, 20)], 1) | E.lin([(57, 47), (54, 20)], 1), '#c8ccd4')
    for y in (26, 32, 38, 44):
        E.pon(E.rec(52 - (y - 20) * .1, y, 3 + (y - 20) * .2, 1), '#c8ccd4')
    E.pon(E.rec(52.6, 17, 2, 3), '#e0402e'), E.suelo(60, ['#8a9a58', '#748448', '#a0b06c'], 30)
    for x, y in ((4, 62), (54, 63), (-16, 62), (76, 62)):
        E.pon(E.eli(x, y, 4, 2.6), '#8c8c98'), E.pon(E.eli(x - 1, y - 1, 2, 1), '#b0b0bc')


def tienda(E):                                                # mística
    E.pon(E.todo(), '#5a2a64')
    for x in range(-27, 90, 7):
        E.pon(E.rec(x, 0, 3, 58), '#6e3678'), E.pon(E.rec(x + 5, 0, 1, 58), '#45204e')
    for x0 in range(-27, 88, 20):
        E.pon(E.pol([(x0, 0), (x0 + 20, 0), (x0 + 20, 4), (x0 + 10, 9), (x0, 4)]), '#c8405a'), E.pon(E.lin([(x0, 4.4), (x0 + 10, 9.4), (x0 + 20, 4.4)], 1), '#f0b83c')
    for x, y in ((6, 18), (52, 17), (-16, 20), (74, 19)):
        E.farol(x, y)
    E.motas(E.todo(10, 50), '#ffe07a', 9, (1, 1), (1, 1))
    E.tablas(56, '#5a3444', 4), E.pon(E.eli(32, 66, 27, 5.6), '#a83a5c'), E.pon(E.eli(32, 66, 23, 4.2), '#c85a74')
    for x in (2, 56, -18, 78):
        E.pon(E.rec(x, 50, 3, 9), '#f4ead6'), E.pon(E.rec(x + 1, 47, 1, 3), '#ffb03c'), E.pon(E.eli(x + 1.4, 47, 5, 5), '#ffd06a', .18)


def nubes(E):                                                 # celestino
    E.bandas(0, 60, ['#f08cae', '#f49cb8', '#f8aec2', '#fcc4cc', '#ffd8d4'])
    for x, y, e in ((3, 12, 1), (44, 9, 1), (50, 24, .8), (-20, 18, 1.2), (72, 14, 1.1)):
        E.nube(x, y, '#fff4f0', '#f8c4cc', e)
    for x, y, e in ((8, 24, 1), (52, 33, 1), (14, 6, .7), (-14, 32, 1.2), (74, 30, 1.2)):
        E.pon(E.eli(x - 1.6 * e, y, 1.9 * e, 1.8 * e) | E.eli(x + 1.6 * e, y, 1.9 * e, 1.8 * e) | E.pol([(x - 3.4 * e, y + .5), (x + 3.4 * e, y + .5), (x, y + 4 * e)]), '#e8506e')
    for c, y in (('#fbd0d4', 54), ('#fff0ec', 58)):
        m = E.todo(y + 3)
        for x in range(-30, 92, 11):
            m |= E.eli(x + E.r.integers(-2, 3), y + 3, 8, 5)
        E.pon(m, c)
    E.motas(E.todo(62), '#f8d4d4', 16, (3, 7), (1, 1))


def disco(E):                                                 # segurata
    E.piedra(E.todo(0, 60), '#565078')
    E.pon(E.rec(18, 8, 30, 52), '#3a1c34'), E.pon(E.rec(20, 10, 26, 50), '#a83050'), E.pon(E.rec(32, 10, 1, 50), '#6e1c38')
    for y in range(15, 58, 7):
        for x in (24, 28, 36, 40):
            E.px(x, y, '#e86a84')
    for x, t in ((0, 'NO'), (-1, 'PASAS')):
        pass
    for x in (2, -22, 66):                                    # rótulo de neón
        E.pon(E.rec(x, 9, 14, 9), '#1c1630'), E.pon(E.rec(x + 1, 10, 12, 7), '#33204c'), _t(E, x + 2, 11, 'BAR', '#ff8fd0')
    for x in (52, -8, 82):
        E.farol(x, 16, 10)
    for x in (2, 13, 54, -14, 70):
        E.pon(E.rec(x, 44, 2, 18), '#e0a83c'), E.pon(E.rec(x - 1, 42, 4, 3), '#ffd35c')
    E.pon(E.lin([(3, 47), (8, 52), (13, 47)], 2) | E.lin([(-13, 47), (-5, 52), (2, 47)], 2) | E.lin([(55, 47), (62, 52), (70, 47)], 2), '#d8344a')
    E.suelo(60, ['#4a4462', '#3c3652', '#5a5474'], 26), E.pon(E.pol([(20, 60), (46, 60), (54, 72), (12, 72)]), '#b82e4a'), E.motas(E.pol([(20, 60), (46, 60), (54, 72), (12, 72)]), '#a02440', 12)


def salon(E):                                                 # yayo
    E.pon(E.todo(0, 54), '#8a5a3e')
    for x in range(-27, 88, 5):
        E.pon(E.rec(x, 0, 1, 54), '#744a34')
    E.pon(E.eli(9, 13, 6.4, 6.4), '#5a3222'), E.pon(E.eli(9, 13, 5, 5), '#fff3d6'), E.pon(E.rec(9, 9, 1, 5) | E.rec(9, 13, 3, 1), '#33202c')
    E.piedra(E.rec(38, 16, 24, 40), '#a89ca0'), E.pon(E.rec(36, 14, 28, 3), '#5e3422'), E.pon(E.rec(43, 34, 15, 22), '#24161e')
    for k, c in ((1, '#e8602c'), (.66, '#ffa83c'), (.34, '#ffe58a')):
        E.pon(E.pol([(50.5 - 6 * k, 56), (50.5 - 5 * k, 56 - 8 * k), (50.5 - 2 * k, 56 - 11 * k), (50.5, 56 - 18 * k), (50.5 + 3 * k, 56 - 10 * k), (50.5 + 6 * k, 56)]), c)
    E.pon(E.rec(42, 9, 4, 5), '#d8903a'), E.pon(E.rec(52, 8, 6, 6), '#e8d8b0'), E.pon(E.rec(53, 9, 4, 4), '#7a9ab0')
    m = E.pol([(0, 58), (-1, 38), (3, 32), (14, 32), (18, 38), (19, 58)])
    E.pon(m, '#3f7a64'), E.pon(E.pol([(11, 34), (15, 34), (17, 40), (17, 58), (13, 58)]), '#2f6050'), E.motas(m, '#4c8a72', 14)
    E.pon(E.rec(-22, 18, 14, 11), '#c8903c'), E.pon(E.rec(-20, 20, 10, 7), '#7ab0c0'), E.pon(E.rec(68, 24, 14, 32), '#6b3f28')
    for y in (30, 38, 46):
        for i, c in enumerate(('#c8402e', '#e8b83c', '#3f8a94', '#e8dcc0', '#7a5a9a')):
            E.pon(E.rec(69 + i * 2.4, y - 5, 2, 6), c)
    E.tablas(54, '#7a4a34', 4), E.pon(E.eli(32, 66, 26, 5.4), '#a83e38'), E.pon(E.eli(32, 66, 22, 4), '#c85a4a')


def alcoba(E):                                                # insomne
    E.pon(E.todo(0, 56), '#3c5088')
    for y in range(3, 56, 6):
        for x in range(-27, 88, 8):
            E.px(x + (y // 6 % 2) * 4, y, '#5268a4')
    E.pon(E.rec(38, 6, 20, 24), '#a8683a'), E.pon(E.rec(40, 8, 16, 20), '#141e44'), E.pon(E.eli(50, 15, 4, 4), '#fff0b8'), E.pon(E.eli(51.4, 14, 3, 3), '#141e44')
    for x, y in ((42, 11), (44, 22), (53, 24), (42, 17)):
        E.px(x, y, '#fff3d6')
    E.pon(E.rec(47, 8, 1, 20) | E.rec(40, 17, 16, 1), '#a8683a')
    E.pon(E.rec(1, 9, 16, 9), '#1c1630'), E.pon(E.rec(3, 11, 3, 1) | E.rec(3, 13, 3, 1) | E.rec(3, 15, 3, 1) | E.rec(5, 11, 1, 5) | E.rec(7, 12, 1, 1) | E.rec(7, 14, 1, 1) | (E.rec(9, 11, 3, 5) & ~E.rec(10, 12, 1, 3)) | (E.rec(13, 11, 3, 5) & ~E.rec(14, 12, 1, 3)), '#ff5a48')
    E.pon(E.rec(-14, 38, 30, 18), '#7a4a2c'), E.pon(E.pol([(-12, 44), (15, 43), (17, 56), (-12, 58)]), '#d8cce0'), E.pon(E.rec(5, 40, 9, 5), '#f4ecf4')
    E.pon(E.rec(66, 34, 12, 22), '#8a5733'), E.farol(72, 30)
    E.tablas(56, '#5a4468', 4), E.pon(E.eli(32, 66, 22, 4.6), '#7a5a9a', .8)
    for x, y in ((3, 62), (55, 63)):
        E.pon(E.rec(x, y, 4, 2), '#f4ecf4')


def ayto(E):                                                  # alcalde
    pueblo_cielo(E)
    E.casa(-24, 50, 20, 20), E.casa(64, 50, 22, 21, tejado='#b8482c')
    E.pon(E.rec(2, 22, 56, 30), '#f0dcb0'), E.motas(E.rec(2, 22, 56, 30), '#e4cc9c', 26), E.pon(E.pol([(-1, 23), (5, 14), (55, 14), (61, 23)]), '#b8482c'), E.motas(E.pol([(0, 22), (6, 15), (54, 15), (60, 22)]), '#a03c28', 14)
    E.pon(E.rec(24, 2, 13, 13), '#f0dcb0'), E.pon(E.pol([(22, 3), (30.5, -5), (39, 3)]), '#b8482c')
    for x in (6, 15, 42, 51):
        E.pon(E.rec(x, 28, 5, 8), '#5a7a94'), E.pon(E.rec(x - 1, 36, 7, 1), '#8a5733'), E.motas(E.rec(x - 1, 34, 7, 2), '#e0463c', 6, (1, 1), (1, 1)), E.pon(E.rec(x, 41, 5, 11), '#8a5a38')
    for i, x in enumerate(range(-27, 88, 4)):
        u = ((x + 27) % 30) / 30
        y = 9 + 12 * u * (1 - u)
        E.pon(E.pol([(x, y), (x + 3, y), (x + 1.5, y + 4)]), ['#e8502e', '#ffc93c', '#3f9a94'][i % 3])
    E.piedra(E.todo(52), '#b8aca0', 6)


def bosque(E, c='#26566a', cl=('#16264c', '#1e345c', '#2c4a70', '#3c6484'), luna=(14, 14, 8)):
    E.pon(E.todo(), osc(c, .6)), E.bandas(0, 50, list(cl))
    x, y, q = luna
    E.pon(E.eli(x, y, q * 1.5, q * 1.5), '#f8e6a8', .14), E.pon(E.eli(x, y, q, q), '#f6e6b0'), E.pon(E.eli(x + q * .3, y + q * .3, q * .25, q * .25) | E.eli(x - q * .4, y - q * .2, q * .18, q * .18), '#d8c088')
    E.motas(E.todo(0, 26), '#fff3d6', 6, (1, 1), (1, 1))
    for i, x in enumerate(range(-30, 92, 9)):
        E.pino(x + E.r.integers(-2, 3), 54, E.r.uniform(.8, 1.1), osc(c, .72))
    for x in (-20, 0, 58, 80):
        E.pino(x, 60, 1.35, c)


def claro(E):                                                 # chucho hambriento apaisado y tragón
    bosque(E), E.suelo(56, ['#4a6a54', '#3c5a48', '#5c7c60'], 44)
    for x, y in ((6, 62), (53, 61), (-16, 62), (76, 63)):
        E.pon(E.rec(x, y, 5, 1) | E.rec(x - 1, y - 1, 2, 3) | E.rec(x + 4, y - 1, 2, 3), '#e8dcc8')


def pantano(E):                                               # baboso
    bosque(E, '#3c6a4a', ('#1c2c3c', '#28404a', '#3a5a58', '#5a7c64'), (46, 13, 7)), E.suelo(54, ['#4a6a48', '#3c583c', '#5e8058'], 40)
    for x, y, w in ((4, 60, 13), (54, 64, 10), (-16, 63, 14), (76, 61, 13)):
        E.pon(E.eli(x, y, w, 2.6), '#3a7a84'), E.pon(E.eli(x - 2, y - .6, w * .5, 1), '#6ab0ac')
    for x in (12, 50, -8, 68, 84):
        E.pon(E.rec(x, 46, 1, 14), '#6a8a44'), E.pon(E.rec(x, 43, 2, 5), '#8a5a34')


def huesos(E):                                                # sin cenar
    bosque(E, '#4a4a78', ('#1e1a40', '#2e2858', '#463c70', '#6a5484'), (13, 13, 8)), E.suelo(54, ['#6a5a78', '#584a66', '#7c6c8c'], 40)
    for x, y in ((50, 53), (7, 56), (-14, 55), (74, 54)):
        E.pon(E.oct(x - 4, y - 8, 9, 10), '#8c8ca0'), E.pon(E.oct(x - 4, y - 8, 3, 10), '#a4a4b8'), E.pon(E.rec(x - 1, y - 6, 3, 1) | E.rec(x, y - 7, 1, 5), '#5c5c74')
    for x, y in ((4, 66), (54, 65), (-20, 66), (80, 65)):
        E.pon(E.rec(x, y, 6, 1) | E.rec(x - 1, y - 1, 2, 1) | E.rec(x - 1, y + 1, 2, 1) | E.rec(x + 5, y - 1, 2, 1) | E.rec(x + 5, y + 1, 2, 1), '#f0e4d0')


def camerino(E):                                              # rubio
    E.pon(E.todo(0, 56), '#a8508e')
    for x in range(-27, 88, 6):
        E.pon(E.rec(x, 0, 2, 56), '#b8609c')
    E.pon(E.oct(8, 5, 46, 46, 5), '#7a4a2c'), E.pon(E.oct(10, 7, 42, 42, 4), '#8ed0dc'), E.pon(E.pol([(14, 40), (34, 8), (40, 8), (20, 46)]), '#b0e4ea')
    for t in range(7):
        for p in ((8 + t * 7, 5), (8 + t * 7, 49), (8, 6 + t * 7), (52, 6 + t * 7)):
            E.pon(E.rec(p[0], p[1], 2, 2), '#ffe89a')
    for x in (-18, 70):
        E.pon(E.rec(x, 40, 14, 2), '#f0d8e4')
        for i, c in enumerate(('#48b8c4', '#e8b83c', '#e8488a')):
            E.pon(E.rec(x + 1 + i * 4, 33, 3, 7), c), E.pon(E.rec(x + 2 + i * 4, 31, 1, 2), '#fff3d6')
    E.tablas(56, '#8a4a78', 4), E.pon(E.eli(32, 66, 24, 4.8), '#f0a8c4')


def hall(E):                                                  # cotilla apaisada
    E.pon(E.todo(0, 48), '#7a9870')
    for x in range(-27, 88, 5):
        E.pon(E.rec(x, 0, 2, 48), '#6a8862')
    E.pon(E.todo(48, 58), '#7a4a34'), E.pon(E.todo(48, 49) | E.todo(57, 58), '#5a3226')
    E.pon(E.rec(40, 4, 22, 54), '#5a3226'), E.pon(E.rec(42, 7, 18, 51), '#8a5236')
    for x in (47, 53):
        E.pon(E.rec(x, 7, 1, 51), '#6e3f2a')
    E.pon(E.eli(57, 36, 2, 2), '#ffd35c')
    for x in (4, -18, 72):
        E.pon(E.rec(x, 9, 13, 14), '#8a5530'), E.pon(E.rec(x + 2, 11, 9, 10), '#f0d0a0'), E.pon(E.pol([(x + 2, 21), (x + 5, 15), (x + 8, 17), (x + 11, 21)]), '#8a5a6a')
    E.tablas(58, '#6e4030', 4), E.pon(E.eli(32, 66, 24, 5), '#a84e50'), E.pon(E.eli(32, 66, 21, 3.8), '#c07060')


def otono(E):                                                 # escopetas apaisado
    E.bandas(0, 40, ['#6cb0dc', '#84c0e0', '#a0d0e0']), E.monte([(-40, 44), (-10, 34), (30, 38), (60, 32), (100, 38), (100, 50), (-40, 50)], '#7a9a5c')
    E.suelo(44, ['#d8a040', '#c08430', '#ecc058'], 46)
    for x, R, c in ((-18, 13, '#e07a28'), (2, 12, '#c8542a'), (58, 13, '#d8642a'), (80, 12, '#e8902e')):
        E.arbol(x, 50, R, c)
    E.motas(E.todo(48), '#c8502a', 22, (2, 3), (1, 1)), E.motas(E.todo(48), '#8a5a28', 24)


def cueva(E):                                                 # chucho hambriento apaisado
    bosque(E), E.piedra(E.pol([(50, 60), (50, 30), (58, 14), (76, 10), (100, 16), (100, 60)]), '#6a5a68', 6), E.pon(E.pol([(58, 60), (58, 38), (66, 28), (80, 28), (86, 40), (86, 60)]), '#24141e')
    for k, c in ((1, '#e8602c'), (.6, '#ffc03c')):
        E.pon(E.pol([(72 - 6 * k, 58), (72, 58 - 16 * k), (72 + 6 * k, 58)]), c)
    E.suelo(56, ['#6a5a72', '#584a60', '#7c6c84'], 44)


DE = {'cazurro': campo, 'cotilla': hall, 'escopetas': otono, 'lobo': cueva, 'mistica': tienda, 'celestino': nubes, 'segurata': disco, 'yayo': salon, 'insomne': alcoba, 'alcalde': ayto,
      'cazurro-1': patio, 'cazurro-2': pajar, 'cazurro-3': granja, 'cazurro-4': corral, 'cazurro-5': bar, 'cazurro-6': cocina, 'cazurro-7': monte, 'lobo-1': claro, 'lobo-2': pantano, 'lobo-3': huesos, 'albino': camerino}


def fondo(r, ancho=GW):
    E = Fondo(ancho, sum(map(ord, r)))
    DE[r](E), sombra(E)
    return E.img()

"""Cartas de los papeles: personaje a doble resolución sobre su propio escenario."""
import numpy as np
from PIL import Image
from pixel import rampa
from escena import Escena, texto, ancho, plaza
import reparto

CW, CH = 132, 165
Q = 1.5                                                       # resolución del escenario; la figura ya viene a ese tamaño


def figura(r):
    return reparto.TODOS[r]()


# ---------- escenarios
def suelo(E, c, y=138):
    E.adoquin(E.rec(0, y, CW, 40), c, 10)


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


class Ancha(Escena):
    """Mismo escenario con 64 píxeles más por cada lado."""
    ox = 64

    def __init__(s):
        super().__init__(CW + 128, CH, Q)

    def pol(s, p):
        X = [x for x, _ in p]
        k = 80 if min(X) <= 0 and max(X) >= CW else 0          # solo se estira lo que cruza de lado a lado
        return super().pol([(x - k if x <= 0 else x + k if x >= CW else x, y) for x, y in p])

    def rec(s, x, y, w, h):
        if x <= 0 and x + w >= CW:
            x, w = -80, CW + 160
        return super().rec(x, y, w, h)


def fondo(r, ancha=False):
    E = Ancha() if ancha else Escena(CW, CH, Q)
    f = E.rec(0, 0, CW, CH)
    nd = None
    if r == 'lobo':
        cielo(E, '#1b2a52', '#3f6a8a'), luna(E, 66, 52, 44, False)
        for i, (x, e) in enumerate(((8, 1.5), (30, 1.1), (104, 1.15), (126, 1.6), (-30, 1.2), (162, 1.3))):
            for k in range(4):
                w = (26 - k * 5) * e
                E.pinta(E.pol([(x - w, 148 - k * 22 * e), (x, 148 - k * 22 * e - 34 * e), (x + w, 148 - k * 22 * e)]), '#25566a', tex=.7)
        E.pinta(E.rec(0, 138, CW, 40), '#3a6a5a', tex=1.2)
        for x in range(-51, 185, 11):
            E.mata(x, 142 + x % 5, '#4f8a6a', 5)
    if r == 'albino':
        cielo(E, '#8a3a7a', '#e07a9a')
        E.pinta(E.eli(66, 62, 52, 56), '#ffc93c'), E.pinta(E.eli(66, 62, 47, 51), '#8fd0dc', vol=.6)
        for a in ((40, 90, 76, 20), (58, 100, 96, 30)):
            E.mezcla(E.lin([a[:2], a[2:]], 7), (255, 255, 255), .35)
        for k in range(16):
            an = k * np.pi / 8
            E.emite(E.eli(66 + 50 * np.cos(an), 62 + 54 * np.sin(an), 2.7, 2.7), '#fff3c0')
        E.tablas(E.rec(0, 138, CW, 40), '#a85a7a', 12)
    if r == 'cazurro':
        cielo(E, '#6fc0dc', '#f6d890'), E.pinta(E.eli(104, 32, 15, 15), '#ffe58a')
        E.pinta(E.cur([(-20, 110), (30, 92), (80, 104), (150, 88), (150, 180), (-20, 180)]), '#b8b050', tex=.6)
        E.casa(8, 112, 26, 18, '#c0553a', puerta=False, alero=3)
        E.pinta(E.rec(0, 124, CW, 50), '#e0a840', tex=1.4)
        r_ = np.random.default_rng(1)
        for x in range(-52, 186, 5):
            y = 122 + r_.integers(0, 16)
            E.pinta(E.lin([(x, y + 26), (x + 1, y)], 1.2), '#d89a30', borde=False), E.pinta(E.eli(x + 1, y - 3, 2, 5), '#f6cf62')
        E.pinta(E.rec(0, 150, CW, 20), '#8a5a34', tex=1.2)
    if r == 'cotilla':
        E.pinta(f, '#7a9a7c', vol=.2)
        for x in range(-60, CW + 60, 12):
            E.mezcla(E.rec(x, 0, 5, CH), (60, 90, 80), .3)
        E.tablas(E.rec(66, 12, 58, 126), '#8a5030', 9), E.pinta(E.rec(63, 8, 64, 5), '#5a3320'), E.pinta(E.rec(62, 8, 4, 131), '#5a3320')
        E.emite(E.eli(95, 40, 5, 5), '#ffc95a'), E.plano(E.eli(95, 40, 2.4, 2.4), '#231a2c'), E.pinta(E.eli(114, 84, 3.6, 3.6), '#ffc93c')
        for i in range(4):
            E.pinta(E.eli(116 + i * 4, 60 + i * 2, 2.4, 1.6), '#c8ccd8')
        E.pinta(E.rec(12, 26, 32, 40), '#a8703f'), E.pinta(E.rec(15, 29, 26, 34), '#f4ead0'), E.pinta(E.cur([(20, 60), (22, 46), (28, 38), (34, 46), (36, 60)]), '#8a4a6a'), E.pinta(E.eli(28, 42, 5, 6), '#f3bd92')
        E.tablas(E.rec(0, 138, CW, 40), '#a8703f', 7, False)
    if r == 'mistica':
        E.pinta(f, '#5a2450', vol=.3)
        for i, x in enumerate(range(-76, 196, 17)):
            E.pinta(E.cur([(x, -6), (x + 17, -6), (x + 15 + (i % 2) * 3, 80), (x + 17, 142), (x, 142), (x + 3, 70)]), '#8a2f50' if i % 2 else '#6f2648', sig=3)
        for x, y in ((20, 24), (110, 30), (38, 60), (100, 72), (14, 90), (118, 104)):
            E.emite(E.lin([(x - 3, y), (x + 3, y)], 1) | E.lin([(x, y - 3), (x, y + 3)], 1), '#ffe58a')
        E.guirnalda((0, 10), (132, 10), 10, 4)
        E.pinta(E.rec(0, 138, CW, 40), '#3f1f48'), E.pinta(E.eli(66, 152, 60, 12), '#b8433c'), E.pinta(E.eli(66, 152, 50, 9), '#e0a03c'), E.pinta(E.eli(66, 152, 44, 7), '#b8433c')
    if r == 'escopetas':
        cielo(E, '#f0a860', '#f8dca0')
        for x, e, c, s in ((14, 1.7, '#c8602c', 1), (116, 1.8, '#d8842c', 2), (50, 1.25, '#e0a03c', 3), (86, 1.2, '#b8482c', 4), (-28, 1.5, '#d8842c', 5), (158, 1.6, '#c8602c', 6)):
            E.arbol(x, 142, e, c, s)
        E.pinta(E.rec(0, 138, CW, 40), '#a8783c', tex=1.6)
        r_ = np.random.default_rng(4)
        for _ in range(100):
            E.px(r_.integers(-44, 174), r_.integers(139, 163), ['#d8602c', '#e8a83c', '#8a4a24'][r_.integers(3)], 3, 2)
    if r == 'celestino':
        cielo(E, '#f08aa4', '#ffd8c0')
        for x, y, q in ((10, 132, 24), (40, 142, 22), (70, 146, 26), (102, 140, 24), (128, 128, 24), (24, 40, 10), (36, 44, 8), (104, 58, 11), (116, 62, 8), (-20, 136, 24), (-44, 140, 22), (156, 136, 24), (176, 142, 20), (-26, 58, 10)):
            E.pinta(E.eli(x, y, q, q * .7), '#fff0ec', borde=False, vol=.3, sig=2.4)
        E.pinta(E.rec(0, 146, CW, 30), '#fff0ec', borde=False, vol=.2)
        for x, y, e in ((16, 80, 2), (112, 24, 2.3), (62, 16, 1.4), (118, 92, 1.4)):
            E.pinta(E.eli(x - 2.4 * e, y, 3 * e, 3 * e) | E.eli(x + 2.4 * e, y, 3 * e, 3 * e) | E.pol([(x - 5.2 * e, y + e), (x + 5.2 * e, y + e), (x, y + 6.6 * e)]), '#e8456a')
    if r == 'segurata':
        E.adoquin(f, '#4a4468', 12)
        E.pinta(E.rec(26, 24, 80, 118), '#6b2440'), E.pinta(E.rec(32, 32, 68, 110), '#a82c48', vol=.5)
        for y in range(44, 136, 18):
            for x in range(42, 98, 16):
                E.pinta(E.eli(x, y, 1.7, 1.7), '#e06a7a')
        E.pinta(E.rec(3, 34, 27, 24), '#1f1a30'), texto(E, 11, 38, 'NO', '#ff8fd0'), texto(E, 6, 48, 'PASAS'[:5], '#ff8fd0')
        for x in (12, 120):
            E.pinta(E.rec(x - 2, 104, 4, 40), '#e0a83c'), E.pinta(E.eli(x, 102, 4, 4), '#ffd35c')
        E.pinta(E.lin([(-6, 116), (4, 122), (12, 108)], 4), '#d8453a'), E.pinta(E.lin([(120, 108), (128, 122), (138, 116)], 4), '#d8453a')
        suelo(E, '#5a5478', 142), E.pinta(E.pol([(38, 142), (94, 142), (112, 170), (20, 170)]), '#b8304a', tex=.6)
    if r == 'yayo':
        E.tablas(f, '#8a5a3c', 14)
        E.adoquin(E.rec(74, 40, 60, 100), '#9a8f98', 11), E.pinta(E.rec(70, 36, 66, 6), '#6b3f24')
        E.pinta(E.rec(86, 84, 38, 56), '#231620', vol=.2)
        for q, c in ((1, '#e8602c'), (.7, '#ffa83c'), (.4, '#ffe58a')):
            E.emite(E.cur([(105 - 14 * q, 138), (105 - 11 * q, 138 - 22 * q), (105 - 4 * q, 138 - 30 * q), (105, 138 - 44 * q), (105 + 7 * q, 138 - 26 * q), (105 + 13 * q, 138 - 18 * q), (105 + 14 * q, 138)]), c)
        E.pinta(E.eli(28, 34, 16, 16), '#6b3f24'), E.pinta(E.eli(28, 34, 13, 13), '#fff3d6', vol=.3), E.plano(E.lin([(28, 34), (28, 25)], 1.6) | E.lin([(28, 34), (34, 37)], 1.6), '#3a2230')
        E.pinta(E.cur([(4, 142), (2, 92), (14, 78), (44, 78), (56, 92), (56, 142)]), '#3f7a64', sig=3), E.pinta(E.rec(80, 26, 10, 10), '#d8903a'), E.pinta(E.rec(108, 24, 14, 12), '#e8d8b0')
        E.tablas(E.rec(0, 138, CW, 40), '#6b4028', 8, False), E.pinta(E.eli(60, 153, 56, 10), '#b8433c', tex=.8)
    if r == 'insomne':
        E.pinta(f, '#3f5a8a', vol=.2)
        for x in range(-42, CW + 44, 16):
            for y in range(8, 136, 16):
                E.px(x + (y // 16 % 2) * 8, y, '#5a78a8', 2, 2)
        E.pinta(E.rec(68, 14, 56, 62), '#a8703f'), E.pinta(E.rec(72, 18, 48, 54), '#16244a', vol=.2)
        luna(E, 104, 36, 10, False)
        for x, y in ((78, 26), (86, 50), (112, 60), (80, 62)):
            E.px(x, y, '#fff3d6', 2, 2)
        E.pinta(E.rec(95, 18, 3, 54), '#a8703f'), E.pinta(E.rec(72, 44, 48, 3), '#a8703f')
        E.pinta(E.rec(12, 22, 26, 25), '#231a2c'), texto(E, 18, 26, 'TIC', '#ff6a5a'), texto(E, 18, 36, 'TAC', '#ff6a5a')
        E.pinta(E.rec(-4, 96, 44, 48), '#8a5733'), E.pinta(E.cur([(-4, 112), (40, 108), (44, 142), (-4, 146)]), '#d8c8b0'), E.tablas(E.rec(0, 140, CW, 40), '#5a4668', 9, False)
    if r == 'alcalde':
        cielo(E, '#6fc0dc', '#f8dca0'), E.casa(-22, 142, 54, 52, '#3f5f94'), E.casa(100, 142, 56, 54, '#a5402f', inv=True)
        for i in range(-4, 16):
            u = i / 11
            x, y = u * 132, 14 + 60 * max(-.1, u * (1 - u))
            E.pinta(E.pol([(x - 5, y), (x + 5, y), (x, y + 10)]), ['#e8583f', '#ffc93c', '#3f9a94'][i % 3])
        suelo(E, '#b0a89c')
    return E


AMB = dict(lobo=(.78, .84, 1.0), mistica=(.8, .74, .92), segurata=(.78, .72, .95), yayo=(.82, .74, .8), insomne=(.74, .8, 1.0), cotilla=(.95, .92, .9))


def carta(r, ancha=False):
    b0 = r.split('-')[0]
    E = fondo(b0, ancha)
    o = E.ox
    if b0 in AMB:
        if r in ('yayo',):
            E.luz(105, 120, 90, .5)
        if r == 'cotilla':
            E.luz(66, 60, 100, .2)
        E.iluminar(AMB[b0])
    b = E.img()
    f = figura(r).img()
    a = np.zeros((E.h, E.w, 4), np.uint8)
    yy, xx = np.mgrid[0:E.h, 0:E.w] / Q
    a[((xx - 66 - o) / 36) ** 2 + ((yy - 158.6) / 5) ** 2 < 1] = (24, 14, 40, 120)
    a[((xx - 66 - o) / 27) ** 2 + ((yy - 158.6) / 3.4) ** 2 < 1] = (16, 8, 30, 175)
    b.alpha_composite(Image.fromarray(a, 'RGBA'))
    b.alpha_composite(f.crop((0, 0, 198, E.h - 11)), (int(o * Q), 11))
    return b.convert('RGB')


def marco(color, emblema):
    """Marco de naipe: moldura del color del equipo, cantoneras doradas, medallón y placa para el nombre."""
    W, H = 224, 336
    E = Escena(W, H)
    red = lambda a, r: E.rec(a + r, a, W - 2 * a - 2 * r, H - 2 * a) | E.rec(a, a + r, W - 2 * a, H - 2 * a - 2 * r) | E.eli(a + r, a + r, r, r) | E.eli(W - a - r, a + r, r, r) | E.eli(a + r, H - a - r, r, r) | E.eli(W - a - r, H - a - r, r, r)
    E.pinta(red(1, 12), color, sig=2.2, vol=1.1, tex=.25)
    E.pinta(red(4, 9) & ~red(6, 8), '#f0b840', vol=.9, sig=.8)
    E.pinta(red(10, 4) & ~red(12, 3), '#f0b840', vol=.9, sig=.8)
    v = E.rec(13, 13, 198, 248)
    for y in range(20, 330, 12):                              # taraceas en la moldura
        for x in (8, W - 8.5):
            E.mezcla(E.pol([(x, y - 3), (x + 1.8, y), (x, y + 3), (x - 1.8, y)]), (255, 226, 150), .5)
    E.a[v] = 0
    p = E.cur([(9, 266), (20, 262), (112, 259), (204, 262), (215, 266), (215, 322), (204, 327), (112, 329), (20, 327), (9, 322)], 8)
    E.pinta(p, '#f8ebc8', vol=.5, sig=3, tex=.35)
    E.mezcla(E.cur([(14, 269), (112, 264), (210, 269), (210, 319), (112, 324), (14, 319)], 8) & ~E.cur([(15.4, 270.4), (112, 265.4), (208.6, 270.4), (208.6, 317.6), (112, 322.6), (15.4, 317.6)], 8), (170, 110, 50), .7)
    for x, a in ((1, 1), (W - 1, -1)):
        for y, b in ((1, 1), (H - 1, -1)):                     # cantoneras
            q = lambda pts: E.pol([(x + a * i, y + b * j) for i, j in pts])
            E.pinta(q([(3, 0), (26, 0), (22, 7), (13, 9), (9, 13), (7, 22), (0, 26), (0, 3)]) & red(1, 12), '#f0b840', sig=1.6, vol=1.2)
            E.pinta(E.eli(x + a * 9, y + b * 9, 3.4, 3.4), color, vol=1.4, sig=1)
    E.pinta(E.eli(112, 15, 16, 14.6), '#f0b840', sig=2, vol=1.3), E.pinta(E.eli(112, 15, 12.6, 11.4), color, sig=2.4)
    c = '#fff3d6'
    if emblema == 'casa':
        E.pinta(E.rec(106, 14, 12, 8), c, vol=.4), E.pinta(E.pol([(103, 15), (112, 6), (121, 15)]), '#f0b840', vol=.5), E.plano(E.rec(110.4, 17, 4, 5), '#5a3320')
    if emblema == 'pata':
        E.plano(E.eli(112, 18, 4.6, 3.8), c)
        for x, y in ((105.6, 13.6), (109.6, 9.8), (114.4, 9.8), (118.4, 13.6)):
            E.plano(E.eli(x, y, 1.9, 2.3), c)
    if emblema == 'corona':
        E.pinta(E.pol([(104, 20), (103, 9.6), (108, 14), (112, 7), (116, 14), (121, 9.6), (120, 20)]), '#ffd35c', vol=.6)
    E.contorno((40, 22, 26))
    return E.img()


if __name__ == '__main__':
    import sys
    R = ['lobo', 'albino', 'cazurro', 'cotilla', 'mistica', 'escopetas', 'celestino', 'segurata', 'yayo', 'insomne', 'alcalde']
    V = [f'cazurro-{i}' for i in range(1, 8)] + ['lobo-1', 'lobo-2', 'lobo-3']
    for n, c, e in (('pueblo', '#2f7f6c', 'casa'), ('chuchos', '#b02c3c', 'pata'), ('libre', '#7a4a9a', 'corona')):
        marco(c, e).save(f'../img/marco-{n}.png', optimize=True)
    t = Image.new('RGB', (224 * 7, 336 * 3), (24, 31, 60))
    u = Image.new('RGB', (1560, 741))
    for i, r in enumerate(R + V):
        c = carta(r)
        c.quantize(200, dither=0).save(f'../img/{r}.png', optimize=True)
        if r in R:
            w = carta(r, True)
            w.quantize(200, dither=0).save(f'../img/{r}-ancha.png', optimize=True)
            u.paste(w, (R.index(r) % 4 * 390, R.index(r) // 4 * 247))
        q = Image.new('RGBA', (224, 336))
        q.paste(c, (13, 14)), q.alpha_composite(Image.open(f"../img/marco-{'chuchos' if r[:4] == 'lobo' else 'libre' if r == 'albino' else 'pueblo'}.png"))
        t.paste(q, (i % 7 * 224, i // 7 * 336), q)
    t.save('/tmp/cartas.png'), u.save('/tmp/anchas.png')

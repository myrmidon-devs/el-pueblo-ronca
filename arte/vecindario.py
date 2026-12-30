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
        h[:290, 100:275] = False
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


# ---------- vecinos con poder
def mistica():
    L = Cel()
    p = PIEL['media']
    L.pieza(L.pol([(21, 22), (41, 22), (43.6, 32), (43, 47), (38, 49), (25, 49), (20, 46), (19.6, 32)]), '#332a48', (2, 1))          # melena
    L.pieza(L.pol([(24, 65), (31, 65), (31, 68), (22.6, 68)]), '#f0b83c', None), L.pieza(L.pol([(34, 65), (41, 65), (42.4, 68), (34, 68)]), '#f0b83c', None)
    m = L.pieza(L.pol([(27, 38), (38, 38), (40.6, 48), (43.6, 64.4), (21.4, 64.4), (25, 48)]), '#7a4fae', (3, 1))                            # túnica
    for x in (27, 33, 39):
        L.pon(L.pol([(x, 50), (x + 1, 50), (x + 1 + (x - 32) * .2, 64), (x + (x - 32) * .2, 64)]) & m, osc('#7a4fae', .8))
    L.pieza(L.pol([(21.4, 62), (43.6, 62), (44, 65), (21, 65)]), '#f0b83c', (1, 1))
    L.pieza(L.pol([(27, 38), (38, 38), (35, 42), (30, 42)]), '#f0b83c', None)
    cara(L, p, oreja=False)
    L.pieza(L.pol([(21, 23), (41, 23), (42.4, 34), (39, 38), (38.6, 28), (34, 25.4), (28, 25.6), (23.6, 28), (23, 35), (20.6, 34)]), '#332a48', (1, 1))
    L.pieza(L.oct(39.4, 33, 3, 3), '#ffd35c', None), L.px(40, 34, NEG)
    t = L.pieza(L.pol([(19.4, 24), (17.4, 18.6), (21, 13.4), (28, 10.6), (36, 11), (42.6, 14.4), (45, 19), (43, 24), (36, 21), (27, 21)]), '#d8424e', (2, 3))
    for q in ([(20, 19), (27, 12)], [(24, 21), (36, 11)], [(33, 21), (42, 15)]):
        L.pon(L.lin(q, 1) & t, osc('#d8424e', .72))
    L.pieza(L.pol([(19, 21), (27, 18), (36, 18), (43.6, 21), (43.6, 25), (36, 22), (27, 22), (19, 25)]), '#f0b83c', (1, 1))
    L.pieza(L.pol([(29.6, 13), (29.6, 7), (33, 5), (35.4, 8), (33.6, 13)]), '#58c4d0', (1, 1))
    L.pieza(L.pol([(31.4, 13), (34.6, 17), (31.4, 21), (28.2, 17)]), '#48d0a8', (1, 1)), L.px(30, 16, '#ffffff')
    for x in ((27, 41), (38, 41)):
        q = (x[0] - 5 if x[0] < 30 else x[0] + 4, 46)
        L.pieza(L.lin([x, q, (24.6 if x[0] < 30 else 39.6, 51)], 4), '#7a4fae', (1, 2))
    b = L.pieza(L.eli(32, 50, 7.4, 7.2), '#7fd0f0', (2, 3), k=.8)
    L.pon(L.pol([(25, 51), (28, 48), (32, 51), (36, 48), (39, 51), (37, 56), (28, 56)]) & b, '#b8a4ec'), L.px(28, 45, '#ffffff', 3, 1), L.px(27, 46, '#ffffff', 1, 2), L.px(36, 47, '#ffffff'), L.px(32, 55, '#ffffff')
    mano(L, 21.6, 50.4, p, 5, 5, 1), mano(L, 37.6, 50.4, p, 5, 5, -1)
    for x, y in ((13, 38), (47, 34), (50, 50), (12, 55)):
        L.px(x, y - 1, '#ffe07a', 1, 3), L.px(x - 1, y, '#ffe07a', 3, 1)
    return L.img()


def celestino():
    L = Cel()
    for s in (-1, 1):                                         # alas
        x = 32 + s * 6
        for i, (a, b) in enumerate(((17, 32), (19, 39), (16, 46))):
            L.pieza(L.pol([(x, 42 + i), (x + s * a * .6, b - 2), (x + s * a, b), (x + s * a, b + 3), (x + s * a * .6, b + 6), (x, 48 + i)]), '#fbf4f4', (1, 2), k=.84)
    for x in (28, 35.6):
        L.pieza(L.rec(x, 58, 4, 6), C, (1, 0), k=.86)
    L.pieza(L.pol([(35, 63), (41, 63), (43, 65), (43, 68), (35, 68)]), '#c8843c', (1, 1)), L.pieza(L.pol([(26, 63), (32.4, 63), (32.4, 68), (24, 68), (24, 65)]), '#c8843c', (1, 1))
    m = L.pieza(L.pol([(27, 38), (37, 38), (38.4, 46), (42.4, 59.6), (22, 59.6), (26, 46)]), '#fdf6ea', (2, 1), k=.84)
    for x in (27, 32, 37):
        L.pon(L.rec(x, 50, 1, 8) & m, '#d8c8d4')
    L.pon(L.rec(20, 58, 24, 2) & m, '#f0b83c')
    L.pon(L.pol([(27, 38), (30, 38), (39, 47), (39, 50)]) & m, '#e8456a')
    cara(L, C)
    L.px(24, 33, '#f79a86', 2, 1), L.px(35, 33, '#f79a86', 2, 1)
    for x, y, r in ((21.6, 30, 3), (42, 31, 3), (20.4, 24.4, 3.6), (43, 25, 3.6), (23, 18.6, 4), (40.4, 18.8, 4), (28.4, 15, 4.2), (35.6, 15, 4.2), (26, 23, 3), (31.8, 21.6, 3.4), (37.4, 23, 3)):
        L.pieza(L.eli(x, y, r, r), '#f6c444', (1, 1))
    L.pon((L.eli(32, 7.4, 8, 2.6) & ~L.eli(32, 7.4, 6, 1.2)), '#ffe88a')
    alza(L, C, C, 15, 41), L.pieza(L.lin([(37.4, 41), (45, 45)], 3.9), C, (1, 1), k=.86)
    P = [(50.6 - 5.4 * t * t, 43 + t * 14) for t in np.linspace(-1, 1, 9)]                 # arco
    L.pon(L.lin([P[0], P[-1]], 1), '#fff3d6'), L.pieza(L.lin(P, 2), '#b8742e', (1, 0))
    mano(L, 46.6, 41, C, 5, 5, -1)
    palo(L, (17, 26), (17, 58), '#b8742e', 1.6)                                            # flecha
    corazon(L, 17, 23, 1.6)
    for y in (54, 57):
        L.pieza(L.pol([(14, y + 2), (17, y), (20.4, y + 2), (20.4, y + 4), (17, y + 2.4), (14, y + 4)]), '#58c4d0', None)
    mano(L, 14.6, 41, C, 5, 5, 1)
    return L.img()


def segurata():
    L = Cel()
    p = PIEL['tostada']
    piernas(L, '#33385c', '#2c2838', '#4a4660')
    t = torso(L, '#3c4a86', 2)
    L.pon(L.pol([(29, 38), (35.6, 38), (32.4, 47)]) & t, '#f4f4fa'), L.pon(L.pol([(31.4, 38.6), (33.4, 38.6), (34, 45), (32.4, 47), (31, 45)]) & t, '#1f1a2c')
    L.pieza(L.rec(25, 47, 15, 2.4), '#221c30', None), L.px(31, 47, '#f0b83c', 3, 2)
    L.pieza(L.pol([(35.6, 41), (38.8, 41), (38.8, 43.6), (37.2, 45), (35.6, 43.6)]), '#f0b83c', None)
    L.pieza(L.lin([(39.4, 40.6), (43.4, 45), (43, 50)], 4.4), '#3c4a86', (1, 1))
    L.pieza(L.rec(41, 47, 5, 10), '#3a3f52', (1, 1)), L.pieza(L.rec(44, 42, 1.4, 5), '#3a3f52', None), L.px(42, 49, '#ff5a48', 2, 1)
    mano(L, 40.6, 51, p, 5.4, 5, -1)
    cara(L, p, ojos='')
    for x in (23.4, 31.4):
        L.pieza(L.pol([(x, 28), (x + 6, 28), (x + 5.4, 32.4), (x + 1, 32.4)]), '#1c1826', None), L.px(x + 1.4, 29, '#8a98c0', 2, 1)
    L.pon(L.rec(29, 28, 3, 1) | L.rec(37, 28, 5, 1), NEG)
    L.px(29, 35, '#8a4a38', 4, 1), L.pon(L.lin([(42.6, 33), (44, 36), (42.6, 39)], .9), NEG)
    flequillo(L, '#2e2632', 20)
    L.pieza(L.pol([(17.6, 15), (21, 8.6), (30, 6), (40, 7.6), (46, 13), (45, 18), (40, 20), (22, 20)]), '#4d66b4', (2, 3))
    L.pieza(L.pol([(21, 17), (43, 17), (43, 21), (21, 21)]), '#232a48', None)
    L.pieza(L.pol([(17, 21), (36, 21), (35, 24), (20, 24.4)]), '#1c1826', None), L.px(21, 22, '#6a78a4', 6, 1)
    L.pieza(L.pol([(28, 9.6), (31, 8.4), (34, 9.6), (34, 14), (31, 16.6), (28, 14)]), '#f0b83c', (1, 1)), L.px(30, 12, '#c8342e', 2, 2)
    L.pieza(L.lin([(26, 41), (15.4, 45), (12, 40)], 4.6), '#3c4a86', (1, 1))
    for i, (x, y) in enumerate(((6.4, 28.6), (9, 27), (11.6, 27.4), (14.2, 29.4))):
        L.pieza(L.oct(x, y, 2.4, 7, .6), p, None)
    L.pieza(L.oct(15.6, 33, 3.4, 3.4), p, None)
    m = L.oct(6.6, 32.6, 10, 6.4)
    L.pieza(m, p, (1, 1), borde=False, k=.86), L.pon(nd.binary_dilation(m) & ~m & L.rec(6, 38, 12, 2), NEG)
    return L.img()


def yayo():
    L = Cel()
    piernas(L, '#7a6448', '#b8443c', '#d8685a')
    t = torso(L, '#3f7f98')
    L.pon(L.pol([(29, 38), (35, 38), (35.6, 49), (29.6, 49)]) & t, '#f4e6c4')
    for y in (43, 46):
        L.px(32, y, '#8a5a30')
    L.pieza(L.lin([(38, 41), (46.6, 44), (47, 37.6)], 4.4), '#3f7f98', (1, 1)), L.pieza(L.eli(43.4, 40, 3, 2.4), '#3f7f98', None)
    mano(L, 44.4, 30.6, C, 5.4, 5.4, -1)
    for q in ([(51.6, 38), (54, 37)], [(51.4, 42), (54, 43)], [(51.6, 33.6), (53.6, 31.4)]):
        L.pon(L.lin(q, 1), '#ffd84e')
    m = cara(L, C)
    L.pieza(L.pol([(22.6, 26), (23.4, 18.6), (28, 15), (35, 15), (39.4, 19), (39.6, 26)]), C, None), L.pon(L.rec(23, 23, 16, 5), C), L.px(26, 17, '#ffe8cc', 4, 1)
    L.pieza(L.pol([(38.4, 21), (42.4, 20), (45.4, 22), (44, 24), (47, 26.6), (44.4, 28), (46, 31), (42.4, 31.6), (39.6, 30), (38, 26)]), '#f4f2f8', (1, 2), k=.82)
    L.pieza(L.pol([(23.4, 21), (21, 21), (19.4, 24), (21, 25), (19, 28), (21.4, 28.6), (22.8, 30), (23.4, 26)]), '#f4f2f8', (0, 1), k=.82)
    for q in ([(30, 14), (28.6, 9)], [(32, 14), (32.4, 8)], [(34, 14.4), (36.6, 10)]):
        L.pon(L.lin(q, 1.8), NEG)
    for q in ([(30, 14), (28.8, 10)], [(32, 14), (32.3, 9)], [(34, 14.4), (36.2, 11)]):
        L.pon(L.lin(q, .9), '#f4f2f8')
    L.pieza(L.pol([(34.6, 17), (38.4, 19.6), (37.2, 21.8), (33.4, 19.2)]), '#f4b088', None), L.px(35, 19, '#fff0dc')
    L.px(24, 25, '#ffffff', 4, 1), L.px(32, 25, '#ffffff', 4, 1)
    for x in (24, 31.4):
        L.pon(L.oct(x, 27, 5.6, 6) & ~L.oct(x + 1, 28, 3.6, 4), '#c8862c')
    L.pon(L.rec(29.4, 29, 2, 1) | L.rec(37, 29, 3, 1), '#c8862c')
    b = L.pieza(L.pol([(22.6, 33), (26, 34), (31, 33.4), (36, 34), (40, 32), (40, 39), (37, 44), (32, 48.6), (27, 44), (23.4, 39)]), '#f4f2f8', (2, 2), k=.82)
    for x, y in ((27, 38), (31, 41), (34, 38), (30, 45)):
        L.px(x, y, '#c4bcd4', 1, 2)
    L.px(29, 36, '#8a3a34', 4, 1)
    alza(L, '#3f7f98', C, 17, 45)
    palo(L, (19.4, 48), (18.6, 67), '#93562c', 2), L.pieza(L.lin([(19.4, 47), (18, 44), (14, 44.4), (13.4, 47)], 2), '#93562c', None)
    mano(L, 16.6, 44, C, 5, 5, 1)
    return L.img()


def insomne():
    L = Cel()
    pj, ma = '#f08c80', '#4a64b4'
    L.pieza(L.pol([(24, 37), (41, 37), (46, 46), (48, 66), (16, 66), (19, 46)]), osc(ma, .8), None)
    piernas(L, pj, '#7ccfd0', False)
    torso(L, pj)
    for y in (45,):
        L.px(32, y, '#fff3d6')
    L.pieza(L.pol([(20, 20), (42, 20), (45, 32), (43.6, 42), (39, 40), (25, 41), (20, 43), (18.6, 32)]), '#a85428', (2, 1))
    cara(L, C, ojos='', oreja=False)
    L.pon(L.eli(26.6, 30.4, 1, 1), NEG), L.ojo(25, 29.6, 3.6, 1)                           # un ojo a medias y otro como un plato
    L.pon(L.eli(34.4, 30, 3.6, 3.8), NEG), L.pon(L.eli(34.4, 30, 2.8, 3), '#ffffff'), L.ojo(33.6, 28.8, 1.6, 2.8)
    L.px(25, 33, '#c890b0', 3, 1), L.px(32, 35, '#c890b0', 4, 1), L.px(28, 35, '#8a4a40', 2, 1)
    for q in ([(21, 28), (15.6, 25), (21.6, 20)], [(20, 21), (16.4, 14.6), (25, 15)], [(24, 16), (24, 8.4), (31, 13)], [(29, 14), (33.6, 6.4), (37, 13.6)], [(35, 14), (43, 9.4), (41.4, 18)], [(40, 17), (48, 17.6), (42.6, 24)], [(41, 23), (47.4, 27.6), (42, 30)]):
        L.pieza(L.pol(q), '#a85428', None)
    m = L.pieza(L.pol([(20.6, 25), (21, 18), (26, 13.6), (36, 13.4), (41.4, 18), (42.6, 26), (41.6, 31), (39.4, 27), (36, 23.6), (34, 26.4), (31, 23.4), (28, 27), (26, 24), (23.6, 30), (21, 31)]), '#a85428', (2, 2))
    L.pon(L.pol([(24, 18), (33, 16), (36, 18), (26, 20)]) & m, cla('#a85428', .16))
    for s in (-1, 1):
        x = 32 + s * 5
        q = L.pieza(L.pol([(x - s * 1, 38), (x + s * 5, 38), (x + s * 13, 47), (x + s * 14, 66), (x + s * 5, 67), (x + s * 6, 52), (x + s * 1, 44)]), ma, (2, 1))
    for x, y in ((18, 52), (21, 60), (45, 51), (42, 61), (19, 44), (46, 43)):
        L.px(x, y, '#ffe07a', 1, 1), L.px(x - 1, y + 1, '#ffe07a', 3, 1), L.px(x, y + 2, '#ffe07a')
    L.pieza(L.rec(28, 43, 8, 8), '#fff6e4', (1, 1), k=.84), L.pon(L.rec(28, 43, 8, 1), '#6a3c28'), L.pon(L.rec(30, 46, 1, 1) | L.rec(33, 46, 1, 1) | L.rec(30, 47, 4, 1) | L.rec(31, 48, 2, 1), '#e8456a')
    mano(L, 24, 45, C, 4.6, 5, 1), mano(L, 35.4, 45, C, 4.6, 5, -1)
    for x in (30, 33):
        L.px(x, 40, '#ffffff', 1, 2), L.px(x + 1, 38, '#ffffff', 1, 2)
    return L.img()


def alcalde():
    L = Cel()
    piernas(L, '#5c5a78', '#2c2838', '#4a4660')
    t = torso(L, '#3a3858', 1)
    L.pon(L.pol([(29, 38), (35.6, 38), (34.6, 48), (30.6, 48)]) & t, '#faf4e8'), L.px(32, 42, '#f0b83c'), L.px(32, 45, '#f0b83c')
    b = L.pieza(L.pol([(26, 38.4), (29.4, 38), (40, 47), (39.6, 50)]) & t, '#d8424e', None, borde=False)
    j = jarra(L, '#3a3858', C, 1)
    L.pieza(L.oct(35.4, 47.4, 4.6, 4.6), '#f0b83c', (1, 1)), L.pieza(L.pol([(36, 52), (39.6, 52), (40, 56), (37.8, 54.4), (35.6, 56)]), '#d8424e', None)
    cara(L, C)
    flequillo(L, '#b8b4c8', 22)
    L.pon(L.oct(31.2, 26.6, 5.6, 6.6) & ~L.oct(32.2, 27.6, 3.6, 4.6), '#f0b83c'), L.pon(L.lin([(36.4, 33), (38, 38)], .9), '#f0b83c')
    L.pieza(L.pol([(29.6, 32.6), (33, 32), (37, 33.6), (39.6, 32.4), (38.6, 36), (34, 37), (29.6, 35.4), (25, 37), (21, 36), (20.4, 32.6), (23, 33.8), (26.6, 32)]), '#d4d0e0', (1, 1), k=.8)
    c = L.pieza(L.pol([(20.6, 19), (19.6, 9), (23, 7), (40, 7), (43, 9), (42, 19)]), '#3a3858', (3, 1))
    L.px(23, 9, '#6a6890', 1, 5), L.pieza(L.pol([(20.6, 15), (42.4, 15), (42, 20), (21, 20)]), '#d8424e', (2, 1))
    L.pieza(L.pol([(14.6, 20), (20, 19.4), (43, 19.4), (48.6, 20), (46, 24), (17, 24)]), '#3a3858', (1, 1))
    alza(L, '#3a3858', C, 8.4, 42)
    palo(L, (10.8, 24), (10.8, 67), '#7a3c2c', 2), L.pieza(L.eli(10.8, 23, 3.4, 3.4), '#f0b83c', (1, 1)), L.px(9, 21, '#fff3c0')
    for s in (-1, 1):
        L.pieza(L.pol([(10.8, 29), (10.8 + s * 3, 29), (10.8 + s * 4, 38), (10.8 + s * 1, 36)]), '#d8424e', None)
    mano(L, 8.4, 42.6, C, 5, 5, 1)
    return L.img()


# ---------- los primos del Cazurro
def primo(pant, ropa, bota=BOTA, tir=None, rayas=True, an=0, cuello=None, p=C):
    L = Cel()
    piernas(L, pant, bota)
    t = torso(L, ropa, an)
    if rayas:
        cuadros(L, t, ropa)
    if tir:
        for x in (27.4 - an, 35.4 + an):
            L.pieza(L.rec(x, 38, 1.6, 10), tir, None), L.px(x, 47, '#f0b83c', 2, 2)
    for q in ([(27.6, 36.6), (31.8, 37.6), (30.4, 40.6), (27, 39.6)], [(32.4, 37.6), (37, 36.6), (37.6, 39.6), (34, 40.6)]):
        L.pieza(L.pol(q), cuello or cla(ropa, .12), None)
    return L


def boina(L, c, x=0, y=0):
    q = lambda p: [(a + x, b + y) for a, b in p]
    L.pieza(L.oct(28.6 + x, 9 + y, 4, 3), c, None)
    m = L.pieza(L.pol(q([(18, 21), (17.4, 16.6), (21, 13), (28, 11), (38, 12), (44.6, 16), (47.4, 21), (47, 26), (43, 26.6), (38, 23.6), (30, 21), (22, 21.6)])), c, None)
    L.pon(m & L.pol(q([(17, 18), (28, 17.6), (34, 20), (42, 22.6), (48, 21), (48, 28), (38, 28), (17, 24)])), osc(c, .62))
    return m


def botijo():
    L = primo('#4c5490', '#3f8fa8', tir='#8a4632')
    cuadros(L, jarra(L, '#3f8fa8', C), '#3f8fa8')
    cara(L, C, ojos='')
    for x in (25, 32.4):                                      # ojos contentos
        L.ojo(x, 29, 1, 2), L.ojo(x + .8, 28, 2, 1), L.ojo(x + 2.6, 29, 1, 2)
    L.pon(L.rec(27, 33, 5, 1) | L.rec(28, 34, 3, 1), '#8a2a30'), L.px(28, 33, '#ffffff', 1, 1)
    flequillo(L, '#8a4a24'), boina(L, '#8a5a3c')
    b = '#d8844a'
    a = L.eli(14, 44, 5, 5) & ~L.eli(14, 44, 2.6, 3)
    L.pieza(a, b, None), L.pieza(L.pol([(18, 46), (22.6, 41.6), (24.6, 43.6), (21, 49)]), b, None), L.pieza(L.rec(7.4, 45, 4, 4), b, None)
    m = L.pieza(L.pol([(8, 50), (11, 47), (18, 47), (21.6, 50), (22.4, 55), (20, 60), (9.6, 60), (7, 55)]), b, (2, 3), (1, 1))
    L.pon(L.rec(5, 52, 20, 1) & m, '#fbe0b0')
    for x, y in ((25, 38), (26, 35)):
        L.px(x, y, '#9ce0f8', 1, 2)
    cuadros(L, L.pieza(L.lin([(27, 41), (25, 47), (21.4, 53)], 4), '#3f8fa8', (1, 1)), '#3f8fa8')
    mano(L, 16.6, 53, C, 5.4, 5, 1)
    return L.img()


def siesta():
    L = primo('#8a84c8', '#9a92d8', '#ece6f8', rayas=False)
    cara(L, C, ojos='dormido')
    L.pon(L.oct(27.6, 33.4, 3, 3), '#8a2a30')
    flequillo(L, '#d8923a', 21)
    for q in ([(22, 22), (17.4, 17.4), (24, 16)], [(24, 17), (24, 9.6), (30, 14)], [(29, 15), (34, 7.6), (36.6, 14.6)], [(35, 15), (43, 11), (41, 19)], [(40, 18), (47, 20.4), (42, 25)]):
        L.pieza(L.pol(q), '#d8923a', None)
    L.pieza(L.pol([(21, 23), (22.4, 17), (28, 13.6), (36, 13.6), (41, 17), (42.6, 23)]), '#d8923a', (2, 2))
    L.pieza(L.pol([(20.6, 21), (30, 20), (42.6, 21), (42, 26), (36, 27), (32, 25), (27, 27), (21.6, 26)]), '#4a4a94', (1, 1))
    for x in (24, 34):
        L.px(x, 23, '#fff3d6'), L.px(x + 1, 24, '#fff3d6', 2, 1), L.px(x + 3, 23, '#fff3d6')
    m = L.pieza(L.pol([(16.6, 38), (22, 39.6), (32, 38.6), (42, 39.6), (47.4, 38), (45.6, 48), (47.4, 58), (42, 56.4), (32, 57.4), (22, 56.4), (16.6, 58), (18.4, 48)]), '#f4f6fc', (2, 2), k=.84)
    for x in range(20, 46, 4):
        L.pon(L.rec(x, 36, 1, 24) & m, '#8ab4e4')
    L.pieza(L.lin([(27, 41), (20.6, 45), (27, 48.6)], 4), '#9a92d8', (1, 1)), L.pieza(L.lin([(37.6, 41), (44, 46), (37, 51)], 4), '#9a92d8', (1, 1))
    mano(L, 26, 45.6, C, 5, 5, -1), mano(L, 32.4, 49, C, 5, 5, 1)
    for x, y, e in ((46, 15, 3), (50, 8, 4)):
        L.pon(L.rec(x, y, e + 1, 1) | L.rec(x, y + e, e + 1, 1) | L.lin([(x + e + .4, y + .6), (x + .5, y + e)], 1), '#ffffff')
    return L.img()


def tractor():
    L = primo('#6a5040', '#4f6fae', tir='#e0a83c')
    cara(L, C)
    L.pon(L.lin([(24, 34.6), (18.6, 36)], 1), '#8fae3a'), L.pieza(L.oct(15.6, 34.6, 3, 2.6, .6), '#a8d04a', None)
    flequillo(L, '#c0562a')
    m = L.pieza(L.pol([(20.6, 23), (21, 15), (26, 10.6), (35, 10.4), (41, 14), (43, 22), (36, 20)]), '#f0b83c', (2, 3))
    L.pieza(L.pol([(14, 21.6), (24, 19.6), (36, 21), (34, 25), (24, 24), (14.6, 25.4)]), '#f0b83c', (1, 1)), L.pieza(L.oct(29, 9, 3.4, 2.4, .6), '#f0b83c', None)
    L.pieza(L.rec(26.6, 13, 7, 5), '#fff3d6', None), L.px(28, 15, '#c8342e', 4, 1), L.px(28, 14, '#c8342e', 2, 1), L.px(28, 16, NEG, 2, 1), L.px(31, 16, NEG)
    for q in ([(32, 48), (32, 56)], [(32, 48), (24.6, 44)], [(32, 48), (39.4, 44)]):
        L.pieza(L.lin(q, 2), '#7a8098', None)
    for q in ([(27, 41), (21, 43), (21.6, 47)], [(37.6, 41), (43, 43), (42.4, 47)]):
        cuadros(L, L.pieza(L.lin(q, 4), '#4f6fae', (1, 1)), '#4f6fae')
    L.pieza(L.eli(32, 48.6, 10.6, 9.6) & ~L.eli(32, 48.6, 8, 7), '#3f3d50', (1, 1)), L.pieza(L.oct(30, 46.6, 4, 4), '#d8424e', (1, 1))
    mano(L, 19, 46, C, 5, 5, 1), mano(L, 40, 46, C, 5, 5, -1)
    return L.img()


def gallina():
    p = PIEL['tostada']
    L = primo('#7a5a3c', '#e07f34', tir='#4a6a3a', p=p)
    cuadros(L, jarra(L, '#e07f34', p), '#e07f34')
    cara(L, p)
    L.px(27, 34, '#8a2a30', 4, 1)
    flequillo(L, '#2e2430')
    m = L.pieza(L.pol([(22.6, 21), (23, 11), (27, 8), (36, 8), (40, 11), (41, 21)]), '#ecc25a', (2, 1))
    L.pieza(L.pol([(22.6, 16), (41, 16), (41, 20), (22.6, 20)]), '#c8342e', (2, 1))
    s = L.pieza(L.pol([(11.6, 22), (20, 19.6), (43, 19.6), (52, 22), (48, 26), (38, 25), (24, 25), (15.6, 26)]), '#ecc25a', (1, 2))
    for x in range(14, 52, 4):
        L.pon(L.rec(x, 19, 1, 8) & s, '#c8923c')
    for x in (26, 30, 34, 38):
        L.pon(L.rec(x, 9, 1, 6) & m, '#c8923c')
    b = '#fdf6ea'
    for q in ([(24, 47), (27.6, 40), (27, 50)], [(23, 50), (29.6, 45), (26, 54)]):
        L.pieza(L.pol(q), b, None)
    L.pieza(L.pol([(8, 47), (13, 48), (20, 46.6), (25.4, 48), (25, 54), (20, 58.6), (12, 58.6), (8, 54)]), b, (2, 2), k=.84)
    L.pieza(L.pol([(7.6, 50), (7, 42), (9, 38.6), (13.4, 38.6), (15.4, 42), (15.6, 50)]), b, None), L.pon(L.rec(9, 48, 7, 4), b)
    L.pieza(L.pol([(8.6, 38), (8.6, 35), (10, 36), (11, 34.4), (12.4, 36), (14, 35.4), (14, 38)]), '#e0402e', None)
    L.pieza(L.pol([(7, 41), (3.4, 43), (7, 44.6)]), '#f4a830', None), L.pon(L.rec(6.6, 45, 2, 3), '#e0402e'), L.ojo(9.4, 40.6, 1.2, 2.4)
    L.pieza(L.pol([(14, 51), (20, 50), (22.6, 53), (18, 56), (14, 54.6)]), b, (1, 1), k=.84)
    cuadros(L, L.pieza(L.lin([(27, 41), (24.6, 47), (20, 53.6)], 4), '#e07f34', (1, 1)), '#e07f34')
    mano(L, 15, 54.4, p, 5.4, 5, 1)
    return L.img()


def cunado():
    L = primo('#c8ac7c', '#4f9a62', '#5a4650')
    L.pieza(L.rec(26, 47, 13, 2.4), '#5a3624', None), L.px(31, 47, '#f0b83c', 3, 2)
    cuadros(L, jarra(L, '#4f9a62', C), '#4f9a62')
    cara(L, C, ojos='')
    for x in (23.4, 31.4):
        L.pieza(L.pol([(x, 28), (x + 6, 28), (x + 5.4, 32.4), (x + 1, 32.4)]), '#1c1826', None), L.px(x + 1.4, 29, '#8a98c0', 2, 1)
    L.pon(L.rec(29, 28, 3, 1) | L.rec(37, 28, 5, 1), NEG)
    L.px(28, 35, '#8a4a38', 4, 1), L.pon(L.lin([(28, 35), (22, 36.6)], .8), '#f6e0a8')
    h = '#3a2a34'
    L.pieza(L.pol([(38, 20), (42.6, 22), (42.6, 30), (39.6, 30), (38.6, 26)]), h, None)
    m = L.pieza(L.pol([(22, 25), (18.4, 19), (18, 12), (22, 8), (30, 6), (40, 9), (44, 16), (43, 24), (38, 22), (30, 23.6)]), h, None)
    for q in ([(20, 15), (28, 10), (36, 12)], [(22, 20), (31, 16), (41, 18)]):
        L.pon(L.lin(q, 1.2) & m, cla(h, .22))
    cuadros(L, L.pieza(L.lin([(27, 41), (18, 45), (16, 40.4)], 4), '#4f9a62', (1, 1)), '#4f9a62')
    L.pieza(L.oct(13.6, 25, 2.6, 9, .6), C, None), mano(L, 13, 33, C, 6, 5.4, -1)
    return L.img()


def migas():
    L = primo('#5a5a78', '#b8506a', an=2)
    a = L.pieza(L.pol([(28, 40), (36.6, 40), (38.6, 47), (39.6, 59), (25, 59), (26, 47)]), '#fbf0da', (2, 1), k=.84)
    cara(L, C)
    b = '#b4632e'
    L.pieza(L.pol([(22.6, 32.6), (25, 35), (29, 34.4), (34, 35), (38, 33), (40.4, 31), (40, 37), (36, 42), (31, 44), (26, 42), (23, 38)]), b, (1, 2)), L.pon(L.rec(28, 37, 4, 1), '#6a1f24')
    flequillo(L, b), boina(L, '#7a4a7a')
    L.pieza(L.lin([(26, 41), (17.6, 45), (14, 49)], 4.2), '#b8506a', (1, 1)), L.pieza(L.lin([(39.4, 41), (46, 45), (43, 47)], 4.2), '#b8506a', (1, 1))
    palo(L, (19, 53), (8, 50), '#5a3624', 2.4)
    L.pieza(L.pol([(17, 52), (45, 52), (42, 58), (20, 58)]), '#3f3d50', (2, 2))
    m = L.pieza(L.pol([(19, 52), (22, 48.4), (28, 46.6), (36, 47.4), (41, 50), (43, 52.6)]), '#f0c25a', (2, 1))
    r = np.random.default_rng(5)
    for i in range(16):
        x, y = r.integers(21, 42), r.integers(47, 52)
        if m[y, x]:
            L.px(x, y, ['#c8342e', '#c88a34', '#6a9a3c', '#fbe6a0'][i % 4])
    palo(L, (45, 41), (39, 51), '#93562c', 2)
    mano(L, 9.6, 48.4, C, 5, 5, 1), mano(L, 41.6, 42.4, C, 5, 5, -1)
    for x in (24, 31, 37):
        L.px(x, 44, '#ffffff', 1, 2), L.px(x + 1, 42, '#ffffff', 1, 2)
    return L.img()


def cobertura():
    p = PIEL['oscura']
    L = primo('#4a6a68', '#e8963c', tir='#6a4a8a', p=p)
    cuadros(L, jarra(L, '#e8963c', p), '#e8963c')
    cara(L, p)
    L.pon(L.rec(28, 34, 3, 1) | L.rec(27, 35, 1, 1) | L.rec(31, 35, 1, 1), '#4a1a20')
    flequillo(L, '#241c26'), boina(L, '#2f8a80')
    cuadros(L, L.pieza(L.lin([(27, 41), (16.4, 42), (14, 33)], 4), '#e8963c', (1, 1)), '#e8963c')
    L.pieza(L.oct(8.4, 9, 11, 19), '#3a3850', (1, 1)), L.pon(L.rec(10, 11, 8, 14), '#a8e8fa')
    for i in range(4):
        L.pon(L.rec(10 + i * 2, 21 - i * 2, 1, 3 + i * 2), '#5a90a8')
    L.pon(L.lin([(11, 13), (17, 22)], 1.6) | L.lin([(17, 13), (11, 22)], 1.6), '#e0402e')
    mano(L, 11, 25, p, 6, 5.4, 1)
    L.pieza(L.rec(4, 9, 1.6, 5), '#ffd35c', None), L.pieza(L.rec(4, 16.4, 1.6, 1.6), '#ffd35c', None)
    return L.img()


# ---------- la manada, a partir del chucho de la referencia
def zona(p, w=AW, h=AH):
    im = Image.new('L', (w, h))
    ImageDraw.Draw(im).polygon(p, fill=255)
    return np.asarray(im) > 0


def tinte(a, m, c):
    """Cambia de color una zona conservando sus luces."""
    c = np.array(hx(c), float)
    l = a[..., :3].astype(float) @ np.array([.3, .59, .11])
    ref = np.median(l[m])
    k = (l / ref)[..., None]
    o = np.where(k <= 1, c * k, c + (255 - c) * np.clip((k - 1) * .9, 0, 1))
    s = np.array(osc('#%02x%02x%02x' % tuple(int(v) for v in c), .68), float)
    t = np.clip((1 - k) / .32, 0, 1)
    o = np.where(k < 1, c * (1 - t) + s * t, o)
    a[m, :3] = np.clip(o, 0, 255)[m].astype(np.uint8)


def base_lobo(pelo=None, tela=None, sin=()):
    a = np.asarray(recorte('lobo')).copy()
    q = a[..., :3].astype(int)
    r, g, b = q[..., 0], q[..., 1], q[..., 2]
    vivo = a[..., 3] > 0
    yy, xx = np.mgrid[0:AH, 0:AW]
    lengua = (xx > 130) & (xx < 182) & (yy > 268) & (yy < 322)
    cub = ((xx < 95) & (yy < 355)) | ((xx > 262) & (yy < 355))
    metal = cub & (b > 150) & (b - r < 60) & ((yy < 292) | (yy > 340)) & (b > r + 8) | cub & (r > 215)
    piel_ = vivo & (b > r + 14) & (b > g + 14) & (b > 62) & ~metal
    paño = vivo & (yy > 278) & (yy < 398) & (xx > 126) & (xx < 246) & ~lengua & (r > 110) & ~piel_
    if pelo:
        tinte(a, piel_, pelo)
    if tela:
        l = np.clip((r - g) / 135, 0, 1)[..., None]
        c = np.array(hx(tela), float) * (1 - l) * 0 + np.array(hx(tela), float)
        n = np.array([255, 243, 222]) * (1 - l) + c * l
        a[paño, :3] = n[paño].astype(np.uint8)
    puntas = metal & (yy > 335)
    a[puntas, :3] = (255, 243, 222)
    if 'tenedor' in sin:
        a[zona([(0, 190), (96, 190), (88, 270), (66, 291), (0, 296)]), 3] = 0
    if 'cuchillo' in sin:
        a[zona([(290, 190), (350, 190), (350, 289), (275, 291), (283, 250)]), 3] = 0
    if 'lengua' in sin:
        pass
    return a, dict(pelo=piel_, tela=paño, lengua=lengua & (r > 120))


def bajo(a, *obj):
    """Pone los objetos por detrás de las manos."""
    o = une(*obj)
    o.alpha_composite(Image.fromarray(a, 'RGBA'))
    return o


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


def tragon():
    a, z = base_lobo('#a8703c', '#3f7fb8', ('tenedor', 'cuchillo'))
    L = Cel()
    m = L.pieza(L.pol([(21.4, 21), (20.6, 16.6), (24, 13), (31, 11), (39, 12.4), (44, 17), (43.6, 22), (38, 19.6), (29, 18.6)]), '#7a4a8a', (2, 3))
    L.pieza(L.oct(31, 9, 3.6, 2.6, .6), '#7a4a8a', None)
    return une(bajo(a, muslo(8.6, 40), muslo(45.6, 40)), L)


def baboso():
    a, z = base_lobo('#5a566e', '#5a9a50', ('cuchillo',))
    o = bajo(a, hueso(44, 42))
    L = Cel()
    for x in (20, 27):
        L.pon(L.oct(x, 25, 6, 8) & ~L.oct(x + 1, 26, 4, 6), '#f0b83c')
    L.pon(L.rec(26, 28, 1, 1) | L.rec(33, 28, 6, 1), '#f0b83c')
    for x, y, h in ((18.6, 46, 4),):
        L.pieza(L.rec(x, y, 1.6, h), '#9ce4f8', None)
    L.pieza(L.oct(18, 53, 2.6, 2.6, .8), '#9ce4f8', None)
    return une(o, L).transpose(Image.FLIP_LEFT_RIGHT)


def sincenar():
    a, z = base_lobo('#c8a468', '#8a58b0', ('tenedor',))
    L = Cel()
    m = L.pieza(L.pol([(20.6, 24), (22, 18.6), (28, 16), (36, 16.4), (42, 20), (45, 27), (42, 27), (36, 21.6), (28, 21)]), '#3f9a90', (1, 1))
    for x, y in ((25, 19), (31, 17), (37, 19), (42, 23)):
        L.px(x, y, '#fff3d6')
    L.pieza(L.pol([(44, 25), (49, 24), (48, 27), (50, 30), (45, 28.6)]), '#3f9a90', None)
    return une(bajo(a, hueso(8.6, 42)), L)


def rubio():
    a, z = base_lobo('#f0e4d4', None, ('tenedor', 'cuchillo'))
    K = Cel()                                                 # bote de tinte
    K.pieza(K.rec(8, 22, 4, 4), '#fff3d6', None), K.pieza(K.oct(5.4, 26, 9.4, 22), '#48b8c4', (1, 1)), K.pon(K.rec(6, 30, 8, 8), '#fff3d6'), K.pon(K.rec(8, 32, 4, 1) | K.rec(7, 33, 5, 2) | K.rec(9, 35, 2, 1), '#f0a828')
    L = Cel()
    j = '#e8488a'
    for q in ([(13.4, 45), (18.6, 43)], [(37, 42), (38.4, 45)]):
        L.pieza(L.lin(q, 4), j, (1, 1))
    m = L.pieza(L.pol([(20, 41.6), (25, 40.6), (34, 40), (36.6, 45), (36, 57), (19, 57), (17.6, 48)]), j, (2, 1))
    L.pon(L.pol([(23.4, 41), (31.6, 40.6), (30, 57), (25, 57)]) & m, '#fbf4ea')
    for q in ([(22.4, 41), (25, 41), (26, 49), (21, 46)], [(33, 40.4), (30.6, 41), (29.4, 49), (35, 46)]):
        L.pieza(L.pol(q), cla(j, .25), None)
    for x, y in ((24, 45), (25, 47), (27, 48), (29, 47), (30, 45)):
        L.px(x, y, '#ffc93c')
    L.pieza(L.oct(26, 49, 3, 3, .8), '#ffc93c', None)
    M = Cel()
    for x in (19.6, 26.6):
        M.pieza(M.pol([(x, 26), (x + 6, 26), (x + 5.6, 30.6), (x + 1, 31)]), '#1c1826', None), M.px(x + 1.4, 27, '#8a98c0', 2, 1)
    M.pon(M.rec(25, 26, 2, 1) | M.rec(32, 26, 6, 1), NEG)
    y = '#f6c03a'                                             # tupé de bote, peinado hacia delante
    t = M.pieza(M.pol([(20.6, 24.6), (15.6, 21), (13.6, 15), (17, 9.6), (24, 7), (32, 8.4), (36.6, 13), (36.4, 18.6), (31, 18), (26.6, 20), (24, 23)]), y, (2, 3))
    for q in ([(17.6, 18), (20, 13), (27, 11)], [(21, 19), (25, 15.6), (33, 14)]):
        M.pon(M.lin(q, 1) & t, cla(y, .55))
    M.pon(M.lin([(20, 22), (24, 18), (31, 16.6)], .9) & t, osc(y, .74))
    o = bajo(a, K)
    # el brazo del bote y la mano quedan por delante de la chaqueta
    man = np.asarray(o).copy()
    yy, xx = np.mgrid[0:AH, 0:AW]
    manos = man.copy()
    manos[~((xx < 98) & (yy > 286) & (yy < 350) | (xx > 262) & (xx < 330) & (yy > 286) & (yy < 350)), 3] = 0
    cab = man.copy()
    cab[(yy > 262) & ~((xx > 124) & (xx < 183) & (yy < 330)), 3] = 0
    return une(o, L, Image.fromarray(manos, 'RGBA'), Image.fromarray(cab, 'RGBA'), M)


TODOS = {**{k: (lambda k=k: recorte(k)) for k in ORIG}, 'mistica': mistica, 'celestino': celestino, 'segurata': segurata, 'yayo': yayo, 'insomne': insomne, 'alcalde': alcalde,
         'cazurro-1': botijo, 'cazurro-2': siesta, 'cazurro-3': tractor, 'cazurro-4': gallina, 'cazurro-5': cunado, 'cazurro-6': migas, 'cazurro-7': cobertura,
         'lobo-1': tragon, 'lobo-2': baboso, 'lobo-3': sincenar, 'albino': rubio}

if __name__ == '__main__':
    import sys
    n = sys.argv[1:] or list(TODOS)
    o = Image.new('RGBA', (AW * 7, AH * -(-len(n) // 7)), (140, 180, 150, 255))
    for i, k in enumerate(n):
        o.alpha_composite(TODOS[k](), (i % 7 * AW, i // 7 * AH))
    o.resize((o.width * 2 // 3, o.height * 2 // 3), 1).save('/tmp/vec.png')

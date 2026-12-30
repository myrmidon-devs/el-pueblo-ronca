"""El molde: las piezas de la referencia (cabeza, cuerpo, brazos, manos, piernas) pasadas a cuadros para vestir a los demás."""
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from chibi import *
import vecindario as V


def rejilla(im):
    a = np.asarray(im)
    g = np.zeros((GH, GW, 4), np.uint8)
    for r in range(GH):
        for c in range(GW):
            q = a[r * 7 + 1:r * 7 + 6, c * 7 + 1:c * 7 + 6].reshape(-1, 4)
            v = q[q[:, 3] > 0]
            if len(v) > 12:
                g[r, c] = np.median(v, 0)
                g[r, c, 3] = 255
    o = (g[..., :3].max(2) < 58) & (g[..., 3] > 0)            # todo el contorno, del mismo negro
    g[o, :3] = NEG
    return g


_M = {}


def molde(k):
    if k not in _M:
        _M[k] = rejilla(V.recorte(k))
    return _M[k].copy()


class Muneco:
    def __init__(s, g=None):
        s.g = np.zeros((GH, GW, 4), np.uint8) if g is None else g
        s.ojos = []

    def z(s, x0, y0, x1, y1):
        m = np.zeros((GH, GW), bool)
        m[y0:y1 + 1, x0:x1 + 1] = 1
        return m

    def color(s, m, c, contraste=1.0):
        """Tiñe una zona con el color c respetando luces y sombras de la referencia."""
        m = m & (s.g[..., 3] > 0) & (s.g[..., :3].max(2) >= 58)
        if not m.any():
            return
        l = s.g[..., :3].astype(float) @ np.array([.3, .59, .11])
        r = np.median(l[m])
        k = 1 + (l / r - 1) * contraste
        b, o, y = np.array(hx(c), float), np.array(osc(c, .6), float), np.minimum(255, np.array(hx(c), float) * 1.22 + 10)
        t = np.clip((1 - k) / .42, 0, 1)[..., None]
        u = np.clip((k - 1) / .4, 0, 1)[..., None]
        s.g[m, :3] = np.where(k[..., None] < 1, b * (1 - t) + o * t, b * (1 - u) + y * u)[m].astype(np.uint8)

    def txt(self, x0, y0, t, /, **p):
        """Dibuja con letras: '.' deja lo que hay y '_' borra."""
        p = {'#': NEG, **p}
        for j, f in enumerate(t.strip('\n').split('\n')):
            for i, ch in enumerate(f):
                x, y = x0 + i, y0 + j
                if ch in '. ' or not (0 <= x < GW and 0 <= y < GH):
                    continue
                self.g[y, x] = (0, 0, 0, 0) if ch == '_' else (*hx(p[ch]), 255)
        return self

    def pega(s, g, dx=0, dy=0):
        h = np.zeros_like(s.g)
        ys, xs = np.nonzero(g[..., 3])
        k = (ys + dy >= 0) & (ys + dy < GH) & (xs + dx >= 0) & (xs + dx < GW)
        s.g[ys[k] + dy, xs[k] + dx] = g[ys[k], xs[k]]
        return s

    def ojo(s, x, y=28, w=1.6, h=4.6, c=NEG):
        s.ojos.append((x, y, w, h, hx(c)))
        return s

    def img(s):
        a = s.g.repeat(T, 0).repeat(T, 1).copy()
        for x, y, w, h, c in s.ojos:
            a[round(y * T):round((y + h) * T), round(x * T):round((x + w) * T)] = (*c, 255)
        return Image.fromarray(a, 'RGBA')


# primer cuadro de cuerpo de cada fila, una vez quitada la azada
BORDE = {**{y: 19 for y in (24, 25, 26)}, 27: 20, 28: 20, 29: 22, 30: 22, 31: 22, 32: 22, 33: 22, 34: 23, 35: 24, 36: 24, 37: 25, 38: 24, 39: 24, 40: 23, 41: 22, 42: 22, 43: 22, 44: 22, 45: 22, 46: 22, 47: 23,
         48: 25, 49: 25, 50: 25, 51: 25, 52: 25, 53: 25, 54: 24, 55: 24, 56: 23, 57: 23, 58: 23, 59: 23, 60: 23, 61: 23}


def base(ropa, pant, bota='#92572e', pelo='#91552d', tirantes=None, piel=None, mano=False, gorro=None, liso=False, ojos=True):
    """Cuerpo y cabeza del Cazurro, sin azada ni espiga, con otra ropa. mano: conserva el puño de la izquierda."""
    g = molde('cazurro')
    puño = np.zeros_like(g)
    puño[39:48, 15:22] = g[39:48, 15:22]
    f = puño[..., :3].astype(int)
    puño[(f[..., 2] < 90) & (f[..., 0] > 90)] = (*NEG, 255)
    for y, x in BORDE.items():
        g[y, :x] = 0
    M = Muneco(g)
    p, q = '#ffcfa2', '#f5a584'
    for x, y0 in ((25, 27), (26, 27), (33, 27)):              # los ojos se pintan aparte
        for y in range(y0, 33):
            g[y, x] = (*hx(PAN), 255)
    if ojos:
        M.ojo(25.1, 28), M.ojo(33, 28)
    M.txt(24, 34, '#SSSSSSSSSS\n#SSSSSSSSS.\n.####SSSSS.', S=p)
    a = M.g[33:40, 20:27]                                     # restos de la espiga
    a[(a[..., 0] > 190) & (a[..., 1] > 140) & (a[..., 2] < 110)] = (0, 0, 0, 0)
    d = g[..., :3].astype(int)
    r, v, b = d[..., 0], d[..., 1], d[..., 2]
    skin = (r > 225) & (v > 150) & (b > 110) & (r > b + 40)
    if ropa:
        M.color(M.z(22, 37, 45, 49) & ~skin & (v < 130) & (r > v + 30) & (r > b + 30), ropa, .55 if liso else 1)
    if tirantes:
        M.color(M.z(26, 38, 28, 47) & (b > r), tirantes), M.color(M.z(33, 38, 36, 47) & (b > r), tirantes)
    M.color(M.z(24, 49, 41, 57) & (b > r), pant)
    M.color(M.z(20, 58, 42, 67), bota)
    M.color(M.z(19, 20, 45, 31) & ~skin & (r > b + 25) & (r < 215), pelo)
    if gorro:
        M.color(M.z(17, 8, 49, 26) & (b > r), gorro)
    if mano:
        M.pega(puño)
    if piel:
        s2 = (M.g[..., 0] > 200) & (M.g[..., 1] > 130) & (M.g[..., 2] > 95) & (M.g[..., 0] > M.g[..., 2] + 40)
        M.color(M.z(14, 22, 43, 52) & s2 & ~((M.g[..., 1] > 170) & (M.g[..., 2] < 90)), piel, .8)
    return M


def sin_gorro(M, hasta=27):
    """Quita gorro y pelo: queda la cara limpia desde la frente."""
    M.g[:hasta] = 0
    M.g[24:37, 37:46] = 0
    return M


PAN, SOM = '#ffcfa2', '#f5a584'


def yayo():
    M = base('#6d7f4c', '#6b5a48', '#a8483c', liso=True, ojos=False)
    M.txt(26, 38, '''
##WWssWW##
AaWWWWWWAa
AAaWWWWaAa
AAaWWWWaAA
AAAaWWaAAA
AAAaWWaAAA
AAAa#GaAAA
aAAa##aAAA
aAAa#GaAAa
aAAa##aAaa
##########
''', A='#7d9156', a='#56683c', W='#f6ecd4', s=PAN, G='#f0c050')
    sin_gorro(M, 28)
    M.g[28:38, 18:46] = 0
    M.txt(20, 14, '''
.......##########........
.....###SSSSSSSS###......
....##SS+++SSSSSSS##.....
...##SS+++SSSSSSSSs##....
...#SSS+SSSSSSSSSSSs#....
..##SSSSSSSSSSSSSSSs###..
..#SSSSSSSSSSSSSSSS##W##.
..#SSSSSSSSSSSSSSS##WWW##
..#SSSSSSSSSSSSSSS#WWWWW#
..#SWWWWSSSSWWWWSS#WWWWw#
..#WWWWWWSSWWWWWWS#WWWww#
..#wSSSwwSSwSSSwwS#WWWw##
..#SSSSSSSSSSSSSSS##Www#.
..#SSSSSSSSSSSSSSS###w##.
..#SSSSSSSSSSSSSSSS#SS#..
..#SSSSSSSSSSSSSSSSsSS#..
..#sSSSSSSSSSSSSSSSssS#..
..##SSSSSssSSSSSSWWSs##..
..#WWSSWWWWWSSSWWWW###...
..#WWWWWWWWWWWWWWWw#.....
..#wWWWWWwwWWWWWWWw#.....
..##WWWw#rr#wWWWWw##.....
...#wWWWWWWWWWWWWw#......
...##WWWWwWWWWwWww#......
....#wWWWWWWWWWww##......
....##wWWwWWwWww##.......
.....##wWWWWwww##........
......##wwWwww##.........
.......###www##..........
.........####............
''', S=PAN, s=SOM, W='#fbf8fb', w='#cfc6da', r='#a04038', **{'+': '#ffe6cc'})
    M.ojo(25.4, 27, 1.6, 4.2), M.ojo(33, 27, 1.6, 4.2)
    C_ = Muneco()                                             # bastón, por detrás del puño
    C_.txt(13, 37, '''
.#####..
##LHHH##
#LH##HH#
#H#..#H#
###..#H#
.....#H#
.....#H#
.....#H#
.....#H#
.....#H#
.....#H#
.....#H#
.....#H#
.....#H#
.....#H#
.....#H#
.....#H#
.....#H#
.....#h#
.....#h#
.....#h#
.....#h#
.....#h#
.....#h#
.....#h#
.....#h#
.....#h#
.....#h#
.....#G#
.....###
''', L='#c88a4c', H='#93562c', h='#74401f', G='#4a4650')
    return C_, M


def monta(*capas):
    """Une capas, de atrás a delante; cada una puede ser un Muneco o un Cel."""
    o = Muneco()
    for c in capas:
        o.pega(c.a if isinstance(c, Cel) else c.g)
        if isinstance(c, Muneco):
            o.ojos = o.ojos + c.ojos
    return o


def puno(x, y, piel=None, espejo=False):
    """El puño de la referencia, colocado con su esquina en x, y (8 x 9 cuadros)."""
    g = molde('escopetas')[39:48, 13:22].copy()
    d = g[..., :3].astype(int)
    carne = (d[..., 0] > 195) & (d[..., 1] > 100) & (d[..., 2] > 80)
    lab, n = nd.label(carne)
    carne = lab == 1 + int(np.argmax(nd.sum(carne, lab, range(1, n + 1))))
    raya = nd.binary_fill_holes(carne) & ~carne
    raya |= nd.binary_closing(carne, np.ones((3, 3))) & ~carne
    g[raya] = (*hx('#e08c6a'), 255)
    carne |= raya
    v = nd.binary_dilation(carne, np.ones((3, 3)))
    g[~v] = 0
    g[v & ~carne] = (*NEG, 255)
    if espejo:
        g = g[:, ::-1]
    M = Muneco()
    M.g[y:y + 9, x:x + 9] = g
    if piel:
        M.color(M.g[..., 3] > 0, piel, .8)
    return M


def cel(f, *a, **k):
    L = Cel()
    f(L, *a, **k)
    return L


def sin_boina(M):
    """Quita la boina y deja el pelo y la cara; encima irá otro sombrero."""
    M.g[:20] = 0
    M.g[20:27, 43:] = 0
    return M


def manga(L, p, c, g=4.4, k=.68):
    m = L.pieza(L.lin(p, g), c, (1, 1), k=k)
    q = np.zeros_like(m)
    q[1:, 1:] = m[:-1, :-1]
    L.pon(m & ~q, cla(c, .14))
    return m


def yayo_():
    a, M = yayo()
    B = Cel()
    manga(B, [(26, 41.4), (20, 43.6)], '#6d7f4c')
    return monta(a, B, M, puno(12, 39))


def segurata():
    p, s_ = '#dfa273', '#b87850'
    M = base('#39406a', '#2f3450', '#2c2a38', liso=True, ojos=False, piel=p)
    M.txt(26, 38, """
##WWssWW##
AaWWTTWWaA
AAaWTTWaAA
AAaWTTWaAA
AAAaTTaAAA
AAAaTTaGGA
AAAAaaAGgA
aAAAaaAAAA
aaAAaaAAaa
aaaaaaaaaa
##########
##bbGGbb##
""", A='#434b7c', a='#2c3258', W='#f4f2f6', T='#b82e3c', G='#f0c050', g='#c8862c', b='#4a4650', **{'s': s_})
    sin_gorro(M, 28)
    M.g[28:38, 18:46] = 0
    M.txt(20, 14, """
........##########.......
.....####hhhhhhhh###.....
....##hHHHHHhhhhhhh##....
...##hHHHHHHhhhhhhhh##...
...#hHHHHHhhhhhhhhhhh#...
..##hhHHhhhhhhhhhhhhh##..
..#hhhhhhhhhhhhhhhhhhh#..
..#hhhhhhhhhhhhhhhhhhh#..
..#hSSSSSSSSShhhhhhhhh#..
..#SSSSSSSSSSSShhhhhhh#..
..#SSSSSSSSSSSSShhhhhh#..
..#SSSSSSSSSSSSShhhhhh#..
..#SSSSSSSSSSSSSShhhhh#..
.#################hhh##..
.##VLVVVV#VLVVVV###SS#...
.##VVLVVV#VVLVVV##SSS#...
..#VVVVVV#VVVVVV##SsS#...
..##VVVV#S#VVVV#SSSss#...
..#S####SSS####SSS##W#...
..#SSSSSSSSSSSSSSs#.WW...
..#SSSSShhhhSSSSSs#..W...
..#SSSShrrrrhSSSs##.WW...
..##SSSShhhhSSSs##..W....
...####ShhhhS####........
......#########..........
""", h='#33292f', H='#54464e', S=p, s=s_, V='#1f1c2e', L='#8f9ccc', r='#8a3f38', W='#e8e4f0')
    W = Cel()                                                 # emisora
    W.pieza(W.rec(17, 26, 1, 8), '#5a5e74', None), W.pieza(W.oct(15.4, 33, 6, 8, .8), '#4a4e64', (1, 1)), W.pon(W.rec(17, 35, 3, 2), '#a8e0c8'), W.px(17, 38, '#ff6a50'), W.px(19, 38, '#8a90a8')
    B = Cel()
    manga(B, [(26, 41.4), (20, 43.6)], '#39406a')
    return monta(W, B, M, puno(13, 39, p))


def melena(M, H, h, l, y0=13, largo=None):
    """Pelo largo, con flequillo y mechones."""
    M.txt(16, y0, """
...........#####.###...........
.........###HHH###H##..........
.......###HHlllHHHHH###........
......##HHlllHHHHHHHHH##.......
.....##HHllHHHHHHHHHHHH##......
....##HHllHHHHHHHHHHHHHH##.....
....#HHHlHHHHHhHHHHHHHHHH##....
...##HHlHHHHHhHHHHHhHHHHHH#....
...#HHHHHHHHhhHHHHhhHHHHHH##...
...#HHHHHHHhhHHHHhhHHHHhHHH#...
..##HHHHHHhhHHHHHh#HHHHhhHH#...
..#HHHHHHhs#HHHHhssHHHHhhHH##..
..#HHHHHh#ss#HHh#SSs#HHHhHHH#..
..#HHHHh##SSS##h#SSSS#HHhHHH#..
..#HHHh##SSSSSS##SSSSS#HhHHH#..
.##HHHh#SSSSSSSSSSSSSS#HhhHH#..
.#HHHHh#SSSSSSSSSSSSSS##HhHH##.
.#HHHhh#SSSSSSSSSSSSSSS#HhHHH#.
.#HHHhh#SSSSSSSSSSSSSSS#HhHHH#.
.#HHHhh#SSSSSSSSSSSSSSS#HhhHH#.
.#HHHhh#SSbbbSSSSSbbbSs#HhhHH#.
.#HHhhh#SSSSSSSSSSSSSSs#HhhHH#.
.#HHhhh##SSSSSrrSSSSSs##HhhHH#.
.#HHhhhh#SSSSSSSSSSSs##HHhhHH#.
.#HHHhhh###########s##HHHhhHH#.
.##HHhhhhhhhh####hhhhHHHhhHH##.
..#HHHhhhhhhhhhhhhhhhHHhhHHH#..
..#HHHHhhhhhhhhhhhhhHHHhhHH##..
..##HHHhhhhhhhhhhhhhHHhhHHH#...
...#HHHHhhhhhhhhhhhHHHhHHH##...
...##HH#hhhhhhhhhhhHH#HHH##....
....####hhhhhhhhhhh####H##.....
""", H=H, h=h, l=l, S=PAN, s=SOM, b='#c79ab8', r='#a0503f')


def insomne():
    M = base('#f0929c', '#f0929c', '#f6c9d2', liso=True, ojos=False)
    M.g[:38] = 0
    M.txt(26, 38, '##AAssAA##\nAAAAAAAAAA\nAAAaAAaAAA\nAAAAaaAAAA', A='#f6a2ac', a='#d87484', s=PAN)
    P = Muneco()
    melena(P, '#a85a2c', '#7c3d1f', '#d08444')
    P.g[38:46, 25:39] = 0
    P.txt(20, 9, '''
...........###....
...###....#HH#....
..#HH##..#HH#.....
...#HHH##HHH#.....
....#HHHHHHHH##...
''', H='#a85a2c')
    P.ojo(25, 27.4, 1.8, 5.2), P.ojo(33, 27.4, 1.8, 5.2)
    a, b = '#5c78cc', '#40589f'
    D = Cel()                                                 # la manta por detrás
    D.pieza(D.pol([(23, 38), (40, 38), (46, 46), (48, 64), (45, 66), (19, 66), (16, 64), (18, 46)]), b, None)
    F = Cel()
    for s_ in (-1, 1):
        x = 31.6 + s_ * 4.6
        m = F.pieza(F.pol([(x - s_ * 1.6, 38), (x + s_ * 4, 37.6), (x + s_ * 10.4, 43), (x + s_ * 12.6, 52), (x + s_ * 13, 63), (x + s_ * 11, 66), (x + s_ * 5.4, 66), (x + s_ * 4.4, 54), (x + s_ * 1.4, 45)]), a, (2, 2) if s_ > 0 else (1, 2))
        for q in ([(x + s_ * 8, 46), (x + s_ * 9, 63)], [(x + s_ * 5, 44), (x + s_ * 7, 56)]):
            F.pon(F.lin(q, 1) & m, b)
        F.pon(F.lin([(x + s_ * 4, 39), (x + s_ * 9, 43.6)], 1) & m, '#7f98e0')
    for x, y in ((20, 50), (23, 60), (43, 49), (41, 60), (19, 58), (45, 57)):
        F.px(x, y, '#ffe07a')
    T_ = Cel()                                                # la taza
    T_.pieza(T_.rec(27.6, 42, 9, 8), '#fff4e0', (1, 1), k=.84), T_.pon(T_.rec(28, 42, 8, 1), '#6a3c28')
    for x, y in ((30, 45), (33, 45)):
        T_.px(x, y, '#e8456a')
    T_.pon(T_.rec(30, 46, 4, 1) | T_.rec(31, 47, 2, 1), '#e8456a')
    return monta(D, M, P, F, T_, puno(20, 42), puno(35, 42, espejo=True))


def zeta(L, x, y, n):
    m = L.rec(x, y, n, 1) | L.rec(x, y + n - 1, n, 1)
    for i in range(n):
        m |= L.rec(x + n - 1 - i, y + i, 1, 1)
    L.pieza(m, '#ffffff', None)


def siesta():
    M = base('#8f86d4', '#8f86d4', '#f0ecf8', gorro='#c8563c', pelo='#c8802e', liso=True, ojos=False)
    for x in (24.6, 32):                                      # ojos cerrados
        M.ojo(x, 30, 1, 1), M.ojo(x + 1, 31, 2.4, 1), M.ojo(x + 3.4, 30, 1, 1)
    M.txt(27, 34, "rrr\nrrr", r='#9a4038')
    L = Cel()
    L.pieza(L.eli(20.6, 32.6, 3, 3), '#b4e6f8', (1, 1), k=.86), L.px(19, 31, '#ffffff', 1, 2)          # la pompa
    zeta(L, 11, 24, 4), zeta(L, 8, 14, 5)
    A = Cel()
    m = A.pieza(A.pol([(15, 40), (19, 41.6), (26, 40.4), (32, 40), (38, 40.4), (45, 41.6), (49, 40), (47.4, 45), (47, 49), (47.4, 53), (49, 58), (45, 56.4), (38, 57.6), (32, 58), (26, 57.6), (19, 56.4), (15, 58), (16.6, 53), (17, 49), (16.6, 45)]), '#fbfbff', (2, 3), k=.88)
    for x in (21, 26, 38, 43):
        A.pon(A.rec(x, 38, 1, 24) & m, '#9cc0ea')
    A.pon(A.lin([(28, 45), (31, 47), (30, 50)], .8) & m, '#d4d8ee'), A.pon(A.lin([(36, 44), (34, 46)], .8) & m, '#d4d8ee')
    for x, y in ((14, 39), (49, 39), (14, 58), (49, 58)):
        A.pieza(A.oct(x, y, 1.6, 1.6, .3), '#9cc0ea', None)
    B = Cel()
    manga(B, [(25.6, 40.6), (21.4, 44), (25, 47)], '#8f86d4', 4.6), manga(B, [(38, 40.6), (42.4, 45), (38.6, 49)], '#8f86d4', 4.6)
    return monta(M, A, B, L, puno(24, 43, espejo=True), puno(31, 46))


def cobertura():
    p = '#b07a52'
    M = base('#e8923a', '#55706c', '#7a4c30', gorro='#2f8f84', pelo='#4a3430', piel=p)
    M.txt(27, 34, ".rrr.\nr...r", r='#6a2c28')
    M.g[39:48, 15:25] = 0
    D = Cel()
    D.pieza(D.oct(11, 12, 8, 15, .8), '#4a4e64', (1, 1)), D.pon(D.rec(12, 14, 6, 10), '#d4f0f6')     # el móvil
    for i, h in enumerate((2, 4, 6)):
        D.pon(D.rec(12 + i * 2 + .1, 23 - h, 1, h), '#a4b8c0')
    D.pon(D.lin([(12.6, 15.6), (17.4, 21.4)], 1.2) | D.lin([(17.4, 15.6), (12.6, 21.4)], 1.2), '#e23c30')
    B = Cel()
    m = manga(B, [(26, 41.4), (19, 40), (16, 34)], '#e8923a', 4.8)
    cuadros(B, m, '#e8923a', .4)
    S_ = Cel()                                                # gotas de sudor
    for x, y in ((45, 28), (47, 33)):
        S_.pieza(S_.rec(x, y, 1, 2), '#a8e4f8', None)
    return monta(D, M, B, S_, puno(11, 25, p))


def cunado():
    M = base('#4f9f68', '#c8ac7c', '#6a4a3a', liso=True, ojos=False, pelo='#4a3228')
    M.txt(26, 38, """
##LLssLL##
AaLLssLLaA
AAaLLLLaAA
AAAaLLaAAA
AAAAaaAAAA
AAAAaAAAAA
AAAAaAAAAA
aAAAAAAAAA
aaAAAAAAaa
aaaaaaaaaa
##########
bbbGGGgbbb
""", A='#58ab72', a='#3a7a50', L='#eef4e8', s=PAN, G='#f0c050', g='#c8862c', b='#6a4630')
    sin_gorro(M, 28)
    M.g[28:38, 18:46] = 0
    M.txt(18, 11, """
...........########.......
.......#####HHHHHH###.....
.....###HHllllHHHHHH##....
....##HHllHHHHHHHHHHH##...
...##HHllHHHHHHHHHHHHH##..
...#HHlHHHHHHHHhHHHHHHH#..
...#HllHHHHHHhhHHHHHhHH#..
...#HlHHHHHhhHHHHHhhHHh#..
...##HHHHhhhHHHHhhHHHhh#..
....#hhhhhHHHhhhHHHHhhh#..
....####hhhhhhhhHHHhhhh#..
....#ssss######shHHhhhh#..
....#SSSSSSSSSSSshHhhhh#..
....#SSSSSSSSSSSSshhhhh#..
....#SSSSSSSSSSSSShhhhh#..
....#SSSSSSSSSSSSSSShhh#..
....#GGGGGGGGGGGG##hhh##..
...#cwcccc#cwcccc####SS#..
...#ccwccc#ccwccc#SSSsS#..
...#cccccc#cccccc#SSssS#..
....#cccc#S#cccc#SSSSS##..
....#S###SSS####SSSs###...
....#SSSSSSSSSSSSSSs#.....
....#SSSSSSSSSSSSSss#.....
....##SSSrrrrrSSSss##.....
.....##SSSSSSrSSss##......
......#############.......
""", H='#5a3a2a', h='#3a241e', l='#94694a', S=PAN, s=SOM, G='#f0c050', c='#2c4a7a', w='#9cd0f0', r='#a0503f')
    P = Cel()
    P.pon(P.lin([(26, 36.4), (20, 37.6)], .9), NEG), P.pon(P.lin([(26.6, 35.4), (20, 36.6)], .8), '#f4dca0')
    D = Cel()
    D.pieza(D.pol([(12.6, 24), (20.4, 24), (19.6, 38), (13.4, 38)]), '#f4b83a', (2, 1), (1, 1)), D.pieza(D.oct(12, 21, 9, 4, 1), '#fffaf0', (1, 1), k=.86)
    for x, y in ((15, 29), (17, 32), (15, 34)):
        D.px(x, y, '#ffe48a')
    B = Cel()
    manga(B, [(26, 41.4), (20.6, 43.6), (17.4, 40.6)], '#4f9f68', 4.6)
    return monta(B, D, M, P, puno(12, 33))


def botijo():
    M = base('#3f93b0', '#4c5490', '#8a5230', gorro='#8a5a3c', pelo='#a8602c', ojos=False)
    for x in (24.6, 32):
        M.ojo(x, 30, 1, 1), M.ojo(x + 1, 29, 2.4, 1), M.ojo(x + 3.4, 30, 1, 1)
    M.txt(26, 33, "rrrrr\n.rWr.", r='#9a4038', W='#ffffff')
    b = '#d98a50'
    L = Cel()
    L.pieza(L.eli(14, 45, 5.4, 5) & ~L.eli(14, 45, 2.8, 2.6), b, (1, 1)), L.pieza(L.pol([(18, 48), (22, 43), (24, 44.6), (21.6, 50)]), b, None), L.pieza(L.rec(7, 45, 4, 4), b, None)
    m = L.pieza(L.pol([(8, 51), (11, 48), (18, 48), (21.6, 51), (22.6, 56), (20.6, 61), (18, 62.6), (11, 62.6), (8.4, 61), (6.6, 56)]), b, (2, 3), (1, 1))
    L.pon(L.rec(5, 53, 20, 1) & m, '#fbe4b8'), L.pon(L.rec(5, 55, 20, 1) & m, '#fbe4b8'), L.px(9, 51, '#fbe4b8', 2, 1)
    B = Cel()
    cuadros(B, manga(B, [(26, 41), (23.6, 47), (20.6, 52)], '#3f93b0'), '#3f93b0', .4)
    return monta(M, L, B, puno(14, 50))


def tractor():
    M = sin_boina(base('#4f74b8', '#6a5444', '#6a4430', pelo='#c0602c', tirantes='#e0a83c'))
    G = Cel()
    c = '#f0b83c'
    m = G.pieza(G.pol([(19.6, 24), (19.6, 18), (22.6, 13.4), (28, 11), (35, 11), (41, 14), (44, 19.6), (44.4, 26.6), (40, 24.6), (34, 23), (26, 23)]), c, (3, 3))
    G.pon(G.pol([(23, 15), (28, 12), (31, 12), (25, 16), (22, 21), (20.6, 21)]) & m, cla(c, .35)), G.pon(G.lin([(32, 11), (32.6, 22)], .8) & m, osc(c, .8))
    G.pieza(G.pol([(12.6, 23.4), (18, 21), (27, 21), (34, 23), (32, 26), (24, 25.4), (17, 26), (12.6, 26)]), '#d8402e', (1, 1)), G.pieza(G.oct(30.4, 9, 3.6, 2.6, .6), '#d8402e', None)
    G.pieza(G.rec(24, 15, 7, 5), '#fff3d6', None), G.pon(G.rec(25, 17, 5, 1) | G.rec(28, 16, 2, 1), '#3f8a4a'), G.px(25, 18, NEG, 2, 1), G.px(29, 18, NEG)
    E = Cel()
    E.pon(E.lin([(27, 35), (20.6, 36.6)], 1.8), NEG), E.pon(E.lin([(27, 35), (20.6, 36.6)], .9), '#a8c84a')
    R = Cel()
    for q in ([(31.6, 50), (31.6, 57)], [(31.6, 50), (24.4, 47)], [(31.6, 50), (38.8, 47)]):
        R.pieza(R.lin(q, 2), '#8a90a8', (1, 0))
    a = R.pieza(R.eli(31.6, 50, 10.4, 9.4) & ~R.eli(31.6, 50, 7.8, 6.8), '#4a4860', (1, 1))
    R.pon(R.lin([(24, 45), (28, 41.8), (33, 41.4)], .9) & a, '#7a7894'), R.pieza(R.oct(29.4, 48, 4.4, 4.4), '#d8402e', (1, 1))
    B = Cel()
    for q in ([(26, 41), (20.6, 44), (20.6, 47)], [(38, 41), (43.4, 44), (43, 47)]):
        cuadros(B, manga(B, q, '#4f74b8'), '#4f74b8', .4)
    M.g[39:53, 37:47] = 0
    return monta(M, G, E, B, R, puno(16, 45), puno(38, 45, espejo=True))


def gallina():
    p = '#d9a06e'
    M = sin_boina(base('#e0803a', '#7a5c40', '#6a4430', pelo='#4a3430', tirantes='#4a6e40', piel=p))
    M.txt(27, 34, "r..\nrrr", r='#8a3830')
    G = Cel()
    c, d = '#eec660', '#c08a34'
    m = G.pieza(G.pol([(23, 22), (23.6, 13), (27, 9.6), (35, 9.6), (39.4, 13), (41, 22)]), c, (2, 1))
    for x in (26, 29, 32, 35):
        G.pon(G.rec(x, 11, 1, 6) & m, d, .6)
    G.pieza(G.pol([(23, 17), (40.6, 17), (41, 21), (22.8, 21)]), '#c8402e', (2, 1))
    m = G.pieza(G.pol([(10, 22.6), (17, 20.6), (30, 20), (45, 20.6), (53, 24), (49, 27.4), (40, 26), (30, 24), (20, 25), (13, 26)]), c, (1, 2), (1, 1))
    for x in range(13, 52, 4):
        G.pon(G.rec(x, 19, 1, 9) & m, d, .6)
    b = '#fdf6ea'
    H = Cel()
    for q in ([(20, 48), (25.4, 40.6), (25, 51)], [(21, 51), (28, 46), (25, 55)]):
        H.pieza(H.pol(q), b, (1, 1), k=.84)
    H.pieza(H.pol([(7, 49), (12, 47), (18, 47), (24, 50), (24.6, 55), (21, 60), (12, 60.6), (7.4, 56)]), b, (2, 2), k=.86)
    H.pieza(H.pol([(6.6, 52), (6, 43), (8, 39.6), (12, 39), (14.4, 42), (14.8, 50)]), b, (1, 0), k=.9), H.pon(H.rec(8, 48, 6, 6), b)
    H.pieza(H.pol([(7, 39), (7, 36), (8.6, 37), (10, 35), (11.4, 37), (13, 36), (13, 39)]), '#e0402e', (0, 1)), H.pieza(H.pol([(6, 42), (2.4, 44), (6, 45.6)]), '#f4a830', None), H.pon(H.rec(5.6, 46, 2, 3), '#e0402e')
    H.pon(H.rec(8, 42, 1, 2), NEG), H.pieza(H.pol([(12, 52), (18, 51), (21.6, 53.6), (17, 57), (13, 55.6)]), b, (1, 1), k=.84)
    for x in (12, 17):
        H.pieza(H.rec(x, 61, 1, 3), '#f4a830', None)
    B = Cel()
    cuadros(B, manga(B, [(26, 41), (25, 47), (21, 53)], '#e0803a'), '#e0803a', .4)
    return monta(M, G, H, B, puno(14, 51, p))


def migas():
    M = base('#b8566e', '#5e6284', '#5a4038', gorro='#8a4a80', pelo='#b0602e')
    M.txt(22, 32, """
#hSSSSSSSSSSSSSh#
#HHSHHHHHHHSSSHh#
#HHHHHHHHHHHHHHh#
#hHHHHWWWWHHHHhh#
##HHHHhrrhHHHHh##
.#hHHHHHHHHHHhh#.
.##hHHHhHHhHhh##.
..##hHHhHhhHh##..
...##hhHhhhh##...
....########.....
""", S=PAN, H='#b0602e', h='#7c3f20', W='#ffffff', r='#8a2a30')
    M.g[39:53, 37:47] = 0
    D = Cel()
    m = D.pieza(D.pol([(27, 43), (37, 43), (39.6, 50), (40, 61), (25, 61), (25.4, 50)]), '#fbf0da', (2, 1), k=.86)
    D.pon(D.rec(29, 55, 7, 1) & m, '#d8c8b0')
    B = Cel()
    cuadros(B, manga(B, [(25.6, 41), (18.4, 45), (15, 48.6)], '#b8566e'), '#b8566e', .4), cuadros(B, manga(B, [(38, 41), (45, 43.6), (44, 46)], '#b8566e'), '#b8566e', .4)
    S_ = Cel()
    S_.pieza(S_.lin([(20, 54), (8, 51)], 2.4), '#6a4630', (0, 1))
    S_.pieza(S_.pol([(17, 53), (46, 53), (43.6, 59), (40, 60.6), (23, 60.6), (19.4, 59)]), '#4a4860', (3, 2)), S_.pon(S_.rec(18, 53, 27, 1), '#6e6c88')
    m = S_.pieza(S_.pol([(20, 53), (22, 50), (27, 48.4), (31, 47.4), (36, 48.4), (41, 50.4), (43.4, 53)]), '#f2c65e', (2, 1), (1, 1))
    r = np.random.default_rng(8)
    ys, xs = np.nonzero(m)
    for i in range(20):
        k = r.integers(len(ys))
        S_.px(xs[k], ys[k], ['#c83a2e', '#c88a34', '#6a9a3c', '#fdeeb4'][i % 4])
    S_.pieza(S_.lin([(46, 40), (40, 51)], 2), '#a8703c', (1, 0))
    return monta(M, D, B, S_, puno(8, 46), puno(40, 41, espejo=True))


def alcalde():
    M = sin_boina(base('#454468', '#6a6888', '#34303f', pelo='#c8c4d8', liso=True))
    M.txt(26, 38, """
##WWTTWW##
RaWWTTWWaA
RRaWWWWaAA
ARRaWWaAAA
AARRWWaAAA
AAARRWaAAA
AAAaRRaAAA
aAAAaRRAAA
aaAAaaRRaa
aaaaaaaRRR
#######GG#
bbbbbbGggb
""", A='#4c4b74', a='#33325a', W='#faf4e8', T='#c83a44', R='#d8424e', G='#f8d060', g='#d89a30', b='#33303e')
    M.txt(21, 32, """
..WW.SSSSSSSSS.WW.
.WWWWWWWWWWWWWWWWw
.wWWWWWwwWWWWWWWw#
..wwww#rrr#wwwww#.
""".replace('.S', '..'), W='#eeeaf6', w='#b4aec8', S=PAN, r='#a0503f')
    H = Cel()
    c = '#4c4b74'
    m = H.pieza(H.pol([(21.6, 20), (20, 9), (23, 7.4), (39, 7.4), (42.6, 9), (42, 20)]), c, (4, 1))
    H.pon(H.rec(23, 9, 1, 6) | H.rec(24, 9, 1, 3), '#7c7aa8')
    H.pieza(H.pol([(20.8, 15.6), (42.2, 15.6), (42, 20), (21, 20)]), '#d8424e', (4, 1))
    m = H.pieza(H.pol([(17.4, 20.4), (21, 19.4), (30, 20), (42, 19.6), (49.6, 22), (48, 25.6), (40, 25), (30, 23), (21, 23.6), (18, 23.4)]), c, (1, 2), (1, 1))
    G = Cel()                                                 # monóculo
    G.pon(G.oct(31, 26, 6, 7) & ~G.oct(32, 27, 4, 5), '#f0b83c'), G.pon(G.lin([(36.4, 32), (38, 36), (37, 39)], .8), '#f0b83c')
    V_ = Cel()                                                # vara de mando
    V_.pieza(V_.rec(15, 28, 2, 40), '#8a4430', (1, 0)), V_.pieza(V_.eli(16, 25, 3.6, 3.6), '#f0b83c', (1, 2), (1, 1)), V_.pieza(V_.rec(14, 29, 4, 1.6), '#f0b83c', None)
    for s_ in (-1, 1):
        V_.pieza(V_.pol([(16, 32), (16 + s_ * 2.6, 32), (16 + s_ * 4, 39), (16 + s_ * 1, 37.4)]), '#d8424e', (1, 0))
    M.g[39:48, 13:21] = 0
    B = Cel()
    manga(B, [(26, 41.4), (20, 43.6)], '#4c4b74', 4.4)
    M2 = monta(V_, B, M)
    return monta(M2, G, H, puno(11, 40))


def mistica():
    p = '#d99c6c'
    P = Muneco()
    melena(P, '#4a3f68', '#2f2746', '#6f629a')
    m = (P.g[..., 0] > 190) & (P.g[..., 1] > 90)
    P.color(m, p, .8)
    P.g[:20] = 0
    P.ojo(25.2, 28), P.ojo(33, 28)
    R = Cel()
    a = '#8456b8'
    for q in ([(25, 64.6), (31, 64.6), (31, 68), (23.6, 68)], [(34, 64.6), (40, 64.6), (41.4, 68), (34, 68)]):
        R.pieza(R.pol(q), '#f0b83c', (0, 1))
    m = R.pieza(R.pol([(27, 38), (37, 38), (39, 46), (42, 56), (43.6, 64.4), (21, 64.4), (22.6, 56), (25.6, 46)]), a, (3, 1), (1, 0))
    for q in ([(27, 50), (25, 62)], [(32, 54), (32, 62)], [(37, 50), (39, 62)]):
        R.pon(R.lin(q, 1) & m, osc(a, .76))
    R.pieza(R.pol([(21, 61.4), (43, 61.4), (44, 65), (20.6, 65)]), '#f0b83c', (2, 1))
    R.pieza(R.pol([(26.6, 38), (37.6, 38), (35, 41.6), (32, 43), (29, 41.6)]), '#f0b83c', (1, 1)), R.px(32, 41, '#48d0a8')
    B = Cel()
    manga(B, [(26, 41), (20.6, 46), (23.6, 51)], a, 4.8), manga(B, [(38, 41), (43.4, 46), (40.6, 51)], a, 4.8)
    O = Cel()
    b = O.pieza(O.eli(32, 50, 7, 6.8), '#74ccf0', (2, 3), k=.8)
    O.pon(O.pol([(25, 51), (28, 48.6), (32, 51), (36, 48.6), (39, 51), (37, 56), (28, 56)]) & b, '#a99aec')
    O.px(28, 46, '#ffffff', 3, 1), O.px(27, 47, '#ffffff', 1, 2), O.px(35, 47, '#ffffff'), O.px(33, 53, '#ffffff')
    T_ = Cel()
    c = '#d8424e'
    t = T_.pieza(T_.pol([(19.6, 24), (17.4, 19.6), (19, 15), (24, 11.4), (31, 10), (39, 11.4), (44, 15), (46, 20), (44.6, 25), (39, 22), (32, 21), (25, 22)]), c, (3, 3))
    for q in ([(19, 20), (24, 14.6), (30, 11)], [(23, 22), (29, 16), (36, 12)], [(31, 21), (37, 17), (43, 15.6)]):
        T_.pon(T_.lin(q, 1) & t, osc(c, .66))
    for q in ([(21, 17.4), (26, 13)], [(27, 17), (32, 13)]):
        T_.pon(T_.lin(q, .9) & t, cla(c, .3))
    T_.pieza(T_.pol([(18.6, 22), (25, 19.6), (32, 19), (39, 19.6), (45, 22), (45, 26), (39, 23.4), (32, 22.6), (25, 23.4), (18.6, 26)]), '#f0b83c', (1, 1), (0, 1))
    T_.pieza(T_.pol([(30, 14), (29.6, 8), (32.6, 5), (35, 8), (34, 14)]), '#58c4d0', (1, 1), (1, 1)), T_.pieza(T_.pol([(32, 13), (35, 17), (32, 21.6), (29, 17)]), '#48d0a8', (1, 1)), T_.px(31, 16, '#ffffff')
    for x in (21, 40):
        T_.pieza(T_.oct(x, 34, 3, 3, .8), '#ffd35c', None)
    X = Cel()
    for x, y in ((14, 40), (49, 38), (50, 54), (12, 56)):
        X.px(x, y - 1, '#ffe88a', 1, 3), X.px(x - 1, y, '#ffe88a', 3, 1)
    return monta(X, R, P, R_frente(R), B, O, T_, puno(20, 47, p), puno(35, 47, p, espejo=True))


def R_frente(R):
    """La túnica por delante de la melena, sin las mangas."""
    L = Cel()
    L.a = R.a.copy()
    return L


def celestino():
    F = Cel()
    cara(F, PAN, ojos='', oreja=False)
    F.px(24, 33, '#f8a898', 2, 1), F.px(35, 33, '#f8a898', 2, 1), F.pon(F.rec(28, 35, 3, 1), '#b05848')
    E = Muneco().ojo(25.2, 28).ojo(33, 28)
    A = Cel()
    for s_ in (-1, 1):
        x = 32 + s_ * 5
        for i, (a, b) in enumerate(((17, 33), (20, 39), (17, 46))):
            m = A.pieza(A.pol([(x, 42 + i * 1.6), (x + s_ * a * .5, b - 2.4), (x + s_ * a * .85, b - 2.6), (x + s_ * a, b), (x + s_ * a * .95, b + 3), (x + s_ * a * .6, b + 5.6), (x, 48 + i)]), '#ffffff', (1, 2), k=.88)
    L = Cel()
    for x in (27, 34.6):
        L.pieza(L.rec(x, 57, 4.4, 6), PAN, (1, 0), k=.86)
    for q in ([(34.6, 62), (41, 62), (43, 64.6), (43, 68), (34.6, 68)], [(25, 62), (31.6, 62), (31.6, 68), (23, 68), (23, 64.6)]):
        L.pieza(L.pol(q), '#c8843c', (1, 2), (1, 1))
    m = L.pieza(L.pol([(27, 38), (37, 38), (38, 45), (41.6, 58.6), (22.4, 58.6), (26, 45)]), '#fffaf0', (2, 1), k=.86)
    for q in ([(27, 49), (26, 57)], [(31, 50), (31, 57)], [(36, 49), (37, 57)]):
        L.pon(L.lin(q, 1) & m, '#dccfdc')
    L.pon(L.rec(18, 57, 28, 2) & m, '#f0b83c'), L.pieza(L.pol([(26.6, 38), (30, 38), (39, 46.4), (39.6, 49.6)]) & m, '#e8506e', None, borde=False)
    H = Cel()
    y_ = '#f6c848'
    for x, y, r in ((21.4, 31, 3), (42, 31.4, 3), (20, 25.6, 3.6), (43.4, 26, 3.6), (22.4, 19.6, 4), (41.4, 19.8, 4), (28, 16, 4.4), (35.8, 16, 4.4), (25, 23.4, 3.2), (31.6, 21.6, 3.8), (38, 23.4, 3.2)):
        H.pieza(H.eli(x, y, r, r), y_, (1, 1)), H.px(x - r * .5, y - r * .5, '#ffe9a0', 2, 1)
    H.pon(H.eli(32, 8.6, 8, 2.6) & ~H.eli(32, 8.6, 6, 1.2), '#fff0a0')
    B = Cel()
    manga(B, [(26, 41), (20.4, 44)], PAN, 4, .86), manga(B, [(38, 41), (45, 43.6)], PAN, 4, .86)
    P = [(51.6 - 5.6 * t * t, 44 + t * 15) for t in np.linspace(-1, 1, 11)]
    B.pon(B.lin([P[0], P[-1]], 1), '#fff8e0'), B.pieza(B.lin(P, 2), '#b8742e', (1, 0))
    for q in (P[0], P[-1]):
        B.pieza(B.eli(*q, 1.4, 1.4), '#f0b83c', None)
    B.pieza(B.lin([(17, 27), (17, 60)], 1.6), '#b8742e', None), corazon(B, 17, 24, 1.7)
    for y in (56, 59):
        B.pieza(B.pol([(14, y + 2), (17, y), (20.4, y + 2), (20.4, y + 4), (17, y + 2.4), (14, y + 4)]), '#58c4d0', None)
    return monta(A, L, F, E, H, B, puno(13, 40), puno(46, 40, espejo=True))


# ---------- la manada
def recontorno(g):
    """Vuelve a cerrar el contorno donde se ha quitado algo."""
    v = (g[..., 3] > 0) & (g[..., :3].max(2) >= 58)
    e = nd.binary_dilation(v, np.ones((3, 3))) & ~(g[..., 3] > 0)
    g[e] = (*NEG, 255)
    n = (g[..., 3] > 0) & ~v                                  # y borra el contorno que ya no rodea nada
    g[n & ~nd.binary_dilation(v, np.ones((3, 3)))] = 0
    return g


def lobo(pelo, claro='#fbe3c8', tela=None, tenedor=False, cuchillo=False):
    g = molde('lobo')
    for x in (23, 24, 25):
        g[21, x] = g[21, 27]
    if not tenedor:
        g[28:41, 5:13] = 0
        g[50:53, 11:16] = 0
        g[49, 9:12] = 0
    if not cuchillo:
        g[28:32, 46:] = 0
        g[32:37, 44:] = 0
        g[36:41, 41:] = 0
        g[50:54, 40:45] = 0
        t = g[28:41, 42:]                                     # restos de la hoja
        t[(t[..., 0] > 150) & (t[..., 1] > 140)] = 0
    M = Muneco(g)
    d = g[..., :3].astype(int)
    r, v, b = d[..., 0], d[..., 1], d[..., 2]
    yy, xx = np.mgrid[0:GH, 0:GW]
    metal = ((xx < 14) & (yy < 41) | (xx > 43) & (yy < 41) | (yy > 49) & (yy < 53) & ((xx < 16) | (xx > 39) & (xx < 45))) & (b > 150)
    paño = (yy >= 39) & (yy < 56) & (xx > 18) & (xx < 34) & ~((xx < 25) & (yy < 46)) & (r > 110) & (r > b + 5)
    lengua = (yy > 37) & (yy < 46) & (xx > 19) & (xx < 26) & (r > 110)
    pelaje = (b > r + 8) & (b > 60) & ~metal
    clara = (r > 190) & (v > 165) & ~paño & ~lengua & ~metal
    if tela:
        k = np.clip((r - v) / 130, 0, 1)[..., None]
        g[paño, :3] = (np.array([255, 243, 222]) * (1 - k) + np.array(hx(tela)) * k)[paño].astype(np.uint8)
    M.color(pelaje, pelo, .9), M.color(clara, claro, .8)
    M.paño, M.lengua = paño, lengua
    recontorno(g)
    return M


IZQ, DER = ((9.4, 30), (13.3, 52.4)), ((48.8, 30), (41.2, 52.4))   # eje que atraviesa cada puño: punta y cabo


def eje(q):
    """Coordenadas propias de un objeto: u cuadros hacia la punta desde el centro del puño, v a los lados."""
    (x0, y0), (x1, y1) = q
    n = np.hypot(x0 - x1, y0 - y1)
    a, b = (x0 - x1) / n, (y0 - y1) / n
    k = (45.4 - y1) / (y0 - y1)
    cx, cy = x1 + (x0 - x1) * k, 45.4
    return lambda p: [(cx + a * u - b * v, cy + b * u + a * v) for u, v in p]


def lleva(tipo, q):
    """Un objeto cogido de verdad: el mango cruza el puño y asoma por debajo."""
    L, t = Cel(), eje(q)
    hueso_ = '#fff3de'
    if tipo == 'muslo':
        L.pieza(L.lin(t([(-6.4, 0), (8, 0)]), 2), hueso_, (1, 0), k=.84)
        for v in (-1.3, 1.3):
            L.pieza(L.eli(*t([(-7, v)])[0], 1.5, 1.5), hueso_, None)
        m = L.pieza(L.pol(t([(5.4, -1.4), (8, -3.6), (12, -4.8), (16, -4.4), (18.6, -2), (18.8, 1.4), (16.4, 4), (12, 4.8), (8, 3.6), (5.4, 1.4)])), '#c46c30', (2, 2), (1, 1))
        L.pon(L.lin(t([(10, -2.4), (15, -2.6)]), 1) & m, '#eaa060')
    if tipo == 'hueso':
        L.pieza(L.lin(t([(-6, 0), (14, 0)]), 2.6), hueso_, (1, 0), k=.84)
        for u in (-7, 15):
            for v in (-1.9, 1.9):
                L.pieza(L.eli(*t([(u, v)])[0], 2.1, 2.1), hueso_, (1, 1), k=.84)
        L.pon(L.lin(t([(-6, 0), (14, 0)]), 1.6), hueso_)
    if tipo == 'cuchillo':
        L.pieza(L.lin(t([(-6.4, 0), (4.6, 0)]), 2.4), '#8a5530', (1, 0))
        m = L.pieza(L.pol(t([(5, -1.8), (13, -1.8), (18, -.4), (19, 1), (13, 2.2), (5, 2)])), '#c4d0e4', (1, 1))
        L.pon(L.lin(t([(6, -.8), (15, -.6)]), .9) & m, '#f4f8ff')
    if tipo == 'peine':
        L.pieza(L.lin(t([(-6.4, 0), (16, 0)]), 2.2), '#38304c', (1, 0))
        for u in np.arange(6, 16.5, 2):
            L.pon(L.lin(t([(u, 0), (u, 3.6)]), 1), '#38304c')
        L.pon(L.lin(t([(6, -.5), (15.6, -.5)]), .8), '#8a80b0')
    if tipo == 'bote':
        L.pieza(L.pol(t([(14, -2), (19, -2), (19, 2), (14, 2)])), '#fff3d6', (1, 0))
        L.pieza(L.pol(t([(-8, -4), (12, -4), (14.4, -2.4), (14.4, 2.4), (12, 4), (-8, 4)])), '#48b8c4', (1, 1), (1, 1))
        L.pon(L.pol(t([(5, -3.4), (11.6, -3.4), (11.6, 3.4), (5, 3.4)])), '#fff3d6')
        L.pon(L.pol(t([(6.4, -2.4), (10, -1.6), (10, 2), (7, 2.4)])), '#f8c63e'), L.pon(L.lin(t([(7, 0), (7, 2)]), .9), '#d08a24')
    return L


def boina_suelta(c, dx, dy):
    g = molde('cazurro')
    d = g[..., :3].astype(int)
    m = (d[..., 2] > d[..., 0]) & (d[..., 2] > 60)
    m[27:] = 0
    m[:, :18] = 0
    e = nd.binary_dilation(m, np.ones((3, 3))) & (g[..., 3] > 0)
    g[~e] = 0
    g[e & ~m] = (*NEG, 255)
    M = Muneco(g)
    M.color(m, c)
    return Muneco().pega(M.g, dx, dy)


def tragon():
    return monta(lleva('muslo', IZQ), lleva('muslo', DER), lobo('#a8703c', tela='#3f7fb8'), boina_suelta('#7a4a8a', -5, 3))


def baboso():
    L = Cel()
    for x in (20, 27):
        L.pon(L.oct(x, 25, 6, 8) & ~L.oct(x + 1, 26, 4, 6), '#f0b83c')
    L.pon(L.rec(26, 28, 1, 1) | L.rec(33, 28, 5, 1), '#f0b83c')
    L.pieza(L.rec(21, 47, 1.6, 5), '#9ce4f8', None), L.pieza(L.oct(20.6, 54, 2.6, 2.6, .8), '#9ce4f8', None)
    return monta(lleva('hueso', DER), lobo('#66627e', tela='#5a9a50', tenedor=True), L).img().transpose(Image.FLIP_LEFT_RIGHT)


def sincenar():
    L = Cel()
    c = '#3f9a90'
    m = L.pieza(L.pol([(20.6, 25), (21, 21), (25, 18), (30, 17), (36, 18), (41, 21), (43.6, 25), (44, 29), (41.6, 28), (37, 23.4), (30, 22), (24, 23.4)]), c, (1, 2), (1, 1))
    for x, y in ((25, 20), (30, 19), (35, 20), (40, 23)):
        L.px(x, y, '#fff3d6')
    L.pieza(L.pol([(43, 26), (48, 24), (47, 27.6), (49, 31), (44, 30)]), c, (1, 1))
    return monta(lleva('hueso', IZQ), lleva('cuchillo', DER), lobo('#c8a468', tela='#8a58b0'), L)


def rubio():
    M = lobo('#ece4ea', '#fffdf8')
    g = M.g
    yy, xx = np.mgrid[0:GH, 0:GW]
    m = (g[..., 3] > 0) & (yy >= 40) & (yy <= 57) & (xx >= 16) & (xx <= 37) & ~((xx >= 18) & (xx <= 25) & (yy <= 45)) & ~((xx >= 34) & (yy <= 41))
    j = '#e8508e'
    g[m] = (*hx(j), 255)
    g[m & (xx >= 35) | m & (yy >= 55)] = (*osc(j, .74), 255)
    g[m & (xx >= 26) & (xx <= 29)] = (*hx('#fff6ea'), 255)
    g[m & ((xx == 25) | (xx == 30)) & (yy < 51)] = (*cla(j, .35), 255)
    g[m & (xx == 24) & (yy > 48) & (yy < 53)] = (*osc(j, .74), 255)
    g[m & (yy == 57)] = (*NEG, 255)
    g[m & (xx == 33) & (yy > 42) & (yy < 51)] = (*NEG, 255)
    g[m & (xx == 19) & (yy > 48) & (yy < 58)] = (*NEG, 255)
    g[(g[..., 3] > 0) & (yy == 46) & (xx >= 19) & (xx <= 25)] = (*NEG, 255)
    for x, y in ((25, 47), (26, 48), (27, 49), (28, 49), (29, 48), (30, 47)):
        g[y, x] = (*hx('#ffc93c'), 255)
    M.txt(26, 50, "#GG#\n#Gg#\n.##.", G='#ffd860', g='#d8902c')
    recontorno(g)
    M.txt(15, 8, """
..........########........
......####YYYYYYYY####....
....##YYYllllYYYYYYYY##...
...#YYYllYYYYYYYYYYYYYy#..
..#YYllYYYYYYYYYYYYYYYyy#.
.#YYlYYYYYYYYYyyYYYYYYyy#.
.#YYlYYYYYYYyyYYYYYYYyyy#.
#YYYYYYYYYyyYYYYYYYyyyy#..
#YYYYYYYyyYYYYYYYyyyyy##..
#yYYYYyyyYYYYYYyyyyyy#....
.#yyyyyy##YYYYyyyyy##.....
..######.#YYYyyyy##.......
.........#yyyyy##.........
.........#####............
""", Y='#f8c63e', y='#d8922a', l='#ffec9c')
    M.txt(19, 26, """
###################
#VLVVVV#VLVVVV####.
#VVLVVV#VVLVVV#....
#VVVVVV#VVVVVV#....
.#VVVV#.#VVVV#.....
..####...####......
""", V='#241f34', L='#94a4d4')
    return monta(lleva('bote', IZQ), lleva('peine', DER), M)


CHUCHOS = {**{k: (lambda k=k: V.recorte(k)) for k in V.ORIG}, 'lobo-1': lambda: tragon().img(), 'lobo-2': baboso, 'lobo-3': lambda: sincenar().img(), 'albino': lambda: rubio().img()}


NUEVOS = {'yayo': yayo_, 'segurata': segurata, 'insomne': insomne, 'alcalde': alcalde, 'mistica': mistica, 'celestino': celestino,
          'cazurro-1': botijo, 'cazurro-2': siesta, 'cazurro-3': tractor, 'cazurro-4': gallina, 'cazurro-5': cunado, 'cazurro-6': migas, 'cazurro-7': cobertura}
TODOS = {**CHUCHOS, **{k: (lambda f=f: f().img()) for k, f in NUEVOS.items()}}

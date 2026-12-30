"""Portada, oficina, cielo, astros, sobre y lacre."""
import numpy as np
from scipy import ndimage as nd
from PIL import Image
from pixel import Lienzo, rampa
from escena import Escena, texto, ancho, plaza
from escena import luna, cielo
from chibi import Cel, NEG, T
from vecindario import recorte
from molde import TODOS

SUELO = (24, 31, 60)


def fundir(E, n):
    a = E.a.astype(float)
    for k in range(n):
        v = ((k + 1) / n) ** 1.3
        a[E.h - n + k, :, :3] = a[E.h - n + k, :, :3] * (1 - v) + np.array(SUELO) * v
    E.a = a.astype(np.uint8)


def portada():
    W, H = 300, 292
    A = Escena(W, H)                                          # luna y montes
    luna(A, 230, 62, 40)
    for y, c, k, s in ((176, '#2f4a7a', 9, 1), (196, '#28406e', 7, 2)):
        r = np.random.default_rng(s)
        A.pinta(A.cur([(-30, y), (50, y - 26), (150, y - 6), (240, y - 30), (330, y - 8), (330, 330), (-30, 330)]), c, vol=.2, tex=.5)
        for i in range(k * 2):
            x, e, q = r.uniform(0, W), r.uniform(.5, .9), y - 8 + r.uniform(-6, 10)
            for j in range(3):
                w = (13 - j * 3.4) * e
                A.pinta(A.pol([(x - w, q - j * 11 * e), (x, q - j * 11 * e - 18 * e), (x + w, q - j * 11 * e)]), c, tex=.8, vol=.6)
    A.png('../img/portada1.png')
    B = cabeza(4, noche=True).transpose(Image.FLIP_LEFT_RIGHT)      # el chucho asomado
    t = Image.new('RGBA', (140, 132))
    t.alpha_composite(B, (4, 132 - B.height))
    t.save('../img/portada2.png', optimize=True)
    E = Escena(W, H)                                          # el pueblo
    E.pinta(E.cur([(-30, 206), (40, 196), (150, 206), (260, 192), (330, 200), (330, 330), (-30, 330)]), '#5f8a6a', vol=.2, tex=.9)
    for x, y, e, c, s in ((10, 212, .9, '#2f7f86', 1), (288, 206, 1, '#2f7f86', 2), (206, 204, .8, '#2a6f7c', 4), (106, 206, .7, '#2a6f7c', 6)):
        E.arbol(x, y, e, c, s)
    # iglesia
    x, y = 158, 222
    E.pinta(E.rec(x - 16, y - 88, 32, 88), '#cdbb98', vol=.4, tex=.6)
    for i, k in enumerate(np.arange(y - 86, y - 4, 8)):
        for a, s in ((x - 16, 1), (x + 16, -1)):
            w = 8 if i % 2 else 5
            E.pinta(E.rec(a if s > 0 else a - w, k, w, 6.6), '#aaa09c', vol=.5)
    E.ventana(x - 6, y - 72, 12, 16, True, True, 34), E.pinta(E.cur([(x - 4, y - 60), (x - 3, y - 67), (x, y - 70), (x + 3, y - 67), (x + 4, y - 60)]), '#a8703f')
    E.pinta(E.eli(x, y - 40, 10, 10), '#6b4028'), E.emite(E.eli(x, y - 40, 7.8, 7.8), '#ffe6a6'), E.plano(E.lin([(x, y - 40), (x, y - 45)], 1.4) | E.lin([(x, y - 40), (x + 4, y - 38)], 1.4), '#3a2230'), E.luz(x, y - 40, 34, .5)
    E.tejado(E.pol([(x - 23, y - 86), (x - 12, y - 98), (x - 1.6, y - 124), (x + 1.6, y - 124), (x + 12, y - 98), (x + 23, y - 86)]), '#a5402f')
    E.pinta(E.rec(x - 1, y - 137, 3, 14), '#f0b030'), E.pinta(E.rec(x - 5, y - 133, 11, 3), '#f0b030')
    for x, y, w, h, t, m, on in ((84, 226, 46, 34, '#a5402f', '#d9c4a0', (1, 0)), (184, 226, 50, 36, '#c9762c', '#dccaa6', (1, 1)), (244, 224, 44, 34, '#7a3a64', '#cfae8c', (0, 1))):
        E.casa(x, y, w, h, t, m, on, 7)
    E.adoquin(E.cur([(-30, 256), (60, 238), (150, 244), (250, 236), (330, 246), (330, 330), (-30, 330)]), '#8b90a8')
    for x, y, w, h, t, m, on in ((16, 262, 52, 38, '#3f5f94', '#d6b89a', (1, 1)), (122, 264, 54, 40, '#a5402f', '#dfd0ae', (1, 0)), (232, 262, 54, 40, '#2f8088', '#d9c4a0', (1, 1))):
        E.casa(x, y, w, h, t, m, on, 7)
    E.farola(97, 270, 48), E.farola(206, 270, 48)
    for k in ((8, 268), (74, 272), (184, 272), (292, 270)):
        E.mata(*k)
    x, q = 259, 196                                           # gato en el tejado
    E.pinta(E.cur([(x - 9, q), (x - 8, q - 6), (x, q - 8), (x + 6, q - 6), (x + 6, q)]), '#4a4460'), E.pinta(E.eli(x - 9, q - 8, 4.6, 4), '#4a4460')
    E.pinta(E.pol([(x - 13, q - 10), (x - 12, q - 15), (x - 9, q - 11)]), '#4a4460'), E.pinta(E.pol([(x - 9, q - 11), (x - 6, q - 15), (x - 5, q - 10)]), '#4a4460')
    E.emite(E.rec(x - 12, q - 9, 1, 2) | E.rec(x - 8, q - 9, 1, 2), '#ffd35c'), E.pinta(E.lin([(x + 6, q - 3), (x + 11, q - 8), (x + 9, q - 14)], 2.4), '#4a4460')
    E.iluminar(), fundir(E, 34)
    E.png('../img/portada3.png')
    t = Image.new('RGBA', (W, H), (18, 26, 54, 255))
    t.alpha_composite(A.img()), t.alpha_composite(Image.open('../img/portada2.png').convert('RGBA'), (-4 + 4, 104)), t.alpha_composite(E.img())
    return t


def oficina():
    W, H = 300, 215
    E = Escena(W, H)
    E.tablas(E.rec(0, 0, W, H), '#6f8a64', 15)
    E.pinta(E.rec(0, 118, W, 5), '#8a5733'), E.tablas(E.rec(0, 123, W, 90), '#7a4a2c', 15)
    E.pinta(E.rec(12, 44, 66, 92), '#6b3f24')
    r = np.random.default_rng(3)
    for y in (48, 78, 108):
        E.pinta(E.rec(15, y, 60, 25), '#3a2230', vol=.1)
        x = 17
        while x < 70:
            w, h = r.integers(4, 9), r.integers(14, 23)
            E.pinta(E.rec(x, y + 25 - h, w, h), ['#d8453a', '#f0b030', '#4aa8a4', '#efe2c4', '#7a5aa0', '#6f8a44'][r.integers(6)], vol=.5)
            E.px(x + 1, y + 28 - h, '#fff3d6', w - 2, 1)
            x += w + 1
    E.pinta(E.eli(256, 66, 20, 20), '#6b3f24'), E.pinta(E.eli(256, 66, 16.4, 16.4), '#fff3d6', vol=.3)
    E.plano(E.lin([(256, 66), (256, 55)], 1.8) | E.lin([(256, 66), (264, 70)], 1.8), '#3a2230')
    E.pinta(E.rec(222, 96, 64, 28), '#8a5733'), E.pinta(E.rec(225, 99, 58, 22), '#f4ead0', vol=.2)
    texto(E, 254 - ancho('VUELVA') // 2, 103, 'VUELVA', '#b5321f'), texto(E, 254 - ancho('MAÑANA') // 2, 112, 'MAÑANA', '#b5321f')
    E.farolillo(104, 58, '#ffae4a', 84, .7, 1.7), E.farolillo(200, 58, '#ffae4a', 84, .7, 1.7)
    n = 10
    for i in range(n):
        m = E.rec(i * 30, 0, 30, 24) | E.eli(i * 30 + 15, 24, 14.8, 8)
        E.pinta(m, '#d8453a' if i % 2 == 0 else '#efe2c8', vol=.5, sig=3)
    E.sombra(E.rec(0, 32, W, 5), .3)
    f = np.asarray(TODOS['alcalde']().resize((59 * 3, 72 * 3), 0))
    y0, x0 = 22, 60
    f = f[:E.a.shape[0] - y0]
    m = f[..., 3] > 0
    zona = E.a[y0:y0 + f.shape[0], x0:x0 + f.shape[1]]
    zona[m] = f[m]
    E.pinta(E.rec(-4, 152, W + 8, 9), '#b87a44', vol=.5), E.tablas(E.rec(0, 161, W, 60), '#8a5733', 18)
    E.sombra(E.rec(0, 161, W, 4), .4)
    for x, y, a in ((36, 138, -3), (56, 142, 2)):
        E.pinta(E.pol([(x, y), (x + 26, y + a), (x + 28, y + 22 + a), (x + 2, y + 22)]), '#f8f0dc', vol=.2)
        for k in (5, 9, 13):
            E.px(x + 5, y + k, '#a8a0b0', 16, 1)
        E.pinta(E.eli(x + 21, y + 17, 3, 3), '#d8453a')
    E.pinta(E.eli(214, 156, 13, 3.4), '#6b3f24'), E.pinta(E.cur([(203, 154), (205, 146), (214, 142), (223, 146), (225, 154)]), '#f0b030', vol=1.4), E.pinta(E.eli(214, 141, 2.4, 2.4), '#f0b030')
    E.pinta(E.rec(248, 150, 22, 7), '#d8453a'), E.pinta(E.lin([(259, 149), (259, 140)], 5), '#8a5733'), E.pinta(E.eli(259, 137, 5.4, 5), '#a8703f')
    E.iluminar((.78, .74, .84))
    return E.png('../img/oficina.png')


def cielos():
    W, H = 135, 270
    E = Escena(W, H)
    cielo(E, '#0e1532', '#34497e', H)
    r = np.random.default_rng(8)
    for i in range(46):
        x, y = r.integers(2, W - 3), r.integers(3, 190)
        E.px(x, y, ['#8fa0d0', '#fff3d6', '#c8d4f4'][i % 3])
        if i % 9 == 0:
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                E.px(x + a, y + b, '#7f90c4')
    E.pinta(E.cur([(-20, 224), (30, 208), (80, 220), (160, 202), (160, 300), (-20, 300)]), '#2c3f76', borde=False, vol=.3)
    E.pinta(E.cur([(-20, 242), (40, 234), (90, 246), (160, 232), (160, 300), (-20, 300)]), '#202e5c', borde=False, vol=.3)
    E.png('../img/noche.png')
    D = Escena(W, H)
    cielo(D, '#7cc4dc', '#ffe2a0', H)
    for x, y, e in ((26, 52, 1), (104, 88, .8), (48, 150, .7)):
        for a, b, q in ((0, 0, 9), (10, -5, 11), (22, 0, 9), (11, 3, 12)):
            D.pinta(D.eli(x + a * e, y + b * e, q * e, q * .7 * e), '#fff4e0', borde=False, vol=.7)
    D.pinta(D.cur([(-20, 222), (30, 206), (80, 218), (160, 200), (160, 300), (-20, 300)]), '#b8c060', borde=False, tex=.6)
    D.pinta(D.cur([(-20, 240), (40, 232), (90, 244), (160, 230), (160, 300), (-20, 300)]), '#e0a840', borde=False, tex=.9)
    D.png('../img/dia.png')


def astros():
    E = Escena(64, 64)
    m = E.eli(32, 32, 20, 20)
    E.pinta(m, '#f0dca0', sig=4.4, vol=1.1)
    for a, b, q in ((-9, -9, 3.4), (-2, -14, 2), (-12, 6, 2.4), (3, 13, 2.6), (11, -7, 2.8)):
        E.mezcla(E.eli(32 + a, 32 + b, q, q), (190, 150, 90), .5)
    for s in (-1, 1):
        for k, y in ((-3, 30), (-2, 31), (-1, 32), (0, 32), (1, 32), (2, 31), (3, 30)):
            E.px(32 + s * 7 + k, y, '#5a3a30')
    E.plano(E.eli(32, 40, 2, 2.6), '#5a3a30'), E.contorno((70, 60, 90)).img().save('../img/luna.png', optimize=True)
    S = Escena(64, 64)
    for k in range(12):
        a = k * np.pi / 6
        S.pinta(S.pol([(32 + 30 * np.cos(a), 32 + 30 * np.sin(a)), (32 + 21 * np.cos(a + .2), 32 + 21 * np.sin(a + .2)), (32 + 21 * np.cos(a - .2), 32 + 21 * np.sin(a - .2))]), '#ff9a2c')
    S.pinta(S.eli(32, 32, 19, 19), '#ffd34c', sig=4.4)
    for s in (-1, 1):
        S.px(32 + s * 7 - 1, 27, '#4a2a20', 3, 5), S.px(32 + s * 7 - 1, 27, '#ffffff', 1, 2), S.mezcla(S.eli(32 + s * 11, 36, 3, 2), (240, 100, 60), .5)
    S.plano(S.cur([(27, 36), (37, 36), (35, 41), (29, 41)]), '#8f2a1c'), S.contorno((130, 60, 20)).img().save('../img/sol.png', optimize=True)


def redondo(E, w, h, r=5):
    return E.rec(1 + r, 1, w - 2 - 2 * r, h - 2) | E.rec(1, 1 + r, w - 2, h - 2 - 2 * r) | E.eli(1 + r, 1 + r, r, r) | E.eli(w - 1 - r, 1 + r, r, r) | E.eli(1 + r, h - 1 - r, r, r) | E.eli(w - 1 - r, h - 1 - r, r, r)


def huella(E, x, y, c, a):
    E.mezcla(E.eli(x, y + 2, 3.2, 2.6) | E.eli(x - 4, y - 1.6, 1.3, 1.6) | E.eli(x - 1.5, y - 3.6, 1.3, 1.6) | E.eli(x + 1.5, y - 3.6, 1.3, 1.6) | E.eli(x + 4, y - 1.6, 1.3, 1.6), c, a)


def sobre():
    """Sobre visto por detrás: solapa arriba en pico, pliegues que se cruzan y lacre en el centro."""
    W, H = 160, 110
    E = Escena(W, H)
    f = redondo(E, W, H)
    E.pinta(f, '#a8743f', vol=.2)                              # forro, se ve al abrir
    for y in range(8, 60, 9):
        for x in range(10 + (y // 9 % 2) * 7, 156, 14):
            E.mezcla(E.pol([(x, y - 2), (x + 2, y), (x, y + 2), (x - 2, y)]), (240, 190, 110), .45)
    lad = E.cur([(-6, 4), (30, 32), (80, 67), (130, 32), (166, 4), (168, 120), (-8, 120)], 6) & f
    E.pinta(lad, '#ecd3a0', vol=.45, sig=3, tex=.35)
    pico = E.cur([(-4, 112), (30, 84), (72, 58), (80, 55), (88, 58), (130, 84), (164, 112), (80, 130)], 6) & f
    E.mezcla(E.cur([(-4, 109), (30, 81), (72, 55), (80, 52), (88, 55), (130, 81), (164, 109), (80, 130)], 6) & lad & ~pico, (120, 74, 40), .3)
    E.pinta(pico, '#f6e4b8', vol=.5, sig=3, tex=.3, borde=False)
    E.mezcla(E.lin([(6, 100), (34, 80), (72, 59)], 1) & pico | E.lin([(154, 100), (126, 80), (88, 59)], 1) & pico, (255, 250, 226), .75)
    for x, y in ((17, 74), (143, 74)):
        huella(E, x, y, (176, 122, 66), .4)
    E.sombra(f & ~redondo(E, W, H - 3), .22)
    E.contorno((92, 54, 34)).img().save('../img/sobre.png', optimize=True)
    S = Escena(W, 78)
    som = S.cur([(4, 4), (156, 4), (150, 14), (92, 70), (80, 77), (68, 70), (10, 14)], 6)
    S.a[som] = (90, 52, 40, 90)
    m = S.cur([(5, 1.4), (80, 1), (155, 1.4), (156, 8), (128, 34), (91, 66), (80, 72), (69, 66), (32, 34), (4, 8)], 6)
    S.pinta(m, '#f9eac4', vol=.55, sig=3, tex=.3, borde=False)
    S.mezcla(S.lin([(13, 10), (36, 32), (73, 62), (80, 66), (87, 62), (124, 32), (147, 10)], 1.2) & m, (206, 158, 92), .8)
    from scipy import ndimage as nd
    b = m & ~nd.binary_erosion(m)
    S.a[b, :3] = (150, 98, 58)
    Image.fromarray(S.a, 'RGBA').save('../img/solapa.png', optimize=True)
    T = Escena(136, 26)                                       # cinta para el nombre
    for s in (0, 1):
        g_ = lambda p: [(x if s == 0 else 136 - x, y) for x, y in p]
        T.pinta(T.pol(g_([(1, 8), (24, 8), (24, 25), (1, 25), (7, 16.5)])), '#a8283a', vol=.6)
        T.pinta(T.pol(g_([(15, 20), (24, 20), (24, 25)])), '#5e1428', vol=.2)
    T.pinta(T.cur([(15, 3), (68, 1), (121, 3), (121, 20), (68, 18), (15, 20)], 6), '#d8453a', vol=.6, sig=2.4)
    T.mezcla(T.lin([(18, 6), (68, 4), (118, 6)], 1), (255, 214, 150), .6)
    T.contorno((74, 20, 34)).img().save('../img/cinta.png', optimize=True)
    C = Escena(40, 40)
    C.pinta(C.cur([(20, 2), (28, 5), (36, 10), (35, 19), (38, 27), (30, 33), (22, 38), (13, 35), (4, 31), (5, 21), (2, 12), (11, 7)]), '#c23b30', vol=1.3), C.pinta(C.eli(20, 20, 12, 12), '#d8453a')
    C.pinta(C.eli(20, 24, 5, 4), '#8f2413', borde=False)
    for x, y in ((13, 19), (17, 14.6), (23, 14.6), (27, 19)):
        C.pinta(C.eli(x, y, 2.3, 2.6), '#8f2413', borde=False)
    C.contorno().img().save('../img/lacre.png', optimize=True)
    H_ = Escena(32, 30)
    H_.pinta(H_.eli(10, 10, 8, 8) | H_.eli(22, 10, 8, 8) | H_.pol([(2.6, 13), (29.4, 13), (16, 28)]), '#e8456a', sig=3), H_.px(7, 6, '#ffd0dc', 3, 3), H_.contorno().img().save('../img/corazon.png', optimize=True)


def cabeza(e, noche=False):
    """La cabeza del chucho de la referencia, con cuadros de e píxeles."""
    a = np.asarray(recorte('lobo')).copy()
    a[281:] = 0
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    a[(xx < 100) | (xx > 262) & (yy > 195) | (yy > 260) & (xx < 176) | (yy > 268) & (xx < 190)] = 0
    a = a[84:294, 98:303]
    h, w = a.shape[0] // 7, a.shape[1] // 7
    g = np.zeros((h, w, 4), np.uint8)
    for r in range(h):
        for c in range(w):
            q = a[r * 7 + 1:r * 7 + 6, c * 7 + 1:c * 7 + 6].reshape(-1, 4)
            v = q[q[:, 3] > 0]
            if len(v) > 12:
                g[r, c] = np.median(v, 0)
    g = np.pad(g, ((1, 1), (1, 1), (0, 0)))
    v = g[..., 3] > 0
    g[nd.binary_dilation(v) & ~v] = (*NEG, 255)
    if noche:
        g[..., :3] = (g[..., :3] * np.array([.7, .74, .98])).astype(np.uint8)
    g = g.repeat(e, 0).repeat(e, 1)
    if noche:                                                 # de noche le brillan los ojos
        k = e / 7
        for x, y in ((157, 186), (203, 191)):
            g[int((y - 77) * k):int((y - 77 + 33) * k), int((x - 91) * k):int((x - 91 + 13) * k)] = (255, 216, 78, 255)
    return Image.fromarray(g, 'RGBA')


def dedo():
    L = Cel(13, 15)
    p = '#ffcfa2'
    L.pieza(L.rec(4, 12, 6, 3), '#c63a2c', None)
    L.pieza(L.rec(3, 1, 2, 8), p, None)
    L.pieza(L.pol([(3, 6), (8, 6), (8, 7), (11, 7), (11, 11), (10, 12), (4, 12), (1, 9), (1, 8), (3, 8)]), p, (1, 1), k=.86)
    L.pon(L.rec(3, 4, 2, 5), p)
    for x, y in ((5, 5), (7, 6), (9, 7)):
        L.px(x, y, NEG, 1, 3 if x > 5 else 4)
    L.img(4).save('../img/dedo.png', optimize=True)


def icono():
    from escenarios import Fondo, bosque
    E = Fondo(36, 3)
    E.ox = 0
    E.pon(E.todo(), '#1e345c'), E.pon(E.eli(18, 17, 17, 17), '#2c4a70'), E.pon(E.eli(18, 16, 14.6, 14.6), '#f6e6b0')
    for x, y, q in ((10, 8, 2), (26, 7, 1.6), (28, 14, 1.4)):
        E.pon(E.eli(x, y, q, q), '#d8c088')
    for x in (1, 35):
        E.pino(x, 36, 1.1, '#26566a')
    t = E.img(12).crop((0, 0, 432, 432))
    c = cabeza(12)
    t.alpha_composite(c, (432 // 2 - c.width // 2 + 4, 46))
    t.convert('RGB').save('../android/icono.png', optimize=True)


if __name__ == '__main__':
    dedo(), icono()
    a = portada(); b = oficina().convert('RGBA'); cielos(); astros(); sobre()
    p = plaza().png('../img/plaza.png')
    t = Image.new('RGBA', (300 * 2 + 320, 360), (18, 26, 54, 255))
    t.alpha_composite(a, (0, 0)), t.alpha_composite(b, (300, 0)), t.alpha_composite(p, (600, 0))
    for i, n in enumerate(('luna', 'sol', 'sobre', 'lacre', 'corazon')):
        t.alpha_composite(Image.open(f'../img/{n}.png').convert('RGBA'), (300 + [0, 64, 130, 0, 50][i], 225 + [0, 0, 0, 66, 66][i]))
    t.resize((1840, 720), 0).save('/tmp/resto.png')

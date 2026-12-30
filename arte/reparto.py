"""Quién es quién: cada papel con su ropa, su gesto y lo que lleva en las manos."""
import numpy as np
import figuras as f
from figuras import Fig, tr, piel, agarra, abierta, reposo, palma, mechon, manga, rampa

METAL, PALO = '#b4c2d0', '#a8713e'


def base(d, detras=None, antes_cabeza=None):
    L = Fig()
    if detras:
        detras(L)
    if d.get('melena'):
        f.melena(L, d['pelo'], *d['melena'])
    elif d.get('pelo') and d.get('casco', True):
        f.casco(L, d['pelo'], abajo=d.get('casco_y', 80))
    if d.get('falda'):
        f.falda(L, d)
    else:
        f.piernas(L, d)
    f.torso(L, d)
    p = piel(d.get('piel', 'clara'))
    if antes_cabeza:
        antes_cabeza(L, p)
    return L, p


def cabeza(L, d, tras=None):
    m, p = f.cara(L, d)
    if d.get('barba'):
        f.barba(L, d['barba'], d.get('barba_l', 0))
    f.rasgos(L, d, p)
    if d.get('bigote'):
        f.bigote(L, d['bigote'], d.get('bigote_t', 1))
    if d.get('peinado'):
        f.flequillo(L, d['pelo'], d['peinado'])
    if tras:
        tras(L, p)


def cadera(L, d, p, s=1):
    """Brazo en jarra."""
    a = d.get('ancho', 0)
    reposo(L, s * (28 + a), 153, p, -s, .92)
    manga(L, d, [(s * (25 + a), 114), (s * (47 + a), 132), (s * (32 + a), 149)], base=2 if s < 0 else 1)


def colgando(L, d, p, s=1):
    a = d.get('ancho', 0)
    reposo(L, s * (35 + a), 164, p, -s)
    manga(L, d, [(s * (25 + a), 114), (s * (33 + a), 137), (s * (34 + a), 158)], base=2 if s < 0 else 1)


# ---------- el Cazurro y sus primos
CAZ = dict(ropa='#cf4636', cuadros='#7c1f2e', cuello='#e0604a', tirantes='#3c5a96', pant='#46608e', remiendo='#d8a860', botas='#7a4c30', cinto=None,
           pelo='#6b3f24', peinado='raya', piel='clara', ceja='#54301c', ceja_g=3.4, iris='#6b8a3c', boca='sonrisa', pecas=1, ancho=2)


def espiga(L, p):
    L.raya([(6, 90), (20, 95), (31, 93)], '#caa048', 1.8)
    for i in range(4):
        L.pinta(L.eli(31 + i * 3.4, 91 - i * .6, 2.6, 2.4), '#f0cc62', sig=1.4), L.pinta(L.eli(32 + i * 3.4, 95 - i * .6, 2.6, 2.4), '#f0cc62', sig=1.4, base=1)


def cazurro():
    d = dict(CAZ)
    L, p = base(d)
    cadera(L, d, p)
    cabeza(L, d, espiga), f.boina(L, '#3a4470')
    manga(L, d, [(-27, 114), (-42, 134), (-50, 128)])
    palma(L, -55, 124, p)
    L.pinta(L.lin([(-55, 44), (-55, 226)], 5), PALO, sig=2)                     # azada
    L.pinta(L.cur([(-59, 38), (-51, 38), (-51, 50), (-59, 50)]), METAL, sig=2), L.pinta(L.pol([(-57, 40), (-57, 50), (-78, 62), (-88, 56), (-76, 46)]), METAL, sig=3, brillo=True)
    agarra(L, -55, 124, -90, p, -1)
    return L.contorno()


def botijo():
    d = dict(CAZ, ropa='#3f8fa8', cuadros='#1f4a6e', cuello='#5cacc2', tirantes='#8a4030', pelo='#8f4a26', boca='hueco', piel='media', ceja='#6a3018', iris='#4a7a9a', ojos='feliz')
    L, p = base(d)
    colgando(L, d, p)
    cabeza(L, d), f.boina(L, '#7a4a34')
    c = '#d98650'
    L.pinta(L.lin([(-66, 128), (-60, 114), (-46, 112), (-38, 124)], 6), c, sig=2)
    L.pinta(L.pol([(-33, 128), (-24, 112), (-18, 115), (-26, 136)]), c, sig=2), L.pinta(L.cur([(-72, 124), (-64, 124), (-62, 134), (-74, 134)]), c, sig=2)
    m = L.pinta(L.cur([(-78, 146), (-68, 128), (-50, 122), (-33, 128), (-24, 146), (-32, 166), (-42, 172), (-60, 172), (-70, 166)]), c, sig=8, brillo=True)
    for y in (142, 147):
        L.raya([(-80, y), (-50, y + 5), (-20, y)], '#fbe0b0', 1.8, 1, m)
    for x, y in ((-14, 108), (-10, 114), (-17, 101)):
        L.pinta(L.cur([(x, y - 4), (x + 2.4, y + 1), (x, y + 3.4), (x - 2.4, y + 1)]), '#8adcf4', sig=1, sombra=False)
    abierta(L, -44, 160, 182, p, 1, .95, 8, 1)
    manga(L, d, [(-27, 114), (-27, 142), (-36, 158)])
    return L.contorno()


def siesta():
    d = dict(CAZ, ropa='#8f86cc', cuadros='#54489a', cuello='#aaa2e0', tirantes=None, pant='#8f86cc', remiendo=None, botas='#e8e2f4', cordones=False, pelo='#d8953c', peinado='pinchos', ojos='dormido', boca='o', ceja='#a86a20', piel='palida', pecas=0)
    L, p = base(d)

    def antifaz(L, p):
        L.pinta(L.cur([(-31, 44), (0, 38), (31, 44), (29, 57), (12, 60), (0, 55), (-12, 60), (-29, 57)]), '#4a4a94', sig=3)
        for s in (-1, 1):
            L.raya([(s * 15 - 6, 49), (s * 15, 53), (s * 15 + 6, 49)], '#f4ecff', 1.8)
    cabeza(L, d, antifaz)
    m = L.pinta(L.cur([(-40, 121), (-45, 112), (-34, 114), (0, 111), (34, 114), (45, 112), (40, 121), (43, 142), (41, 162), (46, 172), (35, 169), (0, 173), (-35, 169), (-46, 172), (-41, 162), (-43, 142)]), '#f2f5fc', sig=8)
    for x in range(-30, 36, 12):
        L.raya([(x, 110), (x * .95, 140), (x, 172)], '#8ab0e0', 2.6, .8, m)
    for s in (-1, 1):
        abierta(L, s * 15, 144 + s * 5, 90 + s * 84, p, s, .95, 8, 1, dorso=True)
        manga(L, d, [(s * 27, 114), (s * 42, 138), (s * 24, 145 + s * 5)], base=2 if s < 0 else 1)
    for x, y, e in ((40, 34, .9), (54, 18, 1.3), (72, -4 + 8, 1.7)):
        L.raya([(x, y), (x + 8 * e, y), (x, y + 8 * e), (x + 8 * e, y + 8 * e)], '#ffffff', 2)
    return L.contorno()


def tractor():
    d = dict(CAZ, ropa='#5a7ab0', cuadros='#2c3f74', cuello='#7898cc', tirantes='#e0a83c', pant='#6a5444', remiendo='#7aa8a0', pelo='#c0582c', ceja='#8a3a1c', piel='media', boca='ladeada', iris='#5a3a24', ojos='medio')
    L, p = base(d)
    cabeza(L, d), f.gorra(L, '#e8b030')
    L.pinta(L.cur([(-13, 24), (13, 24), (13, 41), (-13, 41)], 3), '#fff3d6', vol=.3, sig=2)                  # chapa con un tractor
    L.plano(L.rec(-7, 31, 12, 4) | L.rec(-6, 27, 5, 5) | L.rec(3, 27, 1.6, 5), '#c23b30'), L.plano(L.eli(-4, 36, 3.6, 3.4), '#33263a'), L.plano(L.eli(5, 37, 2.2, 2.2), '#33263a')
    L.raya([(7, 88), (21, 86)], '#8fae4a', 1.8), L.pinta(L.eli(23, 85, 3.2, 2.2), '#a8c85a', sig=1.4)
    for q in ([(0, 142), (0, 168)], [(0, 142), (-23, 131)], [(0, 142), (23, 131)]):
        L.pinta(L.lin(q, 6), '#6a7086', sig=2)
    a = L.eli(0, 142, 33, 29) & ~L.eli(0, 142, 26, 22)
    for s in (-1, 1):
        palma(L, s * 29, 140, p)
    L.pinta(a, '#3a3848', sig=2.4), L.pinta(L.eli(0, 142, 8, 7.6), '#d8453a', sig=3, brillo=True)
    for s in (-1, 1):
        manga(L, d, [(s * 27, 114), (s * 47, 130), (s * 39, 141)], base=2 if s < 0 else 1)
        agarra(L, s * 29.6, 141, -90 + s * 6, p, s)
    return L.contorno()


def gallina():
    d = dict(CAZ, ropa='#e07f34', cuadros='#96401c', cuello='#f09a50', tirantes='#4a6a3a', pant='#7a5a3c', remiendo='#6a9a8a', pelo='#2e2430', ceja='#2e2430', piel='tostada', boca='risa', iris='#5a3a24', pecas=0)
    L, p = base(d)
    colgando(L, d, p)
    cabeza(L, d), f.paja(L, '#c23b30')
    b = '#fdf6ea'
    M = lambda q: [(-106 - x, y) for x, y in q]
    for q in (((-70, 132), (-60, 144), (-88, 112)), ((-72, 138), (-62, 150), (-92, 124)), ((-70, 144), (-60, 154), (-90, 138))):
        mechon(L, *M(q), b)
    L.pinta(L.cur(M([(-74, 142), (-62, 130), (-46, 134), (-36, 122), (-26, 122), (-22, 138), (-28, 156), (-44, 165), (-62, 161)])), b, sig=6)
    L.pinta(L.cur(M([(-38, 128), (-38, 112), (-30, 105), (-21, 109), (-20, 122), (-26, 132)])), b, sig=4, linea=False, sombra=False)
    for x, y in ((-72, 104), (-77, 101), (-82, 104)):
        L.pinta(L.eli(x, y, 3.4, 4), '#e0463c', sig=1.6)
    L.pinta(L.pol([(-85, 112), (-95, 116), (-85, 119)]), '#f4b030', sig=1.6), L.pinta(L.eli(-86, 123, 2.6, 4), '#e0463c', sig=1.4)
    L.plano(L.eli(-79, 113, 2, 2.8), '#2a1a28'), L.px(-80, 111, '#ffffff', 1.6, 1.6)
    L.pinta(L.cur(M([(-64, 138), (-50, 138), (-40, 145), (-48, 154), (-62, 150)])), b, sig=3)
    abierta(L, -50, 160, 184, p, 1, .95, 8, 1)
    manga(L, d, [(-27, 114), (-24, 146), (-40, 160)])
    return L.contorno()


def cunado():
    d = dict(CAZ, ropa='#4f9a6a', cuadros='#24563e', cuello='#6cb484', tirantes=None, cinto='#5a3a28', pant='#c8b088', remiendo=None, botas='#4a3440', pelo='#33262e', peinado='tupe', gafas='sol', boca='ladeada', ceja='#33262e', pecas=0, piel='media', ceja_y=57)
    L, p = base(d)
    cadera(L, d, p, 1)
    cabeza(L, d)
    L.raya([(6, 89), (18, 92)], '#f0d8a0', 1.8)
    abierta(L, -52, 104, -90, p, 1, 1, 0, 0, pulgar=False)                       # dedo en alto: «ya lo decía yo»
    for i in range(3):
        L.pinta(L.lin([(-51 + i * 4.6 - 1, 98), (-51 + i * 4.6 - 1, 105)], 5), p, sig=1.6)
    L.pinta(L.lin([(-57, 101), (-58, 79)], 5.6), p, sig=2), L.pinta(L.lin([(-60, 107), (-52, 108), (-46, 106)], 5), p, sig=1.6)
    L.raya([(-59.4, 80), (-57, 79)], p[3], 2)
    manga(L, d, [(-27, 114), (-47, 134), (-52, 116)])
    return L.contorno()


def migas():
    d = dict(CAZ, ropa='#b8506a', cuadros='#6a2444', cuello='#cf6c80', tirantes=None, pant='#5a5a78', remiendo=None, pelo='#b4683a', ceja='#8a4a24', barba='#b4683a', boca='risa', ancho=5, pecas=0)
    L, p = base(d)
    m = L.pinta(L.cur([(-17, 122), (17, 122), (20, 150), (24, 190), (0, 195), (-24, 190), (-20, 150)]), '#fbf0da', sig=6)
    for s in (-1, 1):
        L.raya([(s * 16, 123), (s * 12, 106)], '#e8d4b0', 3)
    cabeza(L, d), f.boina(L, '#8a5038')
    L.pinta(L.lin([(-44, 146), (-74, 134)], 6), '#6a4630', sig=2)
    L.pinta(L.cur([(-50, 144), (20, 144), (13, 158), (-4, 162), (-26, 162), (-43, 158)]), '#3c3a4c', sig=4), L.pinta(L.eli(-15, 144, 35, 7.4), '#57546c', vol=.4)
    m = L.pinta(L.cur([(-44, 144), (-34, 135), (-20, 131), (-4, 132), (10, 138), (15, 145), (-15, 150)]), '#f0c060', sig=3)
    r = np.random.default_rng(4)
    for i in range(26):
        x, y = r.uniform(-42, 13), r.uniform(133, 148)
        if m[int(y), int(x + 99)]:
            L.px(x, y, ['#c8843a', '#fbe29a', '#c23b30', '#6a9a3c'][i % 4], 2.6, 2)
    palma(L, -62, 139, p), L.pinta(L.lin([(-54, 142), (-74, 134)], 6), '#6a4630', sig=2)
    manga(L, d, [(-30, 114), (-50, 122), (-60, 131)]), agarra(L, -62, 139.4, 22, p, 1, .95)
    manga(L, d, [(30, 114), (46, 130), (36, 127)], base=1), palma(L, 31, 124, p, .95)
    L.pinta(L.lin([(34, 106), (18, 137)], 4.4), PALO, sig=2)
    agarra(L, 30, 124, -58, p, -1, .95)
    for x in (-34, -16, 2):
        L.raya([(x, 125), (x + 3, 119), (x - 1, 113), (x + 2, 107)], '#ffffff', 2, .75)
    return L.contorno()


def cobertura():
    d = dict(CAZ, ropa='#e8963c', cuadros='#a04c20', cuello='#f4ae5c', tirantes='#6a4a8a', pant='#4a6a6a', remiendo='#d8a860', pelo='#241c26', ceja='#241c26', piel='oscura', boca='triste', iris='#4a2c1c', pecas=0, ojos='grande')
    L, p = base(d)
    cadera(L, d, p)
    cabeza(L, d), f.boina(L, '#2f8a80')
    manga(L, d, [(-27, 114), (-51, 114), (-55, 92)])
    palma(L, -56, 80, p)
    L.pinta(L.cur([(-71, 16), (-42, 16), (-40, 18), (-40, 80), (-42, 82), (-71, 82), (-73, 80), (-73, 18)], 4), '#3a3850', sig=3), L.plano(L.rec(-69, 21, 25, 53), '#9fe4f8')
    for i in range(4):
        L.plano(L.rec(-66 + i * 5, 52 - i * 5, 3.6, 5 + i * 5), '#6a9ab0')
    L.raya([(-65, 28), (-48, 56)], '#e8453c', 3.4), L.raya([(-48, 28), (-65, 56)], '#e8453c', 3.4)
    agarra(L, -57, 80, -90, p, -1)
    L.pinta(L.rec(-84, 18, 5, 14), '#ffd35c', sig=2), L.pinta(L.rec(-84, 36, 5, 5), '#ffd35c', sig=2)
    return L.contorno()


# ---------- papeles con poder
def cotilla():
    d = dict(ropa='#f28aa8', camisa='#fff0dc', falda='#f28aa8', ribete='#fff0dc', falda_y=208, vuelo=-2, cuello='#fff0dc', cinto='#c8486e', pelo='#c8502c', peinado='cortina', piel='palida', ceja='#8a3018', iris='#3f9a5a', boca='o', gafas='#7a3a8a', botas='#8ad4d0', medias=piel('palida'), ojos='grande', cil=1, ancho=-2, cordones=False)
    L, p = base(d)
    cadera(L, d, p, -1)

    def rulos(L, p):
        for x, y, a in ((-35, 47, -66), (-24, 27, -36), (24, 27, 36), (35, 47, 66), (0, 19, 0)):
            t = tr(x, y, a)
            L.pinta(L.cur(t([(-10, -8), (10, -8), (11.4, 0), (10, 8), (-10, 8), (-11.4, 0)])), '#58c4c8', sig=4, brillo=True)
            for u in (-5, 0, 5):
                L.raya(t([(u, -7), (u, 7)]), '#2f8a94', 1.4)
    cabeza(L, d, rulos)
    manga(L, d, [(23, 114), (46, 130), (43, 118)], base=1)
    palma(L, 41, 109, p)
    L.pinta(L.lin([(43, 122), (30, 92)], 5), '#7a4a2c', sig=2)                   # lupa
    L.pinta(L.eli(20, 71, 21, 21), '#f0b030', sig=3, brillo=True), L.plano(L.eli(20, 71, 16.6, 16.6), '#e4f8fa')
    L.plano(L.eli(19, 72, 13.6, 13), '#ffffff'), L.plano(L.eli(18, 72, 8.4, 8.8), '#3f9a5a'), L.plano(L.eli(18, 74, 6, 5.6), '#66c47c'), L.plano(L.eli(18, 72, 4.4, 4.8), '#20161e'), L.px(13, 66, '#ffffff', 5, 5), L.px(21, 77, '#ffffff', 2.4, 2.4)
    L.raya([(7, 62), (19, 57), (31, 62)], '#2a1a28', 2.6)
    for q in ([(9, 60), (6, 56)], [(19, 57), (19, 52.6)], [(29, 60), (32, 56)]):
        L.raya(q, '#2a1a28', 1.8)
    agarra(L, 39.6, 112, -113, p, 1, .92)
    return L.contorno()


def mistica():
    d = dict(ropa='#7d4ab0', manga='#7d4ab0', falda='#5c3490', ribete='#f4bc40', vuelo=5, falda_y=214, cinto='#f4bc40', puno='#f4bc40', pelo='#2c2440', melena=(156, 41), piel='media', ceja='#2c2440', iris='#38b0a4', boca='labios', ojos='normal', cil=1, botas='#f4bc40', ancho=-3, ceja_y=59, cordones=False)
    L, p = base(d)
    L.pinta(L.cur([(-18, 103), (0, 116), (18, 103), (18, 110), (0, 124), (-18, 110)]), '#f4bc40', sig=3)

    def tocado(L, p):
        f.flequillo(L, d['pelo'], 'cortina')
        for s in (-1, 1):
            L.pinta(L.eli(s * 33, 89, 5.4, 6) & ~L.eli(s * 33, 89.6, 2.6, 3), '#f8c848', sig=1.6)
        c = '#d8405a'
        L.pinta(L.cur([(-37, 48), (-42, 30), (-26, 12), (0, 6), (26, 12), (42, 30), (37, 48), (20, 40), (0, 38), (-20, 40)]), c, sig=8)
        for a, b, e in (((-39, 42), (8, 8), 2), ((-34, 46), (24, 14), 2), ((38, 42), (6, 12), 1)):
            L.pinta(L.limbo([a, ((a[0] + b[0]) / 2 - (6 if a[0] < 0 else -6), (a[1] + b[1]) / 2 - 5), b], 9, 6), c, sig=3, base=e)
        L.pinta(L.cur([(-37, 45), (0, 34), (37, 45), (36, 53), (0, 42), (-36, 53)]), '#f4bc40', sig=2.4)
        L.pinta(L.cur([(0, 24), (-8, 8), (-2, -3 + 4), (8, 3), (8, 14)]), '#58c4c8', sig=3), L.raya([(1, 24), (3, 6)], '#e4fcff', 1.4)
        L.pinta(L.pol([(0, 24), (8, 33), (0, 45), (-8, 33)]), '#48d0b0', sig=2.4, brillo=True), L.px(-3, 30, '#ffffff', 3, 3)
    cabeza(L, d, tocado)
    for s in (-1, 1):
        manga(L, d, [(s * 23, 114), (s * 41, 136), (s * 27, 154)], base=2 if s < 0 else 1)
    L.pinta(L.cur([(-14, 166), (14, 166), (20, 178), (-20, 178)]), '#f0b030', sig=3)
    for s in (-1, 1):
        abierta(L, s * 23, 158, -90 - s * 12, p, -s, .95, 9, 1.4, pulgar=False)
    m = L.pinta(L.eli(0, 146, 23, 23), '#6cc8f0', sig=9, vol=1.2)
    L.mezcla(L.cur([(-18, 150), (-8, 140), (2, 150), (12, 140), (19, 150), (10, 162), (-10, 162)]) & m, (220, 180, 255), .55)
    L.raya([(-14, 138), (-10, 131), (-3, 127)], '#ffffff', 3.4), L.px(8, 150, '#ffffff', 2, 2), L.px(-4, 156, '#ffffff', 2, 2), L.px(3, 137, '#ffffff', 1.6, 1.6)
    for s in (-1, 1):
        L.pinta(L.lin([(s * 25, 158), (s * 17, 152)], 5.4), p, sig=1.6)
    for x, y in ((-34, 122), (36, 124), (-10, 112), (14, 113)):
        L.raya([(x - 4, y), (x + 4, y)], '#ffe88a', 1.5), L.raya([(x, y - 4), (x, y + 4)], '#ffe88a', 1.5)
    return L.contorno()


def escopetas():
    d = dict(ropa='#6c8a3c', camisa='#f4e6c4', cinto='#7a4a2c', pant='#8a6440', botas='#54382c', pelo='#7a4424', peinado='raya', piel='clara', ceja='#5a2e18', ceja_g=3.6, iris='#5a7a34', ojos='enfado', boca='nada', bigote='#8a4c28', bigote_t=1.12, ancho=3)
    L, p = base(d)
    for i in range(5):                                       # canana cruzada
        x, y = 23 - i * 9.4, 114 + i * 8.6
        L.pinta(L.lin([(x + 5, y - 4.6), (x - 5, y + 4.6)], 8), '#8a5733', sig=2, sombra=False)
    for i in range(5):
        t = tr(22 - i * 9.4, 114.6 + i * 8.6, -42)
        L.pinta(L.pol(t([(-2.4, -6), (2.4, -6), (2.4, 5), (-2.4, 5)])), '#e0503c', sig=1.6), L.plano(L.pol(t([(-2.4, -6), (2.4, -6), (2.4, -3), (-2.4, -3)])), '#ffd35c')
    cadera(L, d, p)

    def gorro(L, p):
        c = '#5f7a34'
        L.pinta(L.cur([(-28, 44), (-27, 20), (-12, 10), (0, 15), (12, 10), (27, 20), (28, 44), (0, 40)]), c, sig=6), L.raya([(0, 15), (1, 28)], rampa(c)[1], 2)
        for q in (((20, 38), (28, 40), (45, 4)), ((22, 38), (28, 42), (54, 14))):
            mechon(L, *q, '#e8583f' if q[2][1] < 10 else '#f6c23e', .12)
        L.pinta(L.cur([(-28, 34), (0, 31), (28, 34), (28, 45), (0, 41), (-28, 45)]), '#8a5733', vol=.5, sig=3)
        L.pinta(L.cur([(-52, 46), (-28, 43), (0, 40), (28, 43), (52, 46), (34, 57), (0, 52), (-34, 57)]), c, sig=4)
    cabeza(L, d, gorro)
    manga(L, d, [(-28, 114), (-44, 134), (-37, 150)])
    # escopeta al hombro: culata abajo en la mano, cañones hacia arriba
    t = tr(-38, 153, -104)
    palma(L, *t([(0, 0)])[0], p)
    for v in (-2.6, 2.6):
        L.pinta(L.lin(t([(34, v), (122, v)]), 5), '#7d8ca4', sig=1.8, sombra=v < 0)
    L.pinta(L.pol(t([(30, -6), (62, -5), (64, 3), (32, 6)])), '#a8662e', sig=2.6)
    L.pinta(L.pol(t([(14, -5), (34, -6.4), (34, 6.4), (16, 6)])), '#c8d2dc', sig=2.4)
    a = L.cur(t([(10, 4), (22, 5), (23, 13), (12, 13)])) & ~L.cur(t([(12.6, 6), (20, 6.6), (20.4, 10.6), (13.6, 10.6)]))
    L.pinta(a, '#c8d2dc', sig=1.4), L.raya(t([(17, 6), (15.6, 10)]), '#4a5468', 1.6)
    L.pinta(L.cur(t([(17, -5), (17, 5), (2, 5), (-14, 12), (-34, 15), (-37, -2), (-16, -4), (2, -4)])), '#a8662e', sig=4)
    L.pinta(L.pol(t([(-33, 15.6), (-37.6, 15), (-40, -2.4), (-35.4, -3)])), '#54382c', sig=1.8)
    for v in (-2.8, 2.8):                                    # tapones de corcho
        L.pinta(L.lin(t([(122, v), (127, v)]), 5.4), '#e4b878', sig=1.6)
    agarra(L, *t([(0, 0)])[0], -104, p, -1)
    return L.contorno()


def celestino():
    d = dict(ropa='#fffaf0', manga='#fffaf0', falda='#fffaf0', ribete='#f4bc40', falda_y=196, vuelo=1, banda='#f0587c', pelo='#f6c44a', casco=False, peinado='rizos', piel='palida', ceja='#c88a28', iris='#4a90d0', boca='risa', ojos=('normal', 'feliz'), botas='#c08848', cil=1, ancho=-4)

    def alas(L):
        for s in (-1, 1):
            for i, (x, y) in enumerate(((60, 184), (76, 168), (87, 146), (92, 118), (86, 90))):
                L.pinta(L.cur([(s * 14, 122 + i * -1), (s * (x * .6), y - 14 - i * 2), (s * x, y - 6), (s * (x + 1), y + 5), (s * (x * .72), y + 10), (s * 16, 138)]), '#ffffff', sig=5, base=2 if s < 0 else 1)
    L, p = base(d, alas)
    cabeza(L, d)
    L.pinta(L.eli(0, 9, 24, 6) & ~L.eli(0, 9, 19, 3), '#ffe27a', sig=2)
    for s in (-1, 1):
        q = [(s * 22, 114), (s * 42, 130), (s * 48, 118)]
        L.pinta(L.limbo(q, 14, 11), p, sig=4, base=2 if s < 0 else 1), L.pinta(L.cur([(s * 14, 106), (s * 26, 108), (s * 34, 120), (s * 27, 129), (s * 15, 122)]), '#fffaf0', sig=4)
        palma(L, s * 50, 109, p, .9)
    P = [(62 - 26 * t * t, 109 + t * 44) for t in np.linspace(-1, 1, 15)]                # arco
    L.raya([P[0], P[-1]], '#fff3d6', 1.4)
    L.pinta(L.limbo(P, 5, 5), '#c4823c', sig=2)
    for q in (P[0], P[-1]):
        L.pinta(L.eli(*q, 4, 4), '#f4bc40', sig=2)
    L.pinta(L.lin([(-50, 150), (-50, 72)], 3.6), PALO, sig=1.6)                          # flecha de corazón
    for y in (146, 152, 158):
        for s in (-1, 1):
            L.pinta(L.pol([(-50, y - 3), (-50 + s * 7, y + 2), (-50 + s * 7, y + 7), (-50, y + 2)]), '#58c4c8', sig=1.6)
    c = '#f0486c'
    L.pinta(L.eli(-57.4, 60, 8.6, 8.4) | L.eli(-42.6, 60, 8.6, 8.4) | L.pol([(-65.4, 63), (-34.6, 63), (-50, 80)]), c, sig=4, brillo=True), L.px(-61, 55, '#ffd4e0', 4, 4)
    agarra(L, 60, 109, -90, p, 1, .95), agarra(L, -50, 109, -90, p, -1, .95)
    return L.contorno()


def segurata():
    d = dict(ropa='#38447a', camisa='#f4f6ff', cinto='#22203a', pant='#2c3458', botas='#2a2638', pelo='#33262e', peinado='raya', piel='tostada', gafas='sol', boca='recta', ceja='#33262e', ceja_y=60, ancho=8)
    L, p = base(d)
    L.pinta(L.pol([(-4, 108), (4, 108), (3, 114), (6, 140), (0, 147), (-6, 140), (-3, 114)]), '#22203a', sig=2)
    L.pinta(L.pol([(14, 122), (26, 122), (26, 131), (20, 136), (14, 131)]), '#f6c23e', sig=2)
    cabeza(L, d), f.visor(L, '#4a62b4')
    L.raya([(33, 76), (36, 84), (33, 92), (36, 100)], '#1c1826', 1.6), L.pinta(L.eli(32, 74, 3, 3.4), '#1c1826', sig=1.4)
    manga(L, d, [(33, 114), (44, 136), (42, 152)], base=1, puno=True)
    palma(L, 43, 162, p)
    L.pinta(L.cur([(36, 140), (51, 140), (52, 176), (35, 176)], 4), '#3c4258', sig=3), L.pinta(L.lin([(39, 141), (39, 124)], 3), '#3c4258', sig=1.4)
    for y in (146, 150, 154):
        L.raya([(40, y), (47, y)], '#8a94b0', 1.4)
    L.px(46, 142, '#ff5a4a', 3, 3), agarra(L, 43, 165, -90, p, 1)
    manga(L, d, [(-33, 114), (-55, 134), (-57, 112)])
    abierta(L, -58, 96, -93, p, -1, 1.3, 11, 1.8)                                         # «no pasas»
    return L.contorno()


def yayo():
    d = dict(ropa='#3f7a9a', camisa='#f8eed4', botones='#a86a3c', pant='#7a6450', botas='#c84c48', cordones=False, pelo='#eeeef6', piel='clara', ceja='#ffffff', ceja_g=4.2, iris='#4a7ab0', gafas='#c8882c', barba='#f4f4fa', barba_l=13, boca='sonrisa', ceja_y=59, casco=False)
    L, p = base(d)

    def calva(L, p):
        for s in (-1, 1):
            for q in (((s * 25, 56), (s * 33, 62), (s * 45, 52)), ((s * 27, 62), (s * 33, 74), (s * 48, 66)), ((s * 27, 70), (s * 32, 84), (s * 44, 84))):
                mechon(L, *q, '#eeeef6', 0, base=2 if s < 0 else 1)
        L.plano(L.cur([(-17, 44), (-10, 41), (-4, 41), (-10, 45), (-16, 49)]), p[3])
        for q in (((-3, 41), (1, 40), (-9, 24)), ((0, 40), (4, 40), (5, 20)), ((3, 40), (7, 41), (17, 27))):
            mechon(L, *q, '#eeeef6', .15)
        t = tr(17, 50, 28)
        L.pinta(L.cur(t([(-9, -4), (9, -4), (10, 0), (9, 4), (-9, 4), (-10, 0)])), '#f4b88a', sig=2, vol=.5), L.plano(L.rec(14, 47, 6, 6) & L.lin(t([(-3, 0), (3, 0)]), 6), '#fbe0c4')
    cabeza(L, d, calva)
    # saca bola: el Yayo está correoso
    q = [(26, 116), (55, 122), (54, 98)]
    L.pinta(L.eli(42, 113, 12, 9), d['ropa'], sig=4, base=1)
    manga(L, d, q, base=1), L.raya([(34, 109), (42, 105), (49, 109)], rampa(d['ropa'])[1], 1.6)
    palma(L, 53, 86, p), agarra(L, 53, 86, 0, p, -1, .95)
    for a, b in (((66, 100), (72, 97)), ((67, 109), (74, 109)), ((64, 91), (69, 86))):
        L.raya([a, b], '#fff3d6', 2)
    manga(L, d, [(-26, 114), (-40, 136), (-41, 148)])
    palma(L, -43, 158, p)
    L.pinta(L.lin([(-44, 160), (-46, 226)], 5.6), '#8a5530', sig=2)
    L.pinta(L.limbo([(-26, 160), (-29, 153), (-38, 150), (-45, 155), (-44, 168)], 6.4, 6), '#8a5530', sig=2), L.pinta(L.lin([(-46, 224), (-46, 228)], 6.4), '#33263a', sig=1.6)
    t = tr(-42, 157, 0)
    for i in range(4):
        L.pinta(L.lin([(-49 + i * 4.8, 151), (-48.4 + i * 4.6, 160)], 5), p, sig=1.6, sombra=i == 0)
    L.pinta(L.lin([(-34, 160), (-41, 163)], 5), p, sig=1.6)
    return L.contorno()


def insomne():
    d = dict(ropa='#f4a08c', cuello='#ffc4b0', pant='#f4a08c', botas='#8ad4d0', cordones=False, pelo='#a85a34', melena=(132, 40), cil=1, peinado='pinchos', piel='palida', ceja='#7a3c20', iris='#4a90a8', boca='recta', ojos=('medio', 'grande'))

    def manta(L):
        L.pinta(L.cur([(-20, 98), (20, 98), (42, 112), (54, 150), (60, 214), (40, 224), (-40, 224), (-60, 214), (-54, 150), (-42, 112)]), '#3c58a8', sig=8, base=1)
    L, p = base(d, manta)
    for y in (128, 142, 156):
        L.pinta(L.eli(0, y, 2.4, 2.4), '#fff0dc', sig=1.4)

    def ojeras(L, p):
        for s, y in ((-1, 83.4), (1, 85.6)):
            L.raya([(s * 8, y - 1), (s * 14, y + .8), (s * 20, y - 1)], '#a878b0', 2.4, .75)
        L.raya([(19, 69), (21, 71)], '#e8604c', 1), L.raya([(18, 78), (21, 77)], '#e8604c', 1)
    cabeza(L, d, ojeras)
    for s in (-1, 1):
        m = L.pinta(L.cur([(s * 10, 100), (s * 24, 100), (s * 44, 112), (s * 55, 150), (s * 61, 214), (s * 50, 224), (s * 34, 222), (s * 30, 176), (s * 38, 150), (s * 24, 124)]), '#4a6cc4', sig=7, base=2 if s < 0 else 1)
        for x, y in ((38, 124), (46, 150), (44, 180), (52, 200), (40, 208)):
            t = tr(s * x, y, 15 * s)
            L.plano(L.pol(t([(0, -5), (1.4, -1.6), (5, 0), (1.4, 1.6), (0, 5), (-1.4, 1.6), (-5, 0), (-1.4, -1.6)])) & m, '#ffe68a')
    for s in (-1, 1):
        manga(L, d, [(s * 28, 124), (s * 34, 142), (s * 21, 145)], base=2 if s < 0 else 1)
        palma(L, s * 14, 142, p, .9)
    L.pinta(L.cur([(-13, 128), (13, 128), (13, 154), (9, 158), (-9, 158), (-13, 154)], 4), '#fff6e4', sig=5), L.pinta(L.eli(0, 128, 13, 3.6), '#fff6e4', vol=.3), L.plano(L.eli(0, 128.4, 10.6, 2.2), '#6a3c28')
    c = '#e8486a'
    L.plano(L.eli(-2.8, 142, 3.2, 3.2) | L.eli(2.8, 142, 3.2, 3.2) | L.pol([(-5.8, 143.4), (5.8, 143.4), (0, 150)]), c)
    for s in (-1, 1):
        for i in range(4):
            L.pinta(L.lin([(s * 18, 136 + i * 4.6), (s * 9.4, 136.6 + i * 4.4)], 4.8), p, sig=1.6, sombra=i == 0)
    for x in (-5, 5):
        L.raya([(x, 122), (x + 3, 117), (x - 1, 112), (x + 2, 107)], '#ffffff', 2, .8)
    return L.contorno()


def alcalde():
    d = dict(ropa='#3c3a5e', camisa='#fffaf0', banda='#d8404c', cinto=None, pant='#6a6888', botas='#2a2638', pelo='#c4c2d0', peinado='raya', piel='clara', ceja='#9a98ac', ceja_g=3.6, iris='#5a4a3c', boca='nada', bigote='#d4d2e0', bigote_t=1.2, ancho=8)
    L, p = base(d)
    for y in (134, 146):
        L.pinta(L.eli(18, y, 2.4, 2.4), '#f6c23e', sig=1.4)
    t = L.pinta(L.pol([(24, 150), (32, 152), (26, 172), (20, 166), (14, 168)]), '#d8404c', sig=2.4)
    L.pinta(L.eli(25, 153, 7, 7), '#f6c23e', sig=3, brillo=True), L.plano(L.eli(25, 153, 3, 3), '#c8842c')
    colgar = lambda L, p: (L.plano(L.eli(14, 73, 11.6, 11.6) & ~L.eli(14, 73, 9.6, 9.6), '#f0b030'), L.raya([(24, 79), (30, 92), (27, 106)], '#f0b030', 1.4))
    cadera(L, d, p)
    cabeza(L, d, colgar), f.chistera(L, '#35324e', '#d8404c')
    manga(L, d, [(-33, 114), (-49, 136), (-57, 128)])
    palma(L, -61, 124, p)
    L.pinta(L.lin([(-61, 62), (-61, 226)], 5), '#7a3c30', sig=2)
    L.pinta(L.eli(-61, 56, 8.6, 8.6), '#f6c23e', sig=4, brillo=True), L.pinta(L.lin([(-66, 67), (-56, 67)], 5), '#f6c23e', sig=1.6)
    for s in (-1, 1):
        L.pinta(L.pol([(-61, 74), (-61 + s * 5, 74), (-61 + s * 10, 100), (-61 + s * 3, 96)]), '#d8404c', sig=2.4)
    agarra(L, -61, 124, -90, p, -1)
    return L.contorno()


# ---------- la manada
def tenedor(L, x, y):
    L.pinta(L.lin([(x, y + 14), (x, y - 40)], 4.4), METAL, sig=1.8)
    L.pinta(L.cur([(x - 9, y - 46), (x + 9, y - 46), (x + 6, y - 36), (x - 6, y - 36)]), METAL, sig=2)
    for k in (-7.4, -2.5, 2.5, 7.4):
        L.pinta(L.lin([(x + k, y - 62), (x + k, y - 45)], 2.8), METAL, sig=1.2)


def cuchillo(L, x, y):
    L.pinta(L.lin([(x, y + 14), (x, y - 16)], 6), '#8a5530', sig=2)
    L.pinta(L.pol([(x - 4, y - 18), (x + 5, y - 18), (x + 6, y - 46), (x + 1, y - 64), (x - 4, y - 54)]), METAL, sig=2.4, brillo=True)


def muslo(L, x, y):
    L.pinta(L.lin([(x, y + 12), (x, y - 16)], 5), '#fff6e4', sig=1.8)
    for s in (-1, 1):
        L.pinta(L.eli(x + s * 3.4, y + 15, 4, 4), '#fff6e4', sig=1.8)
    L.pinta(L.cur([(x - 5, y - 14), (x + 5, y - 14), (x + 14, y - 34), (x + 8, y - 52), (x - 6, y - 53), (x - 14, y - 36)]), '#c8743a', sig=5, brillo=True)


def hueso(L, x, y):
    L.pinta(L.lin([(x, y + 22), (x, y - 34)], 6.4), '#fff6e4', sig=2.2)
    for s in (-1, 1):
        for q in (24, -36):
            L.pinta(L.eli(x + s * 4.6, y + q, 5.4, 5.4), '#fff6e4', sig=2.2)


def lengua(L):
    L.pinta(L.cur([(-5, 101), (6, 101), (8, 114), (2, 121), (-5, 115)]), '#f4788a', sig=3), L.raya([(1, 102), (2, 113)], '#c84a64', 1.2)


def lobo(c='#8492ae', claro='#f0ecf0', tela='#d8404c', izq=tenedor, der=cuchillo, extra=None):
    L = Fig()
    f.lobo_cuerpo(L, c, claro)
    m = L.pinta(L.cur([(-20, 106), (0, 112), (20, 106), (25, 130), (22, 152), (0, 160), (-22, 152), (-25, 130)]), '#fffaf0', sig=6)      # babero de cuadros
    yy, xx = np.mgrid[0:L.h, 0:L.w]
    a, b = ((xx - 1) // 9) % 2 == 0, (yy // 9) % 2 == 0
    L.mezcla(m & a & b, f.hexa(tela), .95), L.mezcla(m & (a ^ b), f.hexa(tela), .45)
    f.lobo_cabeza(L, c, claro)
    lengua(L)
    for s, o in ((1, der), (-1, izq)):
        f.lobo_brazo(L, c, [(s * 27, 116), (s * 47, 138), (s * 56, 122)], 2 if s < 0 else 1)
        palma(L, s * 59, 113, rampa(c), 1.1)
        o(L, s * 60, 112)
        f.zarpa(L, s * 60, 112, -90, c, s)
    if extra:
        extra(L)
    return L.contorno()


def servilleta(L):
    f.boina(L, '#6a4a7a')


def gafitas(L):
    for s in (-1, 1):
        L.plano(L.eli(s * 15, 63, 12, 11) & ~L.eli(s * 15, 63, 10, 9), '#f0b030')
    L.raya([(-3, 62), (3, 62)], '#f0b030', 2)
    for x, y in ((-9, 112), (-7, 122), (11, 118)):
        L.pinta(L.cur([(x, y - 5), (x + 2.6, y + 1), (x, y + 4), (x - 2.6, y + 1)]), '#9ce0f4', sig=1, sombra=False)


def panuelo(L):
    c = '#58b0a0'
    L.pinta(L.cur([(-36, 60), (-34, 36), (-18, 22), (0, 19), (18, 22), (34, 36), (36, 60), (26, 44), (0, 36), (-26, 44)]), c, sig=5)
    for x, y in ((-24, 36), (-10, 28), (8, 28), (24, 38), (0, 33)):
        L.pinta(L.eli(x, y, 2.4, 2.4), '#fff3d6', sig=1.4, sombra=False)


def albino():
    c, claro = '#f4e8d6', '#ffffff'
    L = Fig()
    f.lobo_cuerpo(L, c, claro)
    d = dict(ropa='#e8488a')
    m = L.cur([(-14, 101), (14, 101), (31, 110), (33, 134), (31, 168), (12, 166), (9, 124), (-9, 124), (-12, 166), (-31, 168), (-33, 134), (-31, 110)])
    L.pinta(m, d['ropa'], sig=6)
    for s in (-1, 1):
        L.pinta(L.pol([(s * 9, 101), (s * 22, 104), (s * 24, 118), (s * 9, 134)]), '#ff86b4', sig=3)
    f.lobo_cabeza(L, c, claro, 'gafas')
    for s in (-1, 1):
        g = L.cur([(s * 4, 53), (s * 28, 50), (s * 30, 62), (s * 22, 71), (s * 9, 69), (s * 4, 61)])
        L.plano(g, '#1c1826'), L.raya([(s * 15 - 7, 65), (s * 15 + 1, 55)], '#8a98c0', 2.6, 1, g)
    L.raya([(-6, 54), (6, 54)], '#1c1826', 2.8)
    y = '#f8c03c'                                            # el tupé de bote
    L.pinta(L.cur([(-25, 48), (-22, 28), (-8, 20), (10, 20), (24, 30), (25, 48), (8, 40), (-10, 41)]), y, sig=6)
    for q, v in ((((-24, 46), (-10, 30), (-27, 14)), 2), (((14, 42), (26, 46), (50, 38)), 1), (((-20, 38), (4, 28), (-8, 3)), 2), (((8, 36), (26, 44), (50, 20)), 1), (((-12, 42), (18, 40), (34, 4)), 2), (((-22, 50), (-6, 40), (-24, 66)), 2)):
        mechon(L, *q, y, -.2 if q[2][0] > 0 else .1, base=v)
    L.pinta(L.cur([(-22, 44), (-10, 34), (12, 34), (22, 44), (6, 43), (-8, 45)]), y, sig=4, linea=False, sombra=False)
    for i, (x, q) in enumerate(((-17, 112), (-12, 119), (-5, 123), (2, 123), (9, 119), (15, 112))):
        L.pinta(L.eli(x, q, 3.4, 3.4), '#ffd04a', sig=1.8)
    L.pinta(L.pol([(-7, 126), (4, 126), (-1.5, 137)]), '#ffd04a', sig=2)
    manga(L, d, [(28, 116), (50, 134), (36, 150)], base=1)
    f.zarpa(L, 31, 154, 10, c, 1, .95)
    manga(L, d, [(-28, 116), (-50, 134), (-56, 118)]), palma(L, -58, 108, rampa(c), 1.1)
    L.pinta(L.cur([(-69, 70), (-49, 70), (-47, 76), (-47, 116), (-71, 116), (-71, 76)], 4), '#48b8c0', sig=4), L.pinta(L.rec(-64, 58, 10, 12), '#fff3d6', sig=2)
    L.plano(L.rec(-69, 80, 20, 17), '#fff3d6'), L.plano(L.cur([(-65, 94), (-66, 86), (-59, 82), (-52, 85), (-53, 90), (-60, 89)]), '#f0a828')
    f.zarpa(L, -59, 108, -90, c, -1)
    return L.contorno()


TODOS = {'cazurro': cazurro, 'cazurro-1': botijo, 'cazurro-2': siesta, 'cazurro-3': tractor, 'cazurro-4': gallina, 'cazurro-5': cunado, 'cazurro-6': migas, 'cazurro-7': cobertura,
         'cotilla': cotilla, 'mistica': mistica, 'escopetas': escopetas, 'celestino': celestino, 'segurata': segurata, 'yayo': yayo, 'insomne': insomne, 'alcalde': alcalde,
         'lobo': lobo, 'albino': albino,
         'lobo-1': lambda: lobo('#b07a4c', '#f8e4c8', '#3f8ab0', muslo, tenedor, servilleta),
         'lobo-2': lambda: lobo('#5c5878', '#d4cce0', '#5aa05a', tenedor, hueso, gafitas),
         'lobo-3': lambda: lobo('#d0b484', '#fff6e0', '#8a58b0', hueso, cuchillo, panuelo)}

if __name__ == '__main__':
    import sys
    from PIL import Image
    n = sys.argv[1:] or list(TODOS)
    c = min(len(n), 6)
    o = Image.new('RGBA', (198 * c, 247 * -(-len(n) // c)), (120, 150, 170, 255))
    for i, k in enumerate(n):
        q = TODOS[k]().img()
        o.alpha_composite(q, (i % c * 198, i // c * 247))
    e = 2 if len(n) < 7 else 1.6
    o.resize((int(o.width * e), int(o.height * e)), 0).save('/tmp/rep.png')

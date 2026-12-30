"""Cuerpos, peinados, sombreros y trastos. Rejilla base de 56 x 68; pies en y=63."""
import math
import numpy as np
from pixel import Lienzo, rampa, NEGRO

W, H = 56, 68


def piel(h):
    """La piel no se va al rojo en las sombras."""
    r = rampa(h)
    b = np.array(r[2], float)
    return [tuple(int(v) for v in b * k + np.array(t) * (1 - k)) for k, t in ((.66, (70, 28, 62)), (.84, (120, 48, 70)), (1, (0, 0, 0)), (.72, (255, 226, 178)), (.5, (255, 240, 205)))]


PIEL = dict(clara='#f3bd92', media='#dc9a6c', oscura='#a86a45', palida='#f7d2b4', tostada='#c98355')
GR = {}


def mano(L, x, y, p, s=1, r=2.8, base=2):
    """Puño con pulgar y nudillos (s: hacia dónde mira el pulgar)."""
    L.pinta(L.eli(x, y, r, r * .95), p, base=base)
    if L.prof:
        for k in (-.1, .75):
            L.mezcla(L.lin([(x - s * .2 + s * k * r * .5, y + r * .2), (x + s * k * r * .55, y + r * .78)], .4), (110, 48, 60), .5)
        L.pinta(L.lin([(x - s * r * .5, y - r * .55), (x + s * r * .35, y - r * .25)], r * .62), p, base=3)


def pliegues(L, m, ps, a=.26):
    if L.prof:
        for q in ps:
            L.mezcla(L.lin(q, .75) & m, (24, 10, 44), a)
            L.mezcla(L.lin([(x - .8, y - .3) for x, y in q], .5) & m, (255, 240, 210), a * .7)


def cuerpo(L, d):
    p = piel(PIEL[d.get('piel', 'clara')])
    ropa, cam, pan, bot = d.get('ropa', '#6a5a3c'), d.get('camisa', '#efe2c4'), d.get('pant', '#4b4a52'), d.get('botas', '#5d3f2b')
    g = d.get('gordo', 0)
    falda = d.get('falda')
    # brazo lejano
    far = d.get('lejos', [(35 + g, 38), (38 + g, 44), (37 + g, 49)])
    if d.get('sin_brazos') is None:
        m = L.pinta(L.lin(far, 5), ropa, base=1)
        pliegues(L, m, [[(far[1][0] - 2, far[1][1] - 1), (far[1][0] + 2, far[1][1] + .4)]])
        if L.prof:
            L.pinta(L.lin([(far[-1][0] - 1.8, far[-1][1] - .2), (far[-1][0] + 1.8, far[-1][1] - .2)], 1.6), d.get('camisa', '#efe2c4'), base=1)
        mano(L, far[-1][0], far[-1][1] + 1.8, p, -1, 2.5, 1)
    # piernas
    if falda:
        L.pinta(L.lin([(25, 55), (25, 60)], 3.4), d.get('medias', PIEL[d.get('piel', 'clara')]))
        L.pinta(L.lin([(32, 55), (32, 60)], 3.4), d.get('medias', PIEL[d.get('piel', 'clara')]), base=1)
    else:
        L.pinta(L.cur([(28.5, 48), (35 + g, 48), (35, 58), (29.5, 59)]), pan, base=1)
        q = L.pinta(L.cur([(21 - g, 48), (29, 48), (28, 59), (21.5, 59)]), pan)
        pliegues(L, q, [[(22, 53), (25, 54.4)], [(24, 56), (27.4, 55)], [(27, 50.4), (24.6, 52)]])
        if L.prof:
            L.pinta(L.eli(24.6, 54.6, 2, 1.8) & q, rampa(pan)[3], vol=.5, borde=False)
    L.pinta(L.cur([(29.5, 57.5), (34.5, 57), (37.5, 60.8), (37, 63), (29.5, 63)]), bot, base=1)
    b = L.pinta(L.cur([(21, 57.5), (27, 57.5), (29.8, 61), (29.3, 63.6), (21, 63.6)]), bot)
    if L.prof:
        L.plano(L.rec(20, 62.7, 11, 1) & b, rampa(bot)[0]), L.plano(L.rec(29, 62.2, 10, 1) & (L.a[..., 3] > 0) & L.rec(29.6, 60, 9, 4), rampa(bot)[0])
        L.pinta(L.lin([(21.6, 57.8), (27, 57.8)], 1.9), rampa(bot)[3], vol=.6)
        for y in (59.6, 61):
            L.plano(L.lin([(24.6, y), (27, y - .5)], .5), '#f0d8a0')
    if falda:
        m = L.cur([(21, 44), (35, 44), (39 + g, 57), (36, 59.5), (28, 60.5), (19, 59), (17 - g, 56)])
        L.pinta(m, falda, tex=.3)
        for x in (22, 27, 32):
            L.mezcla(L.lin([(x + 1, 49), (x - (28 - x) * .25, 59)], .9) & m, (20, 10, 40), .28)
    # tronco
    t = L.cur([(20.5 - g, 35), (28, 32.5), (36 + g, 35), (36.5 + g, 43), (35.5 + g, 50), (28, 51.5), (20 - g, 50), (19.5 - g, 42)])
    L.pinta(t, ropa)
    pliegues(L, t, [[(21.4, 41), (24.6, 43)], [(21, 45), (24, 46)], [(36, 44), (34.6, 47)]])
    if d.get('abierta', True):                               # pechera
        c = L.cur([(27.5, 33), (34, 33.5), (34.5 + g, 42), (34 + g, 50), (28.5, 51), (28, 42)]) & t
        L.pinta(c, cam, vol=.7)
        pliegues(L, c, [[(30, 38), (30.6, 44)], [(33, 40), (32.4, 45)]], .18)
        if L.prof:                                            # solapas de la prenda
            L.pinta(L.pol([(27.4, 32.8), (29.4, 34.4), (27.6, 41), (25, 36)]), ropa, base=3, vol=.5)
            L.pinta(L.pol([(34.2, 33.2), (33, 34.6), (34.6, 40), (36.4, 36)]), ropa, base=2, vol=.5)
        if d.get('botones'):
            for y in (38, 42, 46):
                L.px(31, y, d['botones'])
    if 'cuadros' in d:
        for y in (36, 40, 44, 48):
            L.mezcla(L.rec(16, y, 26, 1) & t, d['cuadros'], .55)
        for x in (22, 26, 30, 34):
            L.mezcla(L.rec(x, 32, 1, 20) & t, d['cuadros'], .55)
    if 'delantal' in d:
        dm = L.cur([(24.5, 38), (34, 38), (36, 47), (37, 57), (31, 58.5), (24, 57.5), (23.5, 47)])
        L.pinta(dm, d['delantal'], vol=.8)
        L.px(26, 50, rampa(d['delantal'])[1], 6, 1)
    if 'tirantes' in d:
        for a, b in ((25, 26), (33, 32.5)):
            L.plano(L.lin([(a, 34), (b, 50)], 1.7) & t, d['tirantes'])
    if 'banda' in d:
        L.pinta(L.lin([(22, 36), (35, 49)], 3.2) & t, d['banda'])
    if d.get('cinto', '#3a261c') and not falda:
        z = L.rec(14, 47.2, 28, 2.6) & t
        L.pinta(z, d.get('cinto', '#5a3b26'), vol=.4, base=1)
        L.px(30, 47.4, '#f0c04e', 2.4, 2.2)
    if d.get('zurron'):
        L.pinta(L.lin([(33, 34), (21, 46)], 1.5) & t, d['zurron'])
        L.pinta(L.cur([(17, 45), (23, 45), (23.6, 52), (16.6, 52)]), d['zurron'])
        L.px(19.4, 48, '#f0c04e')
    return p


def brazo(L, d, p):
    g = d.get('gordo', 0)
    n = d.get('cerca', [(20.5 - g, 37.5), (17.6 - g, 43), (18.4 - g, 48.4)])
    ropa = d.get('manga', d.get('ropa', '#6a5a3c'))
    m = L.pinta(L.lin(n, 5.4), ropa)
    pliegues(L, m, [[(n[1][0] - 2, n[1][1] - 2), (n[1][0] + 1.6, n[1][1] - .8)], [(n[1][0] - 2, n[1][1] + .8), (n[1][0] + 1.8, n[1][1] + 1.4)]])
    x, y = n[-1]
    if d.get('puno', True):
        L.pinta(L.eli(x, y - .3, 2.9, 1.7), d.get('camisa', '#efe2c4'))
    mano(L, x + .1, y + 2.1, p if not d.get('guante') else d['guante'], 1, 2.8)


def cuello(L, d):
    if 'panuelo' in d:
        c = d['panuelo']
        L.pinta(L.cur([(20.5, 32), (28, 34), (36.5, 31.5), (36.6, 35), (29, 38), (20.8, 36)]), c)
        L.pinta(L.cur([(22, 35.5), (26, 36.5), (25.5, 43), (22, 42)]), c, base=1)


def cabeza(L, d, p):
    if d.get('orejas', True):
        L.pinta(L.eli(19.7, 24.6, 2.4, 3), p, base=1)
    cara = L.cur([(20, 15), (28, 11.5), (36.5, 15), (38.6, 23), (37, 30), (30.5, 33.8), (23.5, 32), (19.2, 25)])
    L.pinta(cara, p, sig=1.8, vol=.75, sesgo=.12)
    L.mezcla(L.eli(24.6, 28.6, 2.3, 1.4), (232, 88, 63), .38)
    L.mezcla(L.eli(36, 28.4, 1.6, 1.3), (232, 88, 63), .32)
    if L.prof:
        L.mezcla(L.cur([(19, 14), (28, 11), (38, 14), (38.6, 20.4), (28, 18.6), (19, 21)]) & cara, (120, 50, 70), .28)   # sombra del pelo
        L.mezcla(L.cur([(23, 31), (30, 32.4), (37, 29.6), (36, 33), (30, 35), (24, 34)]) & cara, (130, 50, 70), .3)
        L.pinta(L.eli(19.6, 24.8, 1.2, 1.7), p, base=0, borde=False)
        if not d.get('nariz'):
            L.plano(L.lin([(32.2, 26), (32.8, 27.4), (31.8, 27.8)], .6), tuple(int(v * .72) for v in p[2]))
    return cara


def ojos(L, d):
    c, o = d.get('ojos', '#231a2c'), d.get('mirada', 'normal')
    ce = d.get('ceja', '#3a2a20')
    if o in ('normal', 'enfado') and L.prof:                  # ojo con blanco, iris, brillo y pestaña
        iris = d.get('iris', '#7a4a2c')
        for x, w in ((26.4, 4), (33, 3.6)):
            y = 22.4 if o == 'normal' else 23
            f = L.cur([(x, y + 1.4), (x + w * .5, y - .4), (x + w, y + 1.2), (x + w * .9, y + 4), (x + w * .4, y + 4.7), (x, y + 3.8)])
            L.plano(f, '#fffaf0'), L.mezcla(f & L.rec(x - 1, y - 1, 7, 2), (120, 120, 170), .4)
            L.plano(L.eli(x + w * .6, y + 2.4, 1.45, 2.1) & f, iris), L.plano(L.eli(x + w * .64, y + 2.4, .8, 1.3), c), L.px(x + w * .5, y + 1.1, '#ffffff', .8, .9)
            L.plano(L.lin([(x - .3, y + 1.2), (x + w * .5, y - .3), (x + w + .2, y + 1.1)], .8), '#2a1a24')
    elif o == 'normal':
        for x in (27.4, 33.8):
            L.px(x, 22.6, c, 2, 4.2)
            L.px(x, 22.6, '#ffffff', 1, 1.2)
    if o == 'maga':                                            # ojos grandes, párpado de color y pestañas
        for x in (26.6, 33.2):
            L.plano(L.cur([(x - .6, 23), (x + 1.8, 21.4), (x + 4, 22.6), (x + 3.8, 24), (x, 24)]), '#58c8c0')
            L.plano(L.cur([(x - .2, 23.4), (x + 1.8, 22.6), (x + 3.7, 23.6), (x + 3.2, 26.6), (x + .4, 26.6)]), '#ffffff')
            L.px(x + 1.4, 23, c, 1.8, 3.6), L.px(x + 1.4, 23.4, '#ffffff', .7, 1)
            L.px(x - .8, 22.6, c, 4.8, .7), L.px(x + 3.8, 21.8, c, .9, .9)
    if o == 'dormido':
        for x in (26.6, 33):
            L.px(x, 25, c, 3.4, 1)
            L.px(x + (0 if x < 30 else 2.4), 24, c, 1, 1)
    if o == 'enfado' and not L.prof:
        for x in (27.4, 33.8):
            L.px(x, 23.4, c, 2, 3.4)
            L.px(x, 23.4, '#ffffff', 1, 1)
    if d.get('cejas', True):
        k = d.get('ceja_y', 20.4)
        if o == 'enfado':
            L.plano(L.pol([(25.6, k), (30, k + 1.8), (30, k + 3), (25.6, k + 1.3)]), ce)
            L.plano(L.pol([(37.2, k), (33, k + 1.8), (33, k + 3), (37.2, k + 1.3)]), ce)
        else:
            L.px(26.4, k, ce, 3.6, 1)
            L.px(33.4, k, ce, 3.2, 1)
    if d.get('nariz'):
        L.pinta(L.eli(32, 27.4, d['nariz'] + .4, d['nariz']), d.get('nariz_c', '#e8805c'))
    b = d.get('boca', 'recta')
    if b == 'recta':
        L.px(30.4, 30, '#7a3b30', 3, 1)
    if b == 'risa':
        L.plano(L.cur([(28.6, 28.8), (35, 28.8), (33.6, 31.6), (30.4, 31.8)]), '#6e1f22')
        L.px(29.6, 28.8, '#ffffff', 4.4, 1)
    if b == 'o':
        L.plano(L.eli(32, 30.6, 1.6, 1.8), '#6e1f22')
    if b == 'labios':
        L.plano(L.cur([(29.8, 30), (31.4, 29.2), (32.4, 29.7), (33.4, 29.2), (34.8, 30), (32.4, 31.8)]), '#c8344a')
        L.px(30.2, 30, '#8a1f38', 4.2, .6)
    if b == 'mueca':
        L.px(29.6, 30.4, '#7a3b30', 3.2, 1)
        L.px(32.6, 29.6, '#7a3b30', 2, 1)
    if 'gafas' in d:
        for x in (28.4, 34.8):
            m = L.eli(x, 24.6, 3, 3.1)
            i = L.eli(x, 24.6, 2.05, 2.15)
            if d['gafas'] == 'sol':
                L.plano(m, '#17131f')
                L.px(x - 1.4, 23, '#6f7f96', 1.4, 1)
            else:
                L.plano(m & ~i, d['gafas'])
        L.px(30.6, 24, '#17131f' if d['gafas'] == 'sol' else d['gafas'], 2, 1)
        L.px(20.8, 23.6, '#17131f' if d['gafas'] == 'sol' else d['gafas'], 5, 1)
    if 'bigote' in d:
        z = d.get('bigote_t', 1)
        L.pinta(L.cur([(32, 27.6), (36 + z, 27.4 - z * .3), (38 + z * 1.4, 29), (35.4, 31 + z * .4), (32, 29.8), (28, 31.2 + z * .4), (24.6 - z * 1.4, 29.2), (27, 27.4 - z * .3)]), d['bigote'])
    if 'barba' in d:
        l = d.get('barba_l', 0)
        L.pinta(L.cur([(19.6, 25), (23, 28.4), (28, 29.6), (32, 28.6), (36, 29.4), (38.6, 26), (38, 32), (34.5, 37 + l), (30, 39 + l * 1.5), (25, 37 + l), (20.6, 32)]) & ~L.eli(32, 30.6, 2.2, .9), d['barba'], pelo=(29, 20, 11))
        L.px(30.6, 30.4, '#7a2a28', 3, 1)
    if d.get('perilla'):
        L.mezcla(L.cur([(20.6, 27), (26, 28), (32, 27), (38, 27), (37, 31), (30.6, 34), (23, 32.4)]), (70, 50, 60), .34)
        L.px(30.4, 30, '#7a3b30', 3, 1)


# ---------- peinados: detras se pinta antes del cuerpo
def pelo_detras(L, d):
    h, c = d.get('pelo'), d.get('pelo_c', '#5a3422')
    if h == 'melena':
        L.pinta(L.cur([(19, 13), (28, 8), (36, 13), (35, 28), (31, 38), (26, 43), (20, 41), (14.4, 43), (13.4, 32), (15, 21)]), c, pelo=(26, 10, 13), base=1)
    if h == 'coleta':
        L.pinta(L.cur([(19, 13), (12, 11), (8, 18), (9.4, 27), (7, 34), (13, 31), (16, 24)]), c, pelo=(20, 10, 10))
        L.pinta(L.eli(18, 14.4, 2, 2.4), '#d8453a')
    if h == 'trenza':
        for i, (x, y) in enumerate(((16.6, 29), (15, 33.6), (14.4, 38), (14.8, 42))):
            L.pinta(L.eli(x, y, 3.2 - i * .25, 2.8), c, pelo=(x, y - 5, 5))
        L.pinta(L.eli(15.2, 45, 1.6, 1.2), '#d8453a')
        L.pinta(L.eli(15.6, 47.4, 1.8, 2), c)
    if h == 'mono':
        L.pinta(L.eli(18.4, 9.4, 5, 4.8), c, pelo=(18, 5, 7))


def pelo_delante(L, d):
    h, c = d.get('pelo'), d.get('pelo_c', '#5a3422')
    if h in (None, 'calvo'):
        if h == 'calvo':
            L.pinta(L.cur([(19.8, 18), (22.4, 19.6), (22, 25), (20.6, 28.6), (16.4, 27), (15.6, 22), (17.4, 18.4)]), c, pelo=(24, 22, 8))
        return
    if h == 'rizos':
        m = np.zeros((L.h, L.w), bool)
        for x, y, r in ((18.6, 24, 3.6), (17, 19, 4.2), (19, 13.4, 4.6), (24, 9.6, 4.8), (30, 8.8, 4.8), (35.6, 11.6, 4.4), (38.6, 16, 3.4), (27, 14, 4.4), (33, 14.6, 3.4), (22, 17, 4)):
            L.pinta(L.eli(x, y, r, r), c, sig=1.2)
        return
    if h == 'pinchos':
        m = L.pol([(17.4, 28), (15.4, 22), (12.4, 20), (15.6, 17), (12.6, 12.4), (17.6, 12.4), (17, 6.4), (22.4, 9), (24.6, 3.6), (28.4, 7.6), (33, 3.4), (34.2, 8), (39.4, 7), (38.6, 11.6), (42, 13.6), (39.4, 17), (39, 21.4), (36.6, 16.8), (34, 20), (31.6, 16.4), (28, 20.6), (26, 17), (23.4, 21.4), (21.6, 24.4), (20.4, 28)])
    elif h == 'tupe':
        m = L.cur([(18, 26), (16, 18), (18.4, 11), (25, 6.6), (33, 3.4), (41, 6), (41.6, 11.4), (37.6, 14.6), (31, 14.4), (25.4, 16.6), (22, 20.4), (21, 26)])
    elif h == 'raya':
        m = L.cur([(18, 28), (15.8, 19), (19, 10.6), (27, 7), (35.6, 9), (39.8, 15), (39.4, 21), (36.6, 17.4), (31, 14.6), (26, 18.6), (22.6, 21), (21, 28)])
    else:                                                     # flequillo: melena, coleta, trenza, mono
        m = L.cur([(18, 28.6), (15.6, 20), (18.4, 11), (27, 7), (36, 9), (40, 16), (39.6, 24), (37.4, 19), (34, 17.4), (31.4, 18.6), (28.6, 17), (25, 20.4), (22.4, 22), (21.2, 28)])
    L.pinta(m, c, pelo=(26, 8, 15), sig=2)


def sombrero(L, d):
    s, c = d.get('gorro'), d.get('gorro_c', '#7a5230')
    if L.prof and s:                                          # el sombrero da sombra a la frente
        L.mezcla(L.cur([(19, 15), (28, 14), (39, 15), (38.6, 21), (28, 20), (19.4, 22)]) & (L.a[..., 3] > 0), (50, 20, 60), .26)
    if s == 'boina':
        L.pinta(L.cur([(17, 17), (13.6, 12), (18, 6.4), (28, 5), (38.6, 8), (41.4, 13), (38.4, 16.6), (28, 14.6)]), c, sig=2.2)
        L.pinta(L.lin([(28, 5.4), (29.4, 2.4)], 1.5), c)
    if s == 'paja':
        L.pinta(L.cur([(10, 17), (18, 12.6), (30, 12), (42, 13.6), (46, 18), (38, 21), (26, 20), (15, 21.4)]), '#dcae5c', tex=.7)
        L.pinta(L.cur([(19, 15), (19.6, 7), (28, 4), (37, 7), (38, 15), (28, 17)]), '#e6bd6c', tex=.7)
        L.pinta(L.cur([(19, 12.4), (28, 14.4), (38, 12.4), (38.2, 15.6), (28, 17.6), (18.8, 15.6)]), c, vol=.5)
    if s == 'gorra':
        L.pinta(L.cur([(17.4, 17), (17, 9), (27, 4.8), (37, 8), (39.4, 16), (28, 14.6)]), c, sig=2.2)
        L.pinta(L.cur([(27, 13.4), (39, 13), (45, 17.4), (38, 18.4), (28, 16.8)]), c, base=1)
        L.px(26.6, 5, rampa(c)[4], 2, 1)
    if s == 'panuelo':
        L.pinta(L.cur([(17, 26), (15.6, 17), (19, 9.6), (28, 6), (37, 9.6), (40, 18), (36, 15.4), (28, 14), (22.6, 18), (20.6, 25)]), c, sig=2.2)
        L.pinta(L.cur([(17, 24), (20, 25), (17, 32), (13, 31)]), c, base=1)
        for x, y in ((21, 12), (27, 9), (33, 11), (18.6, 18)):
            L.px(x, y, '#fff3d6', 1.4, 1.4)
    if s == 'chistera':
        L.pinta(L.cur([(13, 15), (22, 12), (35, 12), (43, 15), (36, 18.4), (28, 18), (19, 18.4)]), c)
        L.pinta(L.cur([(19.4, 14), (18.4, 3.4), (28, 2.2), (38, 3.4), (37, 14), (28, 16)]), c, sig=2.4)
        L.pinta(L.cur([(19.2, 10.4), (28, 12.4), (37.2, 10.4), (37, 14), (28, 16), (19.4, 14)]), d.get('cinta', '#d8453a'), vol=.5)
    if s == 'lana':
        L.pinta(L.cur([(17.6, 15), (18.6, 7), (28, 3.4), (37.4, 7), (39, 15), (28, 13)]), c, tex=1.1)
        L.pinta(L.cur([(16.4, 13.6), (28, 11.4), (40, 13.6), (40.4, 18), (28, 16), (16.4, 18.4)]), '#efe2c4', tex=.9)
        L.pinta(L.eli(28, 2.8, 3, 2.7), '#efe2c4', tex=1)
    if s == 'visera':
        L.pinta(L.cur([(16, 16), (28, 13), (40, 15), (40, 18.6), (28, 17), (16.4, 19.6)]), c)
    if s == 'flor':
        for a in range(5):
            L.pinta(L.eli(20.4 + 2.2 * math.cos(a * 1.257), 13.4 + 2.2 * math.sin(a * 1.257), 1.6, 1.6), c, borde=a == 0)
        L.px(19.8, 12.8, '#ffe07a', 1.4, 1.4)
    if s == 'explora':
        L.pinta(L.cur([(17.4, 16), (17.4, 8.6), (28, 5), (38, 8.6), (39, 16), (28, 14.6)]), c, sig=2.2)
        L.pinta(L.cur([(17, 13), (28, 11), (39.4, 13), (39.4, 16.6), (28, 14.6), (17, 17)]), '#4a3226', vol=.5)
        for x in (24.6, 33):
            L.pinta(L.eli(x, 13, 3.5, 3.1), '#b98a45')
            L.pinta(L.eli(x, 13, 2.3, 2), '#7fc4d6', vol=1.4)


# ---------- trastos en las manos
def trasto(L, d, cual=None):
    t = cual or d.get('trasto')
    if t == 'horca':
        L.pinta(L.lin([(16.6, 24), (18.6, 62)], 1.7), '#9a6a3c')
        for x in (12.6, 16, 19.4):
            L.pinta(L.lin([(x, 15), (x + .4, 23)], 1.3), '#b9c4cc')
        L.pinta(L.lin([(12.8, 23.6), (19.8, 23)], 1.6), '#b9c4cc')
    if t == 'cesta':
        L.pinta(L.lin([(12, 52), (14, 47.6), (20, 47.4), (24, 52)], 1.3), '#8a5a30')
        L.pinta(L.cur([(10.4, 51.6), (24.6, 51.6), (23, 59), (12, 59)]), '#c08a4a', tex=1.6)
        for x, c in ((13.4, '#d8453a'), (17.4, '#7fae4a'), (21.2, '#e8963a')):
            L.pinta(L.eli(x, 51, 2.3, 2.1), c)
    if t == 'farol':
        L.pinta(L.lin([(18.4, 50), (18.4, 53)], 1), '#4a3a30')
        L.pinta(L.rec(15.4, 53, 6.4, 8), '#3a2f2c')
        L.plano(L.rec(16.6, 54.4, 4, 5), '#ffd76a')
        L.px(17.8, 55.6, '#fff7d0', 1.6, 2.6)
    if t == 'pan':
        L.pinta(L.lin([(14, 37), (20.6, 56)], 3.6), '#d99a4a')
        for k in (0, 1, 2, 3):
            L.plano(L.lin([(14 + k * 1.7, 41 + k * 4), (16.8 + k * 1.7, 40 + k * 4)], .9), '#f4cf8a')
    if t == 'baston':
        L.pinta(L.lin([(18, 48), (17.6, 62.6)], 1.8), '#7a4f2e')
        L.pinta(L.lin([(18, 48), (15.6, 45.6), (13.4, 47.4)], 1.8), '#7a4f2e')
    if t == 'maleta':
        L.pinta(L.rec(10.6, 52, 14, 9.6), '#8a5330')
        L.px(10.6, 56, '#5e3518', 14, 1)
        L.px(16.6, 55, '#f0c04e', 2.4, 2.6)
    if t == 'gallina':
        L.pinta(L.cur([(9, 49), (12, 44.6), (17, 46), (22, 43.4), (23.4, 48), (20, 53.4), (12.6, 53.4)]), '#f6f0e2')
        L.pinta(L.eli(22.6, 41.6, 2.7, 2.8), '#f6f0e2')
        L.px(21.6, 37.8, '#d8453a', 2.6, 1.5)
        L.px(25, 41.6, '#f0b030', 2, 1.3)
        L.px(22.8, 40.8, '#231a2c', 1, 1)
        L.plano(L.lin([(13, 48.6), (18, 49.6)], 1), '#cfc4ad')
    if t == 'taza':
        L.pinta(L.rec(14.6, 46.6, 7, 6.4), '#efe2c4')
        L.px(15.2, 46.8, '#5a3422', 5.8, 1.2)
        for x in (16, 19):
            L.px(x, 42.4, '#ffffff', 1, 1.4)
            L.px(x + 1, 40, '#e8e8ee', 1, 1.6)
    if t == 'flores':
        L.pinta(L.lin([(18.4, 49), (17, 40)], 1), '#5f8f3f')
        L.pinta(L.lin([(19, 49), (21, 41)], 1), '#5f8f3f')
        for x, y, c in ((14.4, 39.4, '#e8583f'), (18, 36.6, '#ffd35c'), (21.8, 39.4, '#f29ab0')):
            L.pinta(L.eli(x, y, 2.5, 2.4), c)
            L.px(x - .4, y - .4, '#fff3d6')
        L.pinta(L.cur([(15.6, 46.6), (21.6, 46.6), (19.6, 53), (17.4, 53)]), '#efe2c4')
    if t == 'pescado':
        L.pinta(L.lin([(18.6, 50), (18.6, 52)], .9), '#efe2c4')
        L.pinta(L.cur([(18.6, 51), (21.6, 55), (20, 60), (21.6, 63), (15.8, 63), (17.2, 60), (15.6, 55)]), '#8fb3c4')
        L.px(17.8, 53.4, '#231a2c')
    if t == 'escoba':
        L.pinta(L.lin([(15, 18), (18.4, 50)], 1.7), '#9a6a3c')
        L.pinta(L.cur([(16.4, 50), (21, 50), (24, 62.6), (13.6, 63)]), '#d9a94c', tex=1.6)
        L.px(16.4, 51.6, '#a83a2c', 5, 1.2)
    if t == 'gato':
        L.pinta(L.cur([(12, 53), (11, 45), (16, 42.6), (22, 45), (23.4, 52), (18, 55)]), '#e08a3c')
        L.pinta(L.eli(20.6, 41.4, 3.8, 3.4), '#e08a3c')
        L.pinta(L.pol([(17.4, 39.6), (17.4, 35.6), (20.4, 38)]), '#e08a3c')
        L.pinta(L.pol([(21.6, 38), (24.4, 35.6), (24.4, 39.8)]), '#e08a3c')
        L.px(19.4, 41, '#231a2c'), L.px(22, 41, '#231a2c')
        L.px(12.6, 47, '#a85a1c', 4, 1), L.px(12.6, 50, '#a85a1c', 5, 1)
    if t == 'regadera':
        L.pinta(L.rec(12, 52, 9.6, 8), '#6f9aa8')
        L.pinta(L.lin([(12.4, 57), (7, 51.6)], 1.8), '#6f9aa8')
        L.pinta(L.lin([(14, 52), (17, 49), (20, 52)], 1.2), '#6f9aa8')


def persona(d, S=1, antes=None, despues=None, borde=True, prof=False):
    np.random.seed(3)
    L = Lienzo(W, H, S)
    L.prof = prof
    if antes:
        antes(L)
    if d.get('mochila'):
        L.pinta(L.cur([(12.4, 34), (19, 32.6), (23, 35), (23, 48), (18, 50), (11.6, 47.6)]), d['mochila'])
        L.pinta(L.cur([(12, 41), (18, 41.6), (18, 48), (12.4, 47)]), d['mochila'], base=1)
        L.pinta(L.lin([(12.6, 31.6), (21, 31.6)], 3), '#a8683a')
    pelo_detras(L, d)
    p = cuerpo(L, d)
    cuello(L, d)
    cabeza(L, d, p)
    ojos(L, d)
    pelo_delante(L, d)
    sombrero(L, d)
    if d.get('trasto_detras'):
        trasto(L, d)
    if d.get('sin_brazos') is None:
        brazo(L, d, p)
    if not d.get('trasto_detras'):
        trasto(L, d)
        if d.get('trasto') in ('pan', 'flores', 'gallina', 'gato'):
            n = d.get('cerca', [(0, 0), (0, 0), (18.4 - d.get('gordo', 0), 48.4)])[-1]
            L.pinta(L.eli(n[0] + .1, n[1] + 1.6, 2.5, 2.2), p)
    if despues:
        despues(L, p)
    return L.contorno() if borde else L


VECINOS = [
 dict(pelo='pinchos', pelo_c='#6b3f26', gorro='boina', gorro_c='#c23b30', ropa='#7d5a34', camisa='#e8d8b0', pant='#46506a', panuelo='#d8453a', trasto='horca', trasto_detras=1, zurron='#8a5530'),
 dict(pelo='trenza', pelo_c='#a8522a', gorro='paja', gorro_c='#2f8f94', ropa='#5c8a4a', camisa='#f0e2c0', falda='#7a5a8a', trasto='cesta', piel='clara'),
 dict(pelo='melena', pelo_c='#2b2230', gorro='panuelo', gorro_c='#d8903a', ropa='#8a3a4a', camisa='#f0dcc0', falda='#c05a3a', delantal='#efe2c4', trasto='farol', piel='tostada'),
 dict(pelo='raya', pelo_c='#2b2230', gorro='gorra', gorro_c='#3a5a94', ropa='#3f5f8a', camisa='#e8e0d0', pant='#4a4038', bigote='#2b2230', bigote_t=.4, trasto='pan', piel='media'),
 dict(pelo='mono', pelo_c='#c9c6cf', ropa='#6a4a7a', camisa='#d8c8e0', falda='#4a3a5a', panuelo='#b89ad0', gafas='#e0b050', trasto='baston', piel='oscura', ceja='#e0dde4'),
 dict(pelo='raya', pelo_c='#8a4a24', gorro='chistera', gorro_c='#3a3444', cinta='#5e8a3a', ropa='#4c6a3c', camisa='#f0e6d0', pant='#3c3a48', bigote='#8a4a24', trasto='maleta'),
 dict(pelo='rizos', pelo_c='#8c2f24', ropa='#c9722c', camisa='#f0e2c0', pant='#5a4632', tirantes='#4a2e1c', trasto='gallina', piel='palida', boca='risa'),
 dict(pelo='raya', pelo_c='#c98a3c', gorro='lana', gorro_c='#3f9a94', ropa='#3a7a80', camisa='#d8e8e0', pant='#54506a', barba='#c98a3c', trasto='taza', gafas='#3a2a20', gordo=1.2),
 dict(pelo='melena', pelo_c='#4a2a1c', gorro='flor', gorro_c='#f0708a', ropa='#a85a34', camisa='#f4e2c8', falda='#3f7a6a', trasto='flores', piel='media', boca='risa'),
 dict(pelo='pinchos', pelo_c='#f0c050', ropa='#4a4458', camisa='#c8c0d4', pant='#6a5436', panuelo='#7a5aa0', mochila='#7a5a34', trasto='pescado', mirada='enfado'),
 dict(pelo='coleta', pelo_c='#e0a84a', ropa='#b84a44', camisa='#f6ead0', pant='#5a5044', panuelo='#f0d070', trasto='escoba', trasto_detras=1, piel='clara'),
 dict(pelo='calvo', pelo_c='#b8b4bc', ropa='#5a6a4a', camisa='#e4dac0', pant='#5a4a3a', barba='#cfccd4', barba_l=1.6, gordo=1.4, ceja='#b8b4bc', trasto='pan', piel='tostada'),
 dict(pelo='pinchos', pelo_c='#1f1a26', ropa='#ece6da', camisa='#7f9ab8', pant='#4a4a5a', gafas='#2b2230', cinto=None, trasto='regadera', piel='palida'),
 dict(pelo='coleta', pelo_c='#5a2f1c', gorro='explora', gorro_c='#9a6a3c', ropa='#6a7a44', camisa='#f0e2c0', pant='#6a5036', panuelo='#c23b30', zurron='#7a4a28', trasto='farol', piel='media'),
 dict(pelo='melena', pelo_c='#c9c6d4', gorro='visera', gorro_c='#4aa0a0', ropa='#3c4a6a', camisa='#dfe6ee', pant='#4a3a34', panuelo='#4aa0a0', trasto='gato', piel='oscura', ceja='#8a8794'),
 dict(pelo='tupe', pelo_c='#2b2230', ropa='#8a2f3a', camisa='#f4ecd8', pant='#2f3040', botones='#f0c04e', trasto='flores', piel='tostada', boca='mueca'),
 dict(pelo='trenza', pelo_c='#d8703a', gorro='lana', gorro_c='#7a4a9a', ropa='#c9983a', camisa='#f4e8cc', falda='#8a4a34', delantal='#dfe6d0', trasto='gallina', piel='palida', boca='risa'),
 dict(pelo='raya', pelo_c='#8a8794', gorro='boina', gorro_c='#3a3a48', ropa='#6a5a4a', camisa='#d8b070', pant='#3f4a5a', bigote='#8a8794', bigote_t=1, trasto='baston', gordo=1, ceja='#8a8794'),
 dict(pelo='rizos', pelo_c='#2b2230', ropa='#4a8aa8', camisa='#f4ecd8', falda='#e0a84a', gafas='#c23b30', trasto='cesta', piel='oscura', boca='risa'),
]


def fantasma(d, S=1):
    """El mismo vecino, versión espíritu: sábana y su sombrero o peinado."""
    L = Lienzo(W, H, S)
    b = rampa('#cfe6ea')
    m = L.cur([(28, 9), (37, 13), (39.6, 24), (40, 40), (41, 56), (37.4, 52.6), (33.6, 58), (29.6, 53), (25.4, 58), (22, 52.6), (16.6, 56.6), (17.4, 40), (17.6, 24), (20, 13)])
    L.pinta(m, b, sig=2.6)
    L.pinta(L.cur([(18, 34), (12, 32), (9.6, 36.6), (13.6, 39), (18, 40)]), b)
    L.pinta(L.cur([(39, 33), (45, 30), (47, 34.4), (43, 38), (39.4, 39)]), b, base=1)
    for x in (27, 34):
        for a, c in ((0, 0), (1, 1), (2, 2), (2, 0), (0, 2)):
            L.px(x - 1.4 + a * 1.3, 22 + c * 1.3, '#2a3550', 1.3, 1.3)
    L.plano(L.eli(31.4, 30.4, 2.4, 2.9), '#2a3550')
    if d.get('gorro') and d['gorro'] != 'flor':
        sombrero(L, d)
    elif d.get('pelo') != 'calvo':
        pelo_delante(L, {**d, 'pelo': d['pelo'] if d['pelo'] in ('pinchos', 'tupe', 'raya', 'rizos') else 'fleq'})
    if 'gafas' in d:
        for x in (28.6, 35.4):
            L.plano(L.eli(x, 23.6, 3.4, 3.5) & ~L.eli(x, 23.6, 2.4, 2.5), d['gafas'] if d['gafas'] != 'sol' else '#17131f')
    return L.contorno((40, 60, 92))


if __name__ == '__main__':
    from PIL import Image
    n = len(VECINOS)
    hoja = Image.new('RGBA', (W * n, H * 2))
    for i, v in enumerate(VECINOS):
        hoja.paste(persona(v).img(), (i * W, 0))
        hoja.paste(fantasma(v).img(), (i * W, H))
    hoja.save('../img/vecinos.png', optimize=True)
    t = Image.new('RGBA', (W * 7, H * 4), (92, 120, 66, 255))
    for i in range(n):
        s = hoja.crop((i * W, 0, i * W + W, H)); t.paste(s, (i % 7 * W, i // 7 * H), s)
    for i in range(7):
        s = hoja.crop((i * W, H, i * W + W, 2 * H)); t.paste(s, (i * W, 3 * H), s)
    t.resize((W * 7 * 4, H * 4 * 4), 0).save('/tmp/gente.png')

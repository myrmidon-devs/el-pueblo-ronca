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
        if L.prof:
            if d.get('lunares'):
                for x, y in ((20, 52), (24, 50), (24.6, 55), (29, 52.6), (33, 50.4), (34, 55.4), (37, 53)):
                    L.plano(L.eli(x, y, .9, .9) & m, d['lunares'])
            L.plano((L.cur([(15, 55.4), (19, 57.4), (28, 58.8), (36, 58), (40, 55.6), (40, 57), (36, 59.4), (28, 60.2), (19, 58.8), (15, 57)])) & m, d.get('puntilla', rampa(falda)[3]))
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
    if L.prof:
        lado = t & L.rec(14, 32, 13, 20)
        if d.get('rayas'):                                    # jersey de rayas
            for y in range(37, 47, 3):
                L.mezcla(L.rec(16, y, 26, 1.4) & t, d['rayas'], .85)
        if d.get('bolsillo'):
            L.pinta(L.cur([(21.4, 42.4), (25.6, 42.8), (25.4, 46.4), (21.6, 46)]), ropa, base=3, vol=.4)
            L.plano(L.lin([(21.6, 43.4), (25.4, 43.7)], .5), rampa(ropa)[0])
        if d.get('bordado'):                                  # cenefa en el bajo de la prenda
            for x in range(20, 27, 2):
                L.plano(L.pol([(x, 45.6), (x + 1, 44.6), (x + 2, 45.6), (x + 1, 46.6)]) & lado, d['bordado'])
        if d.get('medalla'):
            L.plano(L.pol([(23, 38), (25.4, 38), (24.2, 41)]), '#d8404c'), L.pinta(L.eli(24.2, 41.8, 1.5, 1.5), '#f6c23e', vol=1.4)
        if d.get('pajarita'):
            L.pinta(L.pol([(31, 34.6), (27.6, 33), (27.8, 37)]), d['pajarita']), L.pinta(L.pol([(31, 34.6), (34.6, 33), (34.4, 37)]), d['pajarita'], base=1), L.px(30.4, 34, rampa(d['pajarita'])[3], 1.2, 1.4)
        if d.get('lazo'):
            L.plano(L.lin([(29.6, 34), (30.4, 39)], 1) | L.lin([(32, 34), (31.6, 40)], 1), d['lazo'])
    if 'delantal' in d:
        dm = L.cur([(24.5, 38), (34, 38), (36, 47), (37, 57), (31, 58.5), (24, 57.5), (23.5, 47)])
        L.pinta(dm, d['delantal'], vol=.8)
        L.pinta(L.cur([(26.4, 47), (32.6, 47), (32.4, 51.6), (26.6, 51.6)]), d['delantal'], vol=.4, base=3 if L.prof else 2) if L.prof else L.px(26, 50, rampa(d['delantal'])[1], 6, 1)
        if L.prof:
            for x in range(24, 37, 2):
                L.plano(L.eli(x, 57.6, .8, .7) & dm, '#ffffff')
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
    if False:                  # ojo con blanco, iris, brillo y pestaña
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
    if o == 'enfado':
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
    elif h == 'cresta':
        L.mezcla(L.cur([(19.6, 25), (18.4, 16), (24, 11), (34, 11), (38.4, 17), (34, 15.6), (26, 17), (22, 22)]), (60, 40, 60), .55)
        for q in ([(17, 22), (22, 15), (9.6, 13.4)], [(18, 15), (25, 11), (13, 5)], [(22, 12), (30, 10), (21.6, 2.4)], [(27, 11), (35, 11), (32, 2.6)], [(32, 11.4), (38, 15), (41, 7)]):
            L.pinta(L.pol(q), c, sig=1.6)
        return
    elif h == 'raya':
        m = L.cur([(18, 28), (15.8, 19), (19, 10.6), (27, 7), (35.6, 9), (39.8, 15), (39.4, 21), (36.6, 17.4), (31, 14.6), (26, 18.6), (22.6, 21), (21, 28)])
    else:                                                     # flequillo: melena, coleta, trenza, mono
        m = L.cur([(18, 28.6), (15.6, 20), (18.4, 11), (27, 7), (36, 9), (40, 16), (39.6, 24), (37.4, 19), (34, 17.4), (31.4, 18.6), (28.6, 17), (25, 20.4), (22.4, 22), (21.2, 28)])
    L.pinta(m, c, pelo=(26, 8, 15), sig=2)


def sombrero(L, d):
    s, c = d.get('gorro'), d.get('gorro_c', '#7a5230')
    P = getattr(L, 'prof', False)
    if L.prof and s:                                          # el sombrero da sombra a la frente
        L.mezcla(L.cur([(19, 15), (28, 14), (39, 15), (38.6, 21), (28, 20), (19.4, 22)]) & (L.a[..., 3] > 0), (50, 20, 60), .26)
    if s == 'boina':
        L.pinta(L.cur([(17, 17), (13.6, 12), (18, 6.4), (28, 5), (38.6, 8), (41.4, 13), (38.4, 16.6), (28, 14.6)]), c, sig=2.2)
        L.pinta(L.lin([(28, 5.4), (29.4, 2.4)], 1.5), c)
        if P:
            L.pinta(L.cur([(18.4, 15.4), (28, 13.4), (38.4, 15.2), (38.4, 17.4), (28, 15.4), (18.4, 17.6)]), c, base=1, vol=.4)
    if s == 'paja':
        L.pinta(L.cur([(10, 17), (18, 12.6), (30, 12), (42, 13.6), (46, 18), (38, 21), (26, 20), (15, 21.4)]), '#dcae5c', tex=.7)
        L.pinta(L.cur([(19, 15), (19.6, 7), (28, 4), (37, 7), (38, 15), (28, 17)]), '#e6bd6c', tex=.7)
        if P:
            for y in (6.4, 8.8, 11.2):
                L.mezcla(L.lin([(20, y + 1), (28, y + 2.4), (37, y + 1)], .5), (150, 96, 40), .5)
            for x in range(13, 45, 4):
                L.mezcla(L.lin([(28 + (x - 28) * .7, 14), (x, 20)], .5) & (L.a[..., 3] > 0) & L.rec(9, 16, 40, 6), (150, 96, 40), .4)
        L.pinta(L.cur([(19, 12.4), (28, 14.4), (38, 12.4), (38.2, 15.6), (28, 17.6), (18.8, 15.6)]), c, vol=.5)
        if P and d.get('adorno'):
            for a in range(5):
                L.pinta(L.eli(35 + 1.9 * math.cos(a * 1.257), 13.6 + 1.9 * math.sin(a * 1.257), 1.4, 1.4), d['adorno'])
            L.pinta(L.eli(35, 13.6, 1.1, 1.1), '#ffd35c')
    if s == 'gorra':
        L.pinta(L.cur([(17.4, 17), (17, 9), (27, 4.8), (37, 8), (39.4, 16), (28, 14.6)]), c, sig=2.2)
        L.pinta(L.cur([(27, 13.4), (39, 13), (45, 17.4), (38, 18.4), (28, 16.8)]), c, base=1)
        L.px(26.6, 5, rampa(c)[4], 2, 1)
        if P:
            for q in ([(27.6, 5), (24, 14.6)], [(28.4, 5), (33, 13.6)]):
                L.plano(L.lin(q, .6), rampa(c)[1])
            if d.get('chapa'):
                L.pinta(L.eli(34, 11.6, 2.3, 2.1), d['chapa'], vol=1.4)
    if s == 'panuelo':
        L.pinta(L.cur([(17, 26), (15.6, 17), (19, 9.6), (28, 6), (37, 9.6), (40, 18), (36, 15.4), (28, 14), (22.6, 18), (20.6, 25)]), c, sig=2.2)
        L.pinta(L.cur([(17, 24), (20, 25), (17, 32), (13, 31)]), c, base=1)
        for x, y in ((21, 12), (27, 9), (33, 11), (18.6, 18)):
            L.px(x, y, '#fff3d6', 1.4, 1.4)
    if s == 'chistera':
        L.pinta(L.cur([(13, 15), (22, 12), (35, 12), (43, 15), (36, 18.4), (28, 18), (19, 18.4)]), c)
        L.pinta(L.cur([(19.4, 14), (18.4, 3.4), (28, 2.2), (38, 3.4), (37, 14), (28, 16)]), c, sig=2.4)
        L.pinta(L.cur([(19.2, 10.4), (28, 12.4), (37.2, 10.4), (37, 14), (28, 16), (19.4, 14)]), d.get('cinta', '#d8453a'), vol=.5)
        if P and d.get('pluma'):
            L.pinta(L.cur([(35.4, 13), (36, 6), (40, .6), (41.4, 5), (38.6, 11)]), d['pluma']), L.plano(L.lin([(36, 12.4), (39.8, 3)], .5), rampa(d['pluma'])[4])
    if s == 'lana':
        L.pinta(L.cur([(17.6, 15), (18.6, 7), (28, 3.4), (37.4, 7), (39, 15), (28, 13)]), c, tex=1.1)
        L.pinta(L.cur([(16.4, 13.6), (28, 11.4), (40, 13.6), (40.4, 18), (28, 16), (16.4, 18.4)]), '#efe2c4', tex=.9)
        L.pinta(L.eli(28, 2.8, 3, 2.7), '#efe2c4', tex=1)
    if s == 'cocinero':
        L.pinta(L.cur([(18, 16), (17.6, 10), (28, 8), (38, 10), (38.6, 16), (28, 14)]), '#fbf6ee', vol=.8)
        for x, y, r_ in ((18.4, 8, 4.4), (37.4, 8.2, 4.2), (23.4, 6, 4.4), (32.6, 6, 4.4), (28, 7, 4.6)):
            L.pinta(L.eli(x, y, r_, r_ * .86), '#fbf6ee', sig=1.8)
        L.pinta(L.cur([(17.6, 13), (28, 11), (38.6, 13), (39, 17), (28, 15), (17.4, 17.4)]), '#e4dce8', vol=.4)
    if s == 'pescador':
        L.pinta(L.cur([(19.4, 14), (20, 6), (28, 4), (36.4, 6), (37.6, 14), (28, 15)]), c, sig=2.2)
        L.pinta(L.cur([(12.6, 18.6), (18.6, 11.6), (28, 11), (38, 11.6), (44, 18.4), (36, 18.4), (28, 16.4), (20, 18.8)]), c)
        L.plano(L.lin([(19.4, 11.4), (28, 10.4), (37.4, 11.4)], 1), rampa(c)[0])
        L.pinta(L.cur([(23, 10.6), (26, 8.6), (27.4, 11), (25, 12.6)]), '#f0b83c'), L.pinta(L.eli(32, 10, 1.4, 1.4), '#e0503c')
    if s == 'capucha':
        L.pinta(L.cur([(15.6, 33), (13.8, 20), (17, 9), (27, 4), (37, 8), (41, 17), (39.8, 24), (37, 17), (30, 13), (23, 16), (20.4, 23), (21, 33)]), c, sig=2.4)
        L.plano(L.lin([(21, 32), (20.6, 23), (23.4, 16.4), (30, 13.6), (36.8, 17.4), (39.4, 23)], .7), rampa(c)[3])
    if s == 'cinta':
        L.pinta(L.cur([(17, 15), (28, 11.6), (39.6, 14.6), (39.8, 18), (28, 15.4), (17, 18.8)]), c, vol=.5)
        L.pinta(L.cur([(17.6, 16), (12, 14), (9.6, 18), (13, 19)]), c), L.pinta(L.cur([(17.4, 17), (13, 20), (13.4, 24.6), (16.4, 22)]), c, base=1)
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
    if t == 'cordero':
        for x, y, q in ((11.4, 50, 3.4), (15, 47.6, 3.6), (19.4, 48, 3.6), (22.4, 51, 3.2), (18, 52.4, 3.8), (13.6, 53, 3.4)):
            L.pinta(L.eli(x, y, q, q * .92), '#faf5ee', sig=1.4)
        L.pinta(L.cur([(20.6, 41), (24.4, 40.6), (26, 44), (24.6, 48), (21.6, 47.6)]), '#5a4a52'), L.pinta(L.eli(22, 41, 2.6, 1.9), '#faf5ee', sig=1.2), L.pinta(L.cur([(20.4, 43), (17.6, 43.6), (19, 45.6)]), '#5a4a52')
        L.px(24, 43.4, '#ffffff', 1, 1), L.px(24.4, 43.4, '#1c1220', .6, 1)
        for x in (12.6, 20.6):
            L.pinta(L.lin([(x, 55.4), (x, 58)], 1.6), '#5a4a52')
    if t == 'cartas':
        for x, y, a in ((12.4, 47.6, -2), (15, 45.8, -1), (17.4, 44.6, 0)):
            L.pinta(L.pol([(x, y + a * .3), (x + 8, y), (x + 8, y + 5.4), (x, y + 5.4 + a * .3)]), '#fff8e8', vol=.3)
            L.plano(L.lin([(x + .6, y + .6), (x + 4, y + 3), (x + 7.4, y + .6)], .5), '#c8b48c')
        L.pinta(L.eli(21.6, 47.8, 1.2, 1.2), '#d8404c')
    if t == 'acordeon':
        L.pinta(L.cur([(12, 40), (17, 38.6), (17.6, 51), (12.6, 52)]), '#c8343c')
        for i in range(6):
            L.pinta(L.pol([(17 + i * 2, 39.6 + (i % 2) * .8), (19 + i * 2, 40.2 - (i % 2) * .8), (19 + i * 2, 50.4), (17 + i * 2, 50.8)]), '#f4ecdc' if i % 2 else '#3a3444', vol=.4)
        L.pinta(L.cur([(29, 39.4), (34, 40.6), (34, 51), (29, 51.6)]), '#c8343c', base=1)
        for y in (42, 44.4, 46.8, 49):
            L.px(13.6, y, '#fff3d6', 2.4, 1), L.px(31, y, '#f6c23e', 1, 1)
    if t == 'tarta':
        L.pinta(L.cur([(9, 50), (24, 50), (22, 53.4), (11, 53.4)]), '#c8d2dc')
        L.pinta(L.rec(11, 44.6, 11, 5.6), '#f6d8a8'), L.pinta(L.cur([(10.6, 43.6), (22.4, 43.6), (22.6, 46.4), (19, 47.6), (16.6, 46.2), (13.6, 47.8), (10.4, 46.4)]), '#f48aa0')
        L.pinta(L.eli(16.4, 42.2, 1.7, 1.7), '#d8303c')
    if t == 'sandia':
        L.pinta(L.cur([(9, 47), (25, 47), (22.6, 54), (17, 56.6), (11.4, 54)]), '#3f8a4a'), L.pinta(L.cur([(10.6, 47), (23.4, 47), (21.4, 52.6), (17, 54.4), (12.6, 52.6)]), '#f05a5a', vol=.6)
        for x, y in ((13.6, 49), (17, 50.6), (20.4, 49), (16, 48.4)):
            L.px(x, y, '#2a1a20', .8, 1.2)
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
        if d.get('trasto') in ('pan', 'flores', 'gallina', 'gato', 'cordero', 'cartas', 'tarta', 'sandia'):
            n = d.get('cerca', [(0, 0), (0, 0), (18.4 - d.get('gordo', 0), 48.4)])[-1]
            L.pinta(L.eli(n[0] + .1, n[1] + 1.6, 2.5, 2.2), p)
    if despues:
        despues(L, p)
    return L.contorno() if borde else L


VECINOS = [
 dict(pelo='pinchos', pelo_c='#6b3f26', gorro='boina', gorro_c='#c23b30', ropa='#7d5a34', camisa='#e8d8b0', pant='#46506a', panuelo='#d8453a', trasto='horca', trasto_detras=1, zurron='#8a5530', cuadros='#a87a44'),
 dict(pelo='trenza', pelo_c='#a8522a', gorro='paja', gorro_c='#2f8f94', adorno='#f0708a', ropa='#5c8a4a', camisa='#f0e2c0', falda='#7a5a8a', lunares='#c8a8d8', trasto='cesta', piel='clara', lazo='#d8453a'),
 dict(pelo='melena', pelo_c='#2b2230', gorro='panuelo', gorro_c='#d8903a', ropa='#8a3a4a', camisa='#f0dcc0', falda='#c05a3a', delantal='#efe2c4', trasto='farol', piel='tostada', bordado='#f0b83c'),
 dict(pelo='raya', pelo_c='#2b2230', gorro='gorra', gorro_c='#3a5a94', chapa='#f6c23e', ropa='#3f5f8a', camisa='#e8e0d0', pant='#4a4038', bigote='#2b2230', bigote_t=.4, trasto='pan', piel='media', bolsillo=1, panuelo='#d8453a'),
 dict(pelo='mono', pelo_c='#c9c6cf', ropa='#6a4a7a', camisa='#d8c8e0', falda='#4a3a5a', lunares='#a88ac0', panuelo='#b89ad0', gafas='#e0b050', trasto='baston', piel='oscura', ceja='#e0dde4', bordado='#e0b8f0'),
 dict(pelo='raya', pelo_c='#8a4a24', gorro='chistera', gorro_c='#3a3444', cinta='#5e8a3a', pluma='#e8583f', ropa='#4c6a3c', camisa='#f0e6d0', pant='#3c3a48', bigote='#8a4a24', trasto='maleta', pajarita='#d8453a', bolsillo=1),
 dict(pelo='rizos', pelo_c='#8c2f24', ropa='#c9722c', camisa='#f0e2c0', pant='#5a4632', tirantes='#4a2e1c', trasto='gallina', piel='palida', boca='risa', cuadros='#f0b060'),
 dict(pelo='raya', pelo_c='#c98a3c', gorro='pescador', gorro_c='#5a8a80', ropa='#e8b83c', camisa='#d8e8e0', pant='#54506a', barba='#c98a3c', trasto='pescado', bolsillo=1, gordo=1.2),
 dict(pelo='melena', pelo_c='#4a2a1c', gorro='flor', gorro_c='#f0708a', ropa='#a85a34', camisa='#f4e2c8', falda='#3f7a6a', lunares='#a8e0c8', trasto='flores', piel='media', boca='risa', lazo='#f0708a'),
 dict(pelo='pinchos', pelo_c='#f0c050', ropa='#4a4458', camisa='#c8c0d4', pant='#6a5436', panuelo='#7a5aa0', mochila='#7a5a34', trasto='farol', mirada='enfado', bolsillo=1),
 dict(pelo='coleta', pelo_c='#e0a84a', ropa='#b84a44', camisa='#f6ead0', pant='#5a5044', panuelo='#f0d070', trasto='escoba', trasto_detras=1, piel='clara', bordado='#f8d880'),
 dict(pelo='calvo', pelo_c='#b8b4bc', ropa='#5a6a4a', camisa='#e4dac0', pant='#5a4a3a', barba='#cfccd4', barba_l=1.6, gordo=1.4, ceja='#b8b4bc', trasto='baston', piel='tostada', cuadros='#8aa070', medalla=1),
 dict(pelo='pinchos', pelo_c='#1f1a26', ropa='#ece6da', camisa='#7f9ab8', pant='#4a4a5a', gafas='#2b2230', cinto=None, trasto='regadera', piel='palida', bolsillo=1, pajarita='#3a7ab0'),
 dict(pelo='coleta', pelo_c='#5a2f1c', gorro='explora', gorro_c='#9a6a3c', ropa='#6a7a44', camisa='#f0e2c0', pant='#6a5036', panuelo='#c23b30', zurron='#7a4a28', trasto='farol', piel='media', bolsillo=1),
 dict(pelo='melena', pelo_c='#c9c6d4', gorro='cinta', gorro_c='#4aa0a0', ropa='#3c4a6a', camisa='#dfe6ee', pant='#4a3a34', panuelo='#4aa0a0', trasto='gato', piel='oscura', ceja='#8a8794', bordado='#7ad0d0'),
 dict(pelo='tupe', pelo_c='#2b2230', ropa='#8a2f3a', camisa='#f4ecd8', pant='#2f3040', botones='#f0c04e', trasto='flores', piel='tostada', boca='mueca', pajarita='#2f3040', medalla=1),
 dict(pelo='trenza', pelo_c='#d8703a', gorro='capucha', gorro_c='#c8343c', ropa='#c8343c', camisa='#f4e8cc', falda='#f0e0c8', puntilla='#e0707a', delantal='#ffffff', trasto='cesta', piel='palida', boca='risa'),
 dict(pelo='raya', pelo_c='#8a8794', gorro='boina', gorro_c='#3a3a48', ropa='#6a5a4a', camisa='#d8b070', pant='#3f4a5a', bigote='#8a8794', bigote_t=1, trasto='pan', gordo=1, ceja='#8a8794', cuadros='#94806a'),
 dict(pelo='rizos', pelo_c='#2b2230', ropa='#4a8aa8', camisa='#f4ecd8', falda='#e0a84a', lunares='#fff0c0', gafas='#c23b30', trasto='sandia', piel='oscura', boca='risa', lazo='#c23b30'),
 dict(pelo='raya', pelo_c='#5a3422', gorro='cocinero', ropa='#fbf6ee', camisa='#fbf6ee', pant='#5a6484', panuelo='#d8453a', trasto='tarta', gordo=1.4, bigote='#5a3422', bigote_t=.2, botones='#3a3444', piel='clara', delantal='#f4ece0'),
 dict(pelo='trenza', pelo_c='#e8c46a', gorro='panuelo', gorro_c='#5a8a5a', ropa='#8a6a4a', camisa='#f4ecd8', falda='#5a7a94', trasto='cordero', piel='clara', bordado='#f4ecd8'),
 dict(pelo='cresta', pelo_c='#58c83c', ropa='#2e2a3a', camisa='#d8404c', pant='#4a5a8a', cinto='#8a8a9a', trasto='gato', mirada='enfado', piel='palida', medalla=1, boca='mueca', botas='#2e2a34'),
 dict(pelo='mono', pelo_c='#7a3a24', gorro='gorra', gorro_c='#e0a030', chapa='#fff3d6', ropa='#e0a030', camisa='#fff3d6', pant='#3a4a7a', zurron='#a85a34', trasto='cartas', piel='media', boca='risa', bolsillo=1),
 dict(pelo='tupe', pelo_c='#c8682c', gorro='', ropa='#3f8a5a', camisa='#f6ecd4', pant='#5a3f34', rayas='#f0d070', trasto='acordeon', piel='clara', boca='risa', panuelo='#d8453a'),
]
NOMBRES = ['Labriego', 'Hortelana', 'Farolera', 'Panadero', 'La yaya', 'El maletas', 'Gallinero', 'Pescador', 'Florista', 'Mochilero', 'Barrendera', 'El abuelo', 'Jardinero', 'Aviadora', 'La del gato', 'El galán', 'Caperuza', 'El del pan', 'La frutera', 'Pastelero', 'Pastora', 'Punki', 'Cartera', 'Músico']


def grueso(L, c=(26, 16, 28)):
    """Contorno de dos píxeles, para que se lean bien en pequeño."""
    from scipy import ndimage as nd
    o = L.a[..., 3] > 0
    e = nd.binary_dilation(o, iterations=2) & ~o
    L.a[e] = (*c, 255)
    return L


def fantasma(d, S=1, prof=False):
    """El mismo vecino, versión espíritu: sábana y su sombrero o peinado."""
    L = Lienzo(W, H, S)
    L.prof = prof
    b = rampa('#cfe6ea')
    m = L.cur([(28, 9), (37, 13), (39.6, 24), (40, 40), (41, 56), (37.4, 52.6), (33.6, 58), (29.6, 53), (25.4, 58), (22, 52.6), (16.6, 56.6), (17.4, 40), (17.6, 24), (20, 13)])
    L.pinta(m, b, sig=2.6)
    L.pinta(L.cur([(18, 34), (12, 32), (9.6, 36.6), (13.6, 39), (18, 40)]), b)
    L.pinta(L.cur([(39, 33), (45, 30), (47, 34.4), (43, 38), (39.4, 39)]), b, base=1)
    for x in (27, 34):
        for a, c in ((0, 0), (1, 1), (2, 2), (2, 0), (0, 2)):
            L.px(x - 1.4 + a * 1.3, 22 + c * 1.3, '#2a3550', 1.3, 1.3)
    L.plano(L.eli(31.4, 30.4, 2.4, 2.9), '#2a3550')
    if prof:                                                  # pliegues de la sábana y un remiendo
        for q in ([(22, 40), (21, 52)], [(27, 42), (27.6, 54)], [(33, 42), (33.4, 54)], [(37, 38), (38, 50)]):
            L.mezcla(L.lin(q, 1) & m, (90, 140, 170), .4)
        L.mezcla(L.eli(24, 27.6, 2, 1.2) | L.eli(37, 27.6, 1.6, 1.1), (240, 130, 150), .45)
        L.pinta(L.pol([(29, 44), (34, 43.4), (34.4, 48), (29.4, 48.6)]), '#f0c8a0', vol=.4)
        for x, y in ((28.4, 45), (28.8, 47.4), (34.6, 44.4), (34.8, 46.8)):
            L.px(x, y, '#5a7a94', 1, .6)
    if d.get('gorro') and d['gorro'] != 'flor':
        sombrero(L, d)
    elif d.get('pelo') != 'calvo':
        pelo_delante(L, {**d, 'pelo': d['pelo'] if d['pelo'] in ('pinchos', 'tupe', 'raya', 'rizos', 'cresta') else 'fleq'})
    if 'gafas' in d:
        for x in (28.6, 35.4):
            L.plano(L.eli(x, 23.6, 3.4, 3.5) & ~L.eli(x, 23.6, 2.4, 2.5), d['gafas'] if d['gafas'] != 'sol' else '#17131f')
    return L.contorno((40, 60, 92)) if not prof else grueso(L, (40, 60, 92))


if __name__ == '__main__':
    from PIL import Image
    n, E = len(VECINOS), 2
    hoja = Image.new('RGBA', (W * E * n, H * E * 2))
    for i, v in enumerate(VECINOS):
        hoja.paste(grueso(persona(v, E, borde=False, prof=True)).img(), (i * W * E, 0))
        hoja.paste(fantasma(v, E, True).img(), (i * W * E, H * E))
    hoja.quantize(255, method=Image.Quantize.FASTOCTREE, dither=0).save('../img/vecinos.png', optimize=True)
    t = Image.new('RGBA', (W * E * 8, H * E * 6), (52, 66, 112, 255))
    for i in range(n):
        for k in (0, 1):
            s = hoja.crop((i * W * E, k * H * E, i * W * E + W * E, (k + 1) * H * E))
            t.alpha_composite(s, (i % 8 * W * E, (i // 8 + 3 * k) * H * E))
    t.resize((W * 8 * 4, H * 6 * 4), 0).save('/tmp/gente.png')

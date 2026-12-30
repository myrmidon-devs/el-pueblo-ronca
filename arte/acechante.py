"""El chucho enorme que asoma tras las casas, con el mismo píxel fino y la misma luz que el pueblo."""
import numpy as np
from scipy import ndimage as nd
from pixel import Lienzo

W, H = 140, 132
#        contorno       sombra honda   sombra         base           luz            brillo de luna
PELO = [(23, 22, 48), (36, 38, 78), (52, 56, 104), (74, 80, 136), (104, 112, 170), (150, 158, 208)]
CLARO = [(23, 22, 48), (84, 82, 128), (118, 114, 158), (156, 150, 190), (188, 182, 214), (220, 216, 238)]


class Noche(Lienzo):
    def __init__(s):
        super().__init__(W, H, 1)
        s.r = np.random.default_rng(5)

    def masa(s, m, p, sig=6.0, vol=1.0, base=3, linea=True, trama=1.0):
        """Volumen con la luz de la luna, que viene de arriba a la derecha, y trama de pelo."""
        q = np.pad(m.astype(float), 16)
        gy, gx = np.gradient(nd.gaussian_filter(q, sig))
        l = ((-gx * .62 + gy * .78) * sig * 2.5 * vol)[16:-16, 16:-16]
        yy, xx = np.mgrid[0:H, 0:W]
        t = (((xx + yy) % 2) - .5) * .13                       # tramado entre tonos, como en tejados y montes
        n = nd.gaussian_filter(s.r.normal(0, 1, (H, W)), (1.7, .7)) * .34 * trama
        v = l + t + n
        i = base + (v > .42).astype(int) + (v > .92) - (v < -.3) - (v < -.8)
        if linea:
            e = nd.binary_dilation(m) & ~m & (s.a[..., 3] > 0)
            s.a[e, :3] = p[0]
        s.a[m, :3] = np.array(p)[np.clip(i, 1, 5)[m]]
        s.a[m, 3] = 255
        return m

    def mechon(s, a, b, z, p, base=3, curva=0.0):
        a, b, z = (np.array(k, float) for k in (a, b, z))
        n = z - (a + b) / 2
        n = np.array([-n[1], n[0]]) * curva
        u = np.linspace(0, 1, 9)
        L = [tuple(a + (z - a) * k + n * np.sin(np.pi * k)) for k in u] + [tuple(b + (z - b) * k + n * np.sin(np.pi * k)) for k in u[::-1]]
        return s.masa(s.pol(L), p, 2.4, base=base, trama=.5)


def acechante():
    L = Noche()
    # lomo y pecho, que se pierden tras los tejados
    L.masa(L.cur([(-14, 140), (-12, 88), (2, 68), (20, 58), (44, 60), (80, 80), (92, 104), (96, 140)]), PELO, 11, base=2)
    for q in (((-4, 82), (10, 66), (-8, 58)), ((4, 74), (20, 60), (6, 48)), ((-8, 98), (6, 84), (-12, 78))):
        L.mechon(*q, PELO, 2, .1)
    # orejas
    for o, d, b in (([(25, 50), (22, 26), (27, 7), (32, 6), (44, 20), (54, 36)], [(30, 42), (29, 17), (43, 34)], 2), ([(62, 34), (68, 14), (77, 2), (82, 4), (88, 24), (88, 46)], [(71, 34), (78, 12), (84, 40)], 3)):
        L.masa(L.pol(o), PELO, 4, base=b)
        L.masa(L.pol(d), [(23, 22, 48), (70, 46, 88), (98, 64, 106), (132, 88, 124), (156, 108, 138), (176, 128, 152)], 3, base=3, linea=False, trama=.4)
    for q in (((28, 44), (36, 40), (33, 24)), ((74, 38), (81, 38), (77, 22))):
        L.mechon(*q, PELO, 3)
    # gola
    for q in (((26, 56), (34, 74), (6, 74)), ((26, 68), (38, 84), (10, 92)), ((34, 78), (50, 92), (24, 108)), ((48, 86), (64, 94), (46, 116)), ((62, 88), (78, 92), (68, 112))):
        L.mechon(*q, PELO, 3 if q[2][0] > 20 else 2, .08)
    # cabeza
    L.masa(L.cur([(24, 58), (30, 40), (46, 30), (64, 28), (82, 34), (92, 46), (92, 66), (82, 84), (62, 92), (42, 88), (28, 76)]), PELO, 9, linea=False)
    for q in (((44, 34), (54, 30), (42, 20)), ((52, 32), (64, 30), (56, 15)), ((60, 31), (70, 32), (68, 20))):
        L.mechon(*q, PELO, 3, .05)
    for q in ([(58, 34), (62, 48)], [(64, 33), (66, 46)], [(51, 38), (54, 48)]):
        L.plano(L.lin(q, 1.4), PELO[2])
    # antifaz y hocico claros
    for q in ([(34, 62), (44, 52), (56, 54), (62, 70), (52, 84), (38, 78)], [(80, 52), (90, 50), (93, 62), (86, 70)]):
        L.masa(L.cur(q), CLARO, 5, base=2, linea=False)
    for q in (((34, 60), (40, 74), (24, 70)), ((40, 70), (50, 82), (32, 84))):
        L.mechon(*q, CLARO, 2, .06)
    L.masa(L.cur([(58, 80), (76, 84), (98, 84), (112, 82), (106, 92), (86, 97), (66, 94)]), CLARO, 5, base=2)
    L.plano(L.cur([(68, 82), (90, 85), (114, 78), (108, 88), (88, 92), (70, 88)]), (60, 24, 58))
    for x, y, h in ((78, 84, 6), (92, 85, 8), (104, 82, 7)):
        L.plano(L.pol([(x, y - 1), (x + 5, y - 1), (x + 2.4, y + h)]), PELO[0]), L.plano(L.pol([(x + .8, y - 1), (x + 4.2, y - 1), (x + 2.4, y + h - 1.4)]), (236, 232, 246))
    L.masa(L.cur([(62, 66), (74, 56), (90, 54), (106, 57), (120, 63), (123, 72), (116, 80), (98, 86), (78, 86), (66, 80)]), CLARO, 7)
    L.masa(L.cur([(62, 58), (72, 48), (84, 47), (100, 54), (112, 58), (104, 62), (86, 62), (72, 66)]), PELO, 4, linea=False)
    for x, y in ((86, 74), (91, 77), (97, 73), (83, 79), (102, 77)):
        L.px(x, y, CLARO[1], 1, 1)
    L.masa(L.cur([(108, 58), (115, 55), (123, 58), (125, 64), (119, 70), (111, 67)]), [(12, 12, 28), (18, 18, 38), (30, 28, 54), (40, 38, 68), (74, 72, 110), (170, 172, 214)], 3, trama=0)
    L.px(116, 57, (206, 208, 236), 4, 1), L.plano(L.lin([(118, 70), (117, 78)], 1), PELO[0])
    # ojos encendidos
    for x, y in ((54, 50), (77, 47)):
        L.mezcla(L.eli(x + 3, y + 6, 10, 10), (255, 208, 90), .13)
        m = L.cur([(x, y + 3), (x + 3.4, y), (x + 7, y + 3), (x + 7, y + 10), (x + 3.4, y + 13), (x, y + 10)]) & L.pol([(x - 3, y + 1), (x + 10, y + 5.4 if x < 60 else y + 1), (x + 10, y + 20), (x - 3, y + 20)] if x < 60 else [(x - 3, y + 6), (x + 10, y + 1), (x + 10, y + 20), (x - 3, y + 20)])
        L.plano(nd.binary_dilation(m, iterations=1), PELO[0]), L.plano(m, (255, 208, 84)), L.plano(m & L.rec(0, y + 9, W, 9), (240, 158, 58))
        L.plano(L.rec(x + 3, y + 4, 2, 7) & m, (30, 18, 30)), L.px(x + 1, y + 6, (255, 246, 206), 2, 2)
    L.masa(L.pol([(50, 49), (52, 44), (66, 52), (65, 57)]), PELO, 2, base=2, trama=.3), L.masa(L.pol([(75, 54), (74, 49), (87, 43), (89, 47)]), PELO, 2, base=3, trama=.3)
    # baba
    L.plano(L.cur([(96, 92), (98, 97), (96, 101), (94, 97)]), (150, 196, 230)), L.px(95, 96, (226, 244, 252), 1, 2)
    # filo de luna y contorno
    m = L.a[..., 3] > 0
    v = np.zeros_like(m)
    v[1:, :-1] = m[:-1, 1:]
    f = m & ~v
    f[96:] = False
    claro = L.a[..., :3].astype(int).sum(2) > 150
    L.a[f & claro, :3] = (168, 176, 222)
    e = nd.binary_dilation(m) & ~m
    L.a[e] = (*PELO[0], 255)
    return L


if __name__ == '__main__':
    acechante().img().save('../img/portada2.png', optimize=True)

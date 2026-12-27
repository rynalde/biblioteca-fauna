"""Lobo-guará: perna de palafita, corpo raso, crina preta na nuca, orelha enorme e focinho fino de raposa."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "motor"))
from escultura import *

e = Escultura("lobo_guara", 21, (-76, 80), (0, 132), .5, 3900)
e.zoom = 23
e.une(lofte([(-41, 82, 68, 2), (-39, 86, 63, 5.6), (-34, 89, 60, 9), (-24, 90, 60.5, 10.6), (-10, 89, 60, 11), (4, 88.4, 56, 11.6), (16, 89, 53.4, 11.4), (25, 91, 57, 9.4), (32, 92, 65, 6), (36, 90, 74, 3)], gota=-.05))
e.une(cadeia([(0, 18, 76, 13.4, .72), (0, 27.4, 84, 10.8, .72), (0, 36, 93, 8.4, .8), (0, 42, 99.6, 7, .9)]), 4)
e.une(ovo((7, -30.4, 71), (5, 9.6, 14.4), gx=-12), 3.4)
e.une(ovo((7.4, 24.6, 71), (4.4, 7.4, 14), gx=10), 3)
e.une(cadeia([(8.2, -29.6, 64, 8.4, .62), (9, -25.6, 47, 4.8, .7), (9.2, -30.6, 36, 3.1, .75), (9.2, -36, 25, 2.35, .85), (9.2, -35.4, 12, 1.95), (9.2, -34, 4.6, 2.2), (9.2, -31.4, 2.6, 2.3)]), 2.2)
e.une(cadeia([(8.2, 25.4, 63, 6.2, .68), (9, 22.8, 47, 3.7, .75), (9.2, 24.8, 34, 2.7, .85), (9.2, 26.2, 21, 2.2, .9), (9.2, 26.4, 11, 1.95), (9.2, 28, 4.4, 2.2), (9.2, 30.4, 2.6, 2.2)]), 2.2)
e.pata(9.2, -24.6, 4, 2.3, 6.4, 1.35, 1.7, "14100e", abre=.08, meio=.8)
e.pata(9.2, 36.6, 4, 2.3, 6.2, 1.35, 1.7, "14100e", abre=.08, meio=.8)
e.tira(ovo((13, -19, 58), (3.4, 5, 7)), 4)
# Cauda felpuda, com a ponta clara.
e.une(cadeia([(0, -35, 79, 3.4), (0, -42, 73, 3.8), (0, -48.4, 63, 5.2), (0, -52.4, 52, 6), (0, -55.4, 42, 5.7), (0, -59, 32.6, 4.5), (0, -63.4, 24.6, 2.8), (0, -67, 19.4, .8)]), 3)

e.cabeca((0, 47, 103.6), 8)
C = dict(cab=True)
e.une(lofte([(-10, 4, -6, 5), (-6, 7.6, -7, 7.2), (-1, 8, -7.2, 8.2), (4, 6.8, -6.8, 7.2), (8, 4, -6, 5), (13, 2, -5.4, 3.5), (19, 1, -5, 2.7), (23.4, .5, -4.4, 2.3), (25.6, -.6, -3.4, 1.4), (26, -1.4, -2.6, .4)], 2.1), 3, **C)
e.une(ovo((4.9, 0, -3.4), (3.8, 6, 4)), 2, **C)
e.une(ovo((1.7, 21, -2.7), (1.5, 3.6, 1.7)), .8, **C)
e.une(ovo((4.3, 4.8, 3.8), (2, 3, 1.1), gz=-24, gy=22), .9, **C)
e.une(ovo((0, 25, .1), (1.7, 1.7, 1.4)), .5, **C)
e.olho((4.7, 6.4, 1.9), 1.85, (.74, .8, .1), "b97a2c", .55, .66, inclina=-14)
e.tira(ovo((1.05, 26, .1), (.55, .9, .5), gz=-40), .3, **C)
labio = lambda x, y: -3 + .012 * max(0, 22 - y) ** 1.7 - .3 * suave(20, 25, y)
e.tira(cadeia([(0, 25, labio(0, 25), .3), (2.6, 20, labio(0, 20), .34), (3.4, 14, labio(0, 14), .34), (5, 8, labio(0, 8), .3)]), .5, **C)
e.une(orelha((4.6, -2.4, 5), (11, -4.6, 25), 5.2, (.4, .9, .05), 1.15, "folha", .42), 1.2, **C)
yc = np.array([-6, 2, 10, 18, 26, 33, 39, 43])
zc = np.array([87, 91.4, 95, 99, 104, 109, 113, 113])


def crina(x, y, z):
    v = np.ravel(y)
    t = np.interp(v, yc, zc).reshape(np.shape(y)).astype("f4") - 2.6 * (((v.reshape(np.shape(y)) / 4.6) % 1) ** 1.4)
    return np.maximum(np.maximum(np.abs(x) - np.clip(.7 + .3 * (t - z), 0, 3.6), np.maximum((z - t) * .7, t - 15 - z)), np.maximum(-6 - y, y - 42.6))


e.une(([-4, -6, 74], [4, 43, 114], crina), 1.4)
e.detalhe(e.do((0, 9, 0)), (9, 16, 9), .6)
e.detalhe(e.do((1, 24, -1.6)), 5, .92)
e.detalhe(e.do((7, -3.6, 14)), (7, 6, 13), .66)
e.detalhe((9.2, 32, 2), (5, 7, 5), .66)
e.detalhe((9.2, -28, 2), (5, 7, 5), .66)
e.detalhe((0, 20, 102), (4, 27, 10), .5)

L, D, B, K, R = map(hexa, ("b35c2c", "8f4422", "f0e6d2", "221c1a", "d98a50"))


def pele(x, y, z, n):
    r = ruido(x * .7, y * .7, z * .7)
    c = mistura(L, D, .6 * suave(78, 90, z + 2 * r) * suave(34, 24, y))
    c = mistura(c, R, .75 * suave(66, 58, z + 1.5 * r) * suave(10, 4, x))
    c = mistura(c, D, .7 * suave(58, 46, z + 2 * r))
    lx, ly, lz = e.para(x, y, z)
    if y > 28 and z > 76:
        c = mistura(c, B, .92 * suave(-1.6, -4.4, lz + .16 * min(0, ly)) * suave(-22, -12, ly))
        c = mistura(c, hexa('4a2c1f'), .85 * suave(7, 19, ly) * suave(-3, -1, lz))
        c = mistura(c, B, .6 * suave(2.8, 1.5, (Vector((lx, ly, lz)) - Vector((3.9, 6.6, 4.4))).length))
        c = mistura(c, K, .7 * suave(2.4, 1.6, (Vector((lx, ly, lz)) - Vector((4.7, 6.4, 1.9))).length))
        if lz > 7.4 and lx > 3:
            c = mistura(L, B, .95 * suave(0, .4, n.y))
            c = mistura(c, K, .5 * suave(21, 25, lz) * suave(.2, -.2, n.y))
    if y < -48 and z < 60:
        c = mistura(c, D, .5)
    return c


e.pele = pele
serra = lambda a, p, h: h * (1 - 2 * abs(((a / p) % 1) - .5) * 2)
e.marca(lambda x, y, z: min(4.4 - x, z - np.interp(y, yc, zc) + 13 - 1.6 * x + serra(y, 7, 1.6), y + 5, 43 - y), K)
e.marca(lambda x, y, z: 38 - z + (4 if y > 0 else 0) + serra(x * 1.2 + y, 3.4, 1.8) if y > -44 else -9, K)
e.marca(lambda x, y, z: min(36 - z + serra(x * 2 + y, 7, 2.4), -50 - y), B)
e.marca(lambda x, y, z: min(y - 23.4 + .4 * abs(z), z + 2.2), "15100f", True)
e.linha(lambda x, y, z: z - labio(x, y), .26, "1d1412", True, lambda x, y, z: min(y - 7.6, x * 9 + 1.4))
e.fecha()

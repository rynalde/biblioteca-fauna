"""Anta: barril pesado, crina em arco na nuca, tromba curta caída, três dedos atrás e quatro na frente."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "motor"))
from escultura import *

e = Escultura("anta", 41, (-100, 128), (0, 122), .72, 3700)
e.zoom = 34
e.une(lofte([(-90, 82, 58, 3), (-87, 91, 50, 13), (-79, 99, 41, 23), (-64, 102, 36.5, 31), (-42, 100, 34.5, 35), (-14, 97, 34, 36), (12, 96, 35.5, 33.5), (32, 98, 41, 27.5), (47, 100, 52, 19), (55, 98, 62, 9)], gota=.09))
e.une(cadeia([(0, 26, 72, 27, .84), (0, 44, 80, 23.4, .78), (0, 60, 86.5, 18.4, .8), (0, 73, 89.4, 15, .88)]), 9)
e.une(ovo((18.4, -57, 63), (15, 25, 31), gx=-10), 9)
e.une(ovo((17.8, 37, 63), (12, 16.5, 27), gx=10), 8)
e.une(cadeia([(20.6, -55, 50, 16, .85), (22.4, -45, 37, 11, .82), (22.6, -58, 24, 7.6, .82), (22.6, -64, 14, 6.4), (22.6, -63, 6.6, 6.4), (22.6, -57, 5, 6)]), 5)
e.une(cadeia([(19.8, 38, 52, 13, .85), (22.4, 33.6, 37, 9.6, .85), (22.4, 38.6, 20, 7), (22.4, 40.6, 9.6, 6.2), (22.4, 43, 5.4, 5.8)]), 5)
e.pata(22.6, -47, 3, 5.6, 12, 3.5, 0, abre=.1, meio=.86)
e.pata(22.4, 53.4, 4, 6.4, 12, 3.1, 0, abre=.1, meio=.86)
e.tira(ovo((39, -28, 38), (6, 10, 15)), 9)
e.une(cadeia([(0, -87, 82, 3.4), (0, -92, 75, 2.6), (0, -93.6, 68, 1.2)]), 3)

e.cabeca((0, 80, 90), 19)
C = dict(cab=True)
e.une(lofte([(-16, 12, -11, 9), (-10, 16.6, -15, 13.6), (0, 16.6, -17, 14.8), (10, 13, -16.4, 12.6), (20, 9.8, -14.8, 9.6), (28, 7.8, -13, 7.8), (33, 5, -11, 6), (35, 0, -8, 2)], 2.2), 6, **C)
e.une(ovo((7.6, 0, -8), (7, 11, 9)), 4, **C)
# Tromba: sai do alto do focinho e cai por cima da boca.
e.une(cadeia([(0, 14, 4, 9, .92), (0, 26, 1, 7.8, .92), (0, 34, -3.4, 6.6, .95), (0, 38, -9, 5.2, 1), (0, 39, -13, 4.2, 1.06)]), 3, **C)
e.une(ovo((11.4, 6.4, 7.6), (3.4, 6, 2.6), gz=-14), 2, **C)
e.olho((12.1, 8, 4.4), 2.9, (1, .4, .08), "38231a", .62, .7)
e.tira(cadeia([(2, 42.4, -12, .9), (3.4, 41, -9.6, 1.1), (4.6, 38, -8, .6)]), .8, **C)
labio = lambda x, y: -11.4 + .02 * max(0, 28 - y) ** 1.5
e.tira(cadeia([(0, 35, labio(0, 35), .8), (5.6, 30, labio(0, 30), .8), (8.4, 22, labio(0, 22), .7), (9.8, 15, labio(0, 15), .5)]), 1.2, **C)
e.une(orelha((9.4, -9.6, 12), (16, -10, 32), 6.6, (.66, .74, .05), 1.9, "redonda", .45), 1.6, **C)
# Crina dura, do meio da testa até a cernelha.
yc = np.array([14, 24, 36, 48, 60, 72, 82, 90, 96])
zc = np.array([92, 101, 109, 115, 118.4, 119.4, 117, 111, 103])


def crina(x, y, z):
    t = np.interp(np.ravel(y), yc, zc).reshape(np.shape(y)).astype("f4")
    t = t - 1.5 * np.abs(np.sin(y * .52))
    return np.maximum(np.maximum(np.abs(x) - np.clip(1.1 + .13 * (t - z), 0, 3.4), np.maximum((z - t) * .8, t - 30 - z)), np.maximum(16 - y, y - 95))


e.une(([-4, 14, 78], [4, 96, 121], crina), 2)
e.detalhe(e.do((0, 14, 0)), (17, 22, 19), .55)
e.detalhe(e.do((0, 38, -10)), 11, .9)
e.detalhe(e.do((12, -10, 22)), 11, .75)
e.detalhe((22.4, 46, 5), (10, 13, 8), .6)
e.detalhe((22.6, -52, 5), (10, 13, 8), .6)
e.detalhe((0, 60, 112), (6, 40, 9), .5)

P, D, K, G, U = map(hexa, ("6a5445", "50402f", "a58d7b", "362a24", "d8cab0"))
D = hexa("564437")


def pele(x, y, z, n):
    r = ruido(x * .4, y * .4, z * .4)
    c = mistura(P, D, .7 * suave(76, 98, z + 3 * r) * suave(60, 40, y))
    c = mistura(c, hexa("8a7362"), .6 * suave(48, 36, z + 2 * r) * suave(28, 14, x))
    c = mistura(c, G, .85 * suave(36, 14, z + 2 * r))
    lx, ly, lz = e.para(x, y, z)
    if y > 44 and z > 48:
        c = mistura(c, K, .9 * suave(0, -11, lz + .12 * ly) * suave(-30, -8, ly) * suave(36, 24, ly))
        c = mistura(c, D, .7 * suave(24, 34, ly) + .5 * suave(5, 12, lz) * suave(9, 4, lx))
        c = mistura(c, K, .5 * suave(7, 4, (Vector((lx, ly, lz)) - Vector((12.1, 8, 4.4))).length))
        if lz > 13 and lx > 6 and ly < -3:
            c = mistura(D, hexa("8f7565"), .7 * suave(0, .5, n.y))
            c = mistura(c, hexa("efe6d2"), suave(28, 30.5, lz))
    return c


e.pele = pele
e.marca(lambda x, y, z: min(3.6 - x, z - np.interp(y, yc, zc) + 8.5 - .5 * abs(((y / 5) % 2) - 1) * 4, y - 15, 97 - y), "2b211d")
e.linha(lambda x, y, z: z - labio(x, y), .7, "271c18", True, lambda x, y, z: min(y - 14.6, 34 - y, x * 9 + 2))
# Unhas claras: só a ponta dos dedos.
e.marca(lambda x, y, z: min(4.6 - z, max(y - 49.4 + .12 * abs(x - 22.4) ** 1.6, min(-20 - y, y + 51.4 + .12 * abs(x - 22.6) ** 1.6))), "cdbfa4")
e.fecha()

"""Guariba: ombro forte, braço comprido, barba e papada do ronco, cara nua e escura, cauda que agarra."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "motor"))
from escultura import *

e = Escultura("guariba", 18, (-55, 48), (0, 60), .36, 4300)
e.zoom = 15
e.une(lofte([(-31, 36, 26, 2.4), (-29, 40, 23, 6.6), (-24, 43.4, 22, 9.6), (-15, 45.4, 23, 10.6), (-5, 47, 23.4, 11), (5, 49, 23.4, 11.8), (14, 51, 25, 12), (21, 51.4, 28.6, 10), (26, 50, 34, 6)], gota=.04))
e.une(cadeia([(0, 14, 41, 11, .96), (0, 22, 44, 9.8, .96), (0, 28, 45.4, 8.6)]), 4)
e.une(ovo((7.4, -20, 31.6), (5.6, 8.6, 11), gx=-16), 3.4)
e.une(ovo((9.2, 14.4, 38), (5.6, 7.4, 10.6), gx=8), 3.4)
e.une(cadeia([(8, -19, 28, 6.6, .86), (9.6, -14.6, 20, 4.9, .9), (9.4, -18, 13, 3.5), (9, -22, 6.4, 2.6), (9, -21.6, 3, 2.4), (9, -17, 2, 2.1)]), 2.2)
e.une(cadeia([(9.8, 14.4, 33, 5.8, .9), (11.8, 11.6, 23, 4.3, .95), (11.6, 13, 14, 3.5), (11, 14.8, 6, 2.5), (11, 16, 2.8, 2.2)]), 2.2)
# Mãos e pés de dedo comprido, com o polegar aberto.
for x, y, c in ((11, 25.6, 8), (9, -7.4, 9)):
    e.pata(x, y, 4, 2.5, c, 1.05, 0, abre=.08, meio=.86, alto=1.35)
    e.une(cadeia([(x - 1.8, y - c - 1.4, 1.8, 1.3), (x - 4, y - c + 1.6, 1.25, 1.1), (x - 4.9, y - c + 4, .95, .8)]), .6)
e.tira(ovo((15.4, -9, 24), (3, 5, 5)), 3)
rabo = [(0, -26, 37.4, 4.2), (0, -31, 36, 3.7), (0, -37, 32.6, 3.4), (0, -42, 27.4, 3.2), (0, -45.6, 21, 3), (0, -47.4, 14.6, 2.75), (0, -46.4, 8.6, 2.5), (0, -42.8, 5, 2.3), (0, -38.6, 5, 2.1), (0, -36.2, 8.2, 1.85), (0, -37.4, 11.6, 1.5), (0, -39.8, 12.2, .8)]
e.une(cadeia(rabo), 1.4)

e.cabeca((0, 32.4, 46.4), 4)
C = dict(cab=True)
e.une(ovo((0, -1.6, 1), (8.6, 8.8, 8.2)), 2.6, **C)
e.une(ovo((0, 2.4, -9), (8, 6.6, 7.4), gx=-14), 3, **C)      # papada
e.une(ovo((5.4, 1.4, -5), (4, 5.2, 6.6)), 2.4, **C)            # barba que sobe até a orelha
e.une(ovo((0, 4.6, 1), (6, 4, 5.4)), 1.4, **C)               # placa do rosto
e.une(ovo((0, 6.6, 4), (5.6, 2, 1.4), gx=8), 1, **C)         # arcada
e.une(ovo((3.9, 6, -1), (2.3, 2.4, 1.8)), 1.2, **C)          # maçã
e.une(lofte([(4, .8, -6, 4.4), (7, .6, -5.8, 4.2), (9.4, -.6, -5.6, 3.4), (10.8, -2, -4.8, 1.8)], 2.3), 1.2, **C)
e.une(cadeia([(0, 6.8, 3, 1), (0, 9, .6, 1.25), (0, 10.4, -1, 1.35)]), .8, **C)
e.une(ovo((1.3, 10, -1.3), (1, 1, .8)), .4, **C)
e.olho((3, 6.5, 1.85), 1.5, (.24, 1, -.02), "6e3d1d", .52, .66, inclina=0)
e.tira(ovo((1.25, 11, -1.4), (.62, .9, .42), gz=-30, gx=20), .2, **C)
labio = lambda x, y: -3.6 - .05 * x * x + .15 * x
e.tira(cadeia([(0, 11, labio(0, 0), .24), (2, 9.8, labio(2, 0), .26), (3.7, 7.6, labio(3.7, 0), .2)]), .4, **C)
e.une(orelha((7.6, -1.4, -.6), (9.8, -2.6, 4.6), 2.2, (.7, .7, 0), .8, "redonda", .3), .7, **C)
e.detalhe(e.do((0, 6, 0)), (7, 6, 8), .8)
e.detalhe(e.do((9, -2, 2)), 3.4, .78)
e.detalhe((10.6, 21, 1.6), (6, 7, 3.4), .76)
e.detalhe((8.6, -11.6, 1.6), (6, 8, 3.4), .76)
e.detalhe((0, -41, 9), (4, 8, 8), .5)

P, D, R, F, B = map(hexa, ("63402c", "3d2820", "9c4a2b", "38302e", "7d4327"))


def pele(x, y, z, n):
    r = ruido(x, y, z)
    c = mistura(P, D, .65 * suave(36, 24, z + 1.5 * r))
    c = mistura(c, hexa("7d4c31"), .6 * suave(42, 49, z + 1.5 * r) * suave(24, 12, y))
    lx, ly, lz = e.para(x, y, z)
    if y > 18 and z > 28:
        c = mistura(c, B, .85 * suave(1, -6, lz - .1 * lx + .4 * r))
        if lx > 8.1 and -2.6 < lz < 6 and -4 < ly < .6:
            c = F
        c = mistura(c, D, .4 * suave(5, 9, lz))
    if y > -30 and z < 20:
        c = mistura(c, R, .9 * suave(12, 5, z + .8 * r))
    if y < -30:
        s = suave(24, 12, z)
        c = mistura(P, R, .95 * s)
    return c


e.pele = pele


def rosto(x, y, z):
    if y < 2:
        return -9
    return 1 - max((x / 5.7) ** 2 + (max(0, z - 1) / 4.3) ** 2 + (min(0, z - 1) / 7.4) ** 2, 0) + .05 * sin(8 * atan2(z - 1, x + .01))


e.marca(rosto, F, True)
e.marca(lambda x, y, z: 1 - ((x / 3.5) ** 2 + ((z + 2.6) / 2.5) ** 2) if y > 7 else -9, "4c423e", True)
e.marca(lambda x, y, z: .5 - sqrt(((x - 1.25) / 1.3) ** 2 + ((z + 1.4) / .9) ** 2) if y > 9.6 else -9, "120e0d", True)
e.linha(lambda x, y, z: z - labio(x, y), .19, "120e0d", True, lambda x, y, z: min(y - 6.4, 3.9 - x))
e.fecha()

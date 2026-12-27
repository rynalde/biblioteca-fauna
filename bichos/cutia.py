"""Cutia: garupa alta e redonda, perna fina de corredora, cabeça comprida de roedor."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "motor"))
from escultura import *

e = Escultura("cutia", 11.5, (-29, 31), (0, 35), .2, 3200)
e.zoom = 9.5
# Dorso em arco: o ponto mais alto fica na anca.
e.une(lofte([(-24.6, 19, 13.6, 1.2), (-23.6, 22.6, 11.4, 4), (-21, 26.4, 10.2, 6.2), (-16.5, 29, 9.8, 7.7), (-10, 29, 9.8, 8), (-2, 26.6, 9.9, 7.4), (5, 25.2, 10.8, 6.4), (10, 25.4, 12.6, 5.2), (13.6, 26.4, 16, 3.6)], gota=.06))
e.une(cadeia([(0, 6, 19.4, 6.9, .84), (0, 12, 21.6, 5.9, .84), (0, 17, 24, 4.6, .92)]), 2.6)
e.une(ovo((4.3, -14.6, 18), (4, 6.6, 7.8), gx=-14), 2)
e.une(ovo((3.9, 8.4, 17), (2.9, 4, 6), gx=10), 1.8)
e.une(cadeia([(4.6, -14, 15.4, 4, .8), (5.1, -11.4, 11, 2.5, .8), (5.1, -14.8, 6.8, 1.35, .85), (5.1, -16.8, 4.2, 1.12), (5.1, -16.4, 1.7, 1.02), (5.1, -13, 1.1, 1)]), 1)
e.une(cadeia([(4.2, 8.8, 14.6, 2.7, .85), (4.6, 7.2, 10.4, 1.75, .85), (4.6, 8.5, 5.2, 1.1), (4.6, 9, 2.3, 1), (4.6, 10, 1.1, .95)]), 1)
e.pata(5.1, -7.4, 3, 1.15, 4.4, .62, 1, abre=.06)
e.pata(4.6, 13.6, 4, 1.25, 3.4, .56, .7, abre=.08)
e.tira(ovo((8.8, -7.6, 11), (1.8, 2.4, 4)), 2)
e.une(cadeia([(0, -23.4, 17.4, .9), (0, -25.2, 15.4, .7), (0, -25.7, 13.6, .3)]), .8)

e.cabeca((0, 19.4, 25), 14)
C = dict(cab=True)
e.une(lofte([(-6, 1.6, -3.4, 2.4), (-3.6, 3.6, -4.4, 3.8), (-.4, 4.3, -4.6, 4.2), (3, 4, -4.6, 3.7), (6, 3.2, -4.3, 2.9), (8, 2.6, -3.9, 2.45), (9.3, 1.8, -3.2, 2), (10, .4, -1.6, .8)], 2.4, .08), 1.4, **C)
e.une(ovo((2.5, .8, -2), (2, 3.2, 2.3)), 1.2, **C)
e.une(ovo((1.35, 7.4, -1.7), (1.4, 2, 1.7)), .7, **C)
e.une(ovo((2.9, .4, 2.5), (1, 1.8, .8), gz=-10), .7, **C)
e.olho((3.15, 1.5, 1.35), 1.12, (1, .42, .16), "2f1c12", .66, .78)
e.tira(ovo((.95, 9.5, .7), (.5, .7, .36), gz=-35), .2, **C)
e.tira(cadeia([(0, 10.6, -.6, .16), (0, 10.4, -1.9, .16)]), .25, **C)
labio = lambda x, y: -3 + .035 * max(0, 8.4 - y) ** 1.6
e.tira(cadeia([(0, 10.2, labio(0, 10), .16), (1.6, 8.4, labio(0, 8.4), .17), (2.4, 5.6, labio(0, 5.6), .13)]), .3, **C)
e.une(orelha((2.6, -2.8, 3.2), (4.3, -3.8, 6.1), 1.7, (.55, .85, .05), .5, "redonda", .42), .5, **C)
e.detalhe(e.do((0, 5, 0)), (5, 7, 5.6), .6)
e.detalhe(e.do((1, 9.4, -.6)), 2.6, .92)
e.detalhe(e.do((3.4, -3, 5.6)), 2.8, .88)
e.detalhe((4.6, 11, 1), (2.6, 4, 2.4), .72)
e.detalhe((5.1, -11, 1), (2.6, 6, 2.4), .72)

L, F, T, V, M = map(hexa, ("b9592a", "7d4a29", "8a5a34", "e6cfa2", "3f2a1d"))


def pele(x, y, z, n):
    r = ruido(x * 1.6, y * 1.6, z * 1.6)
    c = mistura(T, L, suave(2, -11, y - .25 * (z - 18) + 1.6 * r))
    c = mistura(c, F, .55 * suave(23, 28, z + r) * suave(-20, -8, y))
    c = mistura(c, V, .85 * suave(13.4, 10.4, z + .5 * r) * suave(6, 3, x) * suave(-20, -14, y) * (z > 8))
    c = mistura(c, M, .92 * suave(9.4, 5.4, z + .4 * r))
    lx, ly, lz = e.para(x, y, z)
    if y > 9 and z > 13:
        c = mistura(c, V, .9 * suave(-1.8, -4, lz + .1 * ly) * suave(4, 2, x) * suave(-9, -5, ly))
        c = mistura(c, F, .7 * suave(.5, 2.4, lz) * suave(-4, 2, ly) * suave(2.6, 1.2, lx))
        c = mistura(c, V, .3 * suave(2.2, 1.4, (Vector((lx, ly, lz)) - Vector((3.2, 1.5, 1.35))).length))
        if lz > 4 and lx > 1.6 and ly < -1:
            c = mistura(F, hexa("d69a80"), .75 * suave(0, .5, n.y))
    return c


e.pele = pele
e.linha(lambda x, y, z: z - labio(x, y), .16, "3a2016", True, lambda x, y, z: min(y - 5.2, x * 9 + 1))
e.marca(lambda x, y, z: max(min(y - 8.6, .42 - sqrt(((x - 1.05) / 1.5) ** 2 + ((z - .7) / .9) ** 2)), min(y - 8.6, .2 - x, z + 3, .3 - z)), "2b1a15", True)
e.fecha()

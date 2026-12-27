"""Quati: corpo comprido de garupa alta, focinho longo de ponta arrebitada, máscara e cauda anelada em pé."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "motor"))
from escultura import *

e = Escultura("quati", 11.5, (-39, 37), (0, 77), .25, 4000)
e.zoom = 10.5
e.une(lofte([(-23.6, 21, 14, 1.4), (-22, 24, 12, 4.4), (-18.6, 27, 10.8, 6.6), (-13, 28.2, 10.4, 7.7), (-6, 27.6, 10.2, 7.8), (1, 25.8, 10, 7.2), (7, 25.4, 10.6, 6.2), (11.4, 26.2, 13.4, 5), (14.4, 26.8, 17, 3.2)], gota=.06))
e.une(cadeia([(0, 7, 19.6, 6.4, .84), (0, 12.4, 22, 5.2, .86), (0, 16.6, 24, 4.4, .95)]), 2.4)
e.une(ovo((4.1, -14.4, 17.6), (3.8, 6, 7.4), gx=-14), 2)
e.une(ovo((3.9, 8.2, 17), (3, 4, 5.8), gx=10), 1.8)
e.une(cadeia([(4.5, -14, 15.2, 3.9, .85), (5.1, -11.8, 11, 2.7, .85), (5.1, -15, 6.8, 1.75, .9), (5.1, -16.8, 4, 1.45), (5.1, -16, 1.8, 1.35), (5.1, -13, 1.3, 1.35)]), 1)
e.une(cadeia([(4.2, 8.6, 14.8, 3, .88), (4.6, 7.2, 10.4, 2.15, .9), (4.6, 8.4, 5.2, 1.55), (4.6, 9, 2.4, 1.35), (4.6, 10, 1.4, 1.3)]), 1)
e.pata(5.1, -7.6, 5, 1.9, 4, .58, 1.1, "17110e", abre=.1, meio=.8)
e.pata(4.6, 13.8, 5, 1.9, 3.4, .58, 1.7, "17110e", abre=.1, meio=.8, curva_g=.2)
e.tira(ovo((8.8, -7, 10.8), (1.6, 2.2, 3.6)), 2)
# Rabo com a haste grossa e felpuda até a ponta.
rabo = [(0, -19, 20.4, 3.4), (0, -23.6, 23, 3.1), (0, -26.8, 27.4, 3), (0, -28.2, 33, 3.05), (0, -27.8, 39.4, 3.05), (0, -26.2, 46, 3), (0, -25.2, 52.6, 2.85), (0, -25.8, 59, 2.65), (0, -28, 65.4, 2.4), (0, -31, 70.8, 1.9), (0, -33.2, 74, .8)]
e.une(cadeia(rabo), 1.6)

e.cabeca((0, 18.6, 24.6), 13)
C = dict(cab=True)
e.une(lofte([(-6, 2.4, -3.6, 3), (-3.4, 4.2, -4.4, 4.4), (0, 4.4, -4.6, 4.9), (3, 3.2, -4.2, 3.9), (6, 1.6, -3.4, 2.5), (9, .8, -2.7, 1.75), (12, .5, -2.2, 1.35), (14, .5, -1.8, 1.1), (14.6, .2, -1.2, .5)], 2.15), 1.6, **C)
e.une(ovo((3, .8, -2), (2.2, 3.2, 2.3)), 1.2, **C)
# Ponta do nariz: botão largo, virado para cima.
e.une(ovo((0, 14.2, .15), (1.35, 1.5, 1.15), gx=16), .5, **C)
e.une(ovo((2.7, 2.6, 2.1), (1.2, 1.8, .7), gz=-22, gy=20), .6, **C)
e.olho((2.95, 3.4, .95), 1.02, (.76, .8, .12), "3a2114", .62, .74, inclina=-8)
e.tira(ovo((.72, 15.4, .2), (.4, .6, .4), gz=-35), .15, **C)
labio = lambda x, y: -1.5 + .012 * max(0, 11 - y) ** 1.7 - .06 * max(0, 12 - y)
e.tira(cadeia([(0, 13.4, labio(0, 13.4), .13), (1.4, 10, labio(0, 10), .15), (2.4, 5.6, labio(0, 5.6), .13)]), .3, **C)
e.une(orelha((3.3, -2.2, 2.6), (5, -3.2, 6.4), 1.9, (.4, .9, .05), .6, "redonda", .4), .5, **C)
e.detalhe(e.do((0, 5, 0)), (5.4, 8, 5.4), .62)
e.detalhe(e.do((0, 13.4, -.4)), 2.8, .92)
e.detalhe(e.do((4.2, -2.8, 4.8)), 2.6, .85)
e.detalhe((4.6, 11.6, 1), (2.8, 3.8, 2.2), .78)
e.detalhe((5.1, -10.6, 1), (2.8, 5.4, 2.2), .78)
e.detalhe((0, -27, 46), (4, 7, 30), .35)

P, O, B, K, A = map(hexa, ("8c5230", "b57a40", "ecdcc0", "2b201b", "c0894c"))


def pele(x, y, z, n):
    r = ruido(x * 1.5, y * 1.5, z * 1.5)
    c = mistura(P, O, .9 * suave(-4, 12, y - .2 * (z - 18) + 1.6 * r))
    c = mistura(c, hexa("6c3e25"), .5 * suave(23, 28, z + r) * suave(8, -2, y))
    c = mistura(c, B, .8 * suave(13.6, 10.6, z + .5 * r) * suave(6, 3, x) * suave(-21, -15, y) * (z > 8))
    c = mistura(c, K, .94 * suave(9.6, 6, z + .5 * r))
    lx, ly, lz = e.para(x, y, z)
    if y > 9 and 13 < z < 40:
        c = mistura(c, B, .95 * suave(-1.6, -3.4, lz + .12 * min(ly, 0)) * suave(-10, -5, ly))
        c = mistura(c, hexa("6c3e25"), .5 * suave(1.6, .6, lx) * suave(1, 3, lz) * suave(-5, 0, ly))
        c = mistura(c, hexa("a9835c"), .8 * suave(5, 8, ly) * suave(-1.8, -.6, lz))
        if lz > 3.6 and lx > 2.4 and ly < -1:
            c = mistura(hexa("5a3622"), B, .85 * suave(0, .4, n.y))
    return c


e.pele = pele
bordas = [8 + 3.7 * i for i in range(14)]
e.aneis(rabo, bordas, [K if i % 2 == 0 or i > 12 else A for i in range(14)], lambda x, y, z: 1 if y < -21 and z > 21 and not (z < 26 and y > -23) else -1)
# Máscara: faixa escura do olho ao nariz, com claro em cima e embaixo.
e.marca(lambda x, y, z: min(1.25 - abs(z - .8 + .13 * (y - 3)) + .1 * max(0, 4 - y), y - .4, 14 - y, x - .55 - .06 * max(0, y - 8)), K, True)
e.marca(lambda x, y, z: 1 - sqrt(((x - 2.6) / 1.05) ** 2 + ((y - 2.7) / 1.5) ** 2) if z > 2.1 else -9, B, True)
e.marca(lambda x, y, z: 1 - sqrt(((x - 3.6) / 2) ** 2 + ((y - 3.2) / 1.7) ** 2 + ((z + 1.5) / .85) ** 2), B, True)
e.marca(lambda x, y, z: min(y - 13.2 + .3 * abs(z), z + 1.3), "17100e", True)
e.linha(lambda x, y, z: z - labio(x, y), .14, "3a241a", True, lambda x, y, z: min(y - 5.2, x * 9 + 1))
e.fecha()

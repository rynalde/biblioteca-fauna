"""Bode crioulo: dorso reto, barriga funda, perna seca de casco fendido, chifre em arco, barba e orelha caída."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "motor"))
from escultura import *

e = Escultura("bode", 28, (-54, 70), (0, 118), .5, 4000)
e.zoom = 24
e.une(lofte([(-39, 63, 50, 2), (-37, 69, 46, 6.4), (-32, 73.6, 42, 11), (-22, 74.4, 39, 14), (-8, 72.6, 35, 16.4), (4, 72.4, 34.5, 16), (15, 74.6, 36.5, 13.4), (24, 75.6, 41, 10.4), (31, 74, 48, 7), (35, 70, 55, 3)], gota=.12))
e.une(cadeia([(0, 18, 62, 13.4, .74), (0, 27, 69.6, 10.8, .72), (0, 34.4, 78, 8.4, .78), (0, 39.4, 84.4, 7.2, .88)]), 4.4)
e.une(ovo((8, -26, 54), (5.6, 10, 15), gx=-12), 4)
e.une(ovo((7.8, 21.4, 55), (4.6, 8, 14), gx=10), 3.6)
e.une(cadeia([(8.6, -25, 46, 9, .66), (9.2, -20.6, 36, 5.2, .72), (9.3, -25, 27.4, 3.1, .8), (9.2, -29.2, 20.4, 2.7, .85), (9.2, -28.8, 12, 1.9), (9.2, -28.2, 7, 2.2), (9.2, -26.6, 4, 2.3)]), 2.4)
e.une(cadeia([(8.4, 22.4, 46, 6.2, .74), (9, 21.4, 35, 3.9, .8), (9.2, 22.8, 25.6, 2.75, .95), (9.2, 23, 20, 2.2), (9.2, 23.4, 11.6, 1.8), (9.2, 24, 7, 2.15), (9.2, 25.4, 4, 2.3)]), 2.4)
for y in (25.8, -26.2):   # casco fendido: duas unhas de base chata
    for s in (-1, 1):
        e.une(cadeia([(9.2 + s * 1.25, y - 1.8, 3.4, 1.75), (9.2 + s * 1.55, y + 1.6, 1.9, 1.75), (9.2 + s * 1.35, y + 4, 1.2, 1.1)]), .5)
e.tira(ovo((17, -14, 41), (4, 5, 7)), 4)
e.une(cadeia([(0, -34, 68, 3.6), (0, -39.4, 72, 3), (0, -43, 77.4, 2.6), (0, -44.4, 82, .8)]), 2.4)

e.cabeca((0, 42.6, 87), 30)
C = dict(cab=True)
e.une(lofte([(-9, 5, -6, 4.4), (-5.6, 7.8, -8, 6.8), (0, 7.8, -8.6, 7.6), (5, 6.4, -8.4, 6.6), (11, 4.6, -7.6, 5), (16.4, 3.4, -6.8, 4.1), (20.4, 2.2, -6.2, 3.7), (22.6, .6, -5, 2.6), (23.4, -1.6, -3.4, .6)], 2.25), 3, **C)
e.une(ovo((3.6, 1.6, -4.4), (3.4, 6.4, 3.8)), 1.8, **C)
e.une(ovo((1.9, 19.4, -2.2), (2.2, 3.6, 2.7)), 1, **C)
e.une(ovo((5.6, 4.4, 4.2), (2.2, 3.6, 1.5), gz=-12), 1, **C)
e.olho((6.2, 5, 2), 1.95, (1, .5, .06), "c79a45", .5, .66, inclina=-8)
e.tira(ovo((1.8, 22.6, -.2), (.7, 1.5, .55), gz=-40, gx=-20), .4, **C)
labio = lambda x, y: -4.4 + .02 * max(0, 21 - y) ** 1.4 - .4 * suave(19, 23, y)
e.tira(cadeia([(0, 22.4, labio(0, 22), .3), (3, 19, labio(0, 19), .34), (4.1, 14, labio(0, 14), .32), (4.6, 10.6, labio(0, 10.6), .2)]), .5, **C)
# Orelha comprida, caída para o lado e para a frente.
e.une(orelha((6, -3.4, 3.2), (17.4, 1.4, -4.4), 3.3, (.1, .86, .5), 1, "longa", .5), 1, **C)
# Chifre: sobe da testa, curva para trás e abre.
chifre = [(2.9, 1.4, 6, 2.9), (3.6, -.9, 11.4, 2.7), (4.8, -5.4, 16.6, 2.35), (6.6, -11.8, 19.4, 1.9), (9, -18, 18.8, 1.35), (11, -22.4, 15.8, .7), (11.6, -23.8, 14, .3)]
e.une(cadeia(chifre, .74), .8, **C)
for i in range(1, 11):    # nós do chifre
    t = i / 13
    P = np.array(chifre)
    q = [float(curva(np.linspace(0, 1, 7), P[:, j], np.array([t]))[0]) for j in range(4)]
    e.une(ovo(q[:3], (q[3] * .84, q[3] * 1.1, q[3] * 1.1)), .3, **C)
e.une(cadeia([(0, 15.4, -7, 2.6, .8), (0, 14.4, -11.4, 2.3, .7), (0, 11.4, -16, 1.5, .7), (0, 9, -19.4, .3)]), 1.4, **C)
e.detalhe(e.do((0, 8, -1)), (9, 15, 9), .6)
e.detalhe(e.do((1, 21, -2)), 5, .9)
e.detalhe(e.do((11, -1, 0)), (8, 5, 6), .7)
e.detalhe(e.do((6, -12, 17)), (6, 17, 11), .55)
e.detalhe((9.2, 26, 3), (4.4, 6, 6), .8)
e.detalhe((9.2, -25, 3), (4.4, 6, 6), .8)

P, B, M, K, H = map(hexa, ("c79a62", "ead9b6", "6d422a", "2c241f", "57483a"))


def pele(x, y, z, n):
    r = ruido(x * .7, y * .7, z * .7)
    c = mistura(P, hexa("a87849"), .5 * suave(64, 74, z + 2 * r))
    c = mistura(c, B, .8 * suave(46, 37, z + 2 * r) * suave(16, 9, x))
    c = mistura(c, B, .5 * suave(34, 22, z))
    lx, ly, lz = e.para(x, y, z)
    if lz > 7 and z > 92:
        k = suave(9, 0, z - 92)
        return mistura(H, K, .35 + .65 * suave(10, 24, -ly)) * (.88 + .12 * sin(ly * 2.2 + lz * 1.4))
    return c


e.pele = pele
onda = lambda a, p, h: h * sin(a / p * tau)
e.marca(lambda x, y, z: min(-12 - y + .45 * (z - 56) + onda(z + x, 17, 1.8), z - 37 - .25 * (y + 24) + onda(y, 14, 1.5)) if y < 0 else -9, M)
e.marca(lambda x, y, z: min(y - 14 + .3 * (z - 56) + onda(z, 15, 1.4), 30 - y + .34 * (z - 60) + onda(z + 4, 13, 1.2), z - 43 + onda(y, 9, 1.4)) if 0 < y < 60 and z < 84 else -9, M)
e.marca(lambda x, y, z: min(y + 5 - .3 * abs(z), 15.6 - y + .35 * z, z + 4.6, x - 1.7, 8.4 - x, 6.8 - z) if z < 9 else -9, M, True)
e.marca(lambda x, y, z: (1 if x > 7.6 and -11 < z < 5 and -7 < y < 6 else -1), "7d5236", True, "pronta")
e.marca(lambda x, y, z: min(5.4 - z, 1), K)
e.marca(lambda x, y, z: min(y - 21.4 - .25 * x, z + 2.6 - .5 * x, .9 - z), "4a3229", True)
e.marca(lambda x, y, z: min(-z - 8.6, 17 - y, y - 6, 3 - x), "8d6a48", True)
e.linha(lambda x, y, z: z - labio(x, y), .28, "3a251b", True, lambda x, y, z: min(y - 10, x * 9 + 1.4))
e.fecha()

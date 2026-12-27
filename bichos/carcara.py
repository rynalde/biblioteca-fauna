"""Carcará: boné preto, cara laranja nua, bico azulado em gancho, peito barrado e perna amarela comprida."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "motor"))
from aves import *

e = Escultura("carcara", 13.5, (-24, 30), (0, 60), .28, 2700)
e.zoom = 12.5
K, M, C_, O, A = "2a2320", "4a3a30", "e9dfc8", "d8662c", "d9a63a"
e.une(cadeia([(0, -17, 24, 2.6), (0, -11, 25.6, 6), (0, -3, 29.4, 9), (0, 4.4, 33.6, 9.4), (0, 7.8, 39, 7), (0, 9.4, 44, 5.2), (0, 10, 48, 4.7)], .94))
e.une(cadeia([(4.2, .6, 28, 5.6, .8), (4.6, 1.8, 22, 3.8, .85), (4.5, 0, 17, 2, .9), (4.4, -1.6, 13.6, 1.3), (4.4, -.8, 7, 1.12), (4.4, 1.6, 1.8, 1.25)]), 1.4)
pe(e, 4.4, 2, [(-3.4, 5), (0, 7), (3.4, 5), (0, -4.2)], .85, 2)
e.une(ovo((6.4, -4, 33), (2.6, 13, 6.4), gx=24), 2.4)

e.cabeca((0, 11, 49.4), 2)
C = dict(cab=True)
e.une(ovo((0, -.6, .4), (5.4, 6.4, 5)), 2, **C)
# Boné: achatado em cima, com o penacho curto atrás da nuca.
e.une(lofte([(-9.4, 1.6, .2, .8), (-7, 3.8, .4, 2.6), (-3, 5.7, .8, 4.3), (1.6, 5.7, 1.4, 4.5), (5, 4.2, 1.6, 2.9)], 2.1), 1.1, **C)
e.une(cadeia([(0, 3.4, -.4, 3.3, .8), (0, 6.6, -.3, 2.7, .74), (0, 9.4, -.9, 2.1, .72), (0, 11.2, -2.6, 1.25, .75), (0, 11.4, -4.6, .35)]), .8, **C)
e.une(cadeia([(0, 4, -2.5, 2, .9), (0, 7.4, -2.8, 1.4, .9), (0, 9.2, -2.6, .7)]), .6, **C)
e.tira(cadeia([(3, 3.6, -1.9, .22), (2.1, 7.4, -2, .24), (1.5, 10.2, -2.6, .2)]), .3, **C)
e.une(ovo((3.5, 1.9, 2.1), (1.5, 2.3, .8), gz=-20, gy=14), .5, **C)
e.olho((4.15, 2.6, 1), 1.05, (1, .52, .02), "7a3d1c", .56, .74, inclina=-6)
e.tira(ovo((1.9, 8.6, .9), (.4, .9, .4), gx=35), .15, **C)
e.detalhe(e.do((0, 7, -1)), (4, 7, 6), .85)
e.detalhe(e.do((0, 0, 2)), (6, 9, 5), .55)
e.detalhe((4.4, 0, 9), (2.4, 3, 9), .5)


def pele(x, y, z, n):
    r = ruido(x, y, z)
    return mistura(hexa(K), hexa(M), .6 * suave(26, 36, z + 1.5 * r))


e.pele = pele
onda = lambda a, p, h: h * sin(a / p * tau)
# Pescoço creme que se desfaz em barras escuras no peito.
e.marca(lambda x, y, z: min(z - 36.4 + .55 * (y - 14) * -1 + onda(x, 3.6, .7), 54 - z, y - 1.5 - .5 * (44 - z) * (z < 44)), C_)
for k, z0 in enumerate((37.4, 34.6, 31.8, 29.2)):
    e.linha(lambda x, y, z, z0=z0: z - z0 - .5 * abs(((x / 3) % 1) - .5) * 1.6, .62, "d9cbb0" if k > 1 else M, False, lambda x, y, z, k=k: min(y - 6, 6.6 - x))
e.marca(lambda x, y, z: min(18.4 - z + .4 * sin(y * 3), 1), A)
e.marca(lambda x, y, z: min(z - 1.5 - .3 * min(0, y + 1), 1) if y < 5.6 else -9, K, True)
e.marca(lambda x, y, z: min(y - .9 - .25 * max(0, -z - 1), 2.1 - z, z + 4.6), O, True)
e.marca(lambda x, y, z: min(y - 6 - .3 * (z + 1), z + 7), "93a3ab", True)
e.linha(lambda x, y, z: z + 1.95 + .02 * max(0, y - 6) ** 2, .12, "3a2a20", True, lambda x, y, z: min(y - 3.4, x * 9 + 1))
asa_fechada(e, (7, 39.4), (-32, 20.4), lambda u: 6 - 4.2 * max(0, u - .55), [
    (6, (.52, 5), (.48, -2.4), lambda t: 13 + 5 * t, 1.9, 0, .1, lambda t: C_ if t > .3 else K, K, .5),
    (6, (.3, 7), (.3, -3.6), lambda t: 15 + 2 * t, 2, .02, .45, K, "1c1715", .8),
    (6, (.17, 7.2), (.18, -4), 12, 2.1, .03, .8, M, K, .78),
    (6, (.05, 6.2), (.07, -4), 10.5, 2.2, .04, 1.15, K, M, .8),
    (5, (-.05, 4.2), (-.02, -3.4), 8.6, 2.2, .05, 1.45, K, M, .8)])
for i in (3, -3, 2, -2, 1, -1, 0):
    a = abs(i)
    pena(e, (i * .9, -13, 25 + .25 * (3 - a)), (i * 2.1, -36 + a * 1.3, 12.4 + .2 * a), 2, (i * .12, .4, 1), "ddd1b8", K, .72, False, .08, .75)
e.fecha()

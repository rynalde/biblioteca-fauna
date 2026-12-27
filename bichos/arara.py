"""Arara-vermelha: bico grande em gancho, cara branca riscada, asa em três cores e cauda comprida em ponta."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "motor"))
from aves import *

e = Escultura("arara", 13.5, (-24, 28), (0, 50), .27, 2500)
e.zoom = 12.5
R, G, B, O, K = "bb2a22", "3f8a3c", "245a9e", hexa("efe7d6"), "211d1c"
e.une(cadeia([(0, -17, 13.4, 2.6), (0, -11, 14.8, 5.8), (0, -4, 17.4, 8.6), (0, 2, 21.4, 9.4), (0, 5.6, 27, 8), (0, 8, 32.6, 6.9), (0, 9.6, 37.6, 6.8)], .94))
e.une(cadeia([(5.4, .4, 13, 4.4), (5.7, -.6, 8.6, 3), (5.7, -1.4, 5, 1.7), (5.7, .2, 2, 1.2)]), 1.6)
pe(e, 5.7, .8, [(-2.2, 6), (2, 6.4), (-1.6, -4.4), (2, -4)], .8, 1.7)
e.une(ovo((6.4, -3.5, 20.4), (2.6, 13, 6.4), gx=27), 2.4)

e.cabeca((0, 10.6, 39.4), 0)
C = dict(cab=True)
e.une(ovo((0, -.4, .8), (6.3, 7.4, 6.5)), 2.4, **C)
e.une(ovo((2.8, 3.4, -1.4), (3.4, 4.2, 4.4)), 1.4, **C)
e.une(cadeia([(0, 5, 1.2, 3.7, .74), (0, 7.8, 1.2, 3.6, .72), (0, 10.4, -.4, 2.9, .7), (0, 11.8, -3.4, 1.9, .7), (0, 11.9, -6.6, 1, .75), (0, 11.2, -8.8, .3)]), .3, **C)
e.une(cadeia([(0, 4.2, -3.8, 3, .84), (0, 7.2, -5, 2.7, .84), (0, 9, -5, 2, .9), (0, 9.8, -4.2, 1.2, 1)]), .35, **C)
e.tira(cadeia([(3.4, 5.4, -2.6, .3), (2.8, 9.4, -2.9, .35), (1.6, 12, -4.4, .3)]), .3, **C)
e.olho((5.05, 3.2, 1.9), 1.02, (1, .42, .06), "e6d79a", .5, .84, palpebra=1.18, borda="2a2220")
e.detalhe(e.do((0, 9, -2)), (4.4, 7, 8), .75)
e.detalhe(e.do((4.4, 3, 0)), (3, 5, 5), .8)


def pele(x, y, z, n):
    r = ruido(x, y, z)
    c = mistura(hexa(R), hexa("8d1c1a"), .5 * suave(17, 9, z + r))
    return mistura(c, hexa("d2402c"), .5 * suave(30, 44, z + r))


e.pele = pele
e.marca(lambda x, y, z: min(3.4 - z, 1), "5d5650")
rosto = lambda x, y, z: 1 - sqrt(((y - 4) / (4.1 - .3 * z * .5)) ** 2 + ((z + .9) / 5.2) ** 2) if x > 1.4 else -9
e.marca(rosto, O, True)
for k, (z0, y0, y1) in enumerate(((-.6, 2, 6.2), (-2.2, 1.8, 6), (-3.8, 2.2, 5.4))):
    e.linha(lambda x, y, z, z0=z0: z - z0 + .16 * (y - 4), .17, "a5302a", True, lambda x, y, z, a=y0, b=y1: min(y - a, b - y, x - 2))
gancho = lambda x, y, z: min((y - 5.9 - .1 * abs(z - 2)) * 1.0, 99) if z > -3.2 or y > 11 else -9
e.marca(lambda x, y, z: min(y - 5.7 + .12 * (z - 1.6) ** 2 * .3, 3.6 - x, 8 - z, z + 2.7 + .14 * max(0, y - 5) ** 1.45), "e9dfc8", True)
e.marca(lambda x, y, z: min(y - 5.2 - .2 * (z + 5), -z - 2.7 - .14 * max(0, y - 5) ** 1.45, 11 - y, z + 9), K, True)
e.marca(lambda x, y, z: min(y - 9.6, -z - 4.2, z + 11), K, True)
# Asa fechada: vermelho no ombro, faixa verde, voo azul.
asa_fechada(e, (7, 26.6), (-33, 6.6), lambda u: 6 - 4.2 * max(0, u - .55), [
    (6, (.5, 5.6), (.46, -2.4), lambda t: 15 + 5 * t, 1.9, 0, .1, B, "1d4a86"),
    (6, (.3, 7.4), (.3, -3.6), lambda t: 15 + 2 * t, 2, .02, .45, B, "1d4a86", .8),
    (6, (.17, 7.6), (.18, -4), 12, 2.1, .03, .8, lambda t: G, lambda t: B if t < .5 else "2f7436", .74),
    (6, (.05, 6.4), (.07, -4), 10.5, 2.2, .04, 1.15, R, G, .7),
    (5, (-.05, 4.4), (-.02, -3.4), 8.6, 2.2, .05, 1.45, R, "a3231f", .7)])
for i in (3, -3, 2, -2, 1, -1, 0):
    a = abs(i)
    pena(e, (i * .9, -13, 14.6 + .3 * (3 - a)), (i * 2, -69 + a * 11.5, 4.4 + a * 1.4), 2.5 - .15 * a, (i * .12, .1, 1), R if a < 2 else B, B if a else "a3231f", .62, False, .08, .34)
e.fecha()

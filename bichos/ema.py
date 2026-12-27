"""Ema: corpo de penas soltas caídas, pescoço comprido com a base preta e perna forte de três dedos."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "motor"))
from aves import *

e = Escultura("ema", 30, (-54, 58), (0, 146), .6, 2900)
e.zoom = 19
P, L, D, K, C_ = "8d877b", "a9a294", "6a645a", "2c2826", "cdc5b4"
e.une(lofte([(-46, 74, 62, 3), (-41, 82, 58, 9.4), (-30, 91, 56, 16.4), (-14, 96.4, 54.6, 20), (2, 96.4, 54, 20.4), (16, 93.4, 56, 17), (26, 90, 61, 11), (32, 86, 68, 5)], gota=.06))
e.une(cadeia([(0, 14, 78, 15, .8), (0, 23, 86, 9.6, .85), (0, 27, 96, 6), (0, 27, 108, 4.6), (0, 27.4, 120, 4), (0, 30, 129, 4)]), 6)
e.une(cadeia([(8.6, -5, 70, 12, .8), (9, -1, 58, 8.6, .85), (8.9, -6, 46, 4.8, .9), (8.9, -10.6, 36.4, 3.3), (8.9, -10.6, 33, 3.5), (8.9, -7, 20, 2.3), (8.9, -1.6, 5, 2.7)]), 3.6)
pe(e, 8.9, -1, [(-6, 13), (0, 17), (6, 13)], 1.9, 3)

e.cabeca((0, 33.4, 133.6), 6)
C = dict(cab=True)
e.une(lofte([(-6, 2, -3.4, 2.6), (-3, 4.2, -4.6, 4.6), (1, 4.6, -4.8, 5.2), (5, 3.4, -4.2, 4.4), (8, 2, -3.4, 3.4), (12, 1.2, -2.7, 2.9), (16, .4, -2.2, 2), (18.6, -.8, -1.9, .8)], 2.1), 1.8, **C)
e.une(ovo((3.6, 3.4, 2.5), (1.7, 3, .8), gz=-16), .7, **C)
e.olho((4.2, 3.6, .8), 1.75, (1, .4, .04), "8a5a2c", .6, .76)
e.tira(cadeia([(2.4, 11, .2, .4), (1.9, 13.4, -.1, .35)]), .4, **C)
labio = lambda x, y: -1.7 - .012 * max(0, 14 - y) ** 1.5
e.tira(cadeia([(0, 18.6, -1.5, .2), (2, 15.4, labio(0, 15), .28), (3, 11, labio(0, 11), .3), (4, 6.4, labio(0, 6.4), .2)]), .4, **C)
e.detalhe(e.do((0, 7, 0)), (6, 13, 6), .75)
e.detalhe((8.9, -5, 24), (4, 8, 22), .5)


def pele(x, y, z, n):
    r = ruido(x * .5, y * .5, z * .5)
    c = mistura(hexa(P), hexa(D), .6 * suave(74, 58, z + 2 * r))
    if z > 92 and y > 18:
        c = mistura(hexa(C_), hexa("b3ab9b"), .5 * suave(-.2, .5, -n.y))
    if z < 56:
        c = mistura(hexa("a99a7e"), hexa("8c7d63"), suave(40, 6, z + r))
        c = mistura(c, hexa(P), suave(46, 54, z + r))
    return c


e.pele = pele
onda = lambda a, p, h: h * sin(a / p * tau)
e.marca(lambda x, y, z: min(103 - z + onda(x + y, 5, 2), z - 80 + 1.1 * x + onda(x, 5, 1.6), y - 15 - .24 * (z - 74) + 3 * (z > 96)), K)
e.marca(lambda x, y, z: min(z - 2.6 + .1 * min(0, 2 - y) * 2, 4.6 - y, 3.6 - x, y + 5), K, True)
e.marca(lambda x, y, z: min(y - 7.4 - .35 * abs(z + .6), z + 8), "8f8069", True)
e.linha(lambda x, y, z: z - labio(x, y), .2, "3a3028", True, lambda x, y, z: min(y - 6, x * 9 + 1))


def penugem(s):
    """Penas soltas em fileiras: nascem na pele, caem para trás e para baixo, as de cima por cima."""
    cores = [L, P, "7d776c", D]
    k = 0
    for ang, y0, y1, comp in ((112, -30, 12, 18), (92, -28, 17, 20), (70, -26, 19, 21), (47, -26, 20, 21), (24, -28, 17, 20), (5, -30, 13, 19)):
        y = y0
        while y <= y1:
            a = radians(ang)
            d = Vector((sin(a), 0, cos(a)))
            p, n, _, _ = s.fino.ray_cast(Vector((0, y, 76)) + d * 60, -d)
            if p is not None:
                w = Vector((d.x * .12, -1, -.28 - .5 * sin(a)))
                w = (w - n * w.dot(n)).normalized()
                b = p + w * comp + n * .7
                pena(s, p - n * 1.1, b, 3.7, n, cores[(k * 7 + k // 3) % 3], cores[(k * 5) % 3 + 1], .66, True, .1, .55)
            k += 1
            y += 7.4
    for i in (2, -2, 1, -1, 0):
        a = abs(i)
        pena(s, (i * 3, -37, 83 - 3 * a), (i * 5.4, -57 + 3 * a, 62 - a), 4, (i * .3, -.3, 1), P, D, .66, False, .1, .55)


e.depois = penugem
e.fecha()

"""Capivara: barril fundo sem cauda, pescoço grosso e cabeça de tijolo, com focinho alto e quadrado."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "motor"))
from escultura import *

e = Escultura("capivara", 25, (-52, 68), (0, 74), .42, 3300)
e.zoom = 21
e.une(lofte([(-47, 43, 31, 2), (-45, 50, 25, 9), (-40, 57, 21, 14.5), (-31, 62.5, 18.5, 18.6), (-18, 64, 17.5, 20.6), (-4, 62.5, 17.5, 20.8), (9, 61, 19, 19), (19, 62, 22, 15.5), (27, 63.5, 27, 11), (32, 62, 34, 5)], gota=.1))
# Pescoço sobe grosso até a nuca.
e.une(cadeia([(0, 12, 45, 17, .92), (0, 23, 50.5, 14.6, .88), (0, 33, 55.5, 12.4, .9)]), 6)
e.une(ovo((0, 22, 33), (10, 9, 12), gx=14), 6)
# Coxa e ombro cheios, com o vinco da virilha.
e.une(ovo((11, -29, 35), (9, 13.5, 17), gx=-10), 5)
e.une(ovo((10.4, 17.5, 37), (7.4, 9, 15), gx=10), 4.5)
e.une(cadeia([(11.5, -27, 30, 9, .85), (12.4, -22.5, 21, 6.4, .82), (12.2, -28.5, 13, 4.6, .85), (12, -31, 8, 3.5, .9), (12, -30, 3.6, 3.2), (12, -25, 2.7, 3)]), 2.6)
e.une(cadeia([(10.6, 18, 30, 6.8, .85), (11.2, 15.6, 21, 5.2, .9), (11.2, 17.6, 11.5, 3.8), (11, 18.4, 5.6, 3.2), (11, 20.5, 3, 2.9)]), 2.6)
e.pata(12, -14.5, 3, 3.3, 7.5, 1.55, 1.7, "2a1e17", abre=.12)
e.pata(11, 28.8, 4, 3.7, 7, 1.45, 1.6, "2a1e17", abre=.12)
e.tira(ovo((22, -12, 19), (4, 5, 9)), 5)

e.cabeca((0, 41, 57.5), 9)
C = dict(cab=True)
# Cabeça em tijolo: testa reta, focinho quase tão alto quanto o crânio.
e.une(lofte([(-11, 6, -6, 6), (-7, 9.6, -9, 9.4), (-1, 10.6, -10.4, 10.2), (6, 10.2, -10.6, 9.4), (12, 9.2, -10.4, 8.2), (17, 8.4, -10, 7.9), (20.4, 6.6, -8.6, 7), (22.4, 3.4, -5.6, 4.4), (23, 0, -2.6, 1)], 2.7, .06), 4, **C)
e.une(ovo((6, -1, -5), (4.8, 7, 5.6)), 3, **C)               # bochecha
e.une(ovo((4.2, 17.6, -3.4), (4.4, 5, 4.6)), 2, **C)         # lábio de cima cheio
e.une(ovo((0, 14, -9.4), (5.4, 6, 2.6)), 1.6, **C)           # queixo
e.une(ovo((7.4, 1.6, 6.6), (2.6, 4, 1.6), gz=-8), 1.4, **C)  # sobrancelha
e.olho((8.4, 2.6, 4.7), 1.75, (1, .34, .12), "3a2316", .62, .7, inclina=0)
e.tira(ovo((2.7, 22.2, 3.6), (1.5, 1.6, .85), gz=-30, gx=-25), .5, **C)
e.tira(cadeia([(1.4, 22.8, 1.8, .25), (.25, 23.2, -.4, .35), (0, 22.8, -4, .3)]), .5, **C)
labio = lambda x, y: -5.6 + .05 * max(0, 16 - y) ** 1.35 * .55 - .9 * suave(18, 23, y)
e.tira(cadeia([(0, 23, labio(0, 23), .3), (4, 21.6, labio(0, 21.6), .32), (7.6, 17, labio(0, 17), .32), (8.6, 12, labio(0, 12), .3), (9, 8.4, labio(0, 8.4), .16)]), .6, **C)
e.une(orelha((6.6, -5.4, 9), (9, -7.4, 15), 2.9, (.75, .75, .1), 1.05, "redonda", .4), 1, **C)
e.detalhe(e.do((0, 12, 0)), (13, 15, 13), .62)
e.detalhe(e.do((3, 21, 1)), 6, .9)
e.detalhe(e.do((8, -6, 12)), 5, .85)
e.detalhe((11, 24, 2), (6, 7, 4), .6)
e.detalhe((12, -20, 2), (6, 9, 4), .6)

P, D, V, M, F = map(hexa, ("9c6a40", "6f4a2e", "b98d5f", "4f3725", "5a4232"))


def pele(x, y, z, n):
    r = ruido(x * .7, y * .7, z * .7)
    c = mistura(P, D, .8 * suave(47, 62, z + 2 * r))
    c = mistura(c, V, .8 * suave(27, 19, z + 1.5 * r) * suave(15, 7, x))
    c = mistura(c, M, .85 * suave(17, 6, z + r))
    lx, ly, lz = e.para(x, y, z)
    if ly > -12 and y > 28:
        c = mistura(c, F, .75 * suave(9, 18, ly - .35 * lz))
        c = mistura(c, V, .55 * suave(-6, -10, lz) * suave(17, 9, ly))
        c = mistura(c, V, .4 * suave(4.6, 2.6, (Vector((lx, ly, lz)) - Vector((8.4, 2.6, 4.7))).length))
        if lz > 9.6 and lx > 4.6 and ly < -3:
            c = mistura(M, F, .5 + .5 * n.y)
    return c


e.pele = pele
e.linha(lambda x, y, z: z - labio(x, y), .36, "2a1b14", True, lambda x, y, z: min(y - 8.4, 23.5 - y, x * 9 + 1))
e.marca(lambda x, y, z: 1 - sqrt(((x - 2.9) / 1.35) ** 2 + ((z - 3.6) / .85) ** 2) if y > 19 else -9, "1d1310", True)
e.fecha()

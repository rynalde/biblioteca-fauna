"""Jacaré-tinga: corpo chato rente ao chão, perna aberta, placas no dorso, crista dupla na cauda e dente à mostra."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "motor"))
from escultura import *

e = Escultura("jacare", 36, (-128, 80), (0, 34), .55, 3700)
e.zoom = 25
e.une(lofte([(-45, 24, 8, 8), (-38, 26, 6.4, 11.6), (-28, 27.6, 5.4, 15.4), (-14, 28.6, 5, 18.2), (0, 28.6, 5, 18.2), (12, 28, 6, 15.8), (22, 27.4, 7.8, 12.4), (31, 27.4, 9, 11), (38, 27, 10, 10.4)], 2.3, .12), 1)
e.une(cadeia([(11, -31, 16, 7, 1.1), (21, -25.4, 13, 5.2), (24.4, -30.4, 7.4, 3.6), (26, -34, 3.6, 2.9), (26.6, -31, 2, 2.4)]), 3)
e.une(cadeia([(11, 19, 16, 6, 1.1), (20.6, 14.4, 13, 4.5), (24.6, 19.4, 7.4, 3.2), (26, 23, 3.4, 2.7), (26.6, 26, 2, 2.2)]), 3)
e.pata(27.4, 35.6, 5, 4.6, 9.4, 1.15, 1.9, "2a2b1d", abre=.2, meio=.86)
e.pata(27.6, -21.6, 4, 4.4, 10, 1.2, 1.9, "2a2b1d", abre=.18, meio=.86)
# Cauda: mais alta que larga, fecha em lâmina.
e.une(lofte([(-126, 5, 2.6, .3), (-116, 8.4, 1.6, 1), (-104, 11.6, 1.4, 1.9), (-92, 14, 1.6, 3), (-80, 16.4, 2, 4.4), (-68, 18.8, 2.8, 6), (-56, 21, 4.4, 8), (-46, 23.4, 6.4, 10), (-36, 25.4, 7.4, 10)], 2.2, .1), 3)

e.cabeca((0, 45, 20.4), 4)
C = dict(cab=True)
# Mandíbula e focinho em dois volumes: a fresta entre eles é a boca.
e.une(lofte([(-10, 6, -9.6, 11), (-4, 5.8, -9, 13), (3, 4.6, -7.6, 12), (10, 2.6, -6.4, 9.8), (18, 1.4, -5.6, 8.6), (25, 1.2, -5, 8.2), (30, .9, -4.6, 7), (33, -.4, -3.8, 4.4), (34, -1.6, -3, 1.6)], 2.5), 3, **C)
e.une(ovo((7.4, -1, 4.6), (4, 6, 3.4), gz=-8), 1.6, **C)
e.une(ovo((0, -5, 5.6), (7.4, 6, 1.6)), 1.4, **C)
e.une(ovo((2.6, 29, 1.6), (2.9, 3.4, 1.9)), 1, **C)
e.une(cadeia([(5.6, 5, 3.8, 1.2), (4.8, 10, 2.4, 1), (3.6, 15, 1.4, .6)]), 1, **C)
e.olho((8.1, .6, 6), 2.3, (.8, .55, .22), "c4a02e", .42, .62, inclina=-10)
e.tira(ovo((2.6, 30.2, 3.2), (.95, 1.3, .8), gz=-25), .4, **C)
labio = lambda x, y: -2.8 + .55 * sin(y * .42 + .6) + 3 * suave(8, -8, y) * .5
for a, b in ((-7, 4), (4, 12), (12, 20), (20, 27)):
    pass
cx = lambda y: float(np.interp(y, [-8, -4, 3, 10, 18, 25, 30, 33], [13, 13.4, 12.2, 10, 8.8, 8.4, 7.2, 4.6]))
e.tira(cadeia([(cx(y), y, labio(0, y), .5) for y in range(-7, 34, 3)] + [(0, 34.4, labio(0, 34), .5)], n=2), .5, **C)
for y, l, r in ((31, 2, .62), (27.4, 2.8, .8), (23.4, 1.7, .6), (19.6, 2.3, .72), (15.6, 1.7, .6), (11.6, 2.2, .7), (7, 1.6, .58), (2.6, 1.5, .55)):
    x = cx(y) - .35
    a, b = e.do((x, y, labio(0, y) + .7)), e.do((x + .25, y + .1, labio(0, y) - l))
    e.garras.append((a, a.lerp(b, .45), b, r, "f0e6c6"))


def placas(s):
    """Quilhas do dorso e crista dupla da cauda: pirâmides próprias com a base enterrada na pele."""
    def quilha(x, y, lx, ly, h, tras=.35):
        p, n, _, _ = s.fino.ray_cast(Vector((x, y, 60)), Vector((0, 0, -1)))
        if p is None:
            return
        w = Vector((n.y * n.x * 0 + 0, 1, 0))
        u = w.cross(n).normalized()
        w = n.cross(u).normalized()
        b = p - n * .7
        v = [b + u * lx + w * ly, b - u * lx + w * ly, b - u * lx - w * ly, b + u * lx - w * ly, p + n * h - w * ly * tras]
        c = ["6f7044", "565a35", "2f3522", "4b5030"]
        f = [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]
        s.pecas.append((v, f, c, x != 0))
    for i, (x, y0, y1, h) in enumerate(((2.7, -43, 25, 1.9), (7.8, -37, 20, 1.6), (12.4, -28, 11, 1.1))):
        y = y0 + (i % 2) * 2.8
        while y < y1:
            quilha(x, y, 2.05, 2.6, h)
            y += 5.6
    for x in (2.2, 6):
        for y in (28.6, 33):
            quilha(x, y, 1.7, 2, 1.5)
    y = -48.6
    while y > -121:
        quilha(2.5 * suave(-96, -50, y) if y > -92 else 0, y, .75 if y > -92 else .6, 2.7, 1.6 + 2.2 * suave(-40, -80, y) * suave(-128, -108, y), 1.1)
        y -= 5.6


e.depois = placas
e.detalhe(e.do((0, 14, 0)), (14, 26, 9), .5)
e.detalhe(e.do((8, 1, 5)), 6, .92)
e.detalhe(e.do((0, 30, 0)), 8, .8)
e.detalhe((27, 31, 1.6), (7, 7, 4), .62)
e.detalhe((27, -26, 1.6), (7, 8, 4), .62)
e.detalhe((0, -8, 29), (15, 40, 5), .5)
e.detalhe((0, -84, 17), (4, 44, 9), .5)

G, D, B, K, A = map(hexa, ("6b6b3c", "3e4527", "e2d6a4", "2c3220", "8f8a54"))


def pele(x, y, z, n):
    r = ruido(x * .5, y * .5, z * .5)
    t = np.interp(y, [-126, -92, -56, -36, 36], [4, 10, 15, 18, 20])
    c = mistura(A, D, suave(t - 6, t + 5, z + 1.4 * r))
    c = mistura(c, B, .95 * suave(t * .62, t * .3, z + r))
    lx, ly, lz = e.para(x, y, z)
    if y > 36:
        c = mistura(G, D, .8 * suave(0, 5, lz + .5 * r))
        c = mistura(c, B, suave(-1.6, -4, lz))
    if abs(x) > 19 and z < 14:
        c = mistura(G, D, .6 * suave(3, 10, z))
    return c


e.pele = pele
onde = lambda x, y, z: z > 12.6 and x < 19
e.cortes.append(lambda x, y, z: z - 12.6 if -45 < y < 24 and x < 19 else 99)
for y0 in (-37, -24.5, -12, .5, 13):
    for l in (-2.6, 2.6):
        e.cortes.append(lambda x, y, z, c=y0 + l: y - c + .22 * x if z > 12.5 and x < 19 and abs(y - c) < 14 else 99)
    e.marca(lambda x, y, z, c=y0: 1 if onde(x, y, z) and abs(y - c + .22 * x) < 2.6 else -1, K, False, "pronta")
eixo = [(0, y, z) for y, z in ((-44, 16), (-68, 11), (-92, 8), (-126, 4))]
e.aneis(eixo, [6 + 5.4 * i for i in range(14)], [K if i % 2 == 0 or i > 11 else None for i in range(14)], lambda x, y, z: 1 if y < -48 and z > 2.4 else -1)
e.linha(lambda x, y, z: z - labio(x, y), .42, "2a1f18", True, lambda x, y, z: min(y + 7, 99))
e.marca(lambda x, y, z: .8 - sqrt(((x - 2.6) / 1.2) ** 2 + ((y - 30) / 1.5) ** 2) if z > 1.4 else -9, "15150e", True)
e.fecha()

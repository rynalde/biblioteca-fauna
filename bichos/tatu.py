"""Tatu-galinha: casco em domo com cintas móveis no meio, escudo na testa, focinho fino e cauda em anéis."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "motor"))
from escultura import *

e = Escultura("tatu", 17, (-67, 44), (0, 33), .27, 2700)
e.zoom = 10.5
# Corpo macio por dentro, casco por fora com a barra solta.
e.une(lofte([(-27, 17, 8, 3), (-23, 20, 5.4, 9.6), (-12, 22, 4.6, 12.4), (2, 22, 4.6, 12.4), (13, 20, 6, 10), (19, 18, 8, 6), (23, 17.4, 9.4, 4)]))
ys = [-30.4, -28.6, -25, -19, -11, -2, 6, 13, 18, 20.6]
T = [13.4, 18, 22, 25.4, 27, 27, 26, 23.6, 21, 19]
L_ = [2, 6.4, 10.2, 13, 14.2, 14.2, 13.4, 11.6, 9.4, 7.4]
Bz = [11, 9.4, 7.8, 6.6, 6, 6, 6.4, 7.4, 9.4, 11]
CINTAS = [-9.6 + 2.35 * i for i in range(8)]


def casco(x, y, z):
    v = np.ravel(y).astype("f8")
    g = lambda a: a.reshape(np.shape(y)).astype("f4")
    t, l, b = g(curva(ys, T, v)), g(curva(ys, L_, v)), g(curva(ys, Bz, v))
    d = 0
    h, l = t - b + d, l + d
    u = np.clip((z - b) / h, -.6, 1.5)
    r = np.sqrt((np.abs(x) / l) ** 2.2 + np.maximum(u, 0) ** 2.2) + 1e-6
    fora = (r - 1) * np.minimum(l, h) * .85
    dentro = (r - 1) * np.minimum(l, h) * .85 + 1.7
    return np.maximum(np.maximum(fora, np.minimum(-dentro, b + 2.2 - z)), np.maximum(b - z, np.maximum(ys[0] - y, y - ys[-1]) * .9))


e.une(([-15, -30.4, 5], [15, 20.6, 28.5], casco), .35)
e.une(cadeia([(8.6, -17, 11, 5, .8), (10, -20, 6.6, 3.3, .9), (10.5, -19, 3.4, 2.5), (10.6, -16, 2, 2.1)]), 1.2)
e.une(cadeia([(8.4, 13.4, 11, 4.4, .8), (9.8, 11.4, 6.6, 3, .9), (10.4, 13, 3.4, 2.3), (10.6, 15, 2, 2)]), 1.2)
e.pata(10.6, -8.6, 5, 2.5, 5.4, .8, 1.9, "4a3c30", abre=.12, meio=.78, grossa=.38, curva_g=.2)
e.pata(10.6, 21.6, 4, 2.2, 4.8, .85, 2.9, "4a3c30", abre=.1, meio=.84, grossa=.42, curva_g=.2)
rabo = [(0, -26, 12.8, 4), (0, -31.6, 11.4, 3.5), (0, -37, 8.8, 2.9), (0, -42, 6.6, 2.4), (0, -47, 4.7, 1.9), (0, -52, 3.2, 1.45), (0, -57.6, 2.2, 1), (0, -63.6, 1.5, .35)]
e.une(cadeia(rabo), .8)
for i in range(1, 13):    # cada anel da cauda sobe um pouco
    t = i / 16
    q = [float(curva(np.linspace(0, 1, 8), [p[j] for p in rabo], np.array([t]))[0]) for j in range(4)]
    e.une(cadeia([(0, q[1] + .55, q[2] + .2, q[3] + .28), (0, q[1] - .55, q[2] - .2, q[3] + .1)], n=1), .25)

e.une(cadeia([(0, 17, 14, 5.2, .95), (0, 23, 14.4, 4.4, .95)]), 1.5)
e.cabeca((0, 25.4, 14.8), 27)
C = dict(cab=True)
e.une(lofte([(-4, 3, -3.6, 3), (-1, 4, -4, 4.3), (3, 3.6, -3.7, 4.2), (6.4, 2.4, -3, 3), (10, 1.4, -2.2, 2), (13.4, .9, -1.6, 1.4), (15.4, .7, -1.3, 1.25), (16.2, .2, -.8, .6)], 2.2), 1.2, **C)
# Escudo da testa: placa por cima do crânio, com beira.
escudo = lofte([(-3.4, 4.2, 1.2, 2.4), (-1, 5, 1.2, 4), (3, 4.4, 1, 3.9), (6.6, 3, .8, 2.4), (9.4, 1.9, .5, 1)], 2.5)
e.une(escudo, .2, **C)
e.une(ovo((0, 15.8, -.2), (1.5, .9, 1.15)), .35, **C)
e.olho((3.75, 3.9, -.1), .95, (1, .5, .05), "2a1a12", .66, .74)
e.tira(ovo((.7, 16.6, -.1), (.4, .5, .36)), .15, **C)
labio = lambda x, y: -1.1 - .1 * (15 - y) - .012 * max(0, 12 - y) ** 1.5
e.tira(cadeia([(0, 15.4, labio(0, 15), .12), (1.3, 12, labio(0, 12), .14), (2.4, 8, labio(0, 8), .12)]), .3, **C)
e.une(orelha((2, -2.4, 3.6), (4, -5, 11), 2.1, (.55, .8, .15), .6, "longa", .5), .5, **C)
e.detalhe(e.do((0, 6, 0)), (5.4, 11, 5.4), .62)
e.detalhe(e.do((0, 15, -.4)), 2.4, .9)
e.detalhe(e.do((3, -3.8, 7.6)), (2.6, 2.6, 4), .85)
e.detalhe((10.6, 18, 1.4), (3.4, 5, 3), .72)
e.detalhe((10.6, -12.6, 1.4), (3.4, 5.4, 3), .72)


P, D, K, V = map(hexa, ("8f7a5e", "6a5742", "4a3b2e", "c3a688"))


def pele(x, y, z, n):
    r = ruido(x * 1.3, y * 1.3, z * 1.3)
    c = mistura(V, hexa("a88a6e"), suave(5, 12, z + r))
    lx, ly, lz = e.para(x, y, z)
    if y > 19:
        c = mistura(hexa("b8987a"), hexa("d8a896"), suave(9, 14, ly))
        if lz > 4.4 and ly < 0:
            c = mistura(D, hexa("a98672"), .8 * suave(0, .4, n.y))
        return c
    if z < 5.4:
        c = mistura(c, D, .7)
    return c


e.pele = pele


def pcasco(x, y, z, n):
    r = ruido(x * 1.1, y * 1.1, z * 1.1)
    c = mistura(D, P, suave(8, 19, z + 1.6 * r))
    return mistura(c, hexa("a8916f"), .55 * suave(20, 27, z + r))


barra = lambda y: np.interp(y, ys, Bz)
e.pele_casco = pcasco
e.marca(lambda x, y, z: min(20.7 - y, y + 30.8, z - barra(y) + .15, 99 if abs(x) + z > 13 or y < -26 else -1) if not (y < -25 and z < 9.6) else -9, pcasco)
e.marca(lambda x, y, z: min(20.7 - y, y + 30.4, z - barra(y) + .15, barra(y) + 1.5 - z, x - 7 if y > -24 and y < 17 else 9), "5a4836")
sobre = lambda x, y, z: z > barra(y) + 1.2 and x < 15
for a in CINTAS:
    e.cortes += [lambda x, y, z, c=c: y - c if sobre(x, y, z) and abs(y - c) < 9 else 99 for c in (a, a + .8)]
    e.marca(lambda x, y, z, a=a: 1 if a < y < a + .8 and sobre(x, y, z) else -1, "4d3b2a", False, "pronta")


def telhas(s):
    """Beira de cada cinta sobe e o vão da frente afunda: a cinta de trás passa por cima da seguinte."""
    for v in s.bm.verts:
        if sobre(abs(v.co.x), v.co.y, v.co.z):
            for a in CINTAS:
                k = .3 if abs(v.co.y - a) < .01 else -.22 if abs(v.co.y - a - .8) < .01 else 0
                if k:
                    v.co += Vector((v.normal.x, 0, v.normal.z)).normalized() * k


e.relevo = telhas
e.marca(lambda x, y, z: min(z - .95, 9.6 - y, y + 3.6, 4.6 - .3 * max(0, y - 3) - x, 5.6 - z), pcasco, True)
bordas = [2.6 + 2.9 * i for i in range(13)]
e.aneis(rabo, bordas, ["6a5742" if i % 2 else "93795a" for i in range(12)] + ["6a5742"], lambda x, y, z: 1 if y < -30.6 or (y < -28 and z < 10) else -1)
e.linha(lambda x, y, z: z - labio(x, y), .13, "4a3226", True, lambda x, y, z: min(y - 7.6, x * 9 + 1))
e.marca(lambda x, y, z: min(y - 15.4, 1), "b57f72", True)
e.fecha()

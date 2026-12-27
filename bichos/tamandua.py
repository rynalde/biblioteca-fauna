"""Tamanduá-bandeira: focinho em tubo, ombro alto, faixa preta com beira clara e a cauda em bandeira de pelo comprido."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "motor"))
from escultura import *

e = Escultura("tamandua", 24, (-156, 100), (0, 70), .6, 4300)
e.zoom = 26
e.une(lofte([(-48, 48, 34, 3), (-45, 53, 28, 7.6), (-39, 56.4, 25.6, 11), (-28, 57.6, 25.4, 13.6), (-14, 58.6, 25.6, 14.2), (0, 60.4, 26, 14), (13, 62.6, 27, 13.6), (24, 62.4, 30, 11.8), (33, 59, 34, 8.4), (38, 56, 38, 4)], gota=.06))
e.une(cadeia([(0, 22, 47, 14, .8), (0, 33, 48, 10.8, .8), (0, 43, 48, 8.4, .86), (0, 49, 47.4, 7.4, .92)]), 4)
e.une(ovo((8.6, -30, 38), (6.4, 10.4, 14.6), gx=-10), 4)
e.une(ovo((9, 20.6, 42), (5.6, 9.4, 15), gx=8), 4)
e.une(cadeia([(9.4, -29.6, 33, 8.4, .78), (10.2, -26, 23, 5.8, .86), (10.3, -31, 13.4, 4.1, .92), (10.3, -33.4, 6.6, 3.7), (10.3, -32, 3.4, 3.2), (10.3, -28, 2.6, 3)]), 3)
e.une(cadeia([(9.6, 21.6, 36, 8.2, .8), (10.4, 19.4, 25, 6.2, .9), (10.4, 21, 14, 5), (10.4, 22, 7, 4.2), (10.4, 23.4, 3.4, 3.3)]), 3)
e.pata(10.3, -21.4, 5, 3.8, 8, 1.2, 1.9, "1f1a17", abre=.1, meio=.86)
# Anda no nó dos dedos: garra grande dobrada para dentro.
e.une(cadeia([(8, 26, 3, 2.3), (8.2, 28.8, 2, 1.9)]), 1.2)
e.une(cadeia([(12.4, 26, 3, 2.3), (12.6, 28.6, 2, 1.9)]), 1.2)
for x, r, l in ((7.6, 1.05, 5), (10.3, 1.35, 6.4), (12.9, .95, 4)):
    e.garras.append((Vector((x, 28.2, 2.9)), Vector((x - .8, 31.4, 2.5)), Vector((x - 2.6, 28.4 + l * .55, .5)), r, "3a322d"))
e.tira(ovo((18.4, -14, 26), (4, 6, 7)), 4)
# Bandeira: massa de pelo em lâmina, mais alta que larga, com a beira de baixo em mechas.
ys = np.array([-152, -146, -134, -118, -100, -82, -66, -52, -42, -34])
topo = np.array([5, 11, 20, 30, 39.4, 47, 52.4, 55, 54, 50])
base = np.array([1.6, 1.4, 1.2, 1.4, 2.4, 5, 9.4, 17, 27, 34])
larg = np.array([.6, 2, 3.6, 5.2, 6.6, 7.6, 8.2, 8.4, 7.8, 6])


def bandeira(x, y, z):
    v = np.ravel(y).astype("f8")
    g = lambda a: a.reshape(np.shape(y)).astype("f4")
    t, b, l = g(curva(ys, topo, v)), g(curva(ys, base, v)), g(curva(ys, larg, v))
    # mechas inclinadas para trás: o serrilhado some no alto e cresce na barra
    f = ((y - .9 * z) / 11) % 1
    b = b + 9 * np.abs(f - .5) ** 1.1 * np.clip((-44 - y) / 14, 0, 1) * np.clip((y + 152) / 20, 0, 1)
    h = np.clip((z - b) / np.maximum(t - b, .5), 0, 1)
    w = l * np.sqrt(np.clip(1 - np.abs(2 * h ** .72 - 1) ** 2.4, .02, 1)) * (1 + .035 * np.sin((y - .9 * z) * tau / 11))
    return np.maximum(np.abs(x) - w, np.maximum((z - t) * .8, (b - z) * .7)) * .8


e.une(([-9, -152, 0], [9, -36, 58], lambda x, y, z: np.maximum(bandeira(x, y, z), np.maximum(-152 - y, y + 36))), 2.4)

e.cabeca((0, 51, 47), 29)
C = dict(cab=True)
e.une(lofte([(-8, 5.4, -5.4, 5), (-3, 7.2, -7, 6.8), (4, 6.8, -7, 6.6), (12, 5, -6, 5.4), (22, 3.6, -4.9, 4), (33, 2.6, -3.8, 3.1), (42, 2, -3, 2.45), (47, 1.4, -2.4, 2), (48.6, 0, -1.2, .7)], 2.1), 3, **C)
e.une(ovo((5, 7.4, 2.6), (1.7, 3.2, 1), gz=-6), .8, **C)
e.olho((5.55, 8.2, .8), 1.32, (1, .3, .06), "2c1b13", .66, .7)
e.tira(ovo((1.1, 48.6, .5), (.45, 1, .5), gz=-35), .3, **C)
labio = lambda x, y: -1.5 - .02 * (48 - y)
e.tira(cadeia([(0, 48.4, labio(0, 48), .24), (1.9, 45, labio(0, 45), .3), (2.5, 41, labio(0, 41), .2)]), .4, **C)
e.une(orelha((5.2, -4, 4.8), (9, -6, 9.4), 2.6, (.6, .8, .05), .9, "redonda", .4), .9, **C)
e.detalhe(e.do((0, 20, 0)), (7, 32, 7), .5)
e.detalhe(e.do((0, 45, -1)), 5, .85)
e.detalhe(e.do((7.4, -4, 7)), 4, .8)
e.detalhe((10.3, 25, 3), (5, 7, 5), .6)
e.detalhe((10.3, -26, 3), (5, 8, 5), .62)
e.detalhe((0, -110, 8), (8, 50, 14), .3)

P, D, B, K, L = map(hexa, ("6b6058", "453c37", "e6dcc6", "221c1a", "8b8076"))


def pele(x, y, z, n):
    r = ruido(x * .7, y * .5, z * .7)
    c = mistura(P, L, .5 * suave(50, 60, z + 2 * r) * suave(-44, -30, y))
    c = mistura(c, D, .8 * suave(36, 25, z + 1.5 * r))
    if y < -40:
        c = mistura(P, D, .85 * suave(.75, .15, (z - np.interp(y, ys, base)) / max(4, np.interp(y, ys, topo) - np.interp(y, ys, base)) + .16 * sin((y - .9 * z) * tau / 11)))
        c = mistura(c, L, .4 * suave(.8, 1, (z - np.interp(y, ys, base)) / max(4, np.interp(y, ys, topo) - np.interp(y, ys, base))))
    lx, ly, lz = e.para(x, y, z)
    if y > 38:
        c = mistura(P, L, .6 * suave(0, 5, lz) * suave(20, 4, ly))
        c = mistura(c, D, .6 * suave(24, 44, ly))
        if lz > 6 and lx > 4:
            c = mistura(D, L, .5 * suave(0, .4, n.y))
    return c


e.pele = pele
# Braço claro, com pulseira preta e o nó dos dedos preto.
e.marca(lambda x, y, z: min(y - 11 - .1 * z, 36 - z + .5 * (x - 8), x - 2.4, 36 - y), B)
# Cunha preta da garganta ao lombo e, em volta, a beira clara.
cima = lambda y: 62 - .43 * (y + 16) + .6 * sin(y * .9)
baixo = lambda y: 57 - 1.02 * (y + 13) + .6 * sin(y * .8)
e.marca(lambda x, y, z: min(cima(y) + 2.6 - z, z - baixo(y) + 3.4, 41 - y, y + 21, z - 20), B)
e.marca(lambda x, y, z: min(cima(y) - z, z - baixo(y), 42 - y, y + 13, z - 20), K)
e.marca(lambda x, y, z: min(2 - abs(z - 11.4), y - 8), K, False, lambda x, y, z: z - 11.4 if y > 8 else 99)
e.marca(lambda x, y, z: min(5.4 - z, y - 8), K)
e.marca(lambda x, y, z: y - 46.2, "17120f", True)
e.linha(lambda x, y, z: z - labio(x, y), .22, "1d1613", True, lambda x, y, z: min(y - 40, x * 9 + 1.4))
e.fecha()

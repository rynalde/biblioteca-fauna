"""Peças das aves: pena solta, asa fechada em camadas, leque da cauda e pé de dedos finos."""
from escultura import *


def pena(e, base, ponta, larg, fora, cor, ponta_cor=None, corte=.7, espelha=True, bojo=.1, reta=.62):
    """Pena com nervura: nasce em `base`, acaba em `ponta`, com a face de cima virada para `fora`. Da fração `corte` em diante usa `ponta_cor`."""
    b, p = Vector(base), Vector(ponta)
    d = p - b
    n = Vector(fora)
    n = (n - d.normalized() * n.dot(d.normalized())).normalized()
    s = d.cross(n).normalized()
    v, ts = [], (0, .38, corte, .93)
    for t, w in zip(ts, (.55, .92, 1, reta)):
        c = b + d * t - n * bojo * larg * 1.6 * t * t
        v += [c + s * larg * w, c + n * larg * bojo * 1.5, c - s * larg * w]
    v.append(p - n * bojo * larg * 1.6)
    f, c = [], []
    for i in range(3):
        k = cor if i < 2 or not ponta_cor else ponta_cor
        a = i * 3
        f += [(a, a + 1, a + 4, a + 3), (a + 1, a + 2, a + 5, a + 4), (a + 3, a + 5, a + 2, a)]
        c += [k, k, k]
    k = ponta_cor or cor
    f += [(9, 10, 12), (10, 11, 12), (12, 11, 9), (0, 2, 1)]
    c += [k, k, k, cor]
    e.pecas.append((v, f, c, espelha))


def asa_fechada(e, ombro, ponta, x, filas):
    """Camadas de fora para dentro, deitadas na pele. Cada fila: (n, (u0, v0), (u1, v1), comprimento, largura, cai, salto, cor, cor da ponta[, corte]).
    u corre do ombro à ponta (0 a 1), v é a distância para baixo do eixo; `x(u)` é a distância ao meio onde não há mais corpo; `salto` levanta a fila."""
    o, p = Vector((0, *ombro)), Vector((0, *ponta))
    ax = p - o
    L, ax = ax.length, (p - o).normalized()
    baixo = Vector((0, ax.z, -ax.y))
    if baixo.z > 0:
        baixo = -baixo

    def monta(s):
        def ponto(u, v, h):
            q = o + ax * L * u + baixo * v
            a, n, _, _ = s.fino.ray_cast(Vector((60, q.y, q.z)), Vector((-1, 0, 0)))
            if a is None or a.x < x(u):
                return Vector((x(u) + h, q.y, q.z)), Vector((1, 0, .1))
            return a + Vector((h, 0, 0)), n
        for fila in filas:
            n, (u0, v0), (u1, v1), comp, larg, cai, salto, cor, pc = fila[:9]
            for i in range(n):
                t = i / max(1, n - 1)
                u, v = u0 + (u1 - u0) * t, v0 + (v1 - v0) * t
                c = comp(t) if callable(comp) else comp
                h = salto + .12 * (i % 2)
                a, na = ponto(u, v, h - .5)
                m, nm = ponto(u + .5 * c / L, v + cai * c * .5, h)
                b, _ = ponto(u + c / L, v + cai * c, h)
                # a pena não entra no corpo: o meio puxa as duas pontas para fora
                f = max(0, m.x - (a.x + b.x) / 2)
                a.x += f * .7
                b.x += f * .7
                pena(s, a, b, larg, (na + nm).normalized(), cor(t) if callable(cor) else cor, pc(t) if callable(pc) else pc, *(fila[9:10]))
    e.depois = monta


def pe(e, x, y, dedos, r, unha, cor="26211d"):
    """dedos: lista de (abertura x, comprimento em y)."""
    for dx, dy in dedos:
        s = 1 if dy > 0 else -1
        e.une(cadeia([(x + dx * .06, y + s * r * .3, r * 1.5, r * 1.05), (x + dx * .5, y + dy * .52, r * 1.15, r * .95), (x + dx, y + dy, r * .85, r * .72)], n=2), r * .5)
        d = Vector((dx, dy, 0)).normalized()
        a = Vector((x + dx, y + dy, r * .95))
        e.garras.append((a - d * r * .4, a + d * unha * .55 + Vector((0, 0, unha * .12)), a + d * unha - Vector((0, 0, a.z - .05)), r * .6, cor))
    e.detalhe((x, y + 1, r), (max(abs(d[0]) for d in dedos) + 3 * r, max(abs(d[1]) for d in dedos) + 3 * r, 4 * r), .6)

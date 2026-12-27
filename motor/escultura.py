"""Motor dos bichos: volume contínuo, malha leve presa à pele densa e mancha recortada na malha.

Cada bicho é um arquivo de bichos/. Contas em centímetros, olhando para +Y, chão em z = 0. Só a metade x >= 0 é esculpida.
blender -b --factory-startup -P bichos/<bicho>.py
Sai em saida/<bicho>/ (ou na pasta da variável SAIDA) o .blend, o .glb e as fotos. O .blend e o .glb ficam em metros.
"""
import bpy, bmesh, os, sys
import numpy as np
import openvdb as vdb
from math import *
from pathlib import Path
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

RAIZ = Path(__file__).resolve().parents[1]
PASTA = Path(os.getenv("SAIDA", RAIZ / "saida"))


def hexa(h):
    return Vector(tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)))


def suave(a, b, x):
    t = min(1, max(0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def mistura(a, b, t):
    return a.lerp(b, min(1, max(0, t)))


def ruido(x, y, z):
    return sin(x * .9 + 1.7 * sin(y * .31)) * sin(z * .7 + 1.3 * sin(x * .4)) * .5 + .5 * sin(y * .53 + z * .37)


def curva(xs, ys, x):
    """Curva que passa pelos pontos sem passar do ponto (Fritsch-Carlson)."""
    xs, ys = np.asarray(xs, "f8"), np.asarray(ys, "f8")
    h, d = np.diff(xs), np.diff(ys) / np.diff(xs)
    m = np.empty_like(xs)
    m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(xs) - 1):
        m[i] = 0 if d[i - 1] * d[i] <= 0 else 2 * d[i - 1] * d[i] / (d[i - 1] + d[i])
    x = np.clip(x, xs[0], xs[-1])
    i = np.clip(np.searchsorted(xs, x) - 1, 0, len(h) - 1)
    t = (x - xs[i]) / h[i]
    return ((1 + 2 * t) * (1 - t) ** 2 * ys[i] + t * (1 - t) ** 2 * h[i] * m[i] + t * t * (3 - 2 * t) * ys[i + 1] + t * t * (t - 1) * h[i] * m[i + 1])


def _une(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


# ------------------------------------------------------------------ formas: (canto baixo, canto alto, distância)
def ovo(c, r, gz=0, gx=0, gy=0):
    R = max(r)
    M = (Matrix.Rotation(radians(gz), 3, "Z") @ Matrix.Rotation(radians(gy), 3, "Y") @ Matrix.Rotation(radians(gx), 3, "X")).transposed()

    def f(x, y, z):
        q = (x - c[0], y - c[1], z - c[2])
        if gz or gx or gy:
            q = [M[i][0] * q[0] + M[i][1] * q[1] + M[i][2] * q[2] for i in range(3)]
        k0 = np.sqrt((q[0] / r[0]) ** 2 + (q[1] / r[1]) ** 2 + (q[2] / r[2]) ** 2)
        k1 = np.sqrt((q[0] / r[0] ** 2) ** 2 + (q[1] / r[1] ** 2) ** 2 + (q[2] / r[2] ** 2) ** 2) + 1e-6
        return k0 * (k0 - 1) / k1
    return [a - R for a in c], [a + R for a in c], f


def cadeia(pts, achata=1, n=4):
    """Membro: pontos (x, y, z, raio[, achatamento em x]) ligados por curva."""
    P = np.array([list(p) + [achata] * (5 - len(p)) for p in pts], "f8")
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P[:, :3], axis=0), axis=1) + 1e-6)])
    t = np.concatenate([np.linspace(s[i], s[i + 1], n, endpoint=False) for i in range(len(s) - 1)] + [[s[-1]]])
    Q = np.stack([curva(s, P[:, j], t) for j in range(5)], 1).astype("f4")

    def f(x, y, z):
        m = None
        for a, b in zip(Q, Q[1:]):
            d = b[:3] - a[:3]
            q = (x - a[0], y - a[1], z - a[2])
            h = np.clip((q[0] * d[0] + q[1] * d[1] + q[2] * d[2]) / max(d @ d, 1e-9), 0, 1)
            v = np.sqrt(((q[0] - d[0] * h) / (a[4] + (b[4] - a[4]) * h)) ** 2 + (q[1] - d[1] * h) ** 2 + (q[2] - d[2] * h) ** 2) - (a[3] + (b[3] - a[3]) * h)
            m = v if m is None else np.minimum(m, v)
        return m
    r = Q[:, 3] * np.maximum(1, Q[:, 4])
    return (Q[:, :3] - r[:, None]).min(0), (Q[:, :3] + r[:, None]).max(0), f


def lofte(sec, quina=2.0, gota=0):
    """Corpo ao longo de Y: seções (y, topo, fundo, meia largura). `quina` acima de 2 deixa a seção quadrada; `gota` positivo engorda embaixo."""
    S = np.array(sec, "f8")
    ys = S[:, 0]

    def f(x, y, z):
        w = np.ravel(y).astype("f8")
        t, b, l = (curva(ys, S[:, j], w) for j in (1, 2, 3))
        c, rz, rx = (t + b) / 2, np.maximum((t - b) / 2, .05), np.maximum(l, .05)
        g = lambda a: a.reshape(np.shape(y)).astype("f4")
        inc = np.minimum(1.6, np.maximum(np.abs(np.gradient(rz + np.abs(0), w)) + np.abs(np.gradient(c, w)), np.abs(np.gradient(rx, w)))) if len(w) > 2 else 0 * w
        c, rz, rx, inc = g(c), g(rz), g(rx), g(inc)
        v = (z - c) / rz
        rx = rx * (1 - gota * np.clip(v, -1, 1))
        u = np.abs(x) / rx
        k0 = (u ** quina + np.abs(v) ** quina) ** (1 / quina) + 1e-6
        d = (k0 - 1) * np.sqrt((x * x + (z - c) ** 2 + 1e-6)) / k0 / np.sqrt(1 + inc ** 2)
        d = np.where(k0 < .3, -np.minimum(rx, rz) * (1 - k0), d)
        fora = np.maximum(0, np.maximum(ys[0] - y, y - ys[-1]))
        return np.where(fora > 0, np.sqrt(np.maximum(d, 0) ** 2 + fora ** 2), d)
    return [-S[:, 3].max() * 1.3, ys[0], S[:, 2].min()], [S[:, 3].max() * 1.3, ys[-1], S[:, 1].max()], f


def orelha(base, ponta, larg, frente, esp, forma="folha", concha=.35):
    """Concha fina: `frente` é para onde o ouvido abre, `concha` o quanto a beira vem para a frente."""
    b, p = Vector(base), Vector(ponta)
    alto = (p - b).length
    u = (p - b).normalized()
    w = Vector(frente)
    w = (w - u * w.dot(u)).normalized()
    s = u.cross(w)
    T = np.linspace(0, 1, 21)
    perfil = {"folha": [(0, .62), (.25, .95), (.45, 1), (.7, .74), (.9, .32), (1, .06)],
              "redonda": [(0, .6), (.25, .92), (.5, 1), (.75, .86), (.92, .5), (1, .1)],
              "longa": [(0, .5), (.2, .72), (.45, .98), (.65, 1), (.85, .66), (1, .1)]}[forma]
    W = curva([a for a, _ in perfil], [c for _, c in perfil], T) * larg

    def f(x, y, z):
        q = (x - b.x, y - b.y, z - b.z)
        h, a, c = (q[0] * d.x + q[1] * d.y + q[2] * d.z for d in (u, s, w))
        l = np.interp(h / alto, T, W).astype("f4")
        fundo = concha * larg * (np.minimum(np.abs(a) / larg, 1.4)) ** 2 - .1 * larg * np.sin(np.clip(h / alto, 0, 1) * pi)
        g = esp * (1.25 - .55 * np.clip(h / alto, 0, 1))
        return _une(np.abs(c - fundo) - g / 2, -np.maximum(np.abs(a) - l, h - alto), .001) * 0 + np.maximum(np.maximum((np.abs(c - fundo) - g / 2) * .85, (np.abs(a) - l) * .8), np.maximum(h - alto, -h - .25 * larg))
    R = larg + esp + concha * larg
    return [min(b[i], p[i]) - R for i in range(3)], [max(b[i], p[i]) + R for i in range(3)], f


class Escultura:
    def __init__(s, nome, lx, y, z, passo, alvo=3400):
        s.nome, s.passo, s.alvo = nome, passo, alvo
        nx, ny, nz = int(lx / passo) + 1, int((y[1] - y[0]) / passo) + 1, int((z[1] + 1.5 * passo * 4) / passo) + 5
        s.org = np.array([0, y[0], z[0] - 4 * passo])
        s.x, s.y, s.z = (s.org[i] + passo * np.arange(n, dtype="f4") for i, n in enumerate((nx, ny, nz)))
        s.v = np.full((nx, ny, nz), 9 * passo, "f4")
        s.relevo = s.depois = None
        s.finos, s.marcas, s.garras, s.olhos, s.pecas, s.cortes = [], [], [], [], [], []
        s.pele = lambda x, y, z, n: hexa("888888")

    # ---- quadro próprio da cabeça: origem, queda do focinho em graus, tamanho
    def cabeca(s, origem, queda=0, tam=1):
        s.OC, s.QC, s.TC = Vector(origem), radians(-queda), tam

    def para(s, x, y, z):
        a, y, z = s.QC, y - s.OC.y, z - s.OC.z
        return x / s.TC, (cos(a) * y + sin(a) * z) / s.TC, (-sin(a) * y + cos(a) * z) / s.TC

    def do(s, p):
        a, x, y, z = s.QC, *(c * s.TC for c in p)
        return Vector((x, s.OC.y + cos(a) * y - sin(a) * z, s.OC.z + sin(a) * y + cos(a) * z))

    def _op(s, forma, k, op, cab):
        lo, hi, f = forma
        if cab:
            q = [s.do((x, y, z)) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
            lo, hi = [min(a[i] for a in q) for i in range(3)], [max(a[i] for a in q) for i in range(3)]
        m = 1.2 * k + 2 * s.passo
        c = [slice(max(0, int((lo[i] - m - s.org[i]) / s.passo)), max(0, int((hi[i] + m - s.org[i]) / s.passo) + 2)) for i in range(3)]
        if any(a.stop <= a.start for a in c):
            return
        p = s.x[c[0]][:, None, None], s.y[c[1]][None, :, None], s.z[c[2]][None, None, :]
        if cab:
            p = s.para(*p)
        d = f(*p) * (s.TC if cab else 1)
        s.v[tuple(c)] = _une(s.v[tuple(c)], d, k) if op == "une" else -_une(-s.v[tuple(c)], d, k)

    def une(s, forma, k=1, cab=False):
        s._op(forma, k, "une", cab)

    def tira(s, forma, k=1, cab=False):
        s._op(forma, k, "tira", cab)

    def detalhe(s, centro, raio, w):
        s.finos.append((Vector(centro), raio if hasattr(raio, "__len__") else (raio,) * 3, w))

    def olho(s, c, r, olhar, iris, pupila=.5, aberto=.72, inclina=0, palpebra=1.24, borda="1b1411", fenda=False):
        """Globo próprio com pálpebra esculpida em volta. Posição e olhar no quadro da cabeça."""
        w = Vector(olhar).normalized()
        gz, gx = -degrees(atan2(w.x, w.y)), degrees(asin(w.z))
        s.une(ovo(c, (r * palpebra,) * 3), r * .8, True)
        s.tira(ovo(Vector(c) + w * r * 1.05, (r * 1.02, r * 1.0, r * aberto), gz, gx, inclina), r * .22, True)
        s.olhos.append((Vector(c), r, w, iris, pupila, borda, fenda))
        s.detalhe(s.do(c), r * s.TC * 2.6, .97)

    def pata(s, x, y, n, larg, comp, r, garra=0, cor="241c18", abre=.12, alto=None, grossa=.3, meio=.82, curva_g=.35):
        """Dedos em leque com a ponta em y; garra = comprimento. x é o centro."""
        h = alto or r * 1.5
        for i in range(n):
            u = (i / (n - 1) * 2 - 1) if n > 1 else 0
            px, py = x + u * larg * (1 - .0) + 0, y - abs(u) ** 1.6 * comp * (1 - meio) * 1.6
            bx = x + u * larg * (1 - abre * 2)
            s.une(cadeia([(bx, py - comp, h * 1.15, r * 1.05), (bx * .4 + px * .6, py - comp * .42, h, r * 1.02), (px, py - r * .5, r * .82, r * .8)], n=3), r * .45)
            if garra:
                d = Vector((u * abre * 1.4, 1, 0)).normalized()
                a = Vector((px, py - r * .15, r * 1.0))
                b = a + d * garra + Vector((0, 0, -min(a.z - .05, garra * curva_g + r * .35)))
                s.garras.append((a - d * r * .3, a.lerp(b, .55) + Vector((0, 0, garra * .14)), b, r * grossa * 1.6, cor))

    def marca(s, f, cor, cab=False, centro=None):
        """f(x, y, z) > 0 pinta de `cor` (hexa ou função do ponto), com a beira cortada na malha. x já vem positivo.
        `centro`: linha do meio de uma mancha fina, cortada antes para a malha não pular por cima dela."""
        s.marcas.append((f, cor, cab, centro))

    def aneis(s, eixo, bordas, tintas, onde):
        """Faixas atravessadas num membro: `bordas` são comprimentos ao longo do eixo, `tintas` a cor de cada trecho (None deixa a pele)."""
        P = np.array([p[:3] for p in eixo], "f8")
        c = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        t = np.linspace(0, c[-1], 160)
        Q = np.stack([curva(c, P[:, j], t) for j in range(3)], 1)

        def s_(x, y, z):
            d = np.sqrt(((Q - (0, y, z)) ** 2).sum(1))
            i = int(d.argmin())
            a, b = Q[max(0, i - 3)], Q[min(159, i + 3)]
            u = (b - a) / np.linalg.norm(b - a)
            return t[i] + float((np.array((0, y, z)) - Q[i]) @ u)
        for b in bordas:
            s.cortes.append(lambda x, y, z, b=b: s_(x, y, z) - b if onde(x, y, z) > 0 and abs(s_(x, y, z) - b) < 12 else 99)
        for a, b, k in zip(bordas, list(bordas[1:]) + [1e9], tintas):
            if k:
                s.marca(lambda x, y, z, a=a, b=b: 1 if onde(x, y, z) > 0 and a < s_(x, y, z) < b else -1, k, False, "pronta")

    def linha(s, f, larg, cor, cab=False, onde=lambda x, y, z: 1):
        s.marca(lambda x, y, z: larg * min(1, onde(x, y, z) / (5 * larg)) - abs(f(x, y, z)), cor, cab, lambda x, y, z: f(x, y, z) if onde(x, y, z) > -larg * 8 else 99)

    # ---------------------------------------------------------------- malha
    def malha(s, alisa=2):
        s.v = np.maximum(s.v, (.06 - s.z)[None, None, :])
        v = np.concatenate([s.v[:0:-1], s.v])
        org = np.array([-s.x[-1], s.org[1], s.org[2]])
        fundo = float(v.max())
        g = vdb.FloatGrid(fundo)
        v[0] = v[-1] = fundo
        g.copyFromArray(v.astype("f4"))
        g.transform = vdb.createLinearTransform(s.passo)
        p, q = g.convertToQuads(isovalue=0)
        p = p + org
        me = bpy.data.meshes.new("Denso")
        me.from_pydata(p.tolist(), [], [list(reversed(f)) for f in q.tolist()])
        ob = bpy.data.objects.new("Denso", me)
        bpy.context.collection.objects.link(ob)
        bm = bmesh.new()
        bm.from_mesh(me)
        vistos, maior, ilhas = set(), [], 0
        for ini in bm.verts:
            if ini in vistos:
                continue
            pilha, ilha = [ini], []
            vistos.add(ini)
            while pilha:
                a = pilha.pop()
                ilha.append(a)
                for e in a.link_edges:
                    b = e.other_vert(a)
                    if b not in vistos:
                        vistos.add(b)
                        pilha.append(b)
            ilhas += 1
            if len(ilha) > len(maior):
                maior = ilha
        m = set(maior)
        bmesh.ops.delete(bm, geom=[a for a in bm.verts if a not in m], context="VERTS")
        for _ in range(alisa):
            bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        for a in bm.verts:
            a.co.z = max(a.co.z, 0)
        if max(bm.verts, key=lambda a: a.co.z).normal.z < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        bm.normal_update()
        bm.to_mesh(me)
        me.update()
        s.fino = BVHTree.FromBMesh(bm)
        s.nfino = [a.normal.copy() for a in bm.verts]
        s.cfino = [a.co.copy() for a in bm.verts]
        s.polif = [[a.index for a in f.verts] for f in bm.faces]
        # Reduz só a metade direita e espelha: simetria exata.
        co = np.array([a.co[:] for a in bm.verts])
        w = np.full(len(co), .1)
        for c, r, k in s.finos:
            d = np.sqrt((((np.abs(co[:, 0]) - abs(c.x)) / r[0]) ** 2) + ((co[:, 1] - c.y) / r[1]) ** 2 + ((co[:, 2] - c.z) / r[2]) ** 2)
            w = np.maximum(w, k * np.clip(2.2 - 1.6 * d, 0, 1))
        gr = ob.vertex_groups.new(name="d")
        for i, k in enumerate(w):
            gr.add([i], float(min(1, k)), "REPLACE")
        densa = len(bm.faces)
        bm.free()
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces), plane_co=(0, 0, 0), plane_no=(-1, 0, 0), clear_outer=True, dist=.02)
        meia = bpy.data.meshes.new("Meia")
        bm.to_mesh(meia)
        bm.free()
        ob.data = meia
        mod = ob.modifiers.new("leve", "DECIMATE")
        mod.ratio = s.alvo / (2 * densa)
        mod.vertex_group, mod.vertex_group_factor, mod.invert_vertex_group = "d", 1, True
        for _ in range(7):
            bpy.context.view_layer.update()
            leve = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            n = 2 * sum(len(p.vertices) - 2 for p in leve.polygons)
            if abs(n - s.alvo) < s.alvo * .04:
                break
            mod.ratio *= s.alvo / n
        bm = bmesh.new()
        bm.from_mesh(leve)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        for a in bm.verts:
            if a.is_boundary:
                a.co.x = 0
        bmesh.ops.mirror(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces), axis="X", merge_dist=.0001)
        bmesh.ops.dissolve_degenerate(bm, dist=.02, edges=bm.edges)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        for a in bm.verts:
            x = a.co.x
            a.co = s.fino.find_nearest(a.co)[0]
            if x == 0:
                a.co.x = 0
        s.limpa(bm)
        print(f"{s.nome}: densa {densa}, cascas {ilhas}, leve {len(bm.faces)}, abertas {sum(not e.is_manifold for e in bm.edges)}")
        bm.normal_update()
        if max(bm.verts, key=lambda a: a.co.z).normal.z < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        s.bm = bm

    def limpa(s, bm):
        ruins = [f for e in bm.edges if len(e.link_faces) > 2 for f in e.link_faces]
        if ruins:
            bmesh.ops.delete(bm, geom=list(set(ruins)), context="FACES_ONLY")
        for e in [e for e in bm.edges if not e.link_faces]:
            bm.edges.remove(e)
        for a in [a for a in bm.verts if not a.link_faces]:
            bm.verts.remove(a)
        ab = [e for e in bm.edges if e.is_boundary]
        if ab:
            bmesh.ops.holes_fill(bm, edges=ab, sides=0)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])

    def corta(s, f, puxa=True):
        """Passa a linha f = 0 pela malha: vértice perto vai para a linha, aresta que cruza é dividida."""
        bm = s.bm
        val = {a: f(a.co) for a in bm.verts}

        def raiz(a, b):
            lo, hi, sa = 0, 1, val[a] > 0
            for _ in range(12):
                m = (lo + hi) / 2
                if (f(a.co.lerp(b.co, m)) > 0) == sa:
                    lo = m
                else:
                    hi = m
            return (lo + hi) / 2
        cruza = [(e, raiz(*e.verts)) for e in bm.edges if (val[e.verts[0]] > 0) != (val[e.verts[1]] > 0) and max(abs(val[a]) for a in e.verts) < 90]
        novo, usado = {}, set()
        for e, t in sorted(cruza, key=lambda c: min(c[1], 1 - c[1])):
            a, b = e.verts
            if t > .5:
                a, b, t = b, a, 1 - t
            if not puxa or t > .22 or a in novo or b in novo:
                continue
            p = a.co.lerp(b.co, t)
            if a.co.x == 0:
                if b.co.x != 0:
                    continue
            novo[a] = p
        for a, p in novo.items():
            x = a.co.x
            # Não deixa a mudança virar um triângulo do avesso.
            antes, velho = [g.normal.copy() for g in a.link_faces], a.co.copy()
            a.co = s.fino.find_nearest(p)[0]
            if x == 0:
                a.co.x = 0
            for g in a.link_faces:
                g.normal_update()
            if any(g.normal.dot(n) < .4 or g.calc_area() < 1e-4 for g, n in zip(a.link_faces, antes)):
                a.co = velho
                for g in a.link_faces:
                    g.normal_update()
            else:
                val[a] = 0
        for e in list(bm.edges):
            a, b = e.verts
            if val[a] * val[b] >= 0 or max(abs(val[a]), abs(val[b])) > 90:
                continue
            t = raiz(a, b)
            _, n = bmesh.utils.edge_split(e, a, t)
            x = n.co.x
            if puxa is not None:
                n.co = s.fino.find_nearest(n.co)[0]
            if abs(x) < 1e-6:
                n.co.x = 0
            val[n] = 0
        for g in list(bm.faces):
            if len(g.verts) < 4:
                continue
            z = [a for a in g.verts if val[a] == 0]
            if len(z) == 2 and not any(z[1] in e.verts for e in z[0].link_edges if g in e.link_faces):
                bmesh.utils.face_split(g, z[0], z[1])
            elif len(z) == 3:
                bmesh.ops.connect_verts(bm, verts=z, faces_exclude=[])
        bmesh.ops.triangulate(bm, faces=[g for g in bm.faces if len(g.verts) > 3])
        bm.normal_update()

    def pinta(s):
        bm = s.bm
        cor = bm.faces.layers.int.new("cor")
        # Linhas repetidas (anel, cinta) são cortadas uma a uma antes: cada aresta cruza uma linha por vez.
        for f in s.cortes:
            s.corta(lambda p: f(abs(p.x), p.y, p.z), None)
        if s.relevo:
            s.relevo(s)
        for i, (f, _, cab, centro) in enumerate(s.marcas):
            def no(g):
                return (lambda p: g(*s.para(abs(p.x), p.y, p.z))) if cab else (lambda p: g(abs(p.x), p.y, p.z))
            if centro == "pronta":
                pass
            else:
                if centro:
                    s.corta(no(centro))
                s.corta(no(f), not centro)
            h = no(f)
            for g in bm.faces:
                if h(g.calc_center_median()) > 0:
                    g[cor] = i + 1
        bmesh.ops.dissolve_degenerate(bm, dist=.015, edges=bm.edges)
        for _ in range(3):
            s.limpa(bm)
        # Fresta que sobra do corte: costura os vértices quase juntos da beira.
        ab = [e for e in bm.edges if e.is_boundary]
        if ab:
            bmesh.ops.remove_doubles(bm, verts=list({a for e in ab for a in e.verts}), dist=.06)
            s.limpa(bm)

    # ------------------------------------------------------------ fecho
    def _bola(s, bm, c, r, w, faixas, seg=12):
        a = w.cross(Vector((0, 0, 1))).normalized()
        b = a.cross(w)
        polo, ant, fs = bm.verts.new(c + w * r), None, []
        for ang, tinta in faixas:
            t = radians(ang)
            an = [bm.verts.new(c + w * r * cos(t) + (a * cos(tau * i / seg) + b * sin(tau * i / seg)) * r * sin(t)) for i in range(seg)]
            for i in range(seg):
                fs.append((bm.faces.new((polo, an[i - 1], an[i]) if ant is None else (ant[i - 1], an[i - 1], an[i], ant[i])), tinta))
            ant = an
        return fs

    def fecha(s, fotos=True):
        s.malha()
        if s.depois:
            s.depois(s)
        s.pinta()
        bm = s.bm
        cl = bm.faces.layers.int["cor"]
        me = bpy.data.meshes.new(s.nome)
        bm.verts.index_update()
        pele = len(bm.faces)
        tintas = [f[cl] for f in bm.faces]
        abertas = sum(not e.is_manifold for e in bm.edges)
        soltas = {}
        for c, r, w, iris, pup, borda, fenda in s.olhos:
            for l in (1, -1):
                m = lambda p: Vector((p.x * l, p.y, p.z))
                C, W = m(s.do(c)), m((s.do(w) - s.do((0, 0, 0))).normalized())
                R = r * s.TC
                fs = s._bola(bm, C, R, W, [(52 * pup, "0b0808"), (52, iris), (64, "1a1310"), (100, borda)])
                lado = W.cross(Vector((0, 0, 1))).normalized()
                g = (W + Vector((0, 0, 1)) * .36 + lado * .26).normalized()
                fs += s._bola(bm, C + g * R * .86, R * .2, g, [(80, "ffffff")], 5)
                for f, t in fs:
                    soltas[f] = t
        for a, m_, b, r, c in s.garras:
            for l in (1, -1):
                A, M, B = (Vector((p.x * l, p.y, p.z)) for p in (a, m_, b))
                w = (M - A).normalized()
                u = w.cross(Vector((0, 0, 1))).normalized()
                v = u.cross(w)
                an = [[bm.verts.new(o + (u * cos(tau * i / 6) * .75 + v * sin(tau * i / 6)) * k) for i in range(6)] for o, k in ((A, r), (M, r * .72))]
                p = bm.verts.new(B)
                for i in range(6):
                    soltas[bm.faces.new((an[0][i - 1], an[0][i], an[1][i], an[1][i - 1]))] = c
                    soltas[bm.faces.new((an[1][i - 1], an[1][i], p))] = c
        for vs, fs, cs, espelha in s.pecas:
            for l in ((1, -1) if espelha else (1,)):
                q = [bm.verts.new((v[0] * l, v[1], v[2])) for v in vs]
                for f, c in zip(fs, cs):
                    soltas[bm.faces.new([q[i] for i in f])] = c
        bmesh.ops.recalc_face_normals(bm, faces=list(soltas))
        bm.faces.index_update()
        solta = {f.index: c for f, c in soltas.items()}
        tintas = [f[cl] for f in bm.faces]
        bm.to_mesh(me)
        bm.free()
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o)
        ob = bpy.data.objects.new(s.nome, me)
        bpy.context.scene.collection.objects.link(ob)
        at = me.color_attributes.new("Cor", "BYTE_COLOR", "CORNER")
        nv = [None] * len(me.vertices)
        for a in me.vertices:
            p, _, i, d = s.fino.find_nearest(a.co)
            if d is not None and d < s.passo * .8:
                n = Vector()
                for k in s.polif[i]:
                    n += s.nfino[k] / (.05 + (s.cfino[k] - p).length)
                nv[a.index] = n.normalized()
        soltos = {i for f in me.polygons if f.index in solta for i in f.vertices}
        normal = [a.normal.copy() for a in me.vertices]
        for i, n in enumerate(normal):
            if nv[i] is None or i in soltos:
                nv[i] = n
        for f in me.polygons:
            f.use_smooth = True
            t = solta.get(f.index)
            for i in f.loop_indices:
                a = me.vertices[f.vertices[i - f.loop_start]]
                p = a.co
                if t is None:
                    m = tintas[f.index]
                    c = s.marcas[m - 1][1] if m else s.pele
                    if callable(c):
                        c = c(abs(p.x), p.y, p.z, nv[a.index])
                else:
                    c = t(p) if callable(t) else t
                at.data[i].color_srgb = (*(hexa(c) if isinstance(c, str) else c), 1)
        me.normals_split_custom_set_from_vertices(nv)
        me.color_attributes.active_color = at
        lo, hi = ([f(a.co[i] for a in me.vertices) for i in range(3)] for f in (min, max))
        for a in me.vertices:
            a.co *= .01
        mat = bpy.data.materials.new("Pele")
        mat.use_nodes = True
        nt = mat.node_tree
        n = nt.nodes.new("ShaderNodeVertexColor")
        n.layer_name = "Cor"
        nt.nodes["Principled BSDF"].inputs["Roughness"].default_value = .82
        nt.links.new(n.outputs[0], nt.nodes["Principled BSDF"].inputs[0])
        me.materials.append(mat)
        me.calc_loop_triangles()
        print(f"FINAL {s.nome}: {len(me.loop_triangles)} triângulos (pele {pele}), abertas {abertas}, tamanho {[round((b - a) / 100, 2) for a, b in zip(lo, hi)]} m, chão {lo[2]:.2f}")
        d = PASTA / s.nome
        d.mkdir(parents=True, exist_ok=True)
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=str(d / f"{s.nome}.blend"), compress=True)
        grava_glb(d / f"{s.nome}.glb")
        if fotos:
            fotografa(d, lo, hi, s.do((0, 0, 0)) if hasattr(s, "OC") else None, getattr(s, "zoom", None))


def grava_glb(arq):
    """Só malha, normais e cor de vértice "Cor". Chamar antes de fotografa, que põe chão, luz e câmera na cena."""
    bpy.ops.export_scene.gltf(filepath=str(arq), export_format="GLB", export_yup=True, export_vertex_color="NAME", export_vertex_color_name="Cor",
                              export_all_vertex_colors=False, export_animations=False, export_texcoords=False)


def fotografa(d, lo, hi, cab, zoom):
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    s.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("m")
    s.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (.78, .84, .9, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = .75
    for e, r in ((2.7, (48, 0, 146)), (1.1, (60, 0, 330))):
        l = bpy.data.objects.new("l", bpy.data.lights.new("l", "SUN"))
        l.data.energy, l.data.angle = e, .1
        l.rotation_euler = [radians(a) for a in r]
        s.collection.objects.link(l)
    ch = bpy.data.meshes.new("chao")
    ch.from_pydata([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [], [(0, 1, 2, 3)])
    mt = bpy.data.materials.new("chao")
    mt.use_nodes = True
    mt.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (.42, .44, .42, 1)
    mt.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1
    ch.materials.append(mt)
    s.collection.objects.link(bpy.data.objects.new("chao", ch))
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
    s.collection.objects.link(cam)
    s.camera = cam
    cam.data.clip_start = .005
    C = Vector([(a + b) / 200 for a, b in zip(lo, hi)])
    R = sqrt(sum((b - a) ** 2 for a, b in zip(lo, hi))) / 200

    longe = max(R * 3.7, (hi[2] - lo[2]) / 100 * 3.25)

    def foto(nome, alvo, ang, alt, dist, tam=(900, 640), lente=70):
        a, h = radians(ang), radians(alt)
        p = Vector(alvo) + Vector((sin(a) * cos(h), cos(a) * cos(h), sin(h))) * dist
        cam.location, cam.data.lens = p, lente
        cam.rotation_euler = (Vector(alvo) - p).to_track_quat("-Z", "Y").to_euler()
        s.render.resolution_x, s.render.resolution_y = tam
        s.render.filepath = str(d / f"{nome}.png")
        bpy.ops.render.render(write_still=True)
    foto("tresq", C, 38, 10, longe)
    foto("perfil", C, 90, 2, longe)
    foto("tras", C, 218, 14, longe)
    if cab:
        z = (zoom or 20) / 100
        foto("rosto", cab / 100, 42, 5, z * 4.6)
        foto("rosto_f", cab / 100, 4, 2, z * 4.6)
        foto("rosto_p", cab / 100, 90, 0, z * 4.6)

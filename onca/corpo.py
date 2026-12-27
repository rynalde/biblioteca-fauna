"""Primeira etapa da onça: o corpo. Grava saida/onca/corpo.blend, que onca/cabeca.py lê.

blender -b --factory-startup -P onca/corpo.py
"""

import bpy, bmesh, os, random
from math import *
from pathlib import Path
from mathutils import Vector
import numpy as np

out = Path(os.getenv("SAIDA", Path(__file__).resolve().parents[1] / "saida")) / "onca"
out.mkdir(exist_ok=True, parents=True)
etapa = int(os.getenv("ETAPA", "4"))
bpy.ops.wm.read_factory_settings(use_empty=True)
sulcos = []
V = []
F = []
C = []
J = set()


def v(x, y, z):
    V.append(Vector((x, y, z)))
    return len(V) - 1


def face(ids, c="pele"):
    ids = list(dict.fromkeys(ids))
    if len(ids) > 2:
        F.append(ids)
        C.append(c)


def ligar(a, b, c="pele", aberto=False):
    assert len(a) == len(b)
    for i in range(int(aberto), len(a)):
        face([a[i - 1], a[i], b[i], b[i - 1]], c(i) if callable(c) else c)


def aro(a, b, t):
    return [v(*V[i].lerp(V[j], t)) for i, j in zip(a, b)]


def fechar(a, c):
    m = v(*(sum((V[i] for i in a), Vector()) / len(a)))
    for i in range(len(a)):
        face([a[i - 1], a[i], m], c)


def borda(A, l, r, u, d):
    return (
        [A[l][i] for i in range(d, u, -1)]
        + [A[k][u] for k in range(l, r)]
        + [A[r][i] for i in range(u, d)]
        + [A[k][d] for k in range(r, l, -1)]
    )


# Seções em centímetros, do sacro até a nuca. Os recortes recebem membros por continuidade.
corpo = [
    (-50, 63, 49, 6),
    (-48, 68, 43, 10),
    (-44, 71, 39, 14),
    (-37, 74, 36, 16),
    (-29, 75, 35, 17),
    (-21, 75, 34, 16),
    (-14, 74, 33, 15),
    (-6, 73, 32, 15.7),
    (2, 72, 31, 16.4),
    (10, 72, 30.5, 16.8),
    (18, 73, 30, 17),
    (25, 74, 29.7, 17),
    (32, 75, 29.6, 17),
    (39, 74, 31, 16),
    (45, 71, 34, 14.6),
    (50, 69, 39, 13.5),
    (55, 67, 41, 13.2),
]
A = []
for k, (y, t, b, w) in enumerate(corpo):
    a = []
    for j in range(13):
        h = j * pi / 12
        x = w * sin(h) ** 0.86
        z = b + (t - b) * (0.5 + 0.5 * cos(h))
        if etapa >= 2 and k in (2, 3, 4, 5, 10, 11, 12, 13, 14):
            x += 1.3 * sin(h) ** 3 * exp(-(((j - 5) / 2) ** 2))
        a.append(v(x, y, z))
    A.append(a)
for k in range(len(A) - 1):
    for j in range(12):
        if (2 <= k < 6 or 10 <= k < 14) and 5 <= j < 11:
            continue
        face([A[k][j], A[k + 1][j], A[k + 1][j + 1], A[k][j + 1]])
for frente, l in enumerate([2, 10]):
    a = borda(A, l, l + 4, 5, 11)
    perfis = (
        [
            (43, -30, 10, 7.9, 11),
            (38, -28, 10, 7.7, 10.5),
            (35, -28, 10, 7.3, 10),
            (31, -29, 10, 6.7, 9),
            (26, -32, 10, 5.5, 7.8),
            (22, -36, 10, 4.5, 6),
            (19, -38, 10, 4.25, 5.1),
            (16, -38, 10, 3.9, 4.4),
            (11, -37, 10, 3.8, 4.1),
            (8, -36, 10, 4, 4.4),
        ]
        if not frente
        else [
            (44, 32, 10.5, 7.8, 10),
            (39, 31, 10.5, 7.4, 9.4),
            (35, 30, 10.5, 7, 9),
            (31, 30.5, 10.5, 6.6, 7.7),
            (26, 31, 10.5, 6.1, 6.5),
            (19, 31, 10.5, 5.1, 5.4),
            (13, 31, 10.5, 4.4, 4.7),
            (10, 31, 10.5, 4.3, 4.5),
            (8, 31.5, 10.5, 4.5, 4.9),
        ]
    )
    p = perfis[-1][1]
    cx = perfis[-1][2]
    for n, (z, y, x, w, r) in enumerate(
        perfis
        + [(6, p + 2, cx, 5.4, 7), (4, p + 3, cx, 5.9, 8), (1.6, p + 3, cx, 5.8, 8), (0, p + 2.8, cx, 5.1, 7.3)]
    ):
        b = []
        for i in range(20):
            h = (i - 8) * pi / 10
            q = cos(h)
            s = sin(h)
            if i == 0 and 6 < z < 30:
                w *= 1 + 0.13 * sin(pi * (z - 6) / 24)
            if z <= 6 and s > 0:
                q = copysign(abs(q) ** 0.8, q)
                s = s**0.7
                if i in (11, 13, 15):
                    s -= 0.23 if z < 6 else 0.11
            b.append(
                v(
                    x + w * q,
                    y + r * s,
                    z
                    + (-1.15 if z in (4, 6) and i in (11, 13, 15) else 0)
                    + ([9 * q - 7.8, 6 * q - 6.3, 4 * q - 5.5, 2 * q - 4, -2][n] if n < 5 else 0),
                )
            )
        if n == 0:
            mid = aro(a, b, 0.53)
            ligar(a, mid)
            a = mid
        if z in (4, 1.6):
            for i in (11, 13, 15):
                u = V[b[i]]
                u.y -= 0.31
                sulcos.append(u)
        ligar(a, b)
        a = b
    fechar(a, "sola")
# Cauda, plano normal à tangente em cada estação
a = A[0]
cauda = [
    (-50, 56, 6),
    (-53, 55, 4.6),
    (-56, 52, 3.9),
    (-58, 48, 3.55),
    (-59, 43, 3.4),
    (-60, 38, 3.35),
    (-61, 33, 3.35),
    (-62, 28, 3.35),
    (-63.5, 23, 3.45),
    (-65, 19, 3.55),
    (-67, 15, 3.6),
    (-70, 12, 3.6),
    (-73, 10.5, 3.65),
    (-76, 10, 3.7),
    (-79, 10.5, 3.7),
    (-82, 12, 3.6),
    (-84, 14, 3.25),
    (-85, 15.5, 2.3),
    (-85.5, 16.2, 1.4),
]
cauda = [(-50 + (y + 50) * 0.89, 56 + (z - 56) * 0.89, w) for y, z, w in cauda]
for n, (y, z, w) in enumerate(cauda[1:], 1):
    dy, dz = [cauda[min(n + 1, len(cauda) - 1)][j] - cauda[n - 1][j] for j in (0, 1)]
    h = atan2(-dz, -dy)
    b = [
        v(w * sin(j * pi / 12), y - w * cos(j * pi / 12) * sin(h), z + w * cos(j * pi / 12) * cos(h))
        for j in range(13)
    ]
    ligar(a, b, "preto" if n in (10, 12, 15, 17, 18) else "cauda", True)
    a = b
for i in range(12):
    face([a[i], a[i + 1], v(0, -82.04, 21.29)], "preto")
# Crânio, maçãs, focinho e mandíbula. Índices 8 e 9 delimitam o lábio.
H = [A[-1]]
for y, xs, zs in [
    (59, [0, 5, 9, 11, 12, 13, 13, 12, 11, 10, 9, 6, 0], [68, 67, 65, 62, 58, 55, 52, 49, 46, 44, 42, 40, 39]),
    (
        64,
        [0, 5, 9, 11.3, 12, 13, 13.6, 12.5, 11, 10.6, 9.4, 6, 0],
        [68, 67.6, 66, 63, 59, 55, 51, 47, 43, 42, 40, 38, 37],
    ),
    (
        69,
        [0, 5, 8.5, 10.6, 11, 12, 12.6, 11.7, 10, 9.6, 8.4, 5, 0],
        [66, 65.6, 64, 61, 58, 55, 51, 47, 42, 41.4, 39, 37, 36],
    ),
    (
        73,
        [0, 4, 7, 9, 9.6, 10, 11, 10, 8.8, 8.3, 7.5, 5, 0],
        [65, 64.6, 63.5, 61, 57, 54, 51, 47, 42, 41.4, 39, 37, 36],
    ),
    (
        76,
        [0, 3, 2.9, 3, 3.1, 5, 8.8, 9, 8, 7.5, 7, 4.7, 0],
        [62, 61, 59.5, 58, 56, 53, 50, 46, 42, 41.4, 39, 37, 36.2],
    ),
    (
        79,
        [0, 2, 3, 3.8, 4.6, 6.2, 7.7, 8, 7, 6.6, 6, 4, 0],
        [56, 55.6, 55, 54, 53, 51, 48.5, 45, 42, 41.4, 39, 37.6, 37],
    ),
    (
        82,
        [0, 1.6, 3, 4, 5, 6.2, 6.8, 6.6, 5.5, 5.2, 5, 3, 0],
        [53, 52.7, 52, 51, 50, 48.5, 46.5, 44, 42, 41.4, 39.6, 38.5, 38],
    ),
    (
        84,
        [0, 1.6, 3, 3.4, 2.6, 1.2, 5.2, 4.5, 3, 3, 2.8, 2, 0],
        [51, 50.8, 50, 49, 48, 47, 45.5, 43.5, 42, 41.4, 40, 39, 38.6],
    ),
]:
    H.append([v(x, y - max(0, y - 79) * 0.44 * (j >= 9), z) for j, (x, z) in enumerate(zip(xs, zs))])
for k in range(8):
    for j in range(12):
        if k < 2 and 1 <= j < 3 or 3 <= k < 5 and 2 <= j < 5 or k >= 3 and j == 8:
            continue
        face([H[k][j], H[k + 1][j], H[k + 1][j + 1], H[k][j + 1]], "creme" if k >= 4 and j >= 6 else "pele")
for k, r in enumerate(H[3:], 3):
    for j in (8, 9):
        V[r[j]].z += [-1, -1, -0.95, -0.88, -0.8, -0.65][k - 3]
    if k >= 6:
        for j in range(6, 9):
            V[r[j]].x += 0.55
for k, r in enumerate(H[3:], 3):
    for j in range(7, 13):
        V[r[j]].z += (0.76 + 0.24 * min(1, (k - 3) / 3)) * [0.75, 1.55, 1.55, 1.2, 0.9, 0.8][j - 7]
    if k >= 5:
        V[r[7]].x += 0.37
        V[r[8]].x -= 0.45
        V[r[9]].x -= 0.42
a = H[-1]
m = [
    v(0, y, z)
    for y, z in [
        (84, 51),
        (85, 50.8),
        (86, 50),
        (86, 48.6),
        (86, 47),
        (85.7, 46),
        (84.6, 45.5),
        (84.3, 44),
        (84, 41.57),
        (82, 40.97),
        (82, 40),
        (82, 39),
        (81.8, 38.6),
    ]
]
for j in range(7, 12):
    V[m[j]].z += [0.75, 1.55, 1.55, 1.2, 0.9][j - 7]
m[0] = a[0]
m[-1] = a[-1]
for j in range(12):
    if j != 8:
        face([a[j], a[j + 1], m[j + 1], m[j]], "preto" if 1 <= j < 5 else "creme" if j >= 5 else "pele")
sup = [r[8] for r in H[3:]] + [m[8]]
inf = [r[9] for r in H[3:]] + [m[9]]
for r in H[3:]:
    J.update(r[9:])
J.update(m[9:])
u, d = sup, inf
for f in [0.09, 0.44, 0.82]:
    g, h = [], []
    for i, (s, t) in enumerate(zip(sup, inf)):
        for b, e, sign in [(g, s, 1), (h, t, -1)]:
            x, y, z = V[e]
            b.append(v(x * (1 - f * 0.46), y * (1 - f) + 69 * f, z + sign * (f * 0.9 - 0.35)))
    J.update(h)
    ligar(u, g, "preto" if f < 0.1 else "boca", True)
    ligar(d, h, "preto" if f < 0.1 else "lingua", True)
    face([u[0], d[0], h[0], g[0]], "boca")
    u, d = g, h
ligar(u, d, "boca", True)
# Pavilhão e órbita saem dos próprios contornos da cabeça
a = borda(H, 0, 2, 1, 3)
for x, y, z, w, r, t, c in [
    (10, 60, 66, 4.7, 2.8, 2.1, "pele"),
    (11.5, 60, 69, 4.65, 2.6, 1.8, "preto"),
    (12, 60, 72, 3.9, 2.15, 1, "preto"),
    (12, 60, 73.2, 2.35, 1.45, 0, "preto"),
]:
    b = []
    for i in range(8):
        h = -(i + 1) * pi / 4
        b.append(
            v(
                x + w * cos(h),
                y + r * sin(h) * 1.22 - 1.85 * cos(h),
                z - t * cos(h) - (0.85 * abs(cos(h)) if z > 71 else 0),
            )
        )
    ligar(a, b, lambda i: "orelha" if i in (5, 6, 7) else c)
    a = b
fechar(a, "preto")
a = borda(H, 3, 5, 2, 5)
for w, r, y, c in [
    (3.33, 2.38, 74.25, "pele"),
    (3.05, 1.87, 74.8, "creme"),
    (2.68, 1.45, 74.86, "preto"),
    (2.24, 1.32, 74.98, "preto"),
    (1.35, 1.08, 75.18, "iris"),
    (0.99, 1.02, 75.3, "iris"),
]:
    b = []
    for i in range(10):
        h = (i - 1.5) * pi / 5
        q = cos(h)
        s = sin(h)
        b.append(v(6.65 + w * q, y - 0.66 * w * q, 56.7 + r * s + 0.22 * w * q))
    ligar(a, b, c)
    a = b
centro = v(*(sum((V[i] for i in a), Vector()) / len(a)))
for i in range(10):
    if i == 4:
        f = [a[3], a[4], centro]
        m0 = sum((V[j] for j in f), Vector()) / 3
        g = [v(*m0.lerp(V[j], 0.63)) for j in f]
        ligar(f, g, "preto")
        face(g, "branco")
    else:
        face([a[i - 1], a[i], centro], "preto")
# Relaxamento restrito às inserções
adj = [set() for _ in V]
for f in F:
    for i, j in zip(f, f[1:] + f[:1]):
        adj[i].add(j)
        adj[j].add(i)
for _ in range(5):
    W = V[:]
    for i, (x, y, z) in enumerate(V):
        if not adj[i] or x < 0.001:
            continue
        t = (
            0.48
            if -48 < y < 48 and 21 < z < 54
            else 0.28
            if 68 < y < 78 and 53 < z < 62 and i in sum(H, [])
            else 0
        )
        if t:
            W[i] = V[i].lerp(sum((V[j] for j in adj[i]), Vector()) / len(adj[i]), t)
    V = W
# Simetria e limpeza da costura
# Pintura por cantos de face. Cada roseta ocupa um retalho da própria pele.
random.seed(823)
rnd = random.random
for r in A[2:14]:
    for i in r[1:11]:
        V[i].y += 1.9 * (rnd() - 0.5)
        if 40 < V[i].z < 66:
            V[i].z += 1.6 * (rnd() - 0.5)
old = list(zip(F, C))
F = []
C = []
for f, c in old:
    x, y, z = sum((V[i] for i in f), Vector()) / len(f)
    if c == "pele":
        if (
            z < 36 + 2 * rnd()
            and x < 7
            and -22 < y < 19
            or 40 < y < 64
            and z < 45
            and x < 9
            or y > 61
            and z < 42
            or z < 2
            and y > -48
        ):
            c = "creme"
        elif z > 69:
            c = "dorso"
    if c == "creme" and 72 < y < 78 and 53 < z < 60:
        c = "preto"

    if c == "pele" and 76 < y < 84 and 44 < z < 49 and x > 5:
        c = "creme"
    if c == "pele" and 67 < y < 77 and 50 < z < 54 and x > 7:
        c = "creme"
    if c == "pele" and 68 < y < 74 and 59.3 < z < 62 and x > 8:
        c = "dorso"
    if c == "pele" and 71 < y < 75 and 55 < z < 59:
        c = "sombra"

    if c == "pele" and z < 2 and y > -46:
        c = "creme"
    if c == "cauda" and 29 < z < 52 and (int(z / 4) + int(x)) % 5 == 0:
        c = "sombra"
    if (
        c not in ["pele", "dorso", "creme", "cauda"]
        or len(f) != 4
        or z < 6
        or y > 83
        or y > 63
        and z < 44
        or y > 54
        and z > 66
        and x > 7
        or y > 76
        and z > 49
        or 70 < y < 78
        and 53 < z < 61
    ):
        face(f, c)
        continue
    L = [(V[f[j]] - V[f[j - 1]]).length for j in range(4)]
    roseta = -45 < y < 30 and z > 37 and max(L) < 11 and min(L) > 3.2 and x > 4
    chance = 0.72 if roseta else 0.48 if z > 36 and y < 70 else 0.42 if y > 55 else 0.16
    if min(L) < 1.15 or rnd() > chance:
        face(f, c)
        continue
    centro = (
        sum((V[i] for i in f), Vector()) / 4
        + (V[f[2]] - V[f[0]]) * (rnd() - 0.5) * 0.21
        + (V[f[1]] - V[f[3]]) * (rnd() - 0.5) * 0.16
    )
    anel = []
    indices = []
    r = 0.62 + rnd() * 0.24 if roseta else 0.55 + rnd() * 0.31
    for j in range(4):
        indices.append(len(anel))
        anel.append(
            v(*centro.lerp(V[f[j]].lerp(V[f[(j + 1) % 4]], 0.09 if roseta else 0.23), r * (0.55 + 0.44 * rnd())))
        )
        if roseta or rnd() < 0.13:
            anel.append(
                v(
                    *centro.lerp(
                        V[f[j]].lerp(V[f[(j + 1) % 4]], 0.36 + 0.28 * rnd()), min(0.95, r * (1 + 0.39 * rnd()))
                    )
                )
            )

    # Distribui as bordas externas sem criar vértices T
    for j in range(4):
        l = indices[j]
        h = indices[j + 1] if j < 3 else len(anel)
        face([f[j], f[(j + 1) % 4], anel[h % len(anel)], *anel[l:h][::-1]], c)
    if roseta:
        b = [v(*centro.lerp(V[i], 0.36 + rnd() * 0.32)) for i in anel]
        falha = int(rnd() * 8)
        ligar(anel, b, lambda i: c if i == falha or rnd() < 0.08 else "preto")
        if rnd() < 0.29:
            a = [v(*centro.lerp(V[i], 0.36)) for i in b[::2]]
            for j in range(4):
                face([a[j - 1], b[2 * j - 2], b[2 * j - 1], b[2 * j], a[j]], "mel")
            face(a, "preto")
        else:
            face(b, "mel")
    else:
        face(anel, "preto")


# Inclinação natural, aplicada também aos pontos de referência da mandíbula.
def postura(p):
    x, y, z = p
    a = radians(-10) * max(0, min(1, (y - 46) / 17))
    return Vector((x, 57 + cos(a) * (y - 57) - sin(a) * (z - 55), 55 + sin(a) * (y - 57) + cos(a) * (z - 55)))


pal = dict(
    mel="be742a",
    sombra="915224",
    dorso="c27c31",
    pele="d9994c",
    creme="f5e4bf",
    sola="503629",
    preto="241b19",
    cauda="c88434",
    orelha="714537",
    iris="daa446",
    boca="421d26",
    lingua="b96367",
    branco="fffaf0",
)
me = bpy.data.meshes.new("Onca")
me.from_pydata([p * 0.01 for p in V], [], F)
for p, c in zip(me.polygons, C):
    p.material_index = list(pal).index(c)
bm = bmesh.new()
bm.from_mesh(me)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
for vert in bm.verts:
    if abs(vert.co.x) < 0.00001:
        vert.co.x = 0
bmesh.ops.mirror(bm, geom=list(bm.faces) + list(bm.edges) + list(bm.verts), axis="X", merge_dist=0.00001)
bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=0.000001)
bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
print("bordas", sum(not e.is_manifold for e in bm.edges))
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
bm.to_mesh(me)
bm.free()
me.update()
obj = bpy.data.objects.new("Onca", me)
bpy.context.collection.objects.link(obj)
bpy.context.view_layer.objects.active = obj
obj.select_set(True)
cor = me.color_attributes.new(name="Cor", type="BYTE_COLOR", domain="CORNER")
for p in me.polygons:
    x, y, z = p.center * 100
    c = list(pal)[p.material_index]
    p.material_index = 0

    rgb = bytes.fromhex(pal[c] if etapa >= 4 else "c4ab8d")
    for i in p.loop_indices:
        pos = me.vertices[me.loops[i].vertex_index].co * 100
        X, Y, Z = abs(pos.x), pos.y, pos.z
        col = Vector(rgb)
        if etapa >= 4 and c in ("pele", "creme", "dorso", "cauda"):

            def trans(t):
                return min(1, max(0, t))

            if 55 < Y and Z < 55:
                luz = max(trans((49 - Z) / 5), trans((53 - Z) / 2) * trans((Y - 61) / 8) * trans((X - 4) / 3))
                col = Vector((216, 149, 71)).lerp(Vector((251, 237, 211)), luz)
            if -46 < Y < 55:
                luz = max(trans((9 - X) / 4) * trans((42 - Z) / 6), trans((41 - Z) / 9) * trans((22 - abs(Y)) / 6))
                col = col.lerp(Vector((244, 225, 194)), luz)
            if Y > -46 and Z < 7:
                col = Vector((212, 146, 67)).lerp(Vector((249, 223, 183)), trans((5 - Z) / 4))
                if any((Vector((X, Y, Z)) - u).length < 0.002 for u in sulcos):
                    col *= 0.48
            if 51 < Y < 68 and Z > 64 and X > 7:
                col *= 0.68
            if Y > 83.8 and X < 0.1 and 43 < Z < 47:
                col *= 0.55
        cor.data[i].color_srgb = (*[q / 255 for q in col], 1)
    p.use_smooth = True
for vert in me.vertices:
    vert.co = postura(vert.co * 100) * 0.01
me.update()
mat = bpy.data.materials.new("Pelagem")
mat.use_nodes = True
nt = mat.node_tree
n = nt.nodes.new("ShaderNodeVertexColor")
n.layer_name = "Cor"
nt.links.new(n.outputs[0], nt.nodes.get("Principled BSDF").inputs[0])
me.materials.append(mat)
for area in bpy.context.screen.areas:
    if area.type == "VIEW_3D":
        area.spaces.active.shading.color_type = "VERTEX"
        area.spaces.active.region_3d.view_distance = 2.4


def prova(me, nome):
    me.calc_loop_triangles()
    from mathutils.bvhtree import BVHTree

    tri = [tuple(t.vertices) for t in me.loop_triangles]
    tree = BVHTree.FromPolygons([v.co for v in me.vertices], tri, all_triangles=True)
    erros = [(a, b) for a, b in tree.overlap(tree) if a < b and not set(tri[a]).intersection(tri[b])]
    print(
        nome,
        len(tri),
        "cruzamentos",
        len(erros),
        [
            tuple(round(i * 100, 1) for i in me.vertices[tri[a][0]].co)
            for a, b in erros[:: max(1, len(erros) // 15)]
        ],
    )
    if os.getenv("PROVAS"):
        buf = []
        for t in me.loop_triangles:
            for i, j in zip(t.vertices, t.loops):
                v = me.vertices[i]
                buf.append([*v.co, *v.normal, *t.normal, *me.color_attributes["Cor"].data[j].color_srgb[:3]])
        np.asarray(buf, "f").tofile(os.getenv("PROVAS") + "/" + nome)


prova(me, "base")
bpy.context.preferences.filepaths.save_version = 0
if etapa == 4:
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "corpo.blend"), compress=True)


# O esqueleto de ensaio só existe depois de salvar o estudo em repouso.
def testar():
    rig = bpy.data.armatures.new("Teste")
    arm = bpy.data.objects.new("Teste", rig)
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")

    def osso(nome, y, z, pai=None):
        b = rig.edit_bones.new(nome)
        b.head = (0, y / 100, z / 100)
        b.tail = (0, y / 100, z / 100 + 0.07)
        if pai:
            b.parent = rig.edit_bones[pai]
        obj.vertex_groups.new(name=nome)

    osso("Base", 0, 42)
    osso("Pescoco", 41, 56, "Base")
    osso("Boca", 65, 41, "Pescoco")
    for sinal in ["E", "D"]:
        osso("Ombro" + sinal, 33, 49, "Base")
        osso("Cotovelo" + sinal, 30, 34, "Ombro" + sinal)
        osso("Quadril" + sinal, -32, 53, "Base")
        osso("Joelho" + sinal, -28, 34, "Quadril" + sinal)
    bpy.ops.object.mode_set(mode="OBJECT")

    def faixa(t):
        t = min(1, max(0, t))
        return t * t * (3 - 2 * t)

    def chave(p):
        return tuple(round(abs(x) if k == 0 else x, 3) for k, x in enumerate(p))

    baixo = {chave(postura(V[i])) for i in J}
    for u in me.vertices:
        x, y, z = u.co * 100
        s = "E" if x > 0 else "D"

        def peso(n, w):
            if w > 0:
                obj.vertex_groups[n].add([u.index], w, "REPLACE")

        if y > 50 or y > 36 and z > 55:
            w = faixa((y - 38) / 19)
            j = faixa((y - 66) / 6) * (1 if chave(u.co * 100) in baixo or z < 36.4 and y < 72 else 0)
            peso("Boca", w * j)
            peso("Pescoco", w * (1 - j))
        elif -49 < y <= 50 and abs(y) > 10:
            w = (
                faixa((59 - z) / 27)
                * faixa((abs(y) - 10) / 12)
                * max(faixa((abs(x) - 2) / 6), faixa((34 - z) / 8))
            )
            if y > 34:
                w *= faixa((51 - y) / 15)
            h = faixa((40 - z) / 13)
            peso(("Ombro" if y > 0 else "Quadril") + s, w * (1 - h))
            peso(("Cotovelo" if y > 0 else "Joelho") + s, w * h)
        else:
            w = 0
        peso("Base", 1 - w)
    m = obj.modifiers.new("Prova", "ARMATURE")
    m.object = arm
    m.use_deform_preserve_volume = True
    for nome, ang in [
        ("Boca", -23),
        ("Pescoco", 8),
        ("OmbroE", 18),
        ("CotoveloE", -27),
        ("QuadrilE", -13),
        ("JoelhoE", 24),
        ("OmbroD", -12),
        ("QuadrilD", 12),
    ]:
        b = arm.pose.bones[nome]
        b.rotation_mode = "XYZ"
        b.rotation_euler.x = radians(ang)
    bpy.context.view_layer.update()
    prova(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data, "flex")


if os.getenv("PROVAS"):
    testar()

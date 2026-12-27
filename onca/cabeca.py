"""Segunda etapa da onça: cabeça, patas e pelagem sobre o corpo de onca/corpo.py. Grava saida/onca/onca.blend, .glb e as fotos.

blender -b --factory-startup -P onca/cabeca.py
Contas em centímetros, bicho olhando para +Y. O volume é um campo de distância: tudo sai numa superfície só, sem peça encaixada.
"""
import bpy, bmesh, os, random, sys
import numpy as np
import openvdb as vdb
from math import *
from pathlib import Path
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "motor"))
import escultura

SAIDA = escultura.PASTA / "onca"
BASE = SAIDA / "corpo.blend"
SAIDA.mkdir(parents=True, exist_ok=True)
ALVO = int(os.getenv("ALVO", "3100"))
random.seed(11)

# ---------------------------------------------------------------- volume
PASSO = 0.35
bpy.ops.wm.open_mainfile(filepath=str(BASE))
velho = bpy.data.objects["Onca"].data
velho.calc_loop_triangles()
pts = np.array([v.co for v in velho.vertices], "f8") * 100
tri = np.array([t.vertices for t in velho.loop_triangles], "u4")
LX, Y0, Y1, Z0, Z1 = 18.2, -92, 98, -2.1, 84
nx, ny, nz = int(2 * LX / PASSO) + 1, int((Y1 - Y0) / PASSO) + 1, int((Z1 - Z0) / PASSO) + 1
tr = vdb.createLinearTransform(PASSO)
org = np.array([-LX, Y0, Z0])
ls = vdb.FloatGrid.createLevelSetFromPolygons(((pts - org)).astype("f4"), triangles=tri, transform=tr, halfWidth=14)
corpo = np.empty((nx, ny, nz), "f4")
ls.copyToArray(corpo)
X = np.abs(org[0] + PASSO * np.arange(nx, dtype="f4"))[:, None, None]
Y = (org[1] + PASSO * np.arange(ny, dtype="f4"))[None, :, None]
Z = (org[2] + PASSO * np.arange(nz, dtype="f4"))[None, None, :]


def une(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def tira(a, b, k):
    return -une(-a, b, k)


def ovo(p, c, r, gz=0, gx=0):
    """Elipsoide; gz gira em volta do eixo Z e gx em volta do X, em graus."""
    x, y, z = p[0] - c[0], p[1] - c[1], p[2] - c[2]
    if gz:
        a = radians(gz)
        x, y = cos(a) * x + sin(a) * y, -sin(a) * x + cos(a) * y
    if gx:
        a = radians(gx)
        y, z = cos(a) * y + sin(a) * z, -sin(a) * y + cos(a) * z
    k0 = np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2)
    k1 = np.sqrt((x / r[0] ** 2) ** 2 + (y / r[1] ** 2) ** 2 + (z / r[2] ** 2) ** 2) + 1e-6
    return k0 * (k0 - 1) / k1


def cone(p, a, b, ra, rb, achata=1):
    a, b = np.array(a, "f4"), np.array(b, "f4")
    d = b - a
    q = [(p[0] - a[0]), p[1] - a[1], p[2] - a[2]]
    h = np.clip((q[0] * d[0] + q[1] * d[1] + q[2] * d[2]) / (d @ d), 0, 1)
    return np.sqrt(((q[0] - d[0] * h) / achata) ** 2 + (q[1] - d[1] * h) ** 2 + (q[2] - d[2] * h) ** 2) - (ra + (rb - ra) * h)


def suave(a, b, x):
    t = min(1, max(0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


# Cabeça num quadro próprio: origem no meio do crânio, focinho em +y, leve queda.
OC, QUEDA = Vector((0, 65.5, 57.2)), radians(-9)
TAM = 1.09  # a cabeça da onça é grande para o corpo


def para_cabeca(x, y, z):
    x, y, z = x / TAM, (y - OC.y) / TAM, (z - OC.z) / TAM
    return x, cos(QUEDA) * y + sin(QUEDA) * z, -sin(QUEDA) * y + cos(QUEDA) * z


def do_cabeca(p):
    x, y, z = (a * TAM for a in p)
    return Vector((x, OC.y + cos(QUEDA) * y - sin(QUEDA) * z, OC.z + sin(QUEDA) * y + cos(QUEDA) * z))


OLHO = Vector((4.75, 8.75, 2.75))
# Só a caixa da frente do corpo recebe a cabeça; economiza memória.
fy = slice(int((40 - Y0) / PASSO), ny)
fz = slice(int((34 - Z0) / PASSO), nz)
P = para_cabeca(X, Y[:, fy], Z[:, :, fz])
cab = ovo(P, (0, -2.5, 2.4), (8.7, 10.5, 7.9))
cab = une(cab, ovo(P, (5.6, 0.8, -2.2), (5.2, 7.4, 6.4), gz=-10), 3)      # bochecha e masseter
cab = une(cab, ovo(P, (3.5, 6.9, 4.5), (3.6, 3.5, 2.5)), 2.4)             # sobrancelha
cab = une(cab, cone(P, (0, 5, 3.3), (0, 12.2, 0.6), 3.6, 2.75, 1.15), 2.2)   # ponte do nariz
cab = une(cab, ovo(P, (0, 7.6, -2.6), (6.9, 6.3, 5.2)), 2.6)
cab = une(cab, ovo(P, (2.75, 11.4, -3.1), (3.55, 3.9, 3.35), gz=8), 0.8)  # almofada do bigode
cab = une(cab, ovo(P, (0, 10.4, -7.2), (3.7, 3.9, 2.5)), 0.9)             # queixo
cab = une(cab, ovo(P, (0, 4.0, -6.0), (6.9, 9.0, 3.8)), 2.4)              # mandíbula
cab = une(cab, ovo(P, (0, 14.2, -0.5), (2.1, 1.35, 1.4)), 0.9)           # ponta do nariz
# Canto interno do olho e sulco ao lado da ponte.
cab = tira(cab, ovo(P, (4.3, 10.6, 1.3), (1.2, 2.6, 0.9), gz=14), 1.5)
# Órbita: amêndoa rasa, com o globo por trás.
cab = tira(cab, ovo(P, (OLHO.x + 0.25, OLHO.y + 1.7, OLHO.z), (2.0, 2.0, 0.92), gz=-28), 0.35)
# Orelha curta e redonda, aberta para a frente e para fora.
ore = ovo(P, (7.3, -3.9, 9.0), (3.1, 1.7, 3.6), gz=-26)
ore = tira(ore, ovo(P, (7.75, -2.35, 9.5), (2.15, 1.6, 2.7), gz=-26), 0.35)
cab = une(cab, ore, 1.1)
cab = cab * TAM
nuca = cone((X, Y[:, fy], Z[:, :, fz]), (0, 45, 56.5), (0, 62, 57), 13.2, 10.4, 0.98)
cab = une(cab, nuca, 4)
gola = cone((X, Y[:, fy], Z[:, :, fz]), (0, 39, 48.5), (0, 62, 51.5), 11.5, 7.2)
cab = une(cab, gola, 4)

vol = corpo.copy()
del corpo
fundo = float(vol.max())
# Tira a cabeça antiga (plano inclinado na nuca) e as patas antigas.
corte = (Y - 49 - 0.42 * (Z - 56)) * 0.92
vol = np.where(Z > 30, np.maximum(vol, corte), vol)
fora = (np.abs(Y) < 60)
vol = np.where(fora, np.maximum(vol, 7.5 - Z), vol)
vol = np.minimum(vol, 4.9)
vol[:, fy, fz] = une(vol[:, fy, fz], cab, 5)
for y0, dian in ((31.2, True), (-36.6, False)):
    f = slice(int((y0 - 9 - Y0) / PASSO), int((y0 + 17 - Y0) / PASSO))
    g = slice(0, int((17 - Z0) / PASSO))
    p = (X, Y[:, f], Z[:, :, g])
    L = 1.0 if dian else 0.9
    cx = 10.45 if dian else 10.0
    pe = cone(p, (cx, y0 - 0.4, 12.5), (cx, y0 + 0.6, 5), 4.3, 4.1)
    pe = une(pe, ovo(p, (cx, y0 + 2.6, 3.7), (4.9 * L, 6.4, 3.9)), 1.8)
    for dx, dy, r in ((-3.75, 6.2, 1.5), (-1.3, 8.1, 1.55), (1.3, 8.2, 1.55), (3.75, 6.4, 1.5)):
        dedo = ovo(p, (cx + dx * L, y0 + dy, 2.5), (r * L, 3.3, 2.65))
        pe = une(pe, dedo, 0.3)
    pe = np.maximum(pe, 0.05 - Z[:, :, g])
    vol[:, f, g] = une(vol[:, f, g], pe, 3)
vol = np.minimum(vol, 4.9)

grade = vdb.FloatGrid(4.9)
grade.copyFromArray(vol.astype("f4"))
grade.transform = tr
v, q = grade.convertToQuads(isovalue=0)
v = v + org
denso = bpy.data.meshes.new("Denso")
denso.from_pydata(v.tolist(), [], [list(reversed(f)) for f in q.tolist()])
dob = bpy.data.objects.new("Denso", denso)
bpy.context.collection.objects.link(dob)
bm = bmesh.new()
bm.from_mesh(denso)
# Só a casca maior: sobra da boca antiga ou do corte sai aqui.
vistos, maior = set(), []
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
    if len(ilha) > len(maior):
        maior = ilha
m = set(maior)
bmesh.ops.delete(bm, geom=[a for a in bm.verts if a not in m], context="VERTS")
bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
gola = [a for a in bm.verts if 42 < a.co.y < 59 and a.co.z > 36 and abs(a.co.x) < 20 and para_cabeca(*a.co)[1] < -5.5 and not (a.co.z > 66 and a.co.y > 57)]
for _ in range(45):  # alisa o encontro do pescoço com o corpo
    bmesh.ops.smooth_vert(bm, verts=gola, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
topo = max(bm.verts, key=lambda a: a.co.z)
if topo.normal.z < 0:
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
bm.normal_update()
bm.to_mesh(denso)
bm.free()
denso.update()
fino = BVHTree.FromObject(dob, bpy.context.evaluated_depsgraph_get())
nfino = [Vector(a.normal) for a in denso.vertices]
polif = [list(p.vertices) for p in denso.polygons]
print("denso", len(denso.polygons))

# ------------------------------------------------------- malha leve e simétrica
gr = dob.vertex_groups.new(name="detalhe")
for a in denso.vertices:
    x, y, z = a.co
    lx, ly, lz = para_cabeca(x, y, z)
    w = 0.12
    if ly > -7 and z > 40 and y > 56:
        w = 0.62 if lz < 6.5 else 0.5
        if (Vector((abs(lx), ly, lz)) - OLHO).length < 4 or ly > 10:
            w = 0.86
    elif z < 7:
        w = 0.78 if y > 35 or -34 < y < 0 else 0.4
    gr.add([a.index], w, "REPLACE")
# Reduz só a metade direita e espelha: simetria exata e malha fechada.
bm = bmesh.new()
bm.from_mesh(denso)
bm.verts.layers.deform.verify()
bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces), plane_co=(0, 0, 0), plane_no=(-1, 0, 0), clear_outer=True, dist=0.02)
meia = bpy.data.meshes.new("Meia")
bm.to_mesh(meia)
bm.free()
dob.data = meia
bpy.context.view_layer.objects.active = dob
mod = dob.modifiers.new("leve", "DECIMATE")
mod.ratio = ALVO / (2 * len(denso.polygons))
mod.vertex_group, mod.vertex_group_factor, mod.invert_vertex_group = "detalhe", 1.0, True
for _ in range(6):  # o peso por região muda a conta final: acerta a razão até chegar no alvo
    bpy.context.view_layer.update()
    leve = bpy.data.meshes.new_from_object(dob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    n = 2 * sum(len(p.vertices) - 2 for p in leve.polygons)
    if abs(n - ALVO) < ALVO * 0.03:
        break
    mod.ratio *= ALVO / n
bm = bmesh.new()
bm.from_mesh(leve)
bmesh.ops.triangulate(bm, faces=bm.faces)
for a in bm.verts:
    if a.is_boundary:
        a.co.x = 0
bmesh.ops.mirror(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces), axis="X", merge_dist=0.0001)
bmesh.ops.dissolve_degenerate(bm, dist=0.02, edges=bm.edges)
for a in bm.verts:
    a.co = fino.find_nearest(a.co)[0]
ruins = [f for e in bm.edges if len(e.link_faces) > 2 for f in e.link_faces]
bmesh.ops.delete(bm, geom=list(set(ruins)), context="FACES_ONLY")
for e in [e for e in bm.edges if not e.link_faces]:
    bm.edges.remove(e)
for a in [a for a in bm.verts if not a.link_faces]:
    bm.verts.remove(a)
bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
print("leve", len(bm.faces), "abertas", sum(not e.is_manifold for e in bm.edges))
TINTA = ["pele", "preto", "mel", "boca", "lingua", "nariz", "iris", "branco", "dente", "labio"]
cor = bm.faces.layers.int.new("cor")

# ---------------------------------------------------------------- boca
CANTO = 6.3


def labio(x, y):
    """Altura da linha da boca no quadro da cabeça: desce em volta da almofada e sobe ao canto."""
    t = min(1, max(0, (y - CANTO) / 10))
    return -7.0 + 1.35 * t ** 0.7 + 0.75 * exp(-((x / 1.1) ** 2)) * suave(0.5, 0.75, t) - 0.25 * exp(-(((x - 2.6) / 1.2) ** 2)) * suave(0.5, 0.75, t)


def achatar(sinal):
    for a in bm.verts:
        l = Vector(para_cabeca(*a.co)) if sinal > 0 else Vector(a.co)
        l.z -= sinal * labio(abs(l.x), l.y)
        a.co = l if sinal > 0 else do_cabeca(l)


achatar(1)
faces = [f for f in bm.faces if max(a.co.y for a in f.verts) > CANTO and abs(f.calc_center_median().z) < 6 and f.calc_center_median().y > 0]
geom = list({e for f in faces for e in f.edges} | {a for f in faces for a in f.verts}) + faces
for h in (0.24, -0.24):
    r = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, h), plane_no=(0, 0, 1), dist=0.06)
    for a in r["geom_cut"]:
        if isinstance(a, bmesh.types.BMVert):
            a.co.z = h
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    faces = [f for f in bm.faces if max(a.co.y for a in f.verts) > CANTO and abs(f.calc_center_median().z) < 6 and f.calc_center_median().y > 0]
    geom = list({e for f in faces for e in f.edges} | {a for f in faces for a in f.verts}) + faces
r = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, 0), plane_no=(0, 0, 1), dist=0.05)
for a in r["geom_cut"]:
    if isinstance(a, bmesh.types.BMVert):
        a.co.z = 0
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
for f in bm.faces:
    if max(abs(a.co.z) for a in f.verts) < 0.26 and min(a.co.y for a in f.verts) > CANTO - 0.9:
        f[cor] = TINTA.index("labio")
fio = [e for e in bm.edges if all(abs(a.co.z) < 1e-4 and a.co.y > CANTO - 0.7 for a in e.verts)]
bmesh.ops.split_edges(bm, edges=fio)
solta = [e for e in bm.edges if e.is_boundary]
viz = {}
for e in solta:
    for a in e.verts:
        viz.setdefault(a, []).append(e.other_vert(a))
print("fio da boca", len(fio), "borda", len(solta), {len(x) for x in viz.values()})


def lado(a, b):
    """+1 se a face desta aresta fica acima do corte."""
    f = next(e for e in a.link_edges if e.other_vert(a) is b).link_faces[0]
    return f.calc_center_median().z


cantos = sorted((a for a in viz if len({round(b.co.z + 0) for b in viz[a]}) and lado(a, viz[a][0]) * lado(a, viz[a][1]) < 0), key=lambda a: a.co.x)
esq, dirr = cantos[0], cantos[-1]


def corrente(ini, fim, sinal):
    ant, atual = ini, next(b for b in viz[ini] if lado(ini, b) * sinal > 0)
    c = [ini, atual]
    while atual is not fim:
        prox = next(b for b in viz[atual] if b is not ant)
        ant, atual = atual, prox
        c.append(atual)
    return c


cima, baixo = corrente(esq, dirr, 1), corrente(esq, dirr, -1)
assert len(cima) == len(baixo)
achatar(-1)
INFERIOR = set()


def anel(c, f, dz):
    s = []
    for a in c:
        l = Vector(para_cabeca(*a.co))
        meio = Vector((0, 4.6, l.z))
        n = l.lerp(meio, f)
        n.z = l.z + dz
        s.append(bm.verts.new(do_cabeca(n)))
    return s


def tecer(a, b, c, vira):
    for i in range(len(a) - 1):
        q = [a[i], a[i + 1], b[i + 1], b[i]]
        q = list(dict.fromkeys(q))
        f = bm.faces.new(q[::-1] if vira else q)
        f[cor] = TINTA.index(c)


u, d = cima, baixo
INFERIOR.update(baixo[1:-1])
for f, du, dd, cu, cd in ((0.07, 0.10, -0.10, "labio", "labio"), (0.32, 1.0, -0.9, "boca", "boca"), (0.72, 1.2, -0.35, "boca", "lingua")):
    a, b = anel(u if u is cima else base_u, f, du), anel(d if d is baixo else base_d, f, dd)
    if u is cima:
        base_u, base_d = cima, baixo
    INFERIOR.update(b)
    tecer(u, a, cu, True)
    tecer(d, b, cd, False)
    for i in (0, -1):
        q = [u[i], a[i], b[i]] if u is cima else [u[i], a[i], b[i], d[i]]
        g = bm.faces.new(q)
        g[cor] = TINTA.index("boca")
    u, d = a, b
tecer(u, d, "boca", True)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.normal_update()
print("depois da boca, abertas", sum(not e.is_manifold for e in bm.edges))
inferior = INFERIOR


# ------------------------------------------------------------- manchas por recorte
def dentro(p, pol):
    x, y = p
    r = False
    for (ax, ay), (bx, by) in zip(pol, pol[1:] + pol[:1]):
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
            r = not r
    return r


def cruza(a, b, c, d):
    def o(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0


def superficie(p):
    """Ponto da pele densa mais perto."""
    return fino.find_nearest(p)[0]


recusas = {}


def recusa(n):
    recusas[n] = recusas.get(n, 0) + 1
    return False


def carimbar(centro, frente, aneis, pinta, normal=None):
    """Recorta polígonos (listas de pontos 2D, de fora para dentro) na pele. `pinta(p2)` devolve a cor de cada pedaço."""
    global arv
    _, n0, idx, _ = arv.find_nearest(centro)
    n = normal or n0
    fr = frente - n * frente.dot(n)
    if fr.length < 0.2:
        fr = Vector((0, 0, 1)) - n * n.z
    fr.normalize()
    ld = n.cross(fr)

    def plano(p):
        q = p - centro
        return (q.dot(fr), q.dot(ld))

    pol = aneis[0]
    raio = max(hypot(*p) for p in pol)
    ini = tabela[idx]
    if not ini.is_valid or ini[cor] != 0:
        return recusa(1)
    pilha, reg = [ini], {ini}
    while pilha:
        f = pilha.pop()
        for e in f.edges:
            for g in e.link_faces:
                if g in reg:
                    continue
                t = [plano(a.co) for a in g.verts]
                if min(abs((a.co - centro).dot(n)) for a in g.verts) > raio + 2:
                    continue
                toca = any(dentro(p, pol) for p in t) or any(dentro(p, t) for p in pol) or any(
                    cruza(t[i - 1], t[i], pol[j - 1], pol[j]) for i in range(len(t)) for j in range(len(pol)))
                if toca:
                    if g[cor] != 0 or g.normal.dot(n) < 0.12:
                        return recusa(2)
                    reg.add(g)
                    pilha.append(g)
    borda = [e for f in reg for e in f.edges if sum(g in reg for g in e.link_faces) == 1]
    lig = {}
    for e in borda:
        for a in e.verts:
            lig.setdefault(a, []).append(e.other_vert(a))
    if any(len(x) != 2 for x in lig.values()):
        return recusa(3)
    ini = next(iter(lig))
    volta, ant, at = [ini], None, ini
    while True:
        px = lig[at][0] if lig[at][0] is not ant else lig[at][1]
        if px is ini:
            break
        volta.append(px)
        ant, at = at, px
        if len(volta) > 200:
            return recusa(4)
    if len(volta) != len(lig):
        return recusa(5)
    lim = [plano(a.co) for a in volta]
    area = sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(lim, lim[1:] + lim[:1]))
    if abs(area) < 0.01 or not all(dentro(p, lim) for p in pol):
        return recusa(6)
    for i in range(len(lim)):
        for j in range(i + 2, len(lim)):
            if (j + 1) % len(lim) != i and cruza(lim[i], lim[(i + 1) % len(lim)], lim[j], lim[(j + 1) % len(lim)]):
                return recusa(7)
    co = [Vector(p) for p in lim]
    ar = [(i, (i + 1) % len(lim)) for i in range(len(lim))]
    for an in aneis:
        k = len(co)
        co += [Vector(p) for p in an]
        ar += [(k + i, k + (i + 1) % len(an)) for i in range(len(an))]
    # Vértice da pele que não encosta em contorno nenhum continua: guarda a curvatura.
    dentro_reg = {a for f in reg for a in f.verts} - set(volta)
    for a in dentro_reg:
        p = plano(a.co)
        if min((Vector(p) - q).length for q in co) > 1.5:
            co.append(Vector(p))
    nv, _, nf, ov, _, _ = delaunay_2d_cdt(co, ar, [], 0, 1e-5)
    novos = []
    for i, p in enumerate(nv):
        o = [k for k in ov[i] if k < len(volta)]
        if o:
            novos.append(volta[o[0]])
        else:
            w = centro + fr * p.x + ld * p.y
            h = arv.ray_cast(w + n * 6, -n, 14)[0]
            alvo = h if h else w
            novos.append(superficie(alvo))
    if sum(isinstance(x, bmesh.types.BMVert) for x in novos) != len(volta):
        return recusa(8)
    fs = []
    for f in nf:
        c = sum((nv[i] for i in f), Vector((0, 0))) / 3
        if dentro(c, lim):
            fs.append((f, pinta(c, aneis)))
    bmesh.ops.delete(bm, geom=list(reg), context="FACES_ONLY")
    mortos = [a for a in dentro_reg]
    novos = [x if isinstance(x, bmesh.types.BMVert) else bm.verts.new(x) for x in novos]
    for f, c in fs:
        a, b, c3 = (novos[i] for i in f)
        if (b.co - a.co).cross(c3.co - a.co).dot(n) < 0:
            b, c3 = c3, b
        g = bm.faces.new((a, b, c3))
        g[cor] = TINTA.index(c)
    for a in mortos:
        if a.is_valid and not a.link_faces:
            bm.verts.remove(a)
    for a in novos:
        if a.is_valid and not a.link_faces:
            bm.verts.remove(a)
    for e in borda:
        if e.is_valid and not e.link_faces:
            bm.edges.remove(e)
    return True


def indexar():
    global arv, tabela
    for e in [e for e in bm.edges if not e.link_faces]:
        bm.edges.remove(e)
    bm.normal_update()
    bm.faces.ensure_lookup_table()
    tabela = list(bm.faces)
    arv = BVHTree.FromBMesh(bm)


def bolha(rx, ry, n, irr=0.18, gira=0):
    f0 = random.random() * tau
    s = []
    for i in range(n):
        h = f0 + tau * i / n
        k = 1 + irr * (2 * random.random() - 1)
        x, y = rx * cos(h) * k, ry * sin(h) * k
        s.append((x * cos(gira) - y * sin(gira), x * sin(gira) + y * cos(gira)))
    return s


def cheia(c, aneis):
    return "preto" if dentro(c, aneis[0]) else "pele"


indexar()
# Nariz: couro largo em cima, em ponta para baixo, visto de frente.
frente_nariz = do_cabeca((0, 15.6, -0.6))
n_nariz = (do_cabeca((0, 1, 0.12)) - do_cabeca((0, 0, 0))).normalized()
cima_v = (do_cabeca((0, 0, 1)) - do_cabeca((0, 0, 0))).normalized()
nar = [(0.95, 1.0), (1.1, 0), (0.95, -1.0), (0.45, -2.1), (-0.35, -1.85), (-0.95, -0.8), (-1.35, -0.2), (-3.6, -0.13), (-3.6, 0.13), (-1.35, 0.2), (-0.95, 0.8), (-0.35, 1.85), (0.45, 2.1)]
print("nariz", carimbar(superficie(frente_nariz), cima_v, [nar], lambda c, a: ("nariz" if c[0] > -1.3 else "labio") if dentro(c, a[0]) else "pele", n_nariz))
indexar()

# Pintas e rosetas: sorteio com espaço mínimo, tamanho e tipo conforme o lugar.
eixo = Vector((0, 1, 0))


def zona(p):
    """tipo, raio, espaço livre. None: sem mancha."""
    x, y, z = abs(p.x), p.y, p.z
    lx, ly, lz = para_cabeca(x, y, z)
    if y > 55 and ly > -9:
        if lz > 7.4 and lx > 4.6 or ly > 8.6 or (Vector((lx, ly, lz)) - OLHO).length < 2.9:
            return None
        if lx < 2.3 and ly > 5.5 or lz < -7:
            return None
        if ly > 2 and lz > 2:
            return ("pinta", 0.62, 1.25)
        return ("pinta", 0.75 + 0.035 * max(0, 4 - ly), 1.35)
    if z < 5.5:
        return None
    if y < -52:
        return None  # a cauda tem anéis próprios
    if z < 26 or z < 36 and abs(y) > 22:
        return ("pinta", 0.95 + 0.022 * z, 1.5)
    if x < 2.6 and z > 66:
        return ("risco", 1.5, 1.5)
    if y > 29:
        return ("pinta", 1.5, 1.52)
    if z < 43:
        return ("pinta", 1.8, 1.55) if abs(y) < 24 else ("pinta", 1.5, 1.45)
    if y < -44:
        return ("pinta", 1.4, 1.45)
    return ("roseta", 3.9, 0.95)


feitas = []
candidatos = []
areas = [(f.calc_area(), [a.co.copy() for a in f.verts]) for f in bm.faces if f[cor] == 0]
total = sum(a for a, _ in areas)
for a, t in areas:
    k = a / total * 14000
    for _ in range(int(k) + (random.random() < k % 1)):
        r1, r2 = sqrt(random.random()), random.random()
        candidatos.append(t[0] * (1 - r1) + t[1] * (r1 * (1 - r2)) + t[2] * (r1 * r2))
random.shuffle(candidatos)
ordem = {"roseta": 0, "risco": 1, "pinta": 2}
lista = [(ordem[z[0]], p, z) for p in candidatos if (z := zona(p))]
lista.sort(key=lambda t: t[0])
conta = {}
passo = 0
for _, p, (tipo, r, folga) in lista:
    r *= 0.86 + 0.3 * random.random()
    alc = {"roseta": 1.12, "risco": 1.0, "pinta": 1.15}[tipo] * r
    if any((p - q).length < (alc + s) * folga for q, s in feitas):
        continue
    if tipo == "roseta":
        n = 7
        gira = random.uniform(-0.35, 0.35)
        f0 = random.random() * tau
        fora_p, dentro_p = [], []
        rx, ry = r * 1.14, r * 0.92
        falhas = set(random.sample(range(n), random.choice((1, 2, 2, 3))))
        for i in range(n):
            h = f0 + tau * i / n
            k = random.uniform(0.85, 1.12)
            g = random.uniform(0.48, 0.66)
            for l, kk in ((fora_p, k), (dentro_p, g)):
                x, y = rx * cos(h) * kk, ry * sin(h) * kk
                l.append((x * cos(gira) - y * sin(gira), x * sin(gira) + y * cos(gira)))
        aneis = [fora_p, dentro_p]
        if random.random() < 0.55:
            ox, oy = random.uniform(-0.12, 0.12) * r, random.uniform(-0.1, 0.1) * r
            aneis.append([(x + ox, y + oy) for x, y in bolha(r * 0.17, r * 0.15, 4, 0.12)])

        def pinta(c, an, f0=f0, gira=gira, falhas=falhas, n=n, fora_p=fora_p, dentro_p=dentro_p):
            if len(an) > 2 and dentro(c, an[2]):
                return "preto"
            if dentro(c, an[1]):
                return "mel"
            if dentro(c, an[0]):
                for i in falhas:
                    j = (i + 1) % n
                    if dentro(c, [fora_p[i], fora_p[j], dentro_p[j], dentro_p[i]]):
                        return "pele"
                return "preto"
            return "pele"
    elif tipo == "risco":
        aneis, pinta = [bolha(r * 1.25, r * 0.62, 6, 0.12)], cheia
    else:
        aneis, pinta = [bolha(r * 1.12, r * 0.86, 5 if r < 1.35 else 6, 0.24, random.uniform(-0.6, 0.6))], cheia
    ex = Vector((0, 0, 1)) if p.z < 34 else eixo
    if carimbar(p, ex, aneis, pinta):
        feitas.append((p, alc))
        conta[tipo] = conta.get(tipo, 0) + 1
        indexar()
print("manchas", conta, recusas)

# Anéis da cauda: corta em planos perpendiculares ao eixo dela.
eixo_cauda = [Vector((0, -50 + (y + 50) * 0.89, 56 + (z - 56) * 0.89)) for y, z in
              [(-50, 56), (-53, 55), (-56, 52), (-58, 48), (-59, 43), (-60, 38), (-61, 33), (-62, 28), (-63.5, 23), (-65, 19), (-67, 15), (-70, 12), (-73, 10.5), (-76, 10), (-79, 10.5), (-82, 12), (-84, 14), (-85.5, 16.2)]]
acum = [0]
for a, b in zip(eixo_cauda, eixo_cauda[1:]):
    acum.append(acum[-1] + (b - a).length)


def na_cauda(s):
    for i in range(len(acum) - 1):
        if s <= acum[i + 1]:
            t = (s - acum[i]) / (acum[i + 1] - acum[i])
            return eixo_cauda[i].lerp(eixo_cauda[i + 1], t), (eixo_cauda[min(i + 2, len(eixo_cauda) - 1)] - eixo_cauda[max(0, i - 1)]).normalized()
    return eixo_cauda[-1], (eixo_cauda[-1] - eixo_cauda[-2]).normalized()


faixas = [(15, 17.2), (21, 23.6), (27.5, 30.4), (34.2, 37.4), (41.2, 44.6), (48.2, 51.8), (55.6, 99)]
for s in sorted({s for f in faixas for s in f if s < 90}):
    c, t = na_cauda(s)
    fs = [f for f in bm.faces if f.calc_center_median().y < -50 and (f.calc_center_median() - c).length < 7.5]
    g = fs + list({e for f in fs for e in f.edges} | {a for f in fs for a in f.verts})
    bmesh.ops.bisect_plane(bm, geom=g, plane_co=c, plane_no=t, dist=0.25)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
marc = [na_cauda(i * 0.25) for i in range(280)]
for f in bm.faces:
    c = f.calc_center_median()
    if c.y < -52.5 and c.z < 52 and f[cor] == 0:
        s = min(range(len(marc)), key=lambda i: (marc[i][0] - c).length_squared) * 0.25
        if any(a <= s <= b for a, b in faixas):
            f[cor] = 1
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.verts.index_update()
abertas = sum(not e.is_manifold for e in bm.edges)

# ------------------------------------------------- olhos e caninos: cascas próprias, metade enterradas
def esfera(c, r, frente, faixas_cor, seg=10):
    w = frente.normalized()
    a = w.cross(Vector((0, 0, 1))).normalized()
    b = a.cross(w)
    polo = bm.verts.new(c + w * r)
    ant = None
    for ang, tinta in faixas_cor:
        s = radians(ang)
        an = [bm.verts.new(c + w * r * cos(s) + (a * cos(tau * i / seg) + b * sin(tau * i / seg)) * r * sin(s)) for i in range(seg)]
        for i in range(seg):
            q = (polo, an[i - 1], an[i]) if ant is None else (ant[i - 1], an[i - 1], an[i], ant[i])
            f = bm.faces.new(q)
            f[cor] = TINTA.index(tinta)
        ant = an
    f = bm.faces.new(ant)
    f[cor] = 1


novas = len(bm.faces)
RO = 1.75 * TAM
for s in (-1, 1):
    c = do_cabeca((s * (OLHO.x - 0.25), OLHO.y - 0.62, OLHO.z))
    olhar = do_cabeca((s * 0.36, 1, 0.02)) - do_cabeca((0, 0, 0))
    esfera(c, RO, olhar, [(15, "preto"), (50, "iris"), (66, "preto"), (95, "preto")])
bm.faces.ensure_lookup_table()


def canino(topo, ponta, r):
    w = (ponta - topo).normalized()
    a = w.orthogonal().normalized()
    b = w.cross(a)
    an = [bm.verts.new(topo + (a * cos(tau * i / 5) + b * sin(tau * i / 5)) * r) for i in range(5)]
    p = bm.verts.new(ponta)
    for i in range(5):
        bm.faces.new((an[i - 1], an[i], p))[cor] = TINTA.index("dente")
    bm.faces.new(an[::-1])[cor] = TINTA.index("dente")
    return an + [p]


for s in (-1, 1):
    canino(do_cabeca((s * 2.5, 11.5, -4.9)), do_cabeca((s * 2.35, 11.6, -7.6)), 0.55)
    INFERIOR.update(canino(do_cabeca((s * 1.95, 11.9, -6.5)), do_cabeca((s * 2.0, 11.8, -4.3)), 0.48))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.verts.index_update()
inf_idx = [a.index for a in INFERIOR if a.is_valid]

# ---------------------------------------------------------------- cor
PAL = dict(pele="d69a4e", dorso="b9752f", creme="f3e6cb", preto="211815", mel="b87334", boca="4a1a22", lingua="b8636a",
           nariz="6b3f3a", iris="d3a032", branco="fffaf0", dente="efe6cf", labio="1d1413")
RGB = {k: Vector(tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))) for k, h in PAL.items()}


def ruido(x, y, z):
    return sin(x * 0.9 + 1.7 * sin(y * 0.31)) * sin(z * 0.7 + 1.3 * sin(x * 0.4)) * 0.5 + 0.5 * sin(y * 0.53 + z * 0.37)


def pelo(p):
    x, y, z = abs(p.x), p.y, p.z
    lx, ly, lz = para_cabeca(x, y, z)
    r = ruido(x, y, z)
    claro = 0
    c = RGB["pele"].copy()
    c = c.lerp(RGB["dorso"], 0.75 * suave(62, 75, z + 1.5 * r))
    if y > 53 and ly > -8:
        d = (Vector((lx, ly, lz)) - OLHO).length
        claro = suave(-2.4, -5.2, lz + 0.8 * r - 0.12 * max(0, ly - 6))                     # queixo e garganta
        claro = max(claro, 0.95 * suave(4.6, 2.3, (Vector((lx, ly, lz)) - Vector((3.4, 11.8, -3.2))).length))  # almofada
        claro = max(claro, 0.85 * suave(2.1, 0.7, (Vector((lx, ly, lz * 1.0)) - Vector((4.6, 8.8, 5.3))).length))  # acima do olho
        claro = max(claro, 0.7 * suave(2.3, 0.9, (Vector((lx, ly, lz)) - Vector((5.2, 9.0, 0.3))).length))
        c = c.lerp(RGB["dorso"], 0.35 * suave(3.2, 1.2, lx) * suave(4, 9, ly) * suave(-1.5, 0.5, lz))
        c = c.lerp(RGB["creme"], claro)
        canto = (Vector((lx, ly, lz)) - Vector((3.25, 10.7, 1.5))).length
        c = c.lerp(RGB["preto"], 0.92 * suave(2.35, 1.6, d))
        c = c.lerp(RGB["preto"], 0.75 * suave(1.25, 0.4, canto))
        if lz > 7 and lx > 4.2:   # orelha: dentro clara, atrás preta com mancha clara
            tras = do_cabeca((0, 1, 0)) - do_cabeca((0, 0, 0))
            c = c.lerp(RGB["creme"], 0.55)
        return c
    claro = suave(42, 32, z + 2 * r) * suave(9.5, 4, x) if abs(y) > 20 else suave(43, 33, z + 2 * r)
    claro = max(claro, suave(9, 3.5, x) * suave(48, 36, z) * suave(20, 45, y))
    claro = max(claro, 0.8 * suave(9, 2, z))
    if y < -52:
        claro = 0.35 * suave(20, 8, z)
    return c.lerp(RGB["creme"], claro)


bm.verts.layers.deform.remove(bm.verts.layers.deform.verify())  # o peso da redução não pode sobrar no modelo
final = bpy.data.meshes.new("OncaNova")
bm.to_mesh(final)
tintas = [f[cor] for f in bm.faces]
bm.free()
obj = bpy.data.objects.new("OncaNova", final)
bpy.context.collection.objects.link(obj)
at = final.color_attributes.new("Cor", "BYTE_COLOR", "CORNER")
for f, t in zip(final.polygons, tintas):
    f.use_smooth = True
    nome = TINTA[t]
    for i in f.loop_indices:
        p = final.vertices[final.loops[i].vertex_index].co
        c = pelo(p) if nome == "pele" else RGB[nome]
        if nome == "pele":
            lx, ly, lz = para_cabeca(abs(p.x), p.y, p.z)
            if lz > 6.6 and lx > 4 and -8 < ly < 1:
                fr = Vector(para_cabeca(*(f.normal + OC)))
                c = RGB["creme"].lerp(RGB["dorso"], 0.42) if fr.y > 0.05 else RGB["preto"].lerp(RGB["creme"], 0.7 * suave(1.7, 0.6, (Vector((lx, 0, lz)) - Vector((7.6, 0, 9.3))).length))
        at.data[i].color_srgb = (*c, 1)
final.color_attributes.active_color = at
# Sombreamento da pele densa: o recorte das manchas não aparece na luz.
normais = []
for a in final.vertices:
    p, _, i, dist = fino.find_nearest(a.co)
    if i is None or dist > 0.25:
        normais.append(a.normal.copy())
    else:
        n = Vector()
        for k in polif[i]:
            n += nfino[k] / (0.05 + (denso.vertices[k].co - p).length)
        normais.append(n.normalized())
final.normals_split_custom_set_from_vertices(normais)
# Peso da mandíbula: embaixo da linha da boca abre inteiro; atrás do canto a pele estica aos poucos.
g = obj.vertex_groups.new(name="mandibula")
inf_idx = set(inf_idx)
sup_idx = {i for f, t in zip(final.polygons, tintas) if TINTA[t] in ("boca", "dente") for i in f.vertices} - inf_idx
for a in final.vertices:
    x, y, z = para_cabeca(*a.co)
    if a.index in inf_idx:
        w = 1
    elif a.index in sup_idx or y < -4 or z > 0 and y < CANTO:
        w = 0
    elif y > CANTO:
        w = 1 if z < labio(abs(x), y) - 0.02 else 0
    else:
        w = suave(-3.5, -7.5, z) * suave(-4, CANTO, y)
    if w > 0:
        g.add([a.index], w, "REPLACE")
for a in final.vertices:
    a.co *= 0.01
final.update()
for o in list(bpy.data.objects):
    if o is not obj:
        bpy.data.objects.remove(o)
mat = bpy.data.materials.new("Pelagem")
mat.use_nodes = True
nt = mat.node_tree
n = nt.nodes.new("ShaderNodeVertexColor")
n.layer_name = "Cor"
bs = nt.nodes["Principled BSDF"]
bs.inputs["Roughness"].default_value = 0.85
nt.links.new(n.outputs[0], bs.inputs[0])
final.materials.clear()
final.materials.append(mat)
final.calc_loop_triangles()
print("FINAL", len(final.loop_triangles), "triângulos; abertas na pele", abertas)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(SAIDA / "onca.blend"), compress=True)
lo, hi = ([f(a.co[i] * 100 for a in final.vertices) for i in range(3)] for f in (min, max))
escultura.grava_glb(SAIDA / "onca.glb")
escultura.fotografa(SAIDA, lo, hi, OC, 20)

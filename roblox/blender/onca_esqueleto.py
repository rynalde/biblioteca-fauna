"""Esqueleto e pesos da onça (saida/onca/onca.blend, de ./gerar.sh onca). Grava roblox/modelos/onca.glb e saida/roblox/onca-esqueleto.blend.

blender -b --factory-startup -P roblox/blender/onca_esqueleto.py
Contas em centímetros do modelo parado, bicho olhando para +Y. A forma e a cor não mudam, só o tamanho (TAMANHO).
"""
import bmesh, bpy, os, sys
import numpy as np
from math import cos, sin, radians
from pathlib import Path
from mathutils import Matrix, Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit

RAIZ = Path(__file__).resolve().parents[2]
BASE = Path(os.getenv("SAIDA", RAIZ / "saida")) / "onca/onca.blend"
TAMANHO = 1.12
bpy.ops.wm.open_mainfile(filepath=str(BASE))
obj = bpy.data.objects["OncaNova"]
malha = obj.data
P = np.array([v.co for v in malha.vertices], "f8") * 100

# ------------------------------------------------------------------ juntas
eixo_cauda = [Vector((0, -50 + (y + 50) * 0.89, 56 + (z - 56) * 0.89)) for y, z in
              [(-50, 56), (-53, 55), (-56, 52), (-58, 48), (-59, 43), (-60, 38), (-61, 33), (-62, 28), (-63.5, 23), (-65, 19), (-67, 15), (-70, 12), (-73, 10.5), (-76, 10), (-79, 10.5), (-82, 12), (-84, 14), (-85.5, 16.2)]]
arco = [0.0]
for a, b in zip(eixo_cauda, eixo_cauda[1:]):
    arco.append(arco[-1] + (b - a).length)
NOS_CAUDA = (0, 13, 29, 45)  # onde cada osso da cauda começa, medido ao longo dela


def na_cauda(s):
    for i in range(len(arco) - 1):
        if s <= arco[i + 1]:
            return eixo_cauda[i].lerp(eixo_cauda[i + 1], (s - arco[i]) / (arco[i + 1] - arco[i]))
    return eixo_cauda[-1]


ossos = {
    "raiz": (None, (0, -33, 54)),
    "lombo": ("raiz", (0, -9, 57)),
    "peito": ("lombo", (0, 14, 56)),
    "pescoco": ("peito", (0, 39, 57)),
    "cabeca": ("pescoco", (0, 53, 58.5), (0, 82, 55)),
    "mandibula": ("cabeca", (0, 65.5, 53), (0, 80, 48)),
    "barriga": ("lombo", (0, -4, 37)),
}
for i, s in enumerate(NOS_CAUDA):
    ossos[f"cauda{i + 1}"] = (f"cauda{i}" if i else "raiz", tuple(na_cauda(s))) + ((tuple(eixo_cauda[-1]),) if i == 3 else ())
PERNAS = {
    "f": ("peito", (10.6, 35.5, 54), (10.7, 28.5, 35), (10.45, 31.5, 10)),
    "t": ("raiz", (10.2, -32, 54), (10.8, -25.5, 35), (10.0, -38, 17.5)),
}
# Cada músculo pega emprestada parte do peso do osso pai: em repouso ele não muda nada.
MUSCULOS = {  # pai, centro, alcance, parte
    "escapula": ("peito", (11, 28, 69), (10, 14, 12), .75),
    "triceps": ("coxa_f", (15, 22, 45), (8, 9, 11), .7),
    "antebraco": ("canela_f", (14, 31, 26), (6, 8, 8), .7),
    "peitoral": ("peito", (8, 44, 46), (8, 9, 10), .7),
    "dorso": ("lombo", (9, -4, 69), (8, 20, 8), .7),
    "coxa": ("coxa_t", (15, -32, 44), (8, 12, 12), .7),
    "gemeo": ("canela_t", (12, -36, 27), (6, 8, 8), .7),
}
for lado, s in (("e", -1), ("d", 1)):
    ossos[f"orelha_{lado}"] = ("cabeca", (s * 8, 62.5, 66), (s * 8.4, 61.5, 73))
    for p, (pai, quadril, joelho, tornozelo) in PERNAS.items():
        q = lambda c: (s * c[0], c[1], c[2])
        ossos[f"coxa_{p}{lado}"] = (pai, q(quadril))
        ossos[f"canela_{p}{lado}"] = (f"coxa_{p}{lado}", q(joelho))
        ossos[f"pe_{p}{lado}"] = (f"canela_{p}{lado}", q(tornozelo), (s * 10.2, 38 if p == "f" else -30, 3))
    for nome, (pai, c, _, _) in MUSCULOS.items():
        ossos[f"musc_{nome}_{lado}"] = (pai + lado if pai[-2:] in ("_f", "_t") else pai, (s * c[0], c[1], c[2]))

    ossos[f"musc_ombro_{lado}"] = ("peito", (s * 13, 34, 50))
    ossos[f"musc_anca_{lado}"] = ("raiz", (s * 13, -31, 50))

# ------------------------------------------------------------------- pesos
nomes = list(ossos)
I = {n: i for i, n in enumerate(nomes)}
W = np.zeros((len(P), len(nomes)))


def S(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


X, Y, Z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
direita = P[:, 0] >= 0
# Coluna: cada osso entra devagar. No pescoço o plano de dobra é inclinado, para o peito não acompanhar a cabeça.
yp = Y + .38 * np.clip(Z - 57, -14, 14)
w_l, w_p, w_n, w_c = S(-25, 4, Y), S(-6, 30, Y), S(33, 47, yp), S(47.5, 58, Y + .2 * (Z - 58))
W[:, I["raiz"]] = 1 - w_l
W[:, I["lombo"]] = w_l * (1 - w_p)
W[:, I["peito"]] = w_l * w_p * (1 - w_n)
W[:, I["pescoco"]] = w_l * w_p * w_n * (1 - w_c)
W[:, I["cabeca"]] = w_l * w_p * w_n * w_c
k = .65 * S(46, 34, Z) * S(-24, -10, Y) * S(18, 6, Y)
W *= (1 - k)[:, None]
W[:, I["barriga"]] += k
# Cauda: posição ao longo do eixo.
am = np.array([na_cauda(s) for s in np.arange(0, arco[-1], .25)])
s_c = np.argmin(((P[:, None, :] - am[None]) ** 2).sum(2), axis=1) * .25
t = S(-46.5, -53.5, Y) * S(9, 5, X)
W *= (1 - t)[:, None]
resto = t
for i in range(3, 0, -1):
    q = S(NOS_CAUDA[i] - 5, NOS_CAUDA[i] + 5, s_c)
    W[:, I[f"cauda{i + 1}"]] += resto * q
    resto = resto * (1 - q)
W[:, I["cauda1"]] += resto


def dobra(a, j, b, meia):
    """0 antes da junta, 1 depois. O plano da dobra é o bissetor dos dois segmentos."""
    a, j, b = (np.array(v, "f8")[1:] for v in (a, j, b))
    n = (j - a) / np.linalg.norm(j - a) + (b - j) / np.linalg.norm(b - j)
    n /= np.linalg.norm(n)
    return S(-meia, meia, (P[:, 1:] - j) @ n)


inicial = W.copy()
livre = np.ones(len(P), bool)
for p, (pai, quadril, joelho, tornozelo) in PERNAS.items():
    baixo = np.array((tornozelo[0], tornozelo[1] + 1, 0))
    if p == "f":
        perto = (Y > 10) & (Y < 60)
        solta = S(37, 29, Z) * S(17, 22, Y) * (Y < 60)
        nucleo = solta + S(44, 37, Z) * S(19, 25, Y) * S(43, 36, Y) * S(8, 13, X)
        d1, d2 = dobra(quadril, joelho, tornozelo, 7), dobra(joelho, tornozelo, baixo, 3.6)
    else:
        perto = (Y < -8) & (Y > -46)
        solta = S(34, 26, Z) * S(-13, -19, Y) * (Y > -46)
        nucleo = solta + S(46, 38, Z) * S(-18, -24, Y) * S(-44, -38, Y) * S(8, 13, X)
        d1, d2 = dobra(quadril, joelho, tornozelo, 7), dobra(joelho, tornozelo, baixo, 5)
    # O peito e a barriga passam baixo entre as pernas: ali a pele é do tronco.
    L = np.clip(nucleo, 0, 1) * np.maximum(S(4, 9, X), S(29, 24, Z))
    livre &= ~(perto & (L > .97))
    inicial *= (1 - L)[:, None]
    for lado, meu in (("e", ~direita), ("d", direita)):
        inicial[meu, I[f"coxa_{p}{lado}"]] += (L * (1 - d1))[meu]
        inicial[meu, I[f"canela_{p}{lado}"]] += (L * d1 * (1 - d2))[meu]
        inicial[meu, I[f"pe_{p}{lado}"]] += (L * d1 * d2)[meu]
W = inicial
# Espinhaço, linha da barriga, pescoço, cabeça e cauda seguem a coluna. O resto da pele se acomoda entre eles e as pernas.
livre &= ~((Z > 69) | (X < 2) | (Y > 53) | (Y < -51))

# Pele: os pesos saem de um problema de energia, não de um palpite. Para cada aresta e cada pose do jogo, mede quanto ela
# estica ou gira diferente das vizinhas; a soma é quadrática nos pesos, e o mínimo é a pele que menos dobra e menos infla.
# As poses ficam em onca_poses.npz (regrave com GRAVAR_POSES=pasta das poses de filme.mjs).
import json
arq = Path(__file__).with_name("onca_poses.npz")
if os.getenv("GRAVAR_POSES"):
    modelo = json.loads((RAIZ / "roblox/malhas/Modelos3D.txt").read_text())["onca"]["ossos"]
    quadros = []
    for f in sorted(Path(os.environ["GRAVAR_POSES"]).glob("onca_*.txt")):
        if "morte" in f.name:
            continue
        for l in f.read_text().split("\n")[1::3]:
            quadros.append(np.array([float(x) for x in l.split(" ")[3:]])[12:12 * (len(modelo) + 1)].reshape(-1, 4, 3))
    np.savez_compressed(arq, poses=np.array(quadros, "f4"), nomes=[b[0] for b in modelo], rep=np.array([b[2:5] for b in modelo], "f4"))
dado = np.load(arq)
poses, gn, grep = dado["poses"].astype("f8"), list(dado["nomes"]), dado["rep"].astype("f8")
E = np.array([e.vertices for e in malha.edges])
usa = [n for n in nomes if not n.startswith(("musc_", "cauda", "orelha", "mandibula", "barriga"))] + [f"musc_{m}_{l}" for m in ("ombro", "anca") for l in "ed"]
# Tudo em studs e nos eixos do jogo. O espelho das poses entra junto, para os dois lados ficarem iguais.
JOGO = lambda q: np.stack([q[..., 0], q[..., 2], -q[..., 1]], -1) * .01 * TAMANHO * 3.57
meio = JOGO((P[E[:, 0]] + P[E[:, 1]]) / 2)
espelho = np.array([-1, 1, 1.0])
outro = lambda n: n[:-1] + {"e": "d", "d": "e"}[n[-1]] if n[-2:] in ("_e", "_d", "fe", "fd", "te", "td") else n
T = np.zeros((len(usa), len(E), 2 * len(poses), 3), "f4")
for k, n in enumerate(usa):
    g = gn.index(n)
    T[k, :, :len(poses)] = np.einsum("pab,ea->epb", poses[:, g, 1:], meio - grep[g]) + poses[:, g, 0]
    g = gn.index(outro(n))
    T[k, :, len(poses):] = (np.einsum("pab,ea->epb", poses[:, g, 1:], meio * espelho - grep[g]) + poses[:, g, 0]) * espelho
T -= T.mean(0)
G = np.einsum("jepc,kepc->ejk", T, T, optimize=True) / T.shape[2]
del T
comp = np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1)
areas = np.zeros(len(E))
chave = {tuple(sorted(e)): i for i, e in enumerate(E.tolist())}
for f in malha.polygons:
    for e in f.edge_keys:
        areas[chave[tuple(sorted(e))]] += f.area * 1e4
c = areas / np.maximum(comp, .15) ** 2
col = [I[n] for n in usa]
w = W[:, col].copy()
sobra = W.sum(1) - w.sum(1)      # barriga, cauda: ficam como estão
w[livre] = w[livre] / np.maximum(w[livre].sum(1), 1e-9)[:, None]
proibe = np.zeros_like(w, bool)  # osso de um lado não puxa a pele do outro
for k, n in enumerate(usa):
    if n[-1] in "ed" and outro(n) != n:
        proibe[:, k] = (P[:, 0] < 1) if n[-1] == "d" else (P[:, 0] > -1)


def simplex(v):
    u = -np.sort(-v, axis=1)
    s = np.cumsum(u, axis=1) - 1
    k = (u - s / np.arange(1, v.shape[1] + 1) > 0).sum(1)
    return np.maximum(v - (s[np.arange(len(v)), k - 1] / k)[:, None], 0)


G *= c[:, None, None]
grau = np.zeros(len(P))
forca = np.linalg.eigvalsh(G)[:, -1]
np.add.at(grau, E[:, 0], forca)
np.add.at(grau, E[:, 1], forca)
passo = .5 / np.maximum(grau, 1e-9)[:, None]
fixo = w.copy()
y, t0 = w.copy(), 1.0


def energia(w):
    d = w[E[:, 0]] - w[E[:, 1]]
    return float(np.einsum("ej,ejk,ek->", d, G, d))


antes = energia(w)
for volta in range(1500):
    d = np.einsum("ejk,ek->ej", G, y[E[:, 0]] - y[E[:, 1]])
    g = np.zeros_like(w)
    np.add.at(g, E[:, 0], d)
    np.add.at(g, E[:, 1], -d)
    n = y - passo * g
    n[proibe] = -9
    n[livre] = simplex(n[livre])
    n[~livre] = fixo[~livre]
    t1 = (1 + (1 + 4 * t0 * t0) ** .5) / 2
    y = n + (t0 - 1) / t1 * (n - w)
    if volta % 200 == 199:
        t1, y = 1.0, n.copy()
    w, t0 = n, t1
print(f"pele: energia {antes:.1f} -> {energia(w):.1f}")
# Três passes de alisamento tiram o ruído dos triângulos pequenos das manchas. O jogo guarda quatro ossos por vértice:
# corta os menores aos poucos, para o corte não virar degrau.
viz = np.bincount(E.ravel(), minlength=len(P))[:, None]
for passe in range(6):
    s = np.zeros_like(w)
    np.add.at(s, E[:, 0], w[E[:, 1]])
    np.add.at(s, E[:, 1], w[E[:, 0]])
    w[livre] = (.4 * w + .6 * s / viz)[livre]
    q = np.sort(w, axis=1)[:, -5:-4] * min(1, .4 + .2 * passe)
    q = np.maximum(w - q, 0)
    w[livre] = (q / np.maximum(q.sum(1), 1e-9)[:, None])[livre]
W[np.ix_(livre, range(len(nomes)))] = 0
W[np.ix_(livre, col)] = w[livre]
# A barriga respira: devolve a parte dela, tirada do lombo e do peito.
k = .65 * S(46, 34, Z) * S(-24, -10, Y) * S(18, 6, Y) * livre
for n in ("lombo", "peito", "raiz"):
    W[:, I["barriga"]] += k * W[:, I[n]]
    W[:, I[n]] *= 1 - k
# Olhos e dentes: rígidos. São cascas próprias.
bm = bmesh.new()
bm.from_mesh(malha)
bm.verts.ensure_lookup_table()
visto, ilhas = set(), []
for v in bm.verts:
    if v.index in visto:
        continue
    fila, ilha = [v], []
    visto.add(v.index)
    while fila:
        a = fila.pop()
        ilha.append(a.index)
        for e in a.link_edges:
            b = e.other_vert(a)
            if b.index not in visto:
                visto.add(b.index)
                fila.append(b)
    ilhas.append(ilha)
ilhas.sort(key=len, reverse=True)
abertas = sum(not e.is_manifold for e in bm.edges)
dobradas = len(P) - len({tuple(np.round(p, 4)) for p in P})
magras = sum(f.calc_area() < 1e-9 for f in bm.faces)
soltas = sum(not v.link_faces for v in bm.verts)
volume = bm.calc_volume(signed=True)
bm.free()
assert all(P[i, 1].min() > 58 for i in ilhas[1:]), "peça solta fora da cabeça"
for i in ilhas[1:]:
    W[i] = 0
    W[i, I["cabeca"]] = 1
# Mandíbula: o peso já veio pronto do modelo. Orelha: da base para a ponta.
g = obj.vertex_groups["mandibula"].index
boca = np.array([next((q.weight for q in v.groups if q.group == g), 0) for v in malha.vertices])
W *= (1 - boca)[:, None]
W[:, I["mandibula"]] += boca
a = radians(-9)
y, z = (Y - 65.5) / 1.09, (Z - 57.2) / 1.09
ly, lz = cos(a) * y + sin(a) * z, -sin(a) * y + cos(a) * z
o = S(7.4, 10.2, lz) * S(4, 5.4, X / 1.09) * (ly > -9) * (ly < .5)
W *= (1 - o)[:, None]
W[direita, I["orelha_d"]] += o[direita]
W[~direita, I["orelha_e"]] += o[~direita]
for nome, (pai, c, r, parte) in MUSCULOS.items():
    q = np.clip(1 - ((X - c[0]) / r[0]) ** 2 - ((Y - c[1]) / r[1]) ** 2 - ((Z - c[2]) / r[2]) ** 2, 0, 1)
    q = parte * q * q * (3 - 2 * q)
    for lado, meu in (("e", ~direita), ("d", direita)):
        i = I[pai + lado if pai[-2:] in ("_f", "_t") else pai]
        d = q * meu * W[:, i]
        W[:, I[f"musc_{nome}_{lado}"]] += d
        W[:, i] -= d
W /= W.sum(1)[:, None]
assert np.isfinite(W).all()

print(f"malha: {len(malha.loop_triangles) or len(malha.polygons)} triângulos, {abertas} arestas abertas, {dobradas} vértices repetidos, "
      f"{magras} faces sem área, {soltas} vértices soltos, {len(ilhas)} cascas, volume {volume:.4f} (positivo: normais para fora)")

# ------------------------------------------------------------------ gravar
for m in list(obj.vertex_groups):
    obj.vertex_groups.remove(m)
normais = [Vector(n.vector) for n in malha.corner_normals]
malha.transform(Matrix.Scale(TAMANHO, 4))
solo = min(v.co.z for v in malha.vertices)
malha.transform(Matrix.Translation((0, 0, -solo)))
# Copas.luau funde pontos na mesma posição: sem esta folga (0,003 stud) o lábio de baixo cola no de cima e a boca não abre.
iguais = {}
for v in malha.vertices:
    iguais.setdefault(tuple(round(c, 5) for c in v.co), []).append(v)
for vs in iguais.values():
    jaw = [W[v.index, I["mandibula"]] for v in vs]
    for v, w in zip(vs, jaw):
        if w - min(jaw) > .5:
            v.co.z -= .00085
malha.normals_split_custom_set(normais)
esc = lambda c: (c[0] * .01 * TAMANHO, c[1] * .01 * TAMANHO, c[2] * .01 * TAMANHO - solo)
ossos = {n: (v[0],) + tuple(esc(c) for c in v[1:]) for n, v in ossos.items()}
ordem = {}
while len(ordem) < len(ossos):  # pai antes do filho
    for n, v in ossos.items():
        if n not in ordem and (v[0] is None or v[0] in ordem):
            ordem[n] = v
obj.name = malha.name = "corpo"
obj["ao"] = 1  # a cor aprovada já é a final: o importador não escurece por cima
for c in list(malha.color_attributes):
    if c.name != "Cor":
        malha.color_attributes.remove(c)
kit.PARTES["quadrupede"] = ("corpo",)
linhas = iter(W)  # exportar_vivo pergunta na ordem dos vértices; há lábios no mesmo ponto com pesos diferentes
kit.exportar_vivo("onca", "quadrupede", 9999, ordem, {"corpo": lambda p: dict(zip(nomes, next(linhas)))}, foto=False, ao=False)
bpy.context.preferences.filepaths.save_version = 0
saida = Path(os.getenv("SAIDA", RAIZ / "saida")) / "roblox"
saida.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(saida / "onca-esqueleto.blend"), compress=True)

"""Kit do Roblox para o Blender: veste um bicho num esqueleto e grava o GLB que roblox/importar.mjs lê.

Metros, Z para cima, bicho olhando para +Y e com a direita dele em +X, pé no chão em z = 0 e centro em x = y = 0.
A cor mora nos vértices (atributo "Cor"); as UVs são opcionais. roblox/importar.mjs leva o GLB para roblox/malhas.
"""
import math, os, sys
import bpy, bmesh
from mathutils import Vector, Matrix, Euler, Quaternion

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
LIMITE = 11.8  # metros da origem: o formato da malha não guarda mais do que isso
PARTES = {
    'quadrupede': ('corpo', 'cabeca', 'cauda', 'perna_fe', 'perna_fd', 'perna_te', 'perna_td'),
    'ave': ('corpo', 'cabeca', 'cauda', 'asa_e', 'asa_d', 'perna_e', 'perna_d'),
}


def novo():
    """Cena vazia. Chame antes de cada modelo."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat = bpy.data.materials.new('Cor')
    mat.use_nodes = True
    n = mat.node_tree
    cor = n.nodes.new('ShaderNodeVertexColor')
    cor.layer_name = 'Cor'
    bsdf = next(x for x in n.nodes if x.type == 'BSDF_PRINCIPLED')
    bsdf.inputs['Roughness'].default_value = 0.9
    n.links.new(cor.outputs['Color'], bsdf.inputs['Base Color'])


def rgb(cor):
    if isinstance(cor, str):
        cor = cor.lstrip('#')
        return tuple(int(cor[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return tuple(cor[:3])


def misturar(a, b, t):
    a, b, t = rgb(a), rgb(b), max(0, min(1, t))
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def pintar(obj, cor):
    """`cor` é um hex ou f(centro_da_face, normal) -> hex/rgb, em coordenadas do objeto. Cor chapada por face."""
    m = obj.data
    at = m.color_attributes.get('Cor') or m.color_attributes.new('Cor', 'BYTE_COLOR', 'CORNER')
    for p in m.polygons:
        c = rgb(cor(p.center, p.normal) if callable(cor) else cor)
        for i in p.loop_indices:
            at.data[i].color_srgb = (*c, 1)
    m.color_attributes.active_color = at
    if not m.materials:
        m.materials.append(bpy.data.materials['Cor'])
    return obj


def malha(nome, vertices, faces, cor='FFFFFF'):
    """Malha a partir de listas. Faces no sentido anti-horário vistas de fora."""
    m = bpy.data.meshes.new(nome)
    m.from_pydata([tuple(v) for v in vertices], [], faces)
    m.validate()
    o = bpy.data.objects.new(nome, m)
    bpy.context.collection.objects.link(o)
    return pintar(o, cor)


def _de_bmesh(nome, bm, cor):
    m = bpy.data.meshes.new(nome)
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(nome, m)
    bpy.context.collection.objects.link(o)
    return pintar(o, cor)


def ovo(centro, tam, cor, giro=(0, 0, 0), seg=10, aneis=6):
    """Elipsoide: `tam` é o tamanho inteiro em x, y, z; `giro` em graus."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=aneis, radius=0.5)
    bm.transform(Matrix.LocRotScale(Vector(centro), Euler([math.radians(g) for g in giro]), Vector(tam)))
    return _de_bmesh('ovo', bm, cor)


def caixa(centro, tam, cor, giro=(0, 0, 0), chanfro=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bm.transform(Matrix.Diagonal((*tam, 1)))
    if chanfro > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=chanfro, segments=1, affect='EDGES')
    bm.transform(Matrix.LocRotScale(Vector(centro), Euler([math.radians(g) for g in giro]), None))
    return _de_bmesh('caixa', bm, cor)


def tubo(caminho, raios, cor, lados=8, tampas=True):
    """Tubo por um caminho. Cada raio é um número ou (lado, cima). Bom para corpo, perna, pescoço, galho e tronco."""
    pts = [Vector(p) for p in caminho]
    if not isinstance(raios, (list, tuple)):
        raios = [raios] * len(pts)
    assert len(raios) == len(pts), 'um raio por ponto'
    vs, fs, lado = [], [], None
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if lado is None:
            lado = Vector((1, 0, 0)) if abs(t.x) < 0.9 else Vector((0, 1, 0))
        lado = (lado - t * lado.dot(t)).normalized()
        cima = lado.cross(t)
        r = raios[i]
        ra, rb = r if isinstance(r, (list, tuple)) else (r, r)
        for j in range(lados):
            a = 2 * math.pi * j / lados
            vs.append(p + lado * (math.cos(a) * ra) + cima * (math.sin(a) * rb))
    n = len(pts)
    for i in range(n - 1):
        for j in range(lados):
            k = (j + 1) % lados
            fs.append((i * lados + j, (i + 1) * lados + j, (i + 1) * lados + k, i * lados + k))
    if tampas:
        fs.append(tuple(range(lados)))
        fs.append(tuple((n - 1) * lados + j for j in reversed(range(lados))))
    o = malha('tubo', vs, fs, cor)
    return virar_para_fora(o, cor)


def virar_para_fora(obj, cor=None):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()
    return pintar(obj, cor) if cor is not None else obj


def folha(pontos, cor, espessura=0.0):
    """Placa plana (folha, pena, orelha, nadadeira) pelo contorno em ordem. O jogo mostra os dois lados de planta;
    em bicho, dê espessura."""
    o = malha('folha', pontos, [tuple(range(len(pontos)))], cor)
    if espessura > 0:
        md = o.modifiers.new('esp', 'SOLIDIFY')
        md.thickness, md.offset = espessura, 0
        _aplicar(o)
    return o


def _aplicar(o):
    dep = bpy.context.evaluated_depsgraph_get()
    m = bpy.data.meshes.new_from_object(o.evaluated_get(dep))
    o.modifiers.clear()
    o.data = m


def espelhar(obj):
    """Cópia espelhada em x (perna, orelha, asa do outro lado)."""
    o = obj.copy()
    o.data = obj.data.copy()
    bpy.context.collection.objects.link(o)
    o.data.transform(Matrix.Diagonal((-1, 1, 1, 1)))
    o.data.flip_normals()
    return o


def juntar(nome, objs, pivo=(0, 0, 0), quina=24):
    """Une os pedaços numa peça só, com a origem na junta `pivo`. Quinas abaixo de `quina` graus ficam suaves."""
    bm = bmesh.new()
    for o in objs:
        o.data.transform(o.matrix_world)
        o.matrix_world = Matrix.Identity(4)
        bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.transform(Matrix.Translation(-Vector(pivo)))
    m = bpy.data.meshes.new(nome)
    bm.to_mesh(m)
    bm.free()
    m.materials.append(bpy.data.materials['Cor'])
    for p in m.polygons:
        p.use_smooth, p.material_index = True, 0
    m.set_sharp_from_angle(angle=math.radians(quina))
    m.color_attributes.active_color = m.color_attributes['Cor']
    for o in objs:
        bpy.data.objects.remove(o)
    r = bpy.data.objects.new(nome, m)
    r.location = pivo
    bpy.context.collection.objects.link(r)
    return r


def triangulos():
    return sum(len(o.data.polygons) for o in bpy.context.scene.objects if o.type == 'MESH')


def _caixa_da_cena():
    mn, mx = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for o in bpy.context.scene.objects:
        if o.type == 'MESH':
            for v in o.data.vertices:
                q = o.location + v.co
                mn, mx = Vector(map(min, mn, q)), Vector(map(max, mx, q))
    return mn, mx


def _conferir(nome, tipo, teto):
    nomes = {o.name for o in bpy.context.scene.objects if o.type == 'MESH'}
    erros = []
    if tipo in PARTES and nomes != set(PARTES[tipo]):
        erros.append(f'partes: faltam {sorted(set(PARTES[tipo]) - nomes)}, sobram {sorted(nomes - set(PARTES[tipo]))}')
    if tipo not in PARTES and len(nomes) != 1:
        erros.append(f'objeto deve ter uma peça só, tem {sorted(nomes)}')
    t = triangulos()
    if t > teto:
        erros.append(f'{t} triângulos, teto {teto}')
    mn, mx = _caixa_da_cena()
    if max(map(abs, (*mn, *mx))) > LIMITE:
        erros.append(f'passa de {LIMITE} m da origem')
    if tipo in PARTES and abs(mn.z) > 0.03:
        erros.append(f'pé em z = {mn.z:.2f}, devia ser 0')
    if erros:
        raise SystemExit(f'ERRO {nome}: ' + '; '.join(erros))
    tam = mx - mn
    print(f'OK {nome}: {t} triângulos, {tam.x:.2f} x {tam.y:.2f} x {tam.z:.2f} m (largura, comprimento, altura)')


def _foto(caminho, lado=420, margem=0.92):
    """Quatro vistas lado a lado: lateral, frente, três quartos e costas em três quartos."""
    c = bpy.context.scene
    c.render.engine = 'CYCLES'
    c.cycles.device, c.cycles.samples, c.cycles.use_denoising = 'CPU', 12, False
    c.cycles.max_bounces = 2
    c.render.threads_mode, c.render.threads = 'FIXED', 4  # três modeladores dividem a máquina
    c.render.resolution_x = c.render.resolution_y = lado
    c.view_settings.view_transform = 'Standard'
    w = c.world or bpy.data.worlds.new('Mundo')
    c.world = w
    w.use_nodes = True
    fundo = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND')
    fundo.inputs[0].default_value, fundo.inputs[1].default_value = (0.75, 0.78, 0.8, 1), 0.75
    sol = bpy.data.objects.new('Sol', bpy.data.lights.new('Sol', 'SUN'))
    sol.data.energy, sol.rotation_euler = 2.6, Euler((math.radians(42), 0, math.radians(35)))
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam'))
    cam.data.type = 'ORTHO'
    c.collection.objects.link(sol)
    c.collection.objects.link(cam)
    c.camera = cam
    mn, mx = _caixa_da_cena()
    meio, diag = (mn + mx) / 2, (mx - mn).length
    cam.data.clip_end = 200
    fotos = []
    # O bicho olha para +Y. Lateral: visto da direita dele, com a cabeça à direita da foto.
    for i, (az, el) in enumerate([(0, 0), (90, 0), (50, 22), (-130, 22)]):
        a, e = math.radians(az), math.radians(el)
        d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
        cam.location = meio + d * 60
        cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        cam.data.ortho_scale = max(diag * margem, 0.1)
        c.render.filepath = f'{caminho}.{i}.png'
        bpy.ops.render.render(write_still=True)
        fotos.append(c.render.filepath)
    import subprocess
    subprocess.run(['magick', *fotos, '+append', caminho], check=True)
    for f in fotos:
        os.remove(f)
    for o in (sol, cam):
        bpy.data.objects.remove(o)


def _adesivos(m):
    """Ilhas abertas de uma pele (pintura, penas) não fazem sombra no corpo."""
    bm = bmesh.new()
    bm.from_mesh(m)
    fila = [v for v in bm.verts if v.is_boundary]
    ilhas = set(fila)
    while fila:
        v = fila.pop()
        for e in v.link_edges:
            u = e.other_vert(v)
            if u not in ilhas:
                fila.append(u)
                ilhas.add(u)
    pontos = {v.index: v.co.copy() for v in ilhas}
    bm.free()
    return pontos


def _ao_pele(m, ao, piso, forca):
    # Média no vértice e um passe nos vizinhos. A luz não muda de repente
    # entre duas faces que só têm normais diferentes na quina.
    vizinhos = [[] for _ in m.vertices]
    valores = [[] for _ in m.vertices]
    for e in m.edges:
        a, b = e.vertices
        vizinhos[a].append(b)
        vizinhos[b].append(a)
    for l, v in zip(m.loops, ao):
        if v > .04:
            valores[l.vertex_index].append(v)
    luz = [sum(a)/len(a) if a else None for a in valores]
    saida = []
    for v in m.vertices:
        i = v.index
        perto = [luz[j] for j in vizinhos[i] if luz[j] is not None]
        media = sum(perto)/len(perto) if perto else 1
        valor = .55*luz[i] + .45*media if luz[i] is not None else media
        # O ventre recebe menos céu mesmo longe do chão. Limita o contraste do pelo.
        sombra = max(1-valor, -.32*v.normal.z)
        saida.append(max(piso, 1-min(.20, forca*sombra)))
    cor = m.color_attributes['Cor']
    for l in m.loops:
        r, g, b, a = cor.data[l.index].color_srgb
        k = saida[l.vertex_index]
        cor.data[l.index].color_srgb = (r*k, g*k, b*k, a)


def assar_ao(forca=0.6, piso=0.45, chao=True, alcance=0.3, amostras=64):
    """Oclusão assada nos vértices: a camada "AO" sai do Cycles e multiplica a "Cor". `exportar` e `exportar_vivo` já chamam.
    `forca`: quanto escurece (0 a 1). `piso`: o mais escuro que a oclusão chega. `chao`: a base escurece junto do solo.
    `alcance`: até onde um canto faz sombra, em parte do tamanho do modelo."""
    c = bpy.context.scene
    objs = [o for o in c.objects if o.type == 'MESH']
    c.render.engine = 'CYCLES'
    c.cycles.device, c.cycles.samples = 'CPU', amostras
    c.render.threads_mode, c.render.threads = 'FIXED', 4
    c.world = c.world or bpy.data.worlds.new('Mundo')
    mn, mx = _caixa_da_cena()
    c.world.light_settings.distance = max((mx - mn).length * alcance, 0.02)
    solo = None
    if chao:
        bpy.ops.mesh.primitive_plane_add(size=(mx - mn).length * 6, location=(0, 0, mn.z - 0.002))
        solo = bpy.context.object
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        m = o.data
        at = m.color_attributes.get('AO') or m.color_attributes.new('AO', 'FLOAT_COLOR', 'CORNER')
        m.color_attributes.active_color = at
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        vivo = o.vertex_groups.get('raiz') is not None and o.vertex_groups.get('cabeca') is not None
        salvo = _adesivos(m) if vivo else {}
        try:
            if salvo:
                for i, p in salvo.items():
                    m.vertices[i].co = p + Vector((0, 0, 3*(mx-mn).length))
                m.update()
            bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
        finally:
            if salvo:
                for i, p in salvo.items():
                    m.vertices[i].co = p
                m.update()
        o.select_set(False)
        at, cor = m.color_attributes['AO'], m.color_attributes['Cor']
        ao = [at.data[i].color[0] for i in range(len(m.loops))]
        if vivo:
            _ao_pele(m, ao, piso, forca)
        else:
            # Vértice enterrado em outra peça sai preto e mancharia a face que aparece: vale a média dos vizinhos à vista.
            soma, vistos = {}, {}
            for l in m.loops:
                if ao[l.index] > 0.04:
                    soma[l.vertex_index] = soma.get(l.vertex_index, 0) + ao[l.index]
                    vistos[l.vertex_index] = vistos.get(l.vertex_index, 0) + 1
            for f in m.polygons:
                bons = [soma[v] / vistos[v] for v in f.vertices if v in vistos]
                for i in f.loop_indices:
                    v = ao[i] if ao[i] > 0.04 else (sum(bons) / len(bons) * 0.85 if bons else 1)
                    k = max(piso, 1 - forca * (1 - min(1, v)))
                    r, g, b, a = cor.data[i].color_srgb
                    cor.data[i].color_srgb = (r * k, g * k, b * k, a)
        m.color_attributes.remove(at)
        m.color_attributes.active_color = m.color_attributes['Cor']
        o['ao'] = 1  # importar.mjs não soma a oclusão barata por cima
    if solo:
        bpy.data.objects.remove(solo)


def gravar_glb(nome, selecao=False):
    alvo = os.path.join(RAIZ, 'roblox', 'modelos', nome + '.glb')
    bpy.ops.export_scene.gltf(filepath=alvo, use_selection=selecao, export_format='GLB', export_yup=True, export_apply=False,
                              export_vertex_color='NAME', export_vertex_color_name='Cor', export_all_vertex_colors=False, export_animations=False,
                              export_materials='EXPORT', export_texcoords=True, export_extras=True)


def exportar(nome, tipo, teto, foto=True, ao=None):
    """Confere, assa a oclusão, grava roblox/modelos/<nome>.glb e a foto saida/roblox/<nome>.png.
    `tipo`: 'quadrupede', 'ave' ou 'objeto'. `teto`: máximo de triângulos. `ao`: opções de assar_ao, ou False para não assar."""
    _conferir(nome, tipo, teto)
    if ao is not False:
        assar_ao(**(ao or {}))
    gravar_glb(nome)
    if foto:
        _foto(os.path.join(RAIZ, 'saida', 'roblox', nome + '.png'))


# CORPO VIVO ---------------------------------------------------------------------------------------------------------
# Um bicho vira uma malha só, vestida num esqueleto. Todo osso nasce alinhado ao mundo: girar um osso em X, Y ou Z
# é girar nos eixos do bicho (X para a direita, Y para a frente, Z para cima), no Blender e no jogo.
OSSOS = {
    'quadrupede': ('raiz', 'lombo', 'peito', 'pescoco', 'cabeca', 'mandibula', 'cauda1', 'orelha_e', 'orelha_d', 'barriga',
                   'musc_ombro_e', 'musc_ombro_d', 'musc_anca_e', 'musc_anca_d',
                   *(f'{o}_{q}' for q in ('fe', 'fd', 'te', 'td') for o in ('coxa', 'canela', 'pe'))),
    'ave': ('raiz', 'peito', 'pescoco1', 'pescoco2', 'cabeca', 'mandibula', 'cauda1', 'musc_peito',
            *(f'{o}_{l}' for l in 'ed' for o in ('asa1', 'asa2', 'asa3', 'coxa', 'canela', 'pe'))),
}


def _lado(osso):
    f = osso.rsplit('_', 1)
    return 0 if len(f) == 1 else {'e': -1, 'd': 1}.get(f[1][-1], 0)


def exportar_vivo(nome, tipo, teto, ossos, pesos, poses=None, foto=True, ao=None):
    """Confere as partes, junta tudo numa malha com esqueleto, grava o GLB e as fotos.
    `ossos`: {osso: (pai ou None, (x, y, z))}, na posição da junta, pai antes do filho; um terceiro valor (x, y, z) diz onde
        o osso termina quando ele não tem filho (ponta do focinho, da cauda, da asa).
    `pesos`: {parte: [ossos que mandam nela]} ou {parte: ([ossos], dureza)}. Cada vértice divide o peso pela distância até o
        segmento de cada osso. Dureza 3 dobra macio; 6 dobra só junto da junta. Também aceita f(ponto) -> {osso: peso}.
    `poses`: {nome da pose: {osso: (rx, ry, rz)}} em graus, ou ((rx, ry, rz), (dx, dy, dz)). Vão para saida/roblox/<nome>_poses.png."""
    _conferir(nome, tipo, teto)
    faltam = [o for o in OSSOS[tipo] if o not in ossos]
    if faltam:
        raise SystemExit(f'ERRO {nome}: faltam ossos {faltam}')
    if len(ossos) > 48:
        raise SystemExit(f'ERRO {nome}: {len(ossos)} ossos, teto 48')
    juntas = {o: Vector(v[1]) for o, v in ossos.items()}
    fins = {}
    for o, v in ossos.items():
        filhos = [juntas[f] for f, w in ossos.items() if w[0] == o and not f.startswith(('musc', 'barriga', 'orelha', 'asa1', 'coxa'))]
        fins[o] = [Vector(v[2])] if len(v) > 2 else filhos or [juntas[o]]

    def distancia(p, o):
        a, melhor = juntas[o], 1e9
        for b in fins[o]:
            ab = b - a
            t = max(0, min(1, (p - a).dot(ab) / ab.length_squared)) if ab.length_squared > 1e-9 else 0
            melhor = min(melhor, (p - a - ab * t).length)
        return melhor

    escala = max((juntas['cabeca'] - juntas['raiz']).length, 0.05)
    partes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    for ob in partes:
        regra = pesos[ob.name]
        grupos = {o: ob.vertex_groups.new(name=o) for o in ossos}
        for v in ob.data.vertices:
            p = v.co + ob.location
            if callable(regra):
                w = dict(regra(p))
            else:
                lista, dureza = regra if isinstance(regra, tuple) else (regra, 4)
                w = {}
                for o in lista:
                    if _lado(o) * p.x < -0.004:
                        continue
                    w[o] = 1 / (distancia(p, o) / escala + 0.02) ** dureza
            w = sorted(w.items(), key=lambda q: -q[1])[:4]
            soma = sum(q for _, q in w)
            if not soma:
                raise SystemExit(f'ERRO {nome}: vértice de {ob.name} sem osso em {tuple(p)}')
            w = [(o, q / soma) for o, q in w if q / soma > 0.04]
            soma = sum(q for _, q in w)
            for o, q in w:
                grupos[o].add([v.index], q / soma, 'REPLACE')
        ob.data.transform(Matrix.Translation(ob.location))
        ob.location = (0, 0, 0)
    ctx = bpy.context
    for o in ctx.scene.objects:
        o.select_set(o.type == 'MESH')
    ctx.view_layer.objects.active = partes[0]
    bpy.ops.object.join()
    corpo = ctx.view_layer.objects.active
    corpo.name = corpo.data.name = 'corpo'
    if ao is not False:
        assar_ao(**{'forca': 0.45, 'piso': 0.6, **(ao or {})})
    arm = bpy.data.objects.new('Esqueleto', bpy.data.armatures.new('Esqueleto'))
    ctx.collection.objects.link(arm)
    ctx.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    for o, v in ossos.items():
        b = arm.data.edit_bones.new(o)
        b.head, b.tail, b.roll = juntas[o], juntas[o] + Vector((0, 0.03, 0)), 0
        if v[0]:
            b.parent = arm.data.edit_bones[v[0]]
    bpy.ops.object.mode_set(mode='OBJECT')
    corpo.parent = arm
    corpo.modifiers.new('Esqueleto', 'ARMATURE').object = arm
    alvo = os.path.join(RAIZ, 'roblox', 'modelos', nome + '.glb')
    bpy.ops.export_scene.gltf(filepath=alvo, export_format='GLB', export_yup=True, export_apply=False, export_skins=True,
                              export_vertex_color='NAME', export_vertex_color_name='Cor', export_all_vertex_colors=False, export_animations=False,
                              export_materials='EXPORT', export_texcoords=False, export_extras=True)
    print(f'OK {nome}: {len(ossos)} ossos')
    if not foto:
        return
    fotos = os.path.join(RAIZ, 'saida', 'roblox')
    _foto(os.path.join(fotos, nome + '.png'), margem=1.05)
    linhas = []
    for pose, giros in (poses or {}).items():
        for b in arm.pose.bones:
            b.rotation_mode, b.rotation_euler, b.location = 'XYZ', (0, 0, 0), (0, 0, 0)
        for o, g in giros.items():
            r, d = g if isinstance(g[0], (tuple, list)) else (g, (0, 0, 0))
            arm.pose.bones[o].rotation_euler = [math.radians(q) for q in r]
            arm.pose.bones[o].location = d
        ctx.view_layer.update()
        f = os.path.join(fotos, f'{nome}.{pose}.tmp.png')
        _foto(f, 300, 0.95)
        linhas.append(f)
    if linhas:
        import subprocess
        subprocess.run(['magick', *linhas, '-append', os.path.join(fotos, nome + '_poses.png')], check=True)
        for f in linhas:
            os.remove(f)

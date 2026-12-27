"""Cópias em .fbx para o Import 3D do Studio: 1 unidade = 1 stud, frente em -Y, base em Z = 0. Grava roblox/fbx/<bicho>.fbx.

blender -b --factory-startup -P roblox/blender/fbx.py -- [bicho ...]
Lê saida/<bicho>/<bicho>.blend (./gerar.sh). A onça sai com esqueleto, de saida/roblox/onca-esqueleto.blend (onca_esqueleto.py).
"""
import bpy, os, sys
from math import pi
from pathlib import Path
from mathutils import Matrix, Vector

METRO = 3.57
RAIZ = Path(__file__).resolve().parents[2]
SAIDA = Path(os.getenv("SAIDA", RAIZ / "saida"))
pasta = RAIZ / "roblox/fbx"
pasta.mkdir(parents=True, exist_ok=True)
bichos = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def caixa(ob):
    v = [ob.matrix_world @ p.co for p in ob.data.vertices]
    return [Vector(f(p[i] for p in v) for i in range(3)) for f in (min, max)]


for nome in bichos or sorted(p.stem for p in (RAIZ / "modelos").glob("*.glb")):
    # Traz os objetos para uma cena sem arquivo: aberto direto, o .blend deixaria o caminho desta máquina escrito no .fbx.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(str(SAIDA / ("roblox/onca-esqueleto.blend" if nome == "onca" else f"{nome}/{nome}.blend"))) as (de, para):
        para.objects = [o for o in de.objects if o in ("corpo", "Esqueleto", nome)]
    for o in para.objects:
        bpy.context.scene.collection.objects.link(o)
    corpo = next(o for o in bpy.data.objects if o.type == "MESH")
    arm = next((o for o in bpy.data.objects if o.type == "ARMATURE"), None)
    if arm:
        arm.data.pose_position = "REST"
    bpy.context.view_layer.update()
    giro = Matrix.Rotation(pi, 4, "Z") @ Matrix.Scale(METRO, 4)
    mundos = {o: giro @ o.matrix_world for o in (corpo, arm) if o}
    corpo.parent = None
    normais = [Vector(n.vector) for n in corpo.data.corner_normals]
    rot = mundos[corpo].to_3x3().normalized()
    for o, m in mundos.items():
        o.data.transform(m)
        o.matrix_world = Matrix.Identity(4)
    corpo.data.normals_split_custom_set([rot @ n for n in normais])
    corpo.name = corpo.data.name = "Body"
    if arm:
        corpo.parent = arm
        arm.name = arm.data.name = "Esqueleto"
        arm.data.pose_position = "POSE"
    faces = sum(len(p.vertices) - 2 for p in corpo.data.polygons)
    antes = caixa(corpo)
    bpy.ops.object.select_all(action="DESELECT")
    for o in mundos:
        o.select_set(True)
    arq = pasta / f"{nome}.fbx"
    bpy.ops.export_scene.fbx(filepath=str(arq), use_selection=True, object_types={"ARMATURE", "MESH"}, add_leaf_bones=False, bake_anim=False,
                             colors_type="SRGB", mesh_smooth_type="OFF", axis_forward="-Z", axis_up="Y", apply_scale_options="FBX_SCALE_ALL")
    # Confere o arquivo lido de volta, não a cena que o gerou.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(arq))
    corpo = next(o for o in bpy.data.objects if o.type == "MESH")
    ossos = next((len(o.data.bones) for o in bpy.data.objects if o.type == "ARMATURE"), 0)
    bpy.context.view_layer.update()
    depois = caixa(corpo)
    lidas = sum(len(p.vertices) - 2 for p in corpo.data.polygons)
    assert lidas == faces and all((a - b).length < .01 for a, b in zip(antes, depois)) and corpo.data.color_attributes, f"{nome}: o .fbx voltou diferente"
    print(f"FBX {nome}: {lidas} triângulos, {ossos} ossos, {[round(x, 2) for x in depois[1] - depois[0]]} studs")

"""Ações da onça. Eixos do jogo, em graus e centímetros. Executar no Blender."""
import bpy, math, json
from pathlib import Path
from mathutils import Matrix, Euler, Vector
root=Path(__file__).resolve().parents[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(root/'roblox/modelos/onca.glb'))
rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
rig.animation_data_create()
# Quatro poses por gesto: entrada, carga, transferência e saída.
# bacia (altura, inclinação), lombo, peito, nuca, queixo, guinada, mão, tensão anterior/posterior.
N=(0,0,0,0,0,0,0,0,0,0)
C=(-10,6,-10,-5,-4,0,0,9,2,5)
S=(16,12,-13,-6,-6,-28,0,48,0,2)
K=(2,-5,5,-4,6,0,0,34,4,0)
P=(-9,-5,8,-6,7,0,0,8,6,1)
D=(-30,2.5,-1,0,8,0,0,0,0,0)
Z=(-30,2.5,-3,-4,-17,0,0,0,0,0)
A=(1,2,-3,3,8,0,-8,0,1,1)
H=(-3,1,-2,-3,4,-21,4,0,2,2)
def turn(side):
 return [(0,0,0,0,0,0,side*x,0,1,1) for x in (3,18,27,10)]
# Décimo primeiro valor: quanto a bacia recua (+) ou avança (-), em cm. As solas ficam onde estão.
G=(-9,3,-5,0,3,-9,0,0,2,3,12)
def paw(side):
 return [G,(-8,9,2,1,3,-16,-side*16,side*26,3,4,11),(-1,5,6,-4,1,-15,side*17,side*61,4,1,-9),(-8,-2,4,-3,4,-6,side*5,8,4,1,3)]
actions={
 'parada':[N,(.9,1,-1,0,2,0,3,0,1,0),N,(-.5,0,0,0,-1,0,-2,0,0,0)],
 'anda':[(-2,2,-2,-1,0,0,4,0,2,1),(-4,-1,1,0,1,0,2,0,0,2),(-2,2,-2,-1,0,0,-4,0,2,1),(-4,-1,1,0,1,0,-2,0,0,2)],
 'trote':[(-5,3,-5,1,1,0,3,0,3,2),(-1,0,1,-2,1,0,1,0,1,1),(-5,3,-5,1,1,0,-3,0,3,2),(-1,0,1,-2,1,0,-1,0,1,1)],
 'galope':[(-7,4,-7,0,2,0,0,0,4,0),(-3,11,-16,-3,6,0,0,0,1,3),(-6,4,-7,-1,3,0,0,0,0,5),(2,-2,5,-3,-1,0,0,0,0,1)],
 'arrancar':[N,C,(-3,7,-8,-1,-4,0,0,16,1,4),N],
 'frear':[N,P,(-4,-3,4,1,3,0,0,0,3,0),N],
 'virarE':turn(1),'virarD':turn(-1),'circular':[G,(-10.5,3,-5,-1,3,-12,2,0,3,2,13),G,(-10.5,3,-5,-1,3,-7,-2,0,2,3,11)],

 'espreitar':[(-14,2,-4,-4,-5,0,x,0,2,2) for x in (4,1,-4,-1)],
 'preparar':[N,C,C,C],'saltar':[C,S,S,K],'contato':[K,K,P,P],
 'pousar':[K,P,(-4,-2,3,-3,4,0,0,0,3,0),N],
 'derrapar':[P,(-8,-7,8,-5,8,0,16,9,5,1),H,N],
 'recompor':[P,H,A,N],'recuar':[N,H,(-5,4,-2,2,3,-9,8,0,2,3),N],
 'alerta':[N,A,A,N],'rosnar':[A,H,(-3,0,0,0,6,-27,0,0,2,1),A],
 'beber':[(-7,-5,-5,-10,-32,x,0,0,3,1) for x in (0,-7,-3,0)],
 'comer':[(-5,-4,-4,-9,-29,x,y,0,3,1) for x,y in [(0,3),(-16,1),(-4,-4),(-8,-1)]],
 'deitar':[N,C,(-19,0,0,-2,5,0,0,0,3,1),D],
 'repouso':[D,(-29.6,2.5,-1,0,9,0,3,0,0,0),D,(-30,2.5,-1,0,7,0,-3,0,0,0)],
 'dormir':[Z,(-29.7,2.5,-3,-4,-16,0,0,0,0,0),Z,Z],
 'levantar':[D,(-16,7,-6,5,-5,0,6,15,4,1),C,N],
 'arranhar':[(0,34,-2,0,-21,-10,4,x,2,4) for x in (24,55,27,4)],
 'pancada':[N,(-6,-6,6,-3,5,-13,18,4,2,2),H,N],
 'esquerda':paw(-1),'direita':paw(1),'mordida':[G,(-11,7,-8,3,2,-24,0,9,2,5,14),(-3,-2,4,-6,5,-33,0,7,4,2,-10),(-7,-1,2,-2,4,-4,0,8,3,1,2)],
 'investida':[C,(-4,7,-9,-4,-5,-9,0,10,1,4),S,K]}
# Transformar a pose ortogonal do jogo no espaço de repouso individual de cada osso.
B=rig.matrix_world.to_3x3().normalized().inverted() @ Matrix(((1,0,0),(0,0,-1),(0,1,0)))
basis={b.name:b.bone.matrix_local.to_3x3().inverted()@B for b in rig.pose.bones}
bones=json.loads((root/'roblox/malhas/Modelos3D.txt').read_text())['onca']['ossos']
slots={b[0]:i*6 for i,b in enumerate(bones)}
out=['-- Gerado por acoes_onca.py na ordem de Modelos3D. Canal e quatro valores.', 'local clips={}']
for name,keys in actions.items():
 action=bpy.data.actions.new(name)
 action.use_fake_user=True
 rig.animation_data.action=action
 rows={}
 for i,(y,a,l,c,n,j,w,f,front,back,*recua) in enumerate(keys):
    R={'raiz':(a,-w*.32,w*.17),'lombo':(l,w*.38,0),'peito':(c,w*.46,-w*.3),'pescoco':(n*.68,w*.49,0),'cabeca':(n*.32,w*.24,0),'mandibula':(j,0,0)}
    T={'raiz':(w*.12,y,recua[0] if recua else 0),'barriga':(0,-1-y*.12,0)}
    for q in range(1,5): R['cauda'+str(q)]=(-a*.22,-w*.22,0)
    for side,sign in [('e',-1),('d',1)]:
        R['orelha_'+side]=(j*.72,sign*j*.28,0)
        for leg in 'ft':
            lead=leg=='f'
            step=0
            if name in ('anda','trote','galope','espreitar','virarE','virarD','circular','recuar'):
                step=([26,0,-24,0] if lead else [-5,-23,0,20])[(i+(2 if sign>0 else 0))%4]
                if name=='galope': step=([10,-42,5,46] if lead else [-12,42,0,-41])[i]+sign*4
            swing=step+(abs(f) if lead and (name not in ('esquerda','direita') or sign*f>0) else (-f*.57 if not lead else 0))
            R['coxa_'+leg+side]=(swing,0,0)
            R['canela_'+leg+side]=(-swing*.51,0,0)
            R['pe_'+leg+side]=(-swing*.49,0,0)
        for k in ('escapula','triceps','antebraco','peitoral','dorso','coxa','gemeo'):
            strength=back if k in ('coxa','gemeo','dorso') else front
            T['musc_'+k+'_'+side]=(sign*.15*strength,.3*strength if k=='escapula' else .05*strength,0)
    for b in rig.pose.bones:
        r=R.get(b.name,(0,0,0))
        t=T.get(b.name,(0,0,0))
        m=basis[b.name]
        b.rotation_mode='QUATERNION'
        b.rotation_quaternion=(m@Euler(tuple(map(math.radians,r)),'ZYX').to_matrix()@m.inverted()).to_quaternion()
        b.location=m@Vector(t)*.01
        for path in ('location','rotation_quaternion'): b.keyframe_insert(data_path=path,frame=1+i*6)
        rot=(m.inverted()@b.rotation_quaternion.to_matrix()@m).to_euler('ZYX')
        vec=m.inverted()@b.location
        rows.setdefault(b.name,[]).append([round(math.degrees(v)*10) for v in rot]+[round(v*1000) for v in vec])
 out.append('clips.'+name+'={')
 for bone,data in rows.items():
    for axis,col in enumerate(zip(*data),1):
        if any(col): out.append('%d,%s,'%(slots[bone]+axis,','.join(map(str,col))))
 out.append('}')
(root/'roblox/src/shared/AcoesOnca.luau').write_text('\n'.join(out)+'\nreturn clips\n')
print(len(actions),len(rig.pose.bones))

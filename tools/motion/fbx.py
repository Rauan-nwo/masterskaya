# FBX со скелетом Unreal (UE5 Mannequin) -> npz для pack.py.  blender -b --factory-startup -P tools/motion/fbx.py -- папка_npz файл.fbx файл.fbx ...
import bpy,sys,os,numpy as np
from mathutils import Matrix
OUT,*F=sys.argv[sys.argv.index('--')+1:]; os.makedirs(OUT,exist_ok=True)
MAP=dict(Hips='pelvis',Spine1='spine_01',Spine2='spine_03',Chest='spine_05',Neck1='neck_01',Neck2='neck_02',Head='head')
for S,s in (('Left','_l'),('Right','_r')): MAP.update({S+'Shoulder':'clavicle'+s,S+'Arm':'upperarm'+s,S+'ForeArm':'lowerarm'+s,S+'Hand':'hand'+s,S+'Leg':'thigh'+s,S+'Shin':'calf'+s,S+'Foot':'foot'+s,S+'ToeBase':'ball'+s})
N=list(MAP)
for f in F:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try: bpy.ops.import_scene.fbx(filepath=f,ignore_leaf_bones=False,automatic_bone_orientation=False)
    except AttributeError: bpy.ops.wm.fbx_import(filepath=f)
    a=next(o for o in bpy.data.objects if o.type=='ARMATURE'); act=a.animation_data.action; f0,f1=[int(round(v)) for v in act.frame_range]; W=a.matrix_world
    def row(M): p,q,_=(W@M).decompose(); return [*p,q.w,q.x,q.y,q.z]
    rest=np.array([row(a.data.bones[MAP[n]].matrix_local) for n in N]); w=[]
    for i in range(f0,f1+1):
        bpy.context.scene.frame_set(i); w.append([row(a.pose.bones[MAP[n]].matrix) for n in N])
    w=np.array(w); k=1.0
    if rest[:,2].max()-rest[:,2].min()>10: k=.01
    rest[:,:3]*=k; w[...,:3]*=k
    d=rest[N.index('LeftToeBase'),:3]-rest[N.index('LeftFoot'),:3]; yaw=np.arctan2(d[0]+(rest[N.index('RightToeBase'),0]-rest[N.index('RightFoot'),0]),-(d[1]+rest[N.index('RightToeBase'),1]-rest[N.index('RightFoot'),1])) # куда смотрят ступни; нужно -Y
    R=np.array(Matrix.Rotation(-yaw,3,'Z')); Rq=Matrix.Rotation(-yaw,3,'Z').to_quaternion()
    def turn(A):
        A=A.copy(); A[...,:3]=A[...,:3]@R.T; q=A[...,3:].copy(); r=np.array([Rq.w,Rq.x,Rq.y,Rq.z]); w0,x0,y0,z0=r; w1,x1,y1,z1=np.moveaxis(q,-1,0)
        A[...,3:]=np.stack([w0*w1-x0*x1-y0*y1-z0*z1,w0*x1+x0*w1+y0*z1-z0*y1,w0*y1-x0*z1+y0*w1+z0*x1,w0*z1+x0*y1-y0*x1+z0*w1],-1); return A
    # кисть в покое: куда смотрят пальцы и ладонь (по костяшкам), чтобы удар шёл костяшками, а не ребром
    hp={}
    for S,s in (('Left','_l'),('Right','_r')):
        b=lambda n: np.array((W@a.data.bones[n+s].matrix_local).to_translation()); h,m,i,p=b('hand'),b('middle_01'),b('index_01'),b('pinky_01'); d1=m-h; n1=np.cross(i-p,d1)*(-1 if S=='Left' else 1); hp[S]=[(R@(v/np.linalg.norm(v)))[[0,2,1]]*[1,1,-1] for v in (d1,n1)]
    np.savez(os.path.join(OUT,os.path.splitext(os.path.basename(f))[0]+'.npz'),names=np.array(N),world=turn(w),rest_world=turn(rest),fps=bpy.context.scene.render.fps/bpy.context.scene.render.fps_base,contacts=np.zeros((0,4)),hands=np.array([hp['Left'],hp['Right']]),parents=np.full(len(N),-1))
    print('ГОТОВО',os.path.basename(f),len(w),'кадров, поворот',round(float(np.degrees(yaw))),'рост',round(float(np.ptp(rest[:,2])),2),flush=True)

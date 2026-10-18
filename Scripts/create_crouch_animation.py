"""Bake prototype crouch idle/walk from existing locomotion, with planted feet.

Run inside Unreal Editor. Source animations are never modified.
"""
import unreal
import math

def add(a, b): return tuple(x+y for x,y in zip(a,b))
def sub(a, b): return tuple(x-y for x,y in zip(a,b))
def mul(a, k): return tuple(x*k for x in a)
def dot(a, b): return sum(x*y for x,y in zip(a,b))
def cross(a,b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def length(a): return math.sqrt(dot(a,a))
def norm(a): return mul(a,1.0/max(length(a),1e-8))
def qm(a,b):
    av,bv=a[:3],b[:3]
    return add(add(mul(bv,a[3]),mul(av,b[3])),cross(av,bv))+(a[3]*b[3]-dot(av,bv),)
def qi(q): return (-q[0],-q[1],-q[2],q[3])
def qr(q,v): return qm(qm(q,v+(0.0,)),qi(q))[:3]
def between(a,b):
    a,b=norm(a),norm(b)
    q=cross(a,b)+(1.0+dot(a,b),)
    return mul(q,1.0/max(length(q),1e-8))
def position(t):
    v=t.get_editor_property('translation');return (v.x,v.y,v.z)
def rotation(t):
    q=t.get_editor_property('rotation');return (q.x,q.y,q.z,q.w)

sources=[('/Game/Characters/Mannequins/Anims/Unarmed/MM_Idle','/Game/Animations/Stealth/AS_CrouchIdle'),
         ('/Game/Characters/Mannequins/Anims/Unarmed/Walk/MF_Unarmed_Walk_Fwd','/Game/Animations/Stealth/AS_CrouchWalk')]
for source,target in sources:
    anim=unreal.load_asset(target) if unreal.EditorAssetLibrary.does_asset_exist(target) else unreal.EditorAssetLibrary.duplicate_asset(source,target)
    info=unreal.AnimSequenceService.get_anim_sequence_info(source)
    bones=['pelvis','thigh_l','calf_l','foot_l','thigh_r','calf_r','foot_r','spine_01']
    keys={b: [[],[],[]] for b in bones}
    for frame in range(info.frame_count):
        pose={str(p.bone_name):p.transform for p in unreal.AnimSequenceService.get_pose_at_time(source,frame/info.frame_rate,True)}
        shifts=(0.0,0.0,-35.0)
        old_hip=position(pose['pelvis']);hip=add(old_hip,shifts)
        hip_q=rotation(pose['pelvis']);root_q=rotation(pose['root'])
        values={'pelvis':(qr(qi(root_q),sub(hip,position(pose['root']))),qm(qi(root_q),hip_q))}
        for side in ['l','r']:
            th,ca,fo='thigh_'+side,'calf_'+side,'foot_'+side
            h0,k0,f0=position(pose[th]),position(pose[ca]),position(pose[fo])
            h=add(h0,shifts);ray=sub(f0,h);d=max(length(ray),1e-5);axis=norm(ray)
            upper,lower=length(sub(k0,h0)),length(sub(f0,k0))
            along=(upper*upper-lower*lower+d*d)/(2*d)
            # Stable anatomical forward pole; the standing walk pole flips
            # during nearly straight-leg frames and produces backward knees.
            forward=(0.0,1.0,0.0)
            knee_plane=sub(forward,mul(axis,dot(forward,axis)))
            knee=add(add(h,mul(axis,along)),mul(norm(knee_plane),math.sqrt(max(upper*upper-along*along,0))))
            tq=qm(between(sub(k0,h0),sub(knee,h)),rotation(pose[th]))
            cq=qm(between(sub(f0,k0),sub(f0,knee)),rotation(pose[ca]))
            values[th]=(qr(qi(hip_q),sub(h,hip)),qm(qi(hip_q),tq))
            values[ca]=(qr(qi(rotation(pose[th])),sub(k0,h0)),qm(qi(tq),cq))
            values[fo]=(qr(qi(rotation(pose[ca])),sub(f0,k0)),qm(qi(cq),rotation(pose[fo])))
        angle=math.radians(-15.0)/2
        lean=(math.sin(angle),0,0,math.cos(angle))
        values['spine_01']=(qr(qi(hip_q),sub(position(pose['spine_01']),old_hip)),qm(qi(hip_q),qm(lean,rotation(pose['spine_01']))))
        for bone,(loc,rot) in values.items():
            keys[bone][0].append(unreal.Vector(*loc))
            keys[bone][1].append(unreal.Quat(*rot))
            keys[bone][2].append(unreal.Vector(1,1,1))
    controller=anim.get_editor_property('controller')
    controller.open_bracket('Prototype crouch with leg IK',True)
    try:
        for bone,data in keys.items():
            if not controller.set_bone_track_keys(bone,*data,True):raise RuntimeError('Failed to bake '+bone)
    finally:controller.close_bracket(True)
    anim.set_editor_property('enable_root_motion',False)
    unreal.EditorAssetLibrary.save_asset(target,False)
    print('Created',target,'frames',info.frame_count)

"""PIE-only stress sampler; do not ship as gameplay."""
import unreal

def start_occlusion_stress():
    global smooth_stress_handle,smooth_stress_result
    w=unreal.EditorLevelLibrary.get_game_world();p=unreal.GameplayStatics.get_player_character(w,0)
    oc=unreal.GameplayStatics.get_all_actors_of_class(w,unreal.load_class(None,'/Game/Greybox/Sewer/BP_SewerCameraOcclusion.BP_SewerCameraOcclusion_C'))[0]
    cm=unreal.GameplayStatics.get_player_camera_manager(w,0)
    smooth_stress_result={'time':0.,'next':.2,'frames':0,'near_reveals':0,'max_camera_step':0.,'done':False}
    previous={'hidden':set(),'location':None}
    assert not p.get_editor_property('ShowAttackHitbox')
    def tick(dt):
        global smooth_stress_handle
        s=smooth_stress_result
        if not unreal.SystemLibrary.is_valid(p):unreal.unregister_slate_post_tick_callback(smooth_stress_handle);return
        s['time']+=unreal.GameplayStatics.get_world_delta_seconds(w);s['frames']+=1
        if s['time']>=s['next']:
            st=next(c for c in p.get_components_by_class(unreal.ActorComponent) if c.get_name()=='BPC_StaminaComponent');st.set_editor_property('CurrentStamina',100.)
            p.call_method('RequestAttack');s['next']+=.18
        now=set(oc.get_editor_property('Occluders'))
        for a in previous['hidden']-now:
            if unreal.SystemLibrary.is_valid(a) and oc.call_method('IsOccluderNearPlayer',(a,)):s['near_reveals']+=1
        previous['hidden']=now
        loc=cm.get_camera_location()
        if previous['location'] is not None:s['max_camera_step']=max(s['max_camera_step'],(loc-previous['location']).length())
        previous['location']=loc
        if s['time']>=6:
            s['done']=True;unreal.unregister_slate_post_tick_callback(smooth_stress_handle)
            print('SMOOTH CAMERA STRESS',s)
    smooth_stress_handle=unreal.register_slate_post_tick_callback(tick)

"""PIE regression: both banks, overhead blocks, restoration after leaving."""
import unreal

def start_arch_test():
    global arch_result,arch_handle
    w=unreal.EditorLevelLibrary.get_game_world();p=unreal.GameplayStatics.get_player_character(w,0)
    oc=unreal.GameplayStatics.get_all_actors_of_class(w,unreal.load_class(None,'/Game/Greybox/Sewer/BP_SewerCameraOcclusion.BP_SewerCameraOcclusion_C'))[0]
    poses=[(-5300,4000),(-4500,4000),(-5300,4500)]
    arch_result={'time':0.,'phase':0,'samples':[],'done':False}
    p.set_actor_location(unreal.Vector(*poses[0],95),False,False)
    def tick(dt):
        s=arch_result;s['time']+=unreal.GameplayStatics.get_world_delta_seconds(w)
        if s['time']<2:return
        s['samples'].append([a.get_actor_label() for a in oc.get_editor_property('Occluders') if a.actor_has_tag('CameraArch')])
        s['phase']+=1;s['time']=0.
        if s['phase']==len(poses):
            unreal.unregister_slate_post_tick_callback(arch_handle)
            s['done']=True;s['passed']=bool(s['samples'][0]) and bool(s['samples'][1]) and not s['samples'][2]
            print('ARCH OCCLUSION',s)
        else:p.set_actor_location(unreal.Vector(*poses[s['phase']],95),False,False)
    arch_handle=unreal.register_slate_post_tick_callback(tick)

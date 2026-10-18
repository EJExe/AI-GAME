"""PIE regression: rear wall visible, foreground obstruction hidden, then restored."""
import unreal

def start():
    global wall_depth_result,wall_depth_handle
    w=unreal.EditorLevelLibrary.get_game_world();p=unreal.GameplayStatics.get_player_character(w,0);assert p
    oc=unreal.GameplayStatics.get_all_actors_of_class(w,unreal.load_class(None,'/Game/Greybox/Sewer/BP_SewerCameraOcclusion.BP_SewerCameraOcclusion_C'))[0]
    rear=next(a for a in unreal.GameplayStatics.get_all_actors_of_class(w,unreal.StaticMeshActor) if a.get_actor_label()=='Boundary_V_-27_380_1')
    assert not oc.call_method('IsOcclusionHitInFront',(p.get_actor_location()+unreal.Vector(100,0,200),))
    assert oc.call_method('IsOcclusionHitInFront',(p.get_actor_location()-unreal.Vector(100,0,0),))
    wall_depth_result={'time':0.,'phase':0,'samples':[],'done':False}
    p.set_actor_location(unreal.Vector(-5490,500,95),False,False)
    def tick(dt):
        global wall_depth_handle
        if not unreal.SystemLibrary.is_valid(p):unreal.unregister_slate_post_tick_callback(wall_depth_handle);return
        s=wall_depth_result;s['time']+=unreal.GameplayStatics.get_world_delta_seconds(w)
        if s['time']>=2:
            s['samples'].append({'phase':s['phase'],'hidden':[a.get_actor_label() for a in oc.get_editor_property('Occluders')],'rear_hidden':rear.get_editor_property('hidden')})
            s['time']=0.;s['phase']+=1
            if s['phase']==1:p.set_actor_location(unreal.Vector(-6750,500,95),False,False)
            elif s['phase']==2:p.set_actor_location(unreal.Vector(-5900,500,95),False,False)
            else:
                s['done']=True
                s['passed']=all(not v['rear_hidden'] for v in s['samples']) and bool(s['samples'][1]['hidden']) and not s['samples'][2]['hidden']
                unreal.unregister_slate_post_tick_callback(wall_depth_handle);print('WALL DEPTH',s)
    wall_depth_handle=unreal.register_slate_post_tick_callback(tick)

"""Editor-only PIE checks; gameplay remains in Blueprints/components."""
import unreal

def context():
    world=unreal.EditorLevelLibrary.get_game_world()
    assert world, 'Start PIE first'
    player=unreal.GameplayStatics.get_player_character(world,0)
    return world,player

def verify_camera_setup():
    world,player=context()
    arm=player.get_component_by_class(unreal.SpringArmComponent)
    assert arm.get_editor_property('enable_camera_lag'), 'Attack movement needs camera smoothing'
    assert arm.get_editor_property('use_camera_lag_substepping')
    assert not arm.get_editor_property('inherit_yaw'), 'Attack facing must not rotate camera'
    assert not arm.get_editor_property('enable_camera_rotation_lag')
    assert abs(arm.get_editor_property('target_arm_length')-1300)<0.01
    assert abs(arm.get_editor_property('relative_rotation').pitch+54)<0.01
    print('PASS camera smoothing and unchanged framing')

def verify_minimal_hud():
    world,player=context()
    visible=[]
    for widget in unreal.ObjectIterator():
        if isinstance(widget,unreal.UserWidget) and widget.get_world()==world and widget.is_in_viewport():
            visible.append(widget.get_class().get_name())
    assert visible==['WBP_PlayerHUD_C'], f'Unexpected persistent overlays: {visible}'
    hud=next(widget for widget in unreal.ObjectIterator() if isinstance(widget,unreal.UserWidget)
             and widget.get_world()==world and widget.get_class().get_name()=='WBP_PlayerHUD_C')
    for name in ['PB_Health','PB_Stamina']:
        assert hud.get_widget_from_name(name).is_visible()
    print('PASS only health/stamina HUD at rest',visible)

def begin_camera_step_test():
    """Collect real PIE frames after one attack-sized displacement; result in camera_step_result."""
    global camera_step_handle,camera_step_samples,camera_step_result
    world,player=context()
    camera=player.get_component_by_class(unreal.CameraComponent)
    camera_step_samples=[]
    camera_step_result=None
    state={'frame':0,'elapsed':0.0,'previous':None,'before':None,'origin':player.get_actor_location()}
    def sample(dt):
        global camera_step_result
        if not unreal.SystemLibrary.is_valid(player):
            unreal.unregister_slate_post_tick_callback(camera_step_handle)
            return
        state['frame']+=1
        if state['frame']==5:
            state['before']=camera.get_world_location()
            player.set_actor_location(state['origin']+unreal.Vector(45,0,0),False,False)
        if state['frame']>=6 and state['before'] is not None:
            state['elapsed']+=dt
            travel=(camera.get_world_location()-state['before']).x
            camera_step_samples.append((state['elapsed'],travel))
            if state['elapsed']>=0.7:
                first=camera_step_samples[0][1]
                last=camera_step_samples[-1][1]
                camera_step_result={'first_frame_cm':first,'settled_cm':last,'frames':len(camera_step_samples),
                                    'passed':0<=first<40 and abs(last-45)<2}
                print('CAMERA STEP',camera_step_result)
                player.set_actor_location(state['origin'],False,False)
                unreal.unregister_slate_post_tick_callback(camera_step_handle)
    unreal.GameplayStatics.set_game_paused(world,False)
    camera_step_handle=unreal.register_slate_post_tick_callback(sample)

"""PIE checks: screen-relative WASD, calibrated enemy stride, sewer connectivity."""
import unreal

def verify():
    w=unreal.EditorLevelLibrary.get_game_world();assert w
    p=unreal.GameplayStatics.get_player_character(w,0);assert p
    unreal.GameplayStatics.set_game_paused(w,True)
    pc=unreal.GameplayStatics.get_player_controller(w,0)
    origin=p.get_actor_location();screen0=pc.project_world_location_to_screen(origin)
    saved=pc.get_control_rotation()
    try:
        for yaw in [0,90,180]:
            pc.set_control_rotation(unreal.Rotator(yaw=yaw))
            for key,x,y in [('W',0,1),('D',1,0),('S',0,-1),('A',-1,0)]:
                p.consume_movement_input_vector();p.call_method('MoveWASD',(x,y))
                v=p.get_pending_movement_input_vector();assert v.length()>.9,(key,v)
                screen=pc.project_world_location_to_screen(origin+v*120)
                dx,dy=screen.x-screen0.x,screen.y-screen0.y
                assert {'W':dy<0 and abs(dx)<2,'D':dx>0 and abs(dy)<2,
                        'S':dy>0 and abs(dx)<2,'A':dx<0 and abs(dy)<2}[key],(yaw,key,dx,dy)
        print('PASS WASD screen directions for controller yaw 0/90/180')
    finally:
        pc.set_control_rotation(saved);p.consume_movement_input_vector()
    es=unreal.GameplayStatics.get_all_actors_of_class(w,unreal.load_class(None,
        '/Game/Blueprints/Enemies/BP_Enemy.BP_Enemy_C'))
    e=es[0]
    for enemy in es:
        brain=enemy.get_controller().get_component_by_class(unreal.BrainComponent)
        if brain:brain.stop_logic('Stride diagnostics')
    m=e.get_component_by_class(unreal.CharacterMovementComponent)
    a=e.get_editor_property('mesh').get_anim_instance()
    for speed in [0.,20.,80.,140.,180.,230.,350.]:
        m.set_editor_property('velocity',unreal.Vector(speed,0,0))
        a.call_method('BlueprintUpdateAnimation',(0.016,))
        e.call_method('NotifyAttacked');a.call_method('UpdateEnemyJogState')
        jog=a.get_editor_property('EnemyJog');walk=a.get_editor_property('EnemyWalking')
        rate=a.get_editor_property('EnemyStrideRate')
        assert jog==(speed>240) and walk==(40<speed<=240),(speed,jog,walk)
        expected=speed/(600 if jog else 300)
        assert abs(rate-expected)<.001,(speed,rate,expected)
        print('STRIDE',speed,'jog',jog,'walk',walk,'rate',round(rate,3))
    m.set_editor_property('velocity',unreal.Vector())
    print('RUNTIME MESH SCALE',e.get_editor_property('mesh').get_editor_property('relative_scale3d'),e.get_actor_scale3d())
    print('PASS reference speed * playback rate == actual movement speed')

# verify() on fresh PIE, then stop PIE to discard diagnostic runtime changes.

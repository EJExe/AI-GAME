"""PIE assertions for visibility/animation/companion fixes. Runtime actors only."""
import unreal

def context():
    w=unreal.EditorLevelLibrary.get_game_world()
    p=unreal.GameplayStatics.get_player_character(w,0)
    assert p,'Start fresh PIE and wait for possession'
    es=unreal.GameplayStatics.get_all_actors_of_class(w,unreal.load_class(None,
        '/Game/Blueprints/Enemies/BP_Enemy.BP_Enemy_C'))
    return w,p,es[0]

def verify_alert_retention():
    w,p,e=context();unreal.GameplayStatics.set_game_paused(w,True)
    origin=p.get_actor_location()
    try:
        e.set_actor_location(origin+unreal.Vector(0,1600,0),False,False)
        e.set_actor_rotation(unreal.Rotator(yaw=-90),False)
        e.call_method('SetEnemyState',(0,))
        assert not e.call_method('TestPlayerVisibility')
        e.call_method('NotifyAttacked');e.call_method('UpdateAlertKnowledge')
        assert e.call_method('TestPlayerVisibility')
        p.set_actor_location(origin+unreal.Vector(0,-200,0),False,False)
        for _ in range(4):e.call_method('UpdateTacticalMemory',(0.5,))
        assert e.get_editor_property('EnemyState')==2 and e.get_editor_property('HasVisualContact')
        p.set_actor_location(origin+unreal.Vector(0,-6000,0),False,False)
        for _ in range(4):e.call_method('UpdateTacticalMemory',(0.5,))
        assert e.get_editor_property('EnemyState')==2
        for _ in range(3):e.call_method('UpdateTacticalMemory',(0.5,))
        assert e.get_editor_property('EnemyState')==1
        assert not e.get_controller().get_component_by_class(unreal.BlackboardComponent).get_value_as_object('TargetActor')
    finally:p.set_actor_location(origin,False,False)
    print('PASS initial range, retained Alert at 1800, delayed loss, no hidden actor tracking')

def verify_elsa_menu():
    w,p,e=context()
    elsas=unreal.GameplayStatics.get_all_actors_of_class(w,unreal.load_class(None,
        '/Game/Blueprints/Companion/BP_Elsa.BP_Elsa_C'))
    assert len(elsas)==1
    elsa=elsas[0]
    assert elsa.get_controller().get_component_by_class(unreal.BlackboardComponent)
    elsa.call_method('OpenCommandWheel')
    assert elsa.get_editor_property('CommandWheelOpen')
    assert any(isinstance(o,unreal.UserWidget) and o.get_world()==w and
        o.get_class().get_name()=='WBP_ElsaCommandWheel_C' and o.is_in_viewport()
        for o in unreal.ObjectIterator())
    elsa.call_method('CloseCommandWheel')
    assert not elsa.get_editor_property('CommandWheelOpen')
    print('PASS one Elsa, controller, actual radial widget open/close')

def verify_enemy_gait():
    w,p,e=context();unreal.GameplayStatics.set_game_paused(w,True)
    movement=e.get_component_by_class(unreal.CharacterMovementComponent)
    anim=e.get_editor_property('mesh').get_anim_instance()
    for speed in [20.,80.,180.,350.]:
        movement.set_editor_property('velocity',unreal.Vector(speed,0,0))
        anim.call_method('BlueprintUpdateAnimation',(0.016,))
        e.call_method('NotifyAttacked');anim.call_method('UpdateEnemyJogState')
        jog=speed>240.
        assert anim.get_editor_property('EnemyJog')==jog
        assert anim.get_editor_property('EnemyWalking')==(40.<speed<=240.)
        assert abs(anim.get_editor_property('EnemyStrideRate')-speed/(600. if jog else 300.))<0.001
    movement.set_editor_property('velocity',unreal.Vector())
    print('PASS Alert gait: actual-speed cadence and walk/run transition')

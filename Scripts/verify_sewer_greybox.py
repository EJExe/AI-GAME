"""Editor/PIE diagnostics for the separate sewer map. No runtime dependency."""
import unreal

def context():
    w=unreal.EditorLevelLibrary.get_game_world()
    assert w and 'L_Sewer_Greybox' in w.get_path_name()
    p=unreal.GameplayStatics.get_player_character(w,0);assert p
    def actors(path):return unreal.GameplayStatics.get_all_actors_of_class(w,unreal.load_class(None,path))
    es=actors('/Game/Blueprints/Enemies/BP_Enemy.BP_Enemy_C')
    elsas=actors('/Game/Blueprints/Companion/BP_Elsa.BP_Elsa_C')
    switches=actors('/Game/Greybox/Sewer/BP_ElsaSewerSwitch.BP_ElsaSewerSwitch_C')
    return w,p,es,elsas,switches

def verify_layout():
    w,p,es,elsas,switches=context()
    assert len(es)==4 and len(elsas)==1 and len(switches)==2
    points=[(200,500,100),(-2200,3000,100),(1200,5000,100),
            (400,7000,100),(2800,7000,100),(400,8800,100)]
    for pos in points:
        assert unreal.NavigationSystemV1.project_point_to_navigation(w,unreal.Vector(*pos),None,None,unreal.Vector(150,150,250)),pos
    for start,end in [((200,500,10),(-850,3400,10)),((-850,3400,10),(1200,5700,10)),
                      ((1200,5700,10),(400,8800,10))]:
        route=unreal.NavigationSystemV1.find_path_to_location_synchronously(w,unreal.Vector(*start),unreal.Vector(*end))
        assert route and len(route.path_points)>1 and not route.is_partial(),(start,end)
    iface=unreal.load_class(None,'/Game/Blueprints/Interfaces/BPI_ElsaStoneTarget.BPI_ElsaStoneTarget_C')
    damage=unreal.load_class(None,'/Game/Blueprints/Interfaces/BPI_Damageable.BPI_Damageable_C')
    for s in switches:
        assert s.get_editor_property('GateActor')
        assert unreal.SystemLibrary.does_implement_interface(s,iface)
        assert not unreal.SystemLibrary.does_implement_interface(s,damage)
    print('PASS sewer counts, main path, both bypass nav areas, Elsa-only interface')

def begin_combat_check():
    global sewer_combat_health,sewer_combat_before,sewer_combat_pawn
    w,p,es,elsas,switches=context()
    p.set_actor_location(unreal.Vector(1000,6500,95),False,False)
    elsas[0].set_actor_location(unreal.Vector(1200,6250,85),False,False)
    e=es[0];e.set_actor_location(unreal.Vector(1180,6500,95),False,False)
    e.set_actor_rotation(unreal.Rotator(yaw=180),False);e.call_method('NotifyAttacked')
    sewer_combat_pawn=p
    sewer_combat_health=p.get_component_by_class(unreal.load_class(None,
        '/Game/Blueprints/Components/BPC_HealthComponent.BPC_HealthComponent_C'))
    sewer_combat_before=sewer_combat_health.get_editor_property('CurrentHealth')
    assert sewer_combat_before>0,'Fresh PIE required'
    print('Combat check started; call finish_combat_check after a few frames')

def finish_combat_check():
    hp=sewer_combat_health.get_editor_property('CurrentHealth')
    assert hp<sewer_combat_before
    print('PASS sewer combat health',sewer_combat_before,'->',hp)

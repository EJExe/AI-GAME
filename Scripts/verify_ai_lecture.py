"""Editor/PIE regression checks for the Blueprint AI migration."""
import json
import unreal

def verify_architecture():
    for path in ['/Game/AI/BehaviorTrees/BT_Enemy','/Game/AI/BehaviorTrees/BT_Elsa']:
        assert unreal.EditorAssetLibrary.does_asset_exist(path), path
        tree=json.loads(unreal.BehaviorTreeService.get_tree(path))
        assert not tree.get('error'), tree
        root=tree['children'][0]
        assert 'Selector' in root['class']
        assert len(root['children'])>=4, 'Real priority branches are required'
        assert root['services'], 'Decision data must update independently of actions'
        def walk(node):
            yield node
            for child in node['children']: yield from walk(child)
        nodes=list(walk(root))
        assert any('BTTask_MoveTo' in n['class'] for n in nodes)
        assert any(n['decorators'] for n in nodes)
        assert not any('BTT_EnemyCombat' in n['class'] for n in nodes)
    print('PASS real BT branches, services, decorators, standard MoveTo')
    enemy=json.loads(unreal.BehaviorTreeService.get_tree('/Game/AI/BehaviorTrees/BT_Enemy'))
    def descendants(n):
        yield n
        for c in n['children']: yield from descendants(c)
    chase=next(n for n in descendants(enemy) if n['name']=='Chase visible player')
    assert 'TargetActor' in chase['properties']['BlackboardKey']
    assert chase['class']=='BTTask_MoveTo' and chase['decorators']
    assert any(n['name']=='Reach last seen position' for n in descendants(enemy))
    print('PASS continuous visible actor chase and separate last-seen navigation')

def actors():
    w=unreal.EditorLevelLibrary.get_game_world()
    assert w, 'Start PIE'
    p=unreal.GameplayStatics.get_player_character(w,0)
    assert p, 'PIE must finish spawning and possess the player before running scenario tests'
    enemies=unreal.GameplayStatics.get_all_actors_of_class(w,unreal.load_class(None,
        '/Game/Blueprints/Enemies/BP_Enemy.BP_Enemy_C'))
    elsa=unreal.GameplayStatics.get_all_actors_of_class(w,unreal.load_class(None,
        '/Game/Blueprints/Companion/BP_Elsa.BP_Elsa_C'))[0]
    return w,p,enemies,elsa

def verify_runtime_bindings():
    w,p,enemies,elsa=actors()
    for e in enemies:
        ctrl=e.get_controller()
        assert ctrl.get_component_by_class(unreal.AIPerceptionComponent)
        bb=ctrl.get_component_by_class(unreal.BlackboardComponent)
        assert bb and bb.get_value_as_vector('HomeLocation').length()>0
        assert e.get_editor_property('UseTacticalTree')
    assert elsa.get_controller().get_component_by_class(unreal.BlackboardComponent)
    assert elsa.get_editor_property('UseTacticalTree')
    print('PASS perception and both runtime blackboards')

def begin_combat_test():
    w,p,enemies,elsa=actors()
    unreal.GameplayStatics.set_game_paused(w,True)
    enemy=enemies[0]
    enemy.set_actor_location(p.get_actor_location()+unreal.Vector(350,0,0),False,False)
    enemy.call_method('NotifyAttacked')
    elsa.set_actor_location(p.get_actor_location()+unreal.Vector(130,0,-28),False,False)
    elsa.call_method('UpdateElsa',(0.7,))
    elsa.call_method('UpdateCompanionDecision')
    bb=elsa.get_controller().get_component_by_class(unreal.BlackboardComponent)
    assert bb.get_value_as_bool('AvoidCombat')
    assert (bb.get_value_as_vector('RetreatLocation')-enemy.get_actor_location()).length()>330
    unreal.GameplayStatics.set_game_paused(w,False)
    print('Combat test running: check actual movement and HUD damage after a few seconds')

def verify_safe_retreat_geometry():
    w,p,enemies,elsa=actors()
    unreal.GameplayStatics.set_game_paused(w,True)
    enemy=enemies[0]
    origin=p.get_actor_location()
    enemy.set_actor_location(origin+unreal.Vector(350,0,0),False,False)
    assert not elsa.call_method('IsRetreatPointSafe',(origin+unreal.Vector(200,0,0),))
    assert elsa.call_method('IsRetreatPointSafe',(origin+unreal.Vector(-300,0,0),))
    enemy.set_actor_location(origin+unreal.Vector(-300,0,0),False,False)
    enemy.call_method('BeginTelegraph',(0,))
    try:
        assert not elsa.call_method('IsRetreatPointSafe',(origin+unreal.Vector(-300,0,0),))
    finally:
        enemy.call_method('InterruptEnemyActions')
    print('PASS retreat rejects combat lane and active telegraphs')

def verify_lost_target_and_stun():
    w,p,enemies,elsa=actors()
    unreal.GameplayStatics.set_game_paused(w,True)
    enemy=enemies[0]
    enemy.call_method('NotifyAttacked')
    last=enemy.get_editor_property('LastSeenLocation')
    origin=p.get_actor_location()
    try:
        p.set_actor_location(origin+unreal.Vector(0,3500,0),False,False)
        for _ in range(8):enemy.call_method('UpdateTacticalMemory',(0.5,))
        assert enemy.get_editor_property('EnemyState')==1
        assert (enemy.get_editor_property('InvestigationLocation')-last).length()<1
        enemy.call_method('OnElsaStoneHit',(enemy.get_actor_location(),))
        for _ in range(6):enemy.call_method('EnemyAIUpdate',(0.5,))
        assert enemy.get_editor_property('EnemyState')==1
    finally:p.set_actor_location(origin,False,False)
    print('PASS last-known search without live tracking and post-stun Suspicious')

def begin_heavy_death_test():
    global death_test_telegraph,death_test_health,death_test_player
    w,p,enemies,elsa=actors()
    unreal.GameplayStatics.set_game_paused(w,True)
    enemy=enemies[0]
    enemy.set_actor_location(p.get_actor_location()+unreal.Vector(180,0,0),False,False)
    enemy.set_actor_rotation(unreal.Rotator(yaw=180),False)
    enemy.call_method('NotifyAttacked')
    enemy.call_method('TryEnemyHeavyAttack')
    assert enemy.get_editor_property('HeavyHitPending')
    death_test_telegraph=enemy.get_editor_property('ActiveTelegraph')
    assert unreal.SystemLibrary.is_valid(death_test_telegraph)
    enemy.call_method('TakeEnemyDamage',(10.0,))
    assert enemy.get_editor_property('HeavyHitPending'), 'Ordinary hit must preserve heavy poise'
    death_test_player=p
    health=p.get_component_by_class(unreal.load_class(None,
        '/Game/Blueprints/Components/BPC_HealthComponent.BPC_HealthComponent_C'))
    death_test_health=health.get_editor_property('CurrentHealth')
    enemy.call_method('TakeEnemyDamage',(9999.0,))
    assert not unreal.SystemLibrary.is_valid(enemy)
    assert not unreal.SystemLibrary.is_valid(death_test_telegraph)
    unreal.GameplayStatics.set_game_paused(w,False)
    print('PASS heavy poise and death cleanup; check no delayed damage after 2 seconds')

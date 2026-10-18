"""PIE assertions for the real Blueprint combat path; not runtime code."""
import math
import unreal

def actors():
    world = unreal.EditorLevelLibrary.get_game_world()
    assert world, 'Start PIE first'
    player = unreal.GameplayStatics.get_player_character(world, 0)
    enemies = unreal.GameplayStatics.get_all_actors_of_class(
        world, unreal.load_class(None, '/Game/Blueprints/Enemies/BP_Enemy.BP_Enemy_C'))
    return world, player, enemies

def verify_post_stun(enemy):
    enemy.call_method('OnElsaStoneHit', (enemy.get_actor_location(),))
    for _ in range(6):
        enemy.call_method('EnemyAIUpdate', (0.5,))
    assert enemy.get_editor_property('EnemyState') == 1, 'Recovery must enter Suspicious'
    assert enemy.get_editor_property('Awareness') < 1, 'Recovery must clear confirmed detection'
    print('PASS post-stun Suspicious')

def verify_forgiving_hit(player, enemy):
    origin = player.get_actor_location()
    angle = math.radians(35)
    enemy.set_actor_location(origin + unreal.Vector(250*math.cos(angle),250*math.sin(angle),0), False, False)
    enemy.call_method('OnElsaStoneHit', (enemy.get_actor_location(),))
    health = enemy.get_component_by_class(unreal.load_class(None,
        '/Game/Blueprints/Components/BPC_HealthComponent.BPC_HealthComponent_C'))
    before = health.get_editor_property('CurrentHealth')
    player.call_method('RequestAttack')
    player.set_actor_rotation(unreal.Rotator(yaw=0),False)
    player.call_method('AttackHitWindow')
    after = health.get_editor_property('CurrentHealth')
    assert after < before, 'Near-edge frontal hit must register'
    player.call_method('PerformAttackTrace')
    assert health.get_editor_property('CurrentHealth') == after, 'One damage application per swing'
    print('PASS forgiving hit and one-hit-per-swing')

def verify_magnetism(player, enemy):
    origin = player.get_actor_location()
    enemy.set_actor_location(origin + unreal.Vector(320,0,0),False,False)
    enemy.call_method('OnElsaStoneHit',(enemy.get_actor_location(),))
    player.call_method('RequestAttack')
    player.set_actor_rotation(unreal.Rotator(yaw=0),False)
    player.call_method('BeginAttackAssist')
    assert player.get_editor_property('AttackAssistTarget') == enemy
    for _ in range(14):
        player.call_method('UpdateAttackTracking',(0.016,))
    travel = (player.get_actor_location()-origin).length()
    assert 30 < travel <= 45.01, f'Invalid lunge distance: {travel}'
    player.call_method('FinishAttack')
    print('PASS bounded magnetism', travel)

def verify_input_queue(player):
    player.call_method('UpdateAttackInput',(0.016,))
    player.call_method('HandleAttackPress')
    first = player.get_editor_property('AttackStartCount')
    assert player.get_editor_property('CombatState') == 1
    player.call_method('HandleAttackPress')
    assert player.get_editor_property('AttackStartCount') == first
    assert player.get_editor_property('AttackBuffered')
    player.call_method('FinishAttack')
    assert player.get_editor_property('AttackStartCount') == first+1
    player.call_method('FinishAttack')
    print('PASS Started click and queued attack, no tick-release latch')

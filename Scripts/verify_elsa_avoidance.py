"""Editor-only PIE regressions. All gameplay under test is in Blueprints."""
import unreal

def actors():
    world = unreal.EditorLevelLibrary.get_game_world()
    player = unreal.GameplayStatics.get_player_character(world, 0)
    enemy = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.load_class(
        None, '/Game/Blueprints/Enemies/BP_Enemy.BP_Enemy_C'))[0]
    elsa = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.load_class(
        None, '/Game/Blueprints/Companion/BP_Elsa.BP_Elsa_C'))[0]
    return world, player, enemy, elsa

def begin_noise_test():
    world, player, enemy, elsa = actors()
    unreal.GameplayStatics.set_game_paused(world, True)
    enemy.set_actor_location(unreal.Vector(-550,-10480,79.65), False, False)
    point = unreal.Vector(-480,-10180,-12.5)  # Inside the test noise object's footprint.
    enemy.call_method('ReceiveDistraction', (point,))
    enemy.call_method('EnemyAIUpdate', (0.1,))
    assert enemy.get_editor_property('EnemyState') == 1
    assert enemy.get_controller().get_move_status() == unreal.PathFollowingStatus.MOVING, \
        'Suspicious must navigate to a reachable point beside the landing object'
    print('PASS noise navigation started', enemy.get_editor_property('LastNavGoal'))
    unreal.GameplayStatics.set_game_paused(world, False)

def verify_retreat_choice():
    world, player, enemy, elsa = actors()
    unreal.GameplayStatics.set_game_paused(world, True)
    origin = player.get_actor_location()
    enemy.set_actor_location(origin + unreal.Vector(220,0,0), False, False)
    enemy.call_method('NotifyAttacked')
    elsa.set_actor_location(origin + unreal.Vector(130,0,-28), False, False)
    elsa.call_method('FollowPlayer')
    assert elsa.get_controller().get_move_status() == unreal.PathFollowingStatus.MOVING, \
        'Elsa must leave the combat lane instead of stopping beside the player'
    goal = elsa.get_editor_property('CombatRetreatGoal')
    assert (goal-enemy.get_actor_location()).length() > 330, 'Retreat must clear enemies'
    path = unreal.NavigationSystemV1.find_path_to_location_synchronously(
        world, elsa.get_actor_location(), goal, elsa)
    assert path.is_valid() and not path.is_partial(), 'Retreat must have a complete path'
    print('PASS safe combat retreat', goal)

def verify_companion_does_not_block_hit():
    world, player, enemy, elsa = actors()
    unreal.GameplayStatics.set_game_paused(world, True)
    origin = player.get_actor_location()
    enemy.set_actor_location(origin+unreal.Vector(220,0,0),False,False)
    enemy.call_method('OnElsaStoneHit',(enemy.get_actor_location(),))
    elsa.set_actor_location(origin+unreal.Vector(110,0,-28),False,False)
    player.call_method('RequestAttack')
    player.set_actor_rotation(unreal.Rotator(yaw=0),False)
    health=enemy.get_component_by_class(unreal.load_class(None,
        '/Game/Blueprints/Components/BPC_HealthComponent.BPC_HealthComponent_C'))
    before=health.get_editor_property('CurrentHealth')
    player.call_method('AttackHitWindow')
    assert health.get_editor_property('CurrentHealth') < before
    player.call_method('FinishAttack')
    print('PASS damage with Elsa between player and enemy')

def verify_noise_arrival_and_return():
    """Run a few seconds after begin_noise_test, while actual PIE navigation runs."""
    world, player, enemy, elsa = actors()
    unreal.GameplayStatics.set_game_paused(world, True)
    assert enemy.get_editor_property('ReachedSearchPoint'), 'Must reach the landing area'
    assert (enemy.get_actor_location()-unreal.Vector(-550,-10480,79.65)).length() > 100
    for _ in range(14):
        enemy.call_method('EnemyAIUpdate', (0.5,))
    assert enemy.get_editor_property('EnemyState') == 0, 'Search must return to Calm'
    print('PASS real noise approach, search, return to Calm')

def verify_wait_priority():
    world, player, enemy, elsa = actors()
    elsa.call_method('CommandWait')
    elsa.call_method('FollowPlayer')
    assert elsa.get_controller().get_move_status() == unreal.PathFollowingStatus.IDLE
    elsa.call_method('CommandFollow')
    print('PASS explicit Wait retains priority')

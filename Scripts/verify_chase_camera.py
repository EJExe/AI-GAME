"""PIE-only regression: moving player chase. Does not edit map assets."""
import unreal

def begin_moving_chase_test():
    global chase_handle, chase_result, chase_samples
    w=unreal.EditorLevelLibrary.get_game_world()
    p=unreal.GameplayStatics.get_player_character(w,0)
    assert p, 'Start fresh PIE on L_Level01_BellCourtyard and wait for possession'
    enemies=unreal.GameplayStatics.get_all_actors_of_class(w,unreal.load_class(None,
        '/Game/Blueprints/Enemies/BP_Enemy.BP_Enemy_C'))
    e=enemies[0]
    for other in enemies[1:]: other.destroy_actor()
    origin=p.get_actor_location()+unreal.Vector(0,1000,0)
    p.set_actor_location(origin,False,False)
    e.set_actor_location(origin-unreal.Vector(0,1000,0),False,False)
    e.set_actor_rotation(unreal.Rotator(yaw=90),False)
    e.call_method('NotifyAttacked')
    chase_samples=[];chase_result=None
    state={'elapsed':0.0}
    def sample(dt):
        global chase_result
        game_dt=unreal.GameplayStatics.get_world_delta_seconds(w)
        state['elapsed']+=game_dt
        p.set_actor_location(p.get_actor_location()+unreal.Vector(0,270*game_dt,0),True,False)
        bb=e.get_controller().get_component_by_class(unreal.BlackboardComponent)
        chase_samples.append(dict(t=state['elapsed'],speed=e.get_velocity().length(),
            distance=e.get_distance_to(p),visible=bb.get_value_as_bool('HasLineOfSight'),
            target=bb.get_value_as_object('TargetActor')==p,
            attacking=bb.get_value_as_bool('AttackReady')))
        if state['elapsed']>=6.0:
            unreal.unregister_slate_post_tick_callback(chase_handle)
            eligible=[s for s in chase_samples if s['t']>1 and s['visible'] and
                      s['distance']>350 and not s['attacking']]
            stopped=[s for s in eligible if s['speed']<10]
            chase_result=dict(samples=len(eligible),stops=len(stopped),
                minimum_speed=min((s['speed'] for s in eligible),default=0),
                passed=len(eligible)>=8 and not stopped and all(s['target'] for s in eligible))
            print('MOVING CHASE',chase_result)
    chase_handle=unreal.register_slate_post_tick_callback(sample)

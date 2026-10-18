"""PIE stress test: actual AI keeps retaliating under continuous weapon damage."""
import unreal

def start():
    global enemy_spam_result,enemy_spam_handle
    w=unreal.EditorLevelLibrary.get_game_world();p=unreal.GameplayStatics.get_player_character(w,0);assert p
    e=unreal.GameplayStatics.get_all_actors_of_class(w,unreal.load_class(None,'/Game/Blueprints/Enemies/BP_Enemy.BP_Enemy_C'))[0]
    e.set_actor_location(p.get_actor_location()+unreal.Vector(180,0,0),False,False)
    e.set_actor_rotation(unreal.Rotator(yaw=180),False);e.call_method('NotifyAttacked')
    assert e.get_controller().get_component_by_class(unreal.BrainComponent).is_running()
    def health(a):return next(c for c in a.get_components_by_class(unreal.ActorComponent) if c.get_name()=='BPC_HealthComponent')
    health(e).set_editor_property('CurrentHealth',1000.);ph=health(p);ph.set_editor_property('CurrentHealth',1000.)
    enemy_spam_result={'time':0.,'next':.2,'hits':0,'active_frames':0,'done':False,'hp_start':ph.get_editor_property('CurrentHealth')}
    def tick(dt):
        global enemy_spam_handle
        s=enemy_spam_result
        if not unreal.SystemLibrary.is_valid(e):unreal.unregister_slate_post_tick_callback(enemy_spam_handle);return
        s['time']+=unreal.GameplayStatics.get_world_delta_seconds(w)
        if s['time']>=s['next']:
            e.call_method('TakeEnemyDamage',(1.,));s['hits']+=1;s['next']+=.2
        if e.get_editor_property('AttackActive'):s['active_frames']+=1
        if s['time']>=8:
            unreal.unregister_slate_post_tick_callback(enemy_spam_handle)
            s['hp_end']=health(p).get_editor_property('CurrentHealth');s['passed']=s['active_frames']>0 and s['hp_end']<s['hp_start'];s['done']=True
            print('ENEMY ANTISTUNLOCK',s)
    enemy_spam_handle=unreal.register_slate_post_tick_callback(tick)

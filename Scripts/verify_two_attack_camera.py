"""PIE regression for a queued second attack against a real nearby enemy."""
import unreal

def start():
    global two_attack_result,two_attack_handle
    w=unreal.EditorLevelLibrary.get_game_world();p=unreal.GameplayStatics.get_player_character(w,0);assert p
    es=unreal.GameplayStatics.get_all_actors_of_class(w,unreal.load_class(None,'/Game/Blueprints/Enemies/BP_Enemy.BP_Enemy_C'));assert es
    for enemy in es:enemy.get_controller().get_component_by_class(unreal.BrainComponent).stop_logic('PIE camera regression')
    enemy=es[0];enemy.set_actor_location(p.get_actor_location()+unreal.Vector(290,0,0),False,False)
    enemy.call_method('OnElsaStoneHit',(enemy.get_actor_location(),))
    pc=unreal.GameplayStatics.get_player_controller(w,0);v=unreal.GameplayStatics.project_world_to_screen(pc,enemy.get_actor_location());pc.set_mouse_location(round(v.x),round(v.y))
    cm=unreal.GameplayStatics.get_player_camera_manager(w,0);arm=p.get_component_by_class(unreal.SpringArmComponent)
    assert arm.get_editor_property('absolute_rotation')
    before=p.get_editor_property('AttackStartCount');samples=[]
    two_attack_result={'time':0.,'sent':0,'done':False}
    def tick(dt):
        global two_attack_handle
        if not unreal.SystemLibrary.is_valid(p):unreal.unregister_slate_post_tick_callback(two_attack_handle);return
        s=two_attack_result;s['time']+=unreal.GameplayStatics.get_world_delta_seconds(w)
        if s['sent']<2 and s['time']>[.2,.5][s['sent']]:p.call_method('RequestAttack');s['sent']+=1
        if p.get_editor_property('CombatState')==1:samples.append(cm.get_camera_location())
        if s['time']>3:
            s['starts']=p.get_editor_property('AttackStartCount')-before
            s['horizontal_range_cm']=max((v.x for v in samples),default=0)-min((v.x for v in samples),default=0)+max((v.y for v in samples),default=0)-min((v.y for v in samples),default=0)
            s['passed']=s['starts']==2 and s['horizontal_range_cm']<.1;s['done']=True
            unreal.unregister_slate_post_tick_callback(two_attack_handle);print('TWO ATTACK CAMERA',s)
    two_attack_handle=unreal.register_slate_post_tick_callback(tick)

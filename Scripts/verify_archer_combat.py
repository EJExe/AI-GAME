"""PIE regression: real BT, ranged hold, arrows, reload widget and heavy warning."""
import unreal

def start():
    global archer_result,archer_handle
    w=unreal.EditorLevelLibrary.get_game_world();p=unreal.GameplayStatics.get_player_character(w,0)
    ac=unreal.load_class(None,'/Game/Blueprints/Enemies/BP_EnemyArcher.BP_EnemyArcher_C');pc=unreal.load_class(None,'/Game/Blueprints/Enemies/BP_EnemyArrow.BP_EnemyArrow_C')
    a=unreal.GameplayStatics.get_all_actors_of_class(w,ac)[0]
    for e in unreal.GameplayStatics.get_all_actors_of_class(w,unreal.load_class(None,'/Game/Blueprints/Enemies/BP_Enemy.BP_Enemy_C')):
        if e!=a:e.get_controller().get_component_by_class(unreal.BrainComponent).stop_logic('PIE archer test')
    p.set_actor_location(unreal.Vector(0,5150,95),False,False);a.set_actor_location(unreal.Vector(0,6050,95),False,False);a.set_actor_rotation(unreal.Rotator(yaw=-90),False);a.call_method('NotifyAttacked')
    def hp():return next(c for c in p.get_components_by_class(unreal.ActorComponent) if c.get_name()=='BPC_HealthComponent')
    hp().set_editor_property('CurrentHealth',1000.)
    widget=next(c for c in a.get_components_by_class(unreal.WidgetComponent) if c.get_name()=='ArcherReloadWidget')
    warning=next(c for c in a.get_components_by_class(unreal.SceneComponent) if c.get_name()=='ArcherWarningRoot')
    archer_result={'time':0.,'warning_frames':0,'bar_min':1.,'bar_max':0.,'min_distance':9999.,'arrow_yaws':{},'done':False}
    def tick(dt):
        s=archer_result;s['time']+=unreal.GameplayStatics.get_world_delta_seconds(w)
        s['warning_frames']+=int(warning.is_visible());s['min_distance']=min(s['min_distance'],a.get_actor_location().distance(p.get_actor_location()))
        obj=widget.get_user_widget_object()
        if obj:
            bar=obj.get_editor_property('ReloadProgress');value=bar.get_editor_property('percent');s['bar_min']=min(s['bar_min'],value);s['bar_max']=max(s['bar_max'],value)
        for arrow in unreal.GameplayStatics.get_all_actors_of_class(w,pc):
            if arrow.get_name() not in s['arrow_yaws']:s['arrow_yaws'][arrow.get_name()]=round(arrow.get_actor_rotation().yaw,1)
        if s['time']>=9:
            unreal.unregister_slate_post_tick_callback(archer_handle)
            s['cycles']=a.get_editor_property('ArcherShotIndex');s['arrows_fired']=a.get_editor_property('ArcherShotsFired');s['hp_end']=hp().get_editor_property('CurrentHealth');s['done']=True
            s['passed']=s['cycles']>=3 and s['arrows_fired']>=5 and s['warning_frames']>0 and s['bar_min']<.2 and s['bar_max']>.8 and s['hp_end']<1000 and s['min_distance']>600
            print('ARCHER COMBAT',s)
    archer_handle=unreal.register_slate_post_tick_callback(tick)

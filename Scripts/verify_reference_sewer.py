"""Editor/PIE diagnostics; no runtime dependency."""
import unreal
import math

def ctx():
    w=unreal.EditorLevelLibrary.get_game_world();assert w
    p=unreal.GameplayStatics.get_player_character(w,0)
    es=unreal.GameplayStatics.get_all_actors_of_class(w,unreal.load_class(None,'/Game/Blueprints/Enemies/BP_Enemy.BP_Enemy_C'))
    elsa=unreal.GameplayStatics.get_all_actors_of_class(w,unreal.load_class(None,'/Game/Blueprints/Companion/BP_Elsa.BP_Elsa_C'))[0]
    return w,p,es,elsa

def component_named(a,name):return next(c for c in a.get_components_by_class(unreal.ActorComponent) if c.get_name()==name)

def start_input_test():
    global reference_tick_handle,reference_input_result
    w,p,es,elsa=ctx()
    for e in es:e.get_controller().get_component_by_class(unreal.BrainComponent).stop_logic('PIE input verification')
    elsa.call_method('OpenCommandWheel');elsa.call_method('CloseCommandWheel')
    assert unreal.GameplayStatics.get_viewport_mouse_capture_mode(w)==unreal.MouseCaptureMode.CAPTURE_PERMANENTLY_INCLUDING_INITIAL_MOUSE_DOWN
    st=component_named(p,'BPC_StaminaComponent');st.set_editor_property('CurrentStamina',100.)
    sub=next(o for o in unreal.ObjectIterator() if isinstance(o,unreal.EnhancedInputLocalPlayerSubsystem) and o.get_world()==w)
    action=unreal.load_asset('/Game/Input/Actions/IA_Attack')
    before=p.get_editor_property('AttackStartCount');requests=p.get_editor_property('AttackRequestCount')
    reference_input_result={'age':0.,'sent':0,'before':before,'requests':requests,'done':False}
    def tick(dt):
        global reference_tick_handle
        s=reference_input_result;s['age']+=dt
        times=[.1,.35,.9,1.8]
        if s['sent']<len(times) and s['age']>=times[s['sent']]:
            sub.inject_input_vector_for_action(action,unreal.Vector(1,0,0),[],[]);s['sent']+=1
        else:sub.inject_input_vector_for_action(action,unreal.Vector(),[],[])
        if s['age']>3.3:
            s['starts']=p.get_editor_property('AttackStartCount')-before
            s['accepted']=p.get_editor_property('AttackRequestCount')-requests
            s['done']=True
            unreal.unregister_slate_post_tick_callback(reference_tick_handle)
            print('REFERENCE INPUT RESULT',s)
    reference_tick_handle=unreal.register_slate_post_tick_callback(tick)
    print('Started 4 real Enhanced Input press/release cycles after wheel close')

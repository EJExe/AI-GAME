"""PIE movement verification of both user screenshots, both directions."""
import unreal
import math

def start():
    global two_pinches_result,two_pinches_handle
    w=unreal.EditorLevelLibrary.get_game_world();p=unreal.GameplayStatics.get_player_character(w,0)
    for a in unreal.GameplayStatics.get_all_actors_of_class(w,unreal.Pawn):
        if a!=p and a.get_controller():
            brain=a.get_controller().get_component_by_class(unreal.BrainComponent)
            if brain:brain.stop_logic('PIE clearance test')
    a=(-2650,5205);b=(-1000,5205);c=(-1640,7340);d=(-840,6720)
    cases=[('A forward',a,b),('A back',b,a),('B forward',c,d),('B back',d,c)]
    two_pinches_result={'phase':0,'age':0.,'samples':[],'done':False}
    def setup():
        name,a,b=cases[two_pinches_result['phase']]
        p.character_movement.stop_movement_immediately();p.set_actor_location(unreal.Vector(*a,110),False,False)
    setup()
    def tick(dt):
        s=two_pinches_result;s['age']+=unreal.GameplayStatics.get_world_delta_seconds(w)
        name,a,b=cases[s['phase']];length=math.dist(a,b);direction=unreal.Vector((b[0]-a[0])/length,(b[1]-a[1])/length,0)
        loc=p.get_actor_location();progress=(loc.x-a[0])*direction.x+(loc.y-a[1])*direction.y
        if s['age']>.3:p.add_movement_input(direction,1,True)
        if progress>=length-10 or s['age']>=11:
            path=unreal.NavigationSystemV1.find_path_to_location_synchronously(w,unreal.Vector(*a,20),unreal.Vector(*b,20))
            s['samples'].append({'case':name,'passed':progress>=length-10,'travel':round(progress,1),'seconds':round(s['age'],2),'nav_valid':path.is_valid(),'nav_partial':path.is_partial(),'nav_length':round(path.get_path_length(),1)})
            s['phase']+=1;s['age']=0.
            if s['phase']==len(cases):
                unreal.unregister_slate_post_tick_callback(two_pinches_handle);p.character_movement.stop_movement_immediately();s['done']=True;s['passed']=all(v['passed'] and v['nav_valid'] and not v['nav_partial'] for v in s['samples']);print('TWO PINCHES WALK',s)
            else:setup()
    two_pinches_handle=unreal.register_slate_post_tick_callback(tick)

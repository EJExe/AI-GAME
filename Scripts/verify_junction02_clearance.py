"""PIE: drive the actual player CharacterMovement through the four hub pinches."""
import unreal

def start():
    global clearance_result,clearance_handle
    w=unreal.EditorLevelLibrary.get_game_world();p=unreal.GameplayStatics.get_player_character(w,0)
    poses=[('N',(0,6050),(1,0)),('S',(0,4250),(1,0)),('W',(-900,5150),(0,1)),('E',(900,5150),(0,1))]
    clearance_result={'phase':0,'age':0.,'samples':[],'done':False}
    def reset():
        name,mid,t=poses[clearance_result['phase']]
        p.character_movement.stop_movement_immediately()
        p.set_actor_location(unreal.Vector(mid[0]-350*t[0],mid[1]-350*t[1],110),False,False)
    reset()
    def tick(dt):
        s=clearance_result;s['age']+=unreal.GameplayStatics.get_world_delta_seconds(w)
        name,mid,t=poses[s['phase']];loc=p.get_actor_location();progress=(loc.x-mid[0])*t[0]+(loc.y-mid[1])*t[1]
        if s['age']>.3:p.add_movement_input(unreal.Vector(t[0],t[1],0),1,True)
        if progress>=340 or s['age']>=5:
            s['samples'].append({'lane':name,'passed':progress>=340,'travel_cm':round(progress+350,1),'seconds':round(s['age'],2)})
            s['phase']+=1;s['age']=0.
            if s['phase']==len(poses):
                unreal.unregister_slate_post_tick_callback(clearance_handle);p.character_movement.stop_movement_immediately();s['done']=True;s['passed']=all(v['passed'] for v in s['samples']);print('WALK CLEARANCE',s)
            else:reset()
    clearance_handle=unreal.register_slate_post_tick_callback(tick)

"""Place solo, pair and triple patrols using existing Blueprint patrol endpoints."""
import unreal
import math

def run():
    assert not unreal.EditorLevelLibrary.get_game_world()
    world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    assert world.get_path_name().startswith('/Game/Maps/L_Sewer_Junction02.')
    act=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    assert not any(a.get_actor_label().startswith('PatrolPack_') for a in act.get_all_level_actors()),'Already populated'
    def xy(p):return unreal.Vector((p[0]-740)*10,(1050-p[1])*10,10)
    def safe(p):
        candidates=[]
        for dx in [0,-100,100,-200,200,-300,300]:
            for dy in [0,-100,100,-200,200,-300,300]:
                q=p+unreal.Vector(dx,dy,0);v=unreal.NavigationSystemV1.project_point_to_navigation(world,q,None,None,unreal.Vector(70,70,35))
                if v and abs(v.z-10)<15 and (v-q).length()<120:candidates.append(v)
        assert candidates,('No dry nav location',p)
        return min(candidates,key=lambda v:(v-p).length())
    # Members share the same route with longitudinal spacing, no shared destination pile-up.
    packs=[('WestTriple',(305,615),(370,605),['melee','melee','archer']),
           ('EastTriple',(900,580),(1030,560),['melee','archer','melee']),
           ('NorthPair',(595,150),(595,280),['melee','archer']),
           ('ExitPair',(1305,215),(1305,290),['melee','melee']),
           ('SouthSolo',(825,875),(855,945),['archer']),
           ('StorageSolo',(215,205),(225,165),['melee']),
           ('ServiceSolo',(1080,440),(1140,450),['archer'])]
    plan=[]
    for name,a,b,kinds in packs:
        start,end=xy(a),xy(b);delta=end-start;length=delta.length();direction=delta/length
        for i,kind in enumerate(kinds):
            spacing=(i-(len(kinds)-1)/2)*150;pa=safe(start+direction*spacing);pb=safe(end+direction*spacing)
            path=unreal.NavigationSystemV1.find_path_to_location_synchronously(world,pa,pb)
            assert path and path.is_valid() and not path.is_partial(),(name,i,'No complete patrol path')
            plan.append((name,i,kind,pa,pb,math.degrees(math.atan2(delta.y,delta.x))))
    for name,i,kind,pa,pb,yaw in plan:
        path='/Game/Blueprints/Enemies/'+('BP_EnemyArcher' if kind=='archer' else 'BP_Enemy')
        cls=unreal.load_class(None,path+'.'+path.rsplit('/',1)[1]+'_C')
        a=act.spawn_actor_from_class(cls,unreal.Vector(pa.x,pa.y,95),unreal.Rotator(yaw=yaw));assert a
        a.set_actor_label('PatrolPack_%s_%d_%s'%(name,i,kind));a.set_folder_path('Junction02/Patrols/'+name)
        a.set_editor_property('PatrolPointA',pa);a.set_editor_property('PatrolPointB',pb);a.tags=['PatrolGroup_'+name,'PatrolMember','CameraKeepVisible']
    assert unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    print('Added',len(plan),'enemies:',sum(v[2]=='archer' for v in plan),'archers;',[(p[0],len(p[3])) for p in packs])

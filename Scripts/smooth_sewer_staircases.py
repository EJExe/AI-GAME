"""Selective in-place smoothing, not a level rebuild. Preserves long room corners."""
import unreal
import math
from collections import defaultdict

def plan():
    world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    assert world and world.get_path_name().startswith('/Game/Maps/L_Sewer_Greybox.')
    act=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    edges=[];adj=defaultdict(list)
    gates=[a.get_actor_location() for a in act.get_all_level_actors() if a.get_actor_label().startswith('ElsaGate_')]
    for a in act.get_all_level_actors():
        if not a.get_actor_label().startswith('Boundary_') or not isinstance(a,unreal.StaticMeshActor):continue
        s=a.get_actor_scale3d()*100;q=a.get_actor_location()
        if abs(s.z-380)>1:continue
        vertical=s.y>s.x;length=(s.y if vertical else s.x)-35
        if length>450:continue
        ends=[(round(q.x),round(q.y+d*length/2)) if vertical else (round(q.x+d*length/2),round(q.y)) for d in [-1,1]]
        i=len(edges);edges.append((a,*ends));adj[ends[0]].append(i);adj[ends[1]].append(i)
    visited=set();result=[]
    for start in list(adj):
        if len(adj[start])!=1:continue
        points=[start];indices=[];p=start
        while True:
            available=[i for i in adj[p] if i not in visited]
            if not available:break
            i=available[0];visited.add(i);indices.append(i)
            _,a,b=edges[i];p=b if p==a else a;points.append(p)
            if len(adj[p])!=2:break
        # Split at reversals: a rectilinear staircase has monotonic X and Y.
        begin=0;sx=sy=0
        def consider(lo,hi):
            ps=points[lo:hi+1]
            if len(ps)<5:return
            dx,dy=ps[-1][0]-ps[0][0],ps[-1][1]-ps[0][1]
            if abs(dx)<200 or abs(dy)<200:return
            if any(math.hypot(x-g.x,y-g.y)<250 for x,y in ps for g in gates):return
            result.append(([edges[i][0] for i in indices[lo:hi]],ps))
        for j,(a,b) in enumerate(zip(points,points[1:])):
            dx=b[0]-a[0];dy=b[1]-a[1];tx=0 if not dx else (1 if dx>0 else -1);ty=0 if not dy else (1 if dy>0 else -1)
            if (tx and sx and tx!=sx) or (ty and sy and ty!=sy):
                consider(begin,j);begin=j;sx=sy=0
            sx=tx or sx;sy=ty or sy
        consider(begin,len(points)-1)
    print('Smoothing plan:',len(result),'staircase runs,',sum(len(a) for a,p in result),'old wall segments')
    return result

def smooth():
    assert not unreal.EditorLevelLibrary.get_game_world()
    runs=plan();assert runs,'No staircase candidates; do not append twice'
    act=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    cube=unreal.load_asset('/Engine/BasicShapes/Cube')
    floor=unreal.load_asset('/Game/Greybox/Sewer/Materials/M_Greybox_Floor')
    wall=unreal.load_asset('/Game/Greybox/Sewer/Materials/M_Greybox_Wall')
    def box(name,a,b,width,z,height,mat,keep=False):
        dx,dy=b[0]-a[0],b[1]-a[1];length=math.hypot(dx,dy)
        obj=act.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector((a[0]+b[0])/2,(a[1]+b[1])/2,z),unreal.Rotator(yaw=math.degrees(math.atan2(dy,dx))))
        obj.set_actor_label(name);obj.set_folder_path('Sewer/SmoothedTurns')
        obj.static_mesh_component.set_static_mesh(cube);obj.static_mesh_component.set_material(0,mat)
        obj.set_actor_scale3d(unreal.Vector((length+12)/100,width/100,height/100))
        if keep:obj.tags=['CameraKeepVisible','SewerWalkable']
    for j,(actors,pts) in enumerate(runs):
        a=pts[0];b=pts[-1];dist=math.dist(a,b)
        # Cubic tangents join the unchanged orthogonal segments at both ends.
        d0=(pts[1][0]-a[0],pts[1][1]-a[1]);d1=(b[0]-pts[-2][0],b[1]-pts[-2][1])
        l0=math.hypot(*d0);l1=math.hypot(*d1)
        c=(a[0]+d0[0]/l0*dist*.32,a[1]+d0[1]/l0*dist*.32)
        d=(b[0]-d1[0]/l1*dist*.32,b[1]-d1[1]/l1*dist*.32)
        n=max(8,math.ceil(dist/120));curve=[]
        for i in range(n+1):
            t=i/n;u=1-t
            curve.append(tuple(u**3*a[k]+3*u*u*t*c[k]+3*u*t*t*d[k]+t**3*b[k] for k in [0,1]))
        for i,(p,q) in enumerate(zip(curve,curve[1:])):
            box('SmoothTurn_%02d_Floor_%02d'%(j,i),p,q,650,-20,40,floor,True)
            box('SmoothTurn_%02d_Wall_%02d'%(j,i),p,q,35,190,380,wall)
        for old in actors:assert act.destroy_actor(old)
    world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    unreal.SystemLibrary.execute_console_command(world,'RebuildNavigation')
    assert unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    print('Saved smooth turns:',len(runs),'; all long room corners, gates and gameplay actors preserved')

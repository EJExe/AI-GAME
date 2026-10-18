"""Trim original floor to the smooth walls; no protruding overlapping floor wedges."""
import unreal
import math

def finish_floor(original_runs):
    act=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    assert not unreal.EditorLevelLibrary.get_game_world()
    floors=[a for a in act.get_all_level_actors() if a.get_actor_label().startswith('Floor_')]
    assert all(isinstance(a,unreal.StaticMeshActor) for a in floors)
    rects=[]
    for a in floors:
        q,e=a.get_actor_bounds(False);rects.append((q.x-e.x,q.y-e.y,q.x+e.x,q.y+e.y))
    lib=unreal.GeometryScript_PolygonList
    def poly(points):
        if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(points,points[1:]+points[:1]))<0:points=list(reversed(points))
        return unreal.GeometryScript_SimplePolygon.conv_array_of_vector2d_to_geometry_script_simple_polygon([unreal.Vector2D(*p) for p in points])
    def one(points):return lib.create_polygon_list_from_single_polygon(poly(points),[])
    def inside(x,y):return any(x0<=x<=x1 and y0<=y<=y1 for x0,y0,x1,y1 in rects)
    base=unreal.GeometryScriptGeneralPolygonList()
    for x0,y0,x1,y1 in rects:base=lib.append_polygon_list(base,one([(x0,y0),(x1,y0),(x1,y1),(x0,y1)]))
    base=lib.polygons_union(base);old_area=lib.get_polygon_list_area(base)
    for actors,pts in original_runs:
        a,b=pts[0],pts[-1];dist=math.dist(a,b)
        dx,dy=pts[1][0]-a[0],pts[1][1]-a[1];l=math.hypot(dx,dy)
        nx,ny=-dy/l,dx/l;mx,my=(a[0]+pts[1][0])/2,(a[1]+pts[1][1])/2
        sign=1 if inside(mx+nx*60,my+ny*60) else -1
        d0=(pts[1][0]-a[0],pts[1][1]-a[1]);d1=(b[0]-pts[-2][0],b[1]-pts[-2][1]);l0=math.hypot(*d0);l1=math.hypot(*d1)
        c=(a[0]+d0[0]/l0*dist*.32,a[1]+d0[1]/l0*dist*.32);d=(b[0]-d1[0]/l1*dist*.32,b[1]-d1[1]/l1*dist*.32)
        n=max(8,math.ceil(dist/120));curve=[]
        for i in range(n+1):
            t=i/n;u=1-t;curve.append(tuple(u**3*a[k]+3*u*u*t*c[k]+3*u*t*t*d[k]+t**3*b[k] for k in [0,1]))
        delta=lib.polygons_union(one(pts+list(reversed(curve))[1:-1]))
        offsets=[]
        for i,p in enumerate(curve):
            before=curve[max(0,i-1)];after=curve[min(n,i+1)];vx,vy=after[0]-before[0],after[1]-before[1];l=math.hypot(vx,vy)
            offsets.append((-vy/l*sign,vx/l*sign))
        inside_band=one(curve+[(p[0]+n[0]*650,p[1]+n[1]*650) for p,n in reversed(list(zip(curve,offsets)))])
        outside_band=one(curve+[(p[0]-n[0]*650,p[1]-n[1]*650) for p,n in reversed(list(zip(curve,offsets)))])
        remove=lib.polygons_intersection(delta,outside_band)
        add=lib.polygons_intersection(delta,inside_band)
        base=lib.polygons_union(lib.append_polygon_list(lib.polygons_difference(base,remove),add))
    area=lib.get_polygon_list_area(base)
    assert abs(area-old_area)/old_area<.05,(old_area,area)
    mesh=unreal.DynamicMesh()
    mesh,error=unreal.GeometryScript_Primitives.append_polygon_list_triangulation(mesh,unreal.GeometryScriptPrimitiveOptions(),unreal.Transform(),base,unreal.GeometryScriptPolygonsTriangulationOptions())
    assert not error,'Refuse to replace floor after a triangulation error'
    opts=unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    opts.set_editor_property('collision_mode',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    path='/Game/Greybox/Sewer/Meshes/SM_SewerSmoothFloor_20261018'
    assert not unreal.EditorAssetLibrary.does_asset_exist(path)
    asset,outcome=unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(mesh,path,opts)
    assert asset,outcome
    material=unreal.load_asset('/Game/Greybox/Sewer/Materials/M_Greybox_Floor')
    asset.set_material(0,material);unreal.EditorAssetLibrary.save_loaded_asset(asset)
    new=act.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector())
    new.set_actor_label('Floor_SmoothComposite');new.set_folder_path('Sewer/SmoothedTurns')
    new.static_mesh_component.set_static_mesh(asset);new.tags=['CameraKeepVisible','SewerWalkable']
    for old in floors:act.destroy_actor(old)
    for a in list(act.get_all_level_actors()):
        if a.get_actor_label().startswith('SmoothTurn_') and '_Floor_' in a.get_actor_label():act.destroy_actor(a)
    world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    unreal.SystemLibrary.execute_console_command(world,'RebuildNavigation')
    assert unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    print('Smooth floor saved; area delta percent',round((area-old_area)/old_area*100,3))

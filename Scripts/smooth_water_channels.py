"""Round water contours, regenerate matching banks and exact dry-floor collision."""
import unreal
import math

def run():
    assert not unreal.EditorLevelLibrary.get_game_world()
    act=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    assert world.get_path_name().startswith('/Game/Maps/L_Sewer_Greybox.')
    lib=unreal.GeometryScript_PolygonList;simple=unreal.GeometryScript_SimplePolygon
    floor=next(a for a in act.get_all_level_actors() if a.get_actor_label()=='Floor_SmoothComposite')
    waters=[a for a in act.get_all_level_actors() if a.get_actor_label().startswith('Water_')]
    assert waters and not any(a.get_actor_label()=='Water_RoundedChannels' for a in waters),'Do not run twice'
    assert floor.get_actor_location().length()<.01
    def poly(pts):return simple.conv_array_of_vector2d_to_geometry_script_simple_polygon([unreal.Vector2D(*p) for p in pts])
    def one(pts):return lib.create_polygon_list_from_single_polygon(poly(pts),[])
    oldwater=unreal.GeometryScriptGeneralPolygonList()
    for a in waters:
        q,e=a.get_actor_bounds(False);pts=[(q.x-e.x,q.y-e.y),(q.x+e.x,q.y-e.y),(q.x+e.x,q.y+e.y),(q.x-e.x,q.y+e.y)]
        oldwater=lib.append_polygon_list(oldwater,one(pts))
    oldwater=lib.polygons_union(oldwater)
    def segment_distance(p,a,b):
        dx,dy=b[0]-a[0],b[1]-a[1];l=dx*dx+dy*dy
        t=0 if not l else max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/l))
        return math.hypot(p[0]-a[0]-dx*t,p[1]-a[1]-dy*t)
    def rdp(pts):
        if len(pts)<3:return pts
        d,i=max((segment_distance(p,pts[0],pts[-1]),i) for i,p in enumerate(pts[1:-1],1))
        if d<155:return [pts[0],pts[-1]]
        return rdp(pts[:i+1])[:-1]+rdp(pts[i:])
    def round_loop(pts):
        far=max(range(len(pts)),key=lambda i:math.dist(pts[0],pts[i]))
        cleaned=rdp(pts[:far+1])[:-1]+rdp(pts[far:]+[pts[0]])[:-1]
        if len(cleaned)<4:cleaned=pts
        result=[]
        for i,p in enumerate(cleaned):
            before,after=cleaned[i-1],cleaned[(i+1)%len(cleaned)]
            a,b=math.dist(before,p),math.dist(p,after);cut=min(140,a*.28,b*.28)
            if min(a,b)<.01:continue
            enter=(p[0]+(before[0]-p[0])*cut/a,p[1]+(before[1]-p[1])*cut/a)
            leave=(p[0]+(after[0]-p[0])*cut/b,p[1]+(after[1]-p[1])*cut/b)
            for k in range(6):
                t=k/5;u=1-t;result.append((u*u*enter[0]+2*u*t*p[0]+t*t*leave[0],u*u*enter[1]+2*u*t*p[1]+t*t*leave[1]))
        return result
    def loop_at(polys,index,hole=-1):
        n,valid=lib.get_polygon_vertex_count(polys,index,hole);assert valid
        result=[]
        for j in range(n):
            v,valid=lib.get_polygon_vertex(polys,j,index,hole);assert valid
            result.append((v.x,v.y))
        return result
    curved=unreal.GeometryScriptGeneralPolygonList()
    for i in range(lib.get_polygon_count(oldwater)):
        outer=round_loop(loop_at(oldwater,i));n,valid=lib.get_polygon_hole_count(oldwater,i)
        holes=[poly(round_loop(loop_at(oldwater,i,h))) for h in range(n)]
        curved=lib.append_polygon_list(curved,lib.create_polygon_list_from_single_polygon(poly(outer),holes))
    curved=lib.polygons_union(curved)
    old_area=lib.get_polygon_list_area(oldwater);new_area=lib.get_polygon_list_area(curved)
    assert .7<new_area/old_area<1.3,(old_area,new_area)
    # Read the actual existing floor, including the previous selective smoothing.
    dm=unreal.DynamicMesh()
    dm,outcome=unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(floor.static_mesh_component.static_mesh,dm,unreal.GeometryScriptCopyMeshFromAssetOptions(),unreal.GeometryScriptMeshReadLOD())
    dry=unreal.GeometryScriptGeneralPolygonList()
    for i in range(unreal.GeometryScript_MeshQueries.get_num_triangle_i_ds(dm)):
        valid,a,b,c=unreal.GeometryScript_MeshQueries.get_triangle_positions(dm,i)
        if valid:dry=lib.append_polygon_list(dry,one([(a.x,a.y),(b.x,b.y),(c.x,c.y)]))
    dry=lib.polygons_union(dry)
    dry=lib.polygons_union(lib.polygons_difference(lib.polygons_union(lib.append_polygon_list(dry,oldwater)),curved))
    dry,success=lib.polygons_morphology_close(dry,unreal.GeometryScriptPolygonOffsetOptions(),.2)
    assert success
    def mesh_asset(polys,name):
        mesh=unreal.DynamicMesh()
        mesh,error=unreal.GeometryScript_Primitives.append_polygon_list_triangulation(mesh,unreal.GeometryScriptPrimitiveOptions(),unreal.Transform(),polys,unreal.GeometryScriptPolygonsTriangulationOptions())
        assert not error,name
        opts=unreal.GeometryScriptCreateNewStaticMeshAssetOptions();opts.set_editor_property('collision_mode',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        path='/Game/Greybox/Sewer/Meshes/'+name;assert not unreal.EditorAssetLibrary.does_asset_exist(path)
        result,outcome=unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(mesh,path,opts);assert result,outcome
        return result
    floorasset=mesh_asset(dry,'SM_SewerRoundedBanks_Floor');waterasset=mesh_asset(curved,'SM_SewerRoundedChannels_Water')
    floorasset.set_material(0,unreal.load_asset('/Game/Greybox/Sewer/Materials/M_Greybox_Floor'))
    waterasset.set_material(0,unreal.load_asset('/Game/Greybox/Sewer/Materials/M_Greybox_Water'))
    floor.static_mesh_component.set_static_mesh(floorasset)
    new=act.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(0,0,-85));new.set_actor_label('Water_RoundedChannels')
    new.set_folder_path('Sewer/RoundedChannels');new.static_mesh_component.set_static_mesh(waterasset);new.tags=['CameraKeepVisible','AttackHazard']
    # Replace only the 65cm water curbs. Tall architecture and bridges stay intact.
    curbs=[a for a in act.get_all_level_actors() if a.get_actor_label().startswith('Boundary_') and isinstance(a,unreal.StaticMeshActor) and abs(a.get_actor_scale3d().z*100-65)<1]
    cube=unreal.load_asset('/Engine/BasicShapes/Cube');mat=unreal.load_asset('/Game/Greybox/Sewer/Materials/M_Greybox_Trim')
    segments=0
    for i in range(lib.get_polygon_count(curved)):
        n,valid=lib.get_polygon_hole_count(curved,i)
        for h in [-1]+list(range(n)):
            pts=loop_at(curved,i,h)
            for a,b in zip(pts,pts[1:]+pts[:1]):
                dx,dy=b[0]-a[0],b[1]-a[1];length=math.hypot(dx,dy)
                if length<1:continue
                obj=act.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector((a[0]+b[0])/2,(a[1]+b[1])/2,32.5),unreal.Rotator(yaw=math.degrees(math.atan2(dy,dx))))
                obj.set_actor_label('RoundedBank_%04d'%segments);obj.set_folder_path('Sewer/RoundedChannels')
                obj.static_mesh_component.set_static_mesh(cube);obj.static_mesh_component.set_material(0,mat)
                obj.set_actor_scale3d(unreal.Vector((length+2)/100,.10,.65));obj.tags=['CameraKeepVisible'];segments+=1
    for a in waters+curbs:act.destroy_actor(a)
    unreal.EditorAssetLibrary.save_loaded_asset(floorasset);unreal.EditorAssetLibrary.save_loaded_asset(waterasset)
    unreal.SystemLibrary.execute_console_command(world,'RebuildNavigation')
    assert unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    print('Rounded water contours and',segments,'bank pieces; water area delta%',round((new_area/old_area-1)*100,2))

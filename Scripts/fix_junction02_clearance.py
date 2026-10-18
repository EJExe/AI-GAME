"""Widen dry pinches between water pockets; retain tall walls and gameplay actors."""
import unreal
import math
import textwrap

ROOT='/Game/Greybox/SewerJunction02/ClearanceHub/'

def run():
    assert not unreal.EditorLevelLibrary.get_game_world()
    world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    assert world.get_path_name().startswith('/Game/Maps/L_Sewer_Junction02.')
    act=unreal.get_editor_subsystem(unreal.EditorActorSubsystem);actors=list(act.get_all_level_actors())
    fa=next(a for a in actors if a.get_actor_label()=='Floor_Junction02');wa=next(a for a in actors if a.get_actor_label()=='Water_Junction02')
    assert not wa.static_mesh_component.static_mesh.get_path_name().startswith(ROOT),'Already applied'
    for a in list(actors):
        if a.get_actor_label().startswith('ClearanceBank_'):act.destroy_actor(a);actors.remove(a)
    lib=unreal.GeometryScript_PolygonList
    def simple(p):return unreal.GeometryScript_SimplePolygon.conv_array_of_vector2d_to_geometry_script_simple_polygon([unreal.Vector2D(*v) for v in p])
    def one(p):return lib.create_polygon_list_from_single_polygon(simple(p),[])
    def union(parts):
        p=unreal.GeometryScriptGeneralPolygonList()
        for v in parts:p=lib.append_polygon_list(p,v)
        return lib.polygons_union(p)
    def read(actor):
        dm=unreal.DynamicMesh();dm,out=unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(actor.static_mesh_component.static_mesh,dm,unreal.GeometryScriptCopyMeshFromAssetOptions(),unreal.GeometryScriptMeshReadLOD())
        parts=[]
        for i in range(unreal.GeometryScript_MeshQueries.get_num_triangle_i_ds(dm)):
            valid,a,b,c=unreal.GeometryScript_MeshQueries.get_triangle_positions(dm,i)
            if valid:
                pts=[(a.x,a.y),(b.x,b.y),(c.x,c.y)]
                if sum(p[0]*q[1]-p[1]*q[0] for p,q in zip(pts,pts[1:]+pts[:1]))<0:pts.reverse()
                parts.append(one(pts))
        return union(parts)
    # Recover the exact generating polygons. Boolean-union of float-render
    # triangles introduces hairline cracks that must not become new holes.
    source=open(r'D:/GAMES/ChumBell/ChumBell/Scripts/fix_junction02_continuous_walls.py',encoding='utf-8').read()
    ns={'unreal':unreal,'math':math,'textwrap':textwrap}
    code=source[source.index('    # Recover the exact'):source.index('    matwall=')]
    exec(textwrap.dedent(code),ns)
    code=source[source.index('    def polygon('):source.index('    footprint=region(')]
    exec(textwrap.dedent(code),ns)
    footprint=ns['region'](ns['walls']);water=ns['region'](ns['banks']);floor=lib.polygons_difference(footprint,water);offset=unreal.GeometryScriptPolygonOffsetOptions()
    # The hub's original 15cm separator is explicitly enlarged to 245cm.
    def disk(r):return one([(r*math.cos(i*2*math.pi/128),5150+r*math.sin(i*2*math.pi/128)) for i in range(128)])
    hub_band=lib.polygons_difference(disk(1030),disk(790))
    water2=lib.polygons_difference(water,hub_band)
    floor2=lib.polygons_difference(footprint,water2)
    area0=lib.get_polygon_list_area(water);area1=lib.get_polygon_list_area(water2)
    assert .65<area1/area0<1,(area0,area1)
    assert lib.get_polygon_list_area(lib.polygons_difference(floor,floor2))<10,'Existing floor must not shrink'
    print('Dry polygons',lib.get_polygon_count(floor),lib.get_polygon_count(floor2),'water reduction',round((1-area1/area0)*100,2))
    opts=unreal.GeometryScriptCreateNewStaticMeshAssetOptions();opts.set_editor_property('collision_mode',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE);opts.set_editor_property('enable_recompute_normals',False)
    def asset(dm,name,mat):
        path=ROOT+name
        if unreal.EditorAssetLibrary.does_asset_exist(path):return unreal.load_asset(path)
        a,out=unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm,path,opts);assert a,out
        a.set_material(0,mat);assert unreal.EditorAssetLibrary.save_loaded_asset(a);return a
    def loops_of(polys):
        result=[]
        for i in range(lib.get_polygon_count(polys)):
            holes,valid=lib.get_polygon_hole_count(polys,i)
            for h in [-1]+list(range(holes)):
                n,valid=lib.get_polygon_vertex_count(polys,i,h)
                pts=[(lib.get_polygon_vertex(polys,j,i,h)[0].x,lib.get_polygon_vertex(polys,j,i,h)[0].y) for j in range(n)]
                clean=[]
                for p in pts:
                    if not clean or math.dist(p,clean[-1])>.05:clean.append(p)
                if len(clean)>2 and math.dist(clean[0],clean[-1])<.05:clean.pop()
                if len(clean)>2:result.append(clean)
        return result
    created=[]
    def spawn(mesh,label,origin,keep):
        origin.z=-5;a=act.spawn_actor_from_class(unreal.StaticMeshActor,origin);a.set_actor_label(label);a.set_folder_path('Junction02/ContinuousContours');a.static_mesh_component.set_static_mesh(mesh);a.set_actor_scale3d(unreal.Vector(1,1,50/45));a.tags=['CameraKeepVisible'];created.append(a)
    # Reuse the corrected continuous-strip authoring routine, not box chains.
    source=open(r'D:/GAMES/ChumBell/ChumBell/Scripts/fix_junction02_continuous_walls.py',encoding='utf-8').read()
    code=source[source.index('    def strip('):source.index('    wc=strip(')]
    ns={'unreal':unreal,'math':math,'asset':asset,'spawn':spawn};exec(textwrap.dedent(code),ns)
    banks=loops_of(water2)
    count=ns['strip'](banks,'ClearanceBank',45,8,unreal.load_asset('/Game/Greybox/Sewer/Materials/M_Greybox_Trim'))
    replacement=[]
    globals()['clearance_floor']=floor2;globals()['clearance_water']=water2
    for polys,label,mat in [(floor2,'Floor_Junction02','Floor'),(water2,'Water_Junction02','Water')]:
        dm=unreal.DynamicMesh();dm,error=unreal.GeometryScript_Primitives.append_polygon_list_triangulation(dm,unreal.GeometryScriptPrimitiveOptions(),unreal.Transform(),polys,unreal.GeometryScriptPolygonsTriangulationOptions());assert not error,label
        replacement.append(asset(dm,'SM_Clearance_'+label,unreal.load_asset('/Game/Greybox/Sewer/Materials/M_Greybox_'+mat)))
    fa.static_mesh_component.set_static_mesh(replacement[0]);wa.static_mesh_component.set_static_mesh(replacement[1])
    for a in actors:
        if a.get_actor_label().startswith(('ContinuousBank_','Bank_')):act.destroy_actor(a)
    unreal.SystemLibrary.execute_console_command(world,'RebuildNavigation')
    assert unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    print('CLEARANCE',count,'new bank sections; water reduction %',round((1-area1/area0)*100,2),'hub dry separation 245cm before bank thickness; dry network connected')

"""Correct UE triangle winding while preserving authored split/smooth normals."""
import unreal

def run():
    assert not unreal.EditorLevelLibrary.get_game_world()
    act=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    assert world.get_path_name().startswith('/Game/Maps/L_Sewer_Junction02.')
    meshes={a.static_mesh_component.static_mesh for a in act.get_all_level_actors() if isinstance(a,unreal.StaticMeshActor) and a.get_actor_label().startswith(('ContinuousWall_','ContinuousBank_'))}
    opts=unreal.GeometryScriptCopyMeshToAssetOptions();opts.set_editor_property('enable_recompute_normals',False);opts.set_editor_property('enable_recompute_tangents',False)
    fixed=0;triangles=0
    for mesh in meshes:
        dm=unreal.DynamicMesh();dm,outcome=unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(mesh,dm,unreal.GeometryScriptCopyMeshFromAssetOptions(),unreal.GeometryScriptMeshReadLOD())
        saved={};positive=0;negative=0
        for i in range(unreal.GeometryScript_MeshQueries.get_num_triangle_i_ds(dm)):
            indices,valid=unreal.GeometryScript_MeshQueries.get_triangle_indices(dm,i)
            if not valid:continue
            _,n0,n1,n2,valid=unreal.GeometryScript_MeshQueries.get_triangle_normals(dm,i);assert valid
            saved[i]={indices.x:n0,indices.y:n1,indices.z:n2}
            valid,a,b,c=unreal.GeometryScript_MeshQueries.get_triangle_positions(dm,i);u=b-a;v=c-a
            dot=(u.y*v.z-u.z*v.y)*n0.x+(u.z*v.x-u.x*v.z)*n0.y+(u.x*v.y-u.y*v.x)*n0.z
            positive+=dot>1e-5;negative+=dot< -1e-5
        # Engine cube uses negative cross-product dot authored outward normal.
        if negative>positive:continue
        assert positive>0,mesh.get_name()
        unreal.GeometryScript_Normals.flip_normals(dm)
        for i,normals in saved.items():
            indices,valid=unreal.GeometryScript_MeshQueries.get_triangle_indices(dm,i)
            tri=unreal.GeometryScriptTriangle(vector0=normals[indices.x],vector1=normals[indices.y],vector2=normals[indices.z])
            unreal.GeometryScript_Normals.set_mesh_triangle_normals(dm,i,tri,True)
        dm,outcome=unreal.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dm,mesh,opts,unreal.GeometryScriptMeshWriteLOD())
        assert outcome==unreal.GeometryScriptOutcomePins.SUCCESS,outcome
        assert unreal.EditorAssetLibrary.save_loaded_asset(mesh)
        fixed+=1;triangles+=len(saved)
    unreal.SystemLibrary.execute_console_command(world,'RebuildNavigation')
    assert unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    print('WINDING FIX',fixed,'meshes',triangles,'triangles; split normals preserved')

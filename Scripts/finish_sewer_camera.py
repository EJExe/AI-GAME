"""Sewer-only camera safety; shared camera Blueprint and original map stay untouched."""
import unreal
exec(open(r'D:/GAMES/ChumBell/ChumBell/Scripts/create_sewer_assets.py',encoding='utf-8').read())
CAM='/Game/Greybox/Sewer/BP_SewerCameraOcclusion'

def references(bp,g):
    ns=B.get_nodes_in_graph(bp,g);ds=B.get_graph_definition(bp,g)[0]
    assert len(ns)==len(ds)
    return {d.ref:n.node_id for d,n in zip(ds,ns)}

def finish_camera():
    assert not unreal.EditorLevelLibrary.get_game_world()
    assert not unreal.EditorAssetLibrary.does_asset_exist(CAM),'Do not append this patch twice'
    bp=unreal.EditorAssetLibrary.duplicate_asset('/Game/Blueprints/Camera/BP_CameraOcclusionManager',CAM)
    assert bp
    old=references(CAM,'EventGraph');g=Graph(CAM,'EventGraph')
    # A projectile can be destroyed after a trace/previous-frame cache captured it.
    for name,source,actor_pin,dest in [
        ('Old',old['Node_7']+'.LoopBody',old['Node_7']+'.Array Element',
         next(n.node_id for n in B.get_nodes_in_graph(CAM,'EventGraph') if 'Keep Occluder Hidden' in n.node_title)+'.execute'),
        ('Hide',old['Node_29']+'.LoopBody',old['Node_29']+'.Array Element',old['Node_16']+'.Exec'),
        ('Hit',old['Node_8']+'.LoopBody',old['BreakHitResult_4']+'.HitActor',old['Array_AddUnique_33']+'.execute')]:
        g.call(name+'Valid','KismetSystemLibrary','IsValid');g.node(name+'Branch','branch')
        g.wire(source,name+'Branch.execute');g.wire(actor_pin,name+'Valid.Object')
        g.wire(name+'Valid.ReturnValue',name+'Branch.Condition');g.wire(name+'Branch.then',dest)
    g.call('Player','GameplayStatics','GetPlayerPawn');g.call('PlayerValid','KismetSystemLibrary','IsValid')
    g.node('PlayerReady','branch');g.wire(old['ReceiveTick']+'.then','PlayerReady.execute')
    g.wire('Player.ReturnValue','PlayerValid.Object');g.wire('PlayerValid.ReturnValue','PlayerReady.Condition')
    g.wire('PlayerReady.then',old['Array_Clear_5']+'.execute');g.build()
    # Ignore stones and trajectory previews proactively, before they can enter the occluder cache.
    assert B.create_function_graph(CAM,'IgnoreTransientActors')
    g=Graph(CAM,'IgnoreTransientActors');g.node('entry','function_entry',existing='true')
    previous='entry.then'
    for i,(name,cls) in enumerate([
        ('Stone','/Game/Blueprints/Companion/BP_ElsaStone.BP_ElsaStone_C'),
        ('Preview','/Game/Blueprints/Companion/BP_ElsaThrowPreview.BP_ElsaThrowPreview_C')]):
        g.call(name+'Actors','GameplayStatics','GetAllActorsOfClass')
        g.val(name+'Actors','ActorClass',cls)
        loop=B.add_macro_instance_node(CAM,'IgnoreTransientActors','ForEachLoop')
        assert loop and not loop.startswith('ERROR'),loop
        g.node(name+'Ignore','variable_get',variable='TraceIgnoreActors')
        g.call(name+'Add','KismetArrayLibrary','Array_AddUnique')
        g.wire(previous,name+'Actors.execute');previous=loop+'.Completed'
        g.wire(name+'Actors.then',loop+'.Exec');g.wire(name+'Actors.OutActors',loop+'.Array')
        g.wire(loop+'.LoopBody',name+'Add.execute')
        g.wire(loop+'.Array Element',name+'Add.NewItem')
        g.wire(name+'Ignore.TraceIgnoreActors',name+'Add.TargetArray')
    g.build();unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    old=references(CAM,'EventGraph');g=Graph(CAM,'EventGraph')
    g.call('IgnoreTransient','BP_SewerCameraOcclusion_C','IgnoreTransientActors')
    g.wire(old['IgnoreLivingPawns_51']+'.then','IgnoreTransient.execute')
    g.wire('IgnoreTransient.then',old['Node_49']+'.execute');g.build()
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    unreal.EditorAssetLibrary.save_asset(CAM,False)
    world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    assert world.get_path_name().startswith('/Game/Maps/L_Sewer_Greybox.')
    actor_sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    oldcams=[a for a in actor_sub.get_all_level_actors() if a.get_class().get_path_name()==
             '/Game/Blueprints/Camera/BP_CameraOcclusionManager.BP_CameraOcclusionManager_C']
    newcam=actor_sub.spawn_actor_from_class(unreal.load_class(None,CAM+'.BP_SewerCameraOcclusion_C'),unreal.Vector())
    assert newcam
    newcam.set_actor_label('Sewer_CameraOcclusion');newcam.set_folder_path('Sewer/Systems')
    for a in oldcams:actor_sub.destroy_actor(a)
    assert unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    print('Sewer-only camera guards and transient ignore installed')

# finish_camera() once explicitly.

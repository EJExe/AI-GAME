"""Reject predictive sphere hits behind the player's ground plane."""
import unreal
exec(open(r'D:/GAMES/ChumBell/ChumBell/Scripts/rebuild_corridor_sewer.py',encoding='utf-8').read())

def install():
    assert not unreal.EditorLevelLibrary.get_game_world()
    for bp in [CAM,'/Game/Blueprints/Camera/BP_CameraOcclusionManager']:
        assert not B.function_exists(bp,'IsOcclusionHitInFront')
        assert B.create_function_graph(bp,'IsOcclusionHitInFront')
        assert B.add_function_parameter(bp,'IsOcclusionHitInFront','Point','FVector',False)
        assert B.add_function_parameter(bp,'IsOcclusionHitInFront','Allowed','bool',True)
        g=Graph(bp,'IsOcclusionHitInFront');g.node('entry','function_entry',existing='true');g.node('result','function_result',existing='true')
        g.call('player','GameplayStatics','GetPlayerPawn');g.call('p','Actor','K2_GetActorLocation')
        g.call('manager','GameplayStatics','GetPlayerCameraManager');g.call('camera','PlayerCameraManager','GetCameraLocation')
        g.call('view','KismetMathLibrary','Subtract_VectorVector');g.call('flat','KismetMathLibrary','Multiply_VectorVector');g.val('flat','B','(X=1,Y=1,Z=0)')
        g.call('direction','KismetMathLibrary','Normal');g.call('hitDelta','KismetMathLibrary','Subtract_VectorVector')
        g.call('depth','KismetMathLibrary','Dot_VectorVector');g.call('front','KismetMathLibrary','LessEqual_DoubleDouble');g.val('front','B',0.)
        for a,b in [('entry.then','result.execute'),('player.ReturnValue','p.self'),('manager.ReturnValue','camera.self'),('p.ReturnValue','view.A'),('camera.ReturnValue','view.B'),('view.ReturnValue','flat.A'),('flat.ReturnValue','direction.A'),('entry.Point','hitDelta.A'),('p.ReturnValue','hitDelta.B'),('hitDelta.ReturnValue','depth.A'),('direction.ReturnValue','depth.B'),('depth.ReturnValue','front.A'),('front.ReturnValue','result.Allowed')]:g.wire(a,b)
        g.build();unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset(bp))
        ids=refs(bp,'EventGraph');g=Graph(bp,'EventGraph')
        for prefix,source,hit,nextref in [
            ('Body',ids['Branch_62']+'.then' if 'Branch_62' in ids else ids['Node_8']+'.LoopBody',ids['BreakHitResult_4']+'.ImpactPoint',ids['Branch_24']+'.execute'),
            ('Center',ids['Node_40']+'.LoopBody',ids['BreakHitResult_41']+'.ImpactPoint',ids['Branch_38']+'.execute')]:
            g.call(prefix+'Depth',bp,'IsOcclusionHitInFront');g.node(prefix+'Front','branch')
            for a,b in [(source,prefix+'Depth.execute'),(hit,prefix+'Depth.Point'),(prefix+'Depth.then',prefix+'Front.execute'),(prefix+'Depth.Allowed',prefix+'Front.Condition'),(prefix+'Front.then',nextref)]:g.wire(a,b)
        g.build();unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset(bp));unreal.EditorAssetLibrary.save_asset(bp,False)

"""Editor authoring: spatial and temporal hysteresis for previously hidden architecture."""
import unreal
exec(open(r'D:/GAMES/ChumBell/ChumBell/Scripts/rebuild_corridor_sewer.py',encoding='utf-8').read())

def stabilize():
    assert not unreal.EditorLevelLibrary.get_game_world()
    for bp in [CAM,'/Game/Blueprints/Camera/BP_CameraOcclusionManager']:
        if B.function_exists(bp,'IsOccluderNearPlayer'):
            ids=refs(bp,'RememberOccluder');assert B.set_node_pin_value(bp,'RememberOccluder',ids['Add_DoubleDouble_4'],'B','1.25')
            unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset(bp));unreal.EditorAssetLibrary.save_asset(bp,False)
            continue
        assert B.create_function_graph(bp,'IsOccluderNearPlayer')
        assert B.add_function_parameter(bp,'IsOccluderNearPlayer','Occluder','AActor',False)
        assert B.add_function_parameter(bp,'IsOccluderNearPlayer','Near','bool',True)
        g=Graph(bp,'IsOccluderNearPlayer');g.node('entry','function_entry',existing='true');g.node('result','function_result',existing='true')
        g.call('player','GameplayStatics','GetPlayerPawn');g.call('loc','Actor','K2_GetActorLocation');g.call('bounds','Actor','GetActorBounds')
        g.val('bounds','bOnlyCollidingComponents','true')
        g.call('offset','KismetMathLibrary','Subtract_VectorVector');g.call('delta','KismetMathLibrary','BreakVector');g.call('extent','KismetMathLibrary','BreakVector')
        for a,b in [('player.ReturnValue','loc.self'),('entry.Occluder','bounds.self'),('loc.ReturnValue','offset.A'),('bounds.Origin','offset.B'),('offset.ReturnValue','delta.InVec'),('bounds.BoxExtent','extent.InVec')]:g.wire(a,b)
        for axis in ['X','Y']:
            g.call('abs'+axis,'KismetMathLibrary','Abs');g.call('edge'+axis,'KismetMathLibrary','Subtract_DoubleDouble');g.call('positive'+axis,'KismetMathLibrary','FMax');g.val('positive'+axis,'B',0)
            g.call('sq'+axis,'KismetMathLibrary','Multiply_DoubleDouble')
            for a,b in [('delta.'+axis,'abs'+axis+'.A'),('abs'+axis+'.ReturnValue','edge'+axis+'.A'),('extent.'+axis,'edge'+axis+'.B'),('edge'+axis+'.ReturnValue','positive'+axis+'.A'),('positive'+axis+'.ReturnValue','sq'+axis+'.A'),('positive'+axis+'.ReturnValue','sq'+axis+'.B')]:g.wire(a,b)
        g.call('distance','KismetMathLibrary','Add_DoubleDouble');g.call('close','KismetMathLibrary','Less_DoubleDouble');g.val('close','B',1000000)
        for a,b in [('sqX.ReturnValue','distance.A'),('sqY.ReturnValue','distance.B'),('distance.ReturnValue','close.A'),('close.ReturnValue','result.Near'),('entry.then','result.execute')]:g.wire(a,b)
        g.build();unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset(bp))
        ids=refs(bp,'KeepOccluderHidden');g=Graph(bp,'KeepOccluderHidden')
        g.call('NearPlayer',bp,'IsOccluderNearPlayer');g.call('HoldStable','KismetMathLibrary','BooleanOR')
        for a,b in [(ids['entry']+'.then','NearPlayer.execute'),(ids['entry']+'.Occluder','NearPlayer.Occluder'),('NearPlayer.then',ids['Branch_4']+'.execute'),('NearPlayer.Near','HoldStable.B'),(ids['Less_DoubleDouble_11']+'.ReturnValue','HoldStable.A'),('HoldStable.ReturnValue',ids['result']+'.Keep')]:g.wire(a,b)
        g.build()
        ids=refs(bp,'RememberOccluder');assert B.set_node_pin_value(bp,'RememberOccluder',ids['Add_DoubleDouble_4'],'B','1.25')
        unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset(bp));unreal.EditorAssetLibrary.save_asset(bp,False)

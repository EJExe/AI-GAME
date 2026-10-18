"""Remove overbroad spatial hiding; retain a short temporal trace-loss grace."""
import unreal
exec(open(r'D:/GAMES/ChumBell/ChumBell/Scripts/rebuild_corridor_sewer.py',encoding='utf-8').read())

def repair():
    assert not unreal.EditorLevelLibrary.get_game_world()
    for bp in [CAM,'/Game/Blueprints/Camera/BP_CameraOcclusionManager']:
        ids=refs(bp,'KeepOccluderHidden');g=Graph(bp,'KeepOccluderHidden')
        g.wire(ids['Less_DoubleDouble_11']+'.ReturnValue',ids['result']+'.Keep');g.build()
        ids=refs(bp,'RememberOccluder');assert B.set_node_pin_value(bp,'RememberOccluder',ids['Add_DoubleDouble_4'],'B','.45')
        unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset(bp));unreal.EditorAssetLibrary.save_asset(bp,False)

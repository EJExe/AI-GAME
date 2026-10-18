"""Editor-only, reference-aware asset moves. Keep redirectors for compatibility."""
import unreal

MOVES=[
 ('/Game/AI/BT_Enemy','/Game/AI/Legacy/BT_Enemy_Legacy'),
 ('/Game/AI/BTT_EnemyCombat','/Game/AI/Legacy/BTT_EnemyCombat_Legacy'),
 ('/Game/AI/BB_Enemy','/Game/AI/Blackboards/BB_EnemyBase'),
 ('/Game/AI/BB_Enemy_Tactical','/Game/AI/Blackboards/BB_Enemy'),
 ('/Game/AI/BT_Enemy_Tactical','/Game/AI/BehaviorTrees/BT_Enemy'),
 ('/Game/AI/BP_EnemyAIController','/Game/AI/Controllers/BP_EnemyAIController'),
 ('/Game/AI/Elsa/BB_Elsa','/Game/AI/Blackboards/BB_Elsa'),
 ('/Game/AI/Elsa/BT_Elsa','/Game/AI/BehaviorTrees/BT_Elsa'),
 ('/Game/AI/Elsa/BP_ElsaAIController','/Game/AI/Controllers/BP_ElsaAIController'),
]

def run():
    assert not unreal.WidgetService.is_pie_running(), 'Stop PIE first'
    for folder in ['Controllers','Perception','Blackboards','BehaviorTrees','Tasks','Services','Legacy']:
        path='/Game/AI/'+folder
        if not unreal.EditorAssetLibrary.does_directory_exist(path):
            assert unreal.EditorAssetLibrary.make_directory(path),path
    for source,destination in MOVES:
        # A second execution must not rename the old redirector into the new asset.
        if unreal.EditorAssetLibrary.does_asset_exist(destination):
            print('Already organized',destination)
            continue
        assert unreal.EditorAssetLibrary.does_asset_exist(source),source
        assert unreal.EditorAssetLibrary.rename_asset(source,destination),(source,destination)
        print('MOVED',source,'->',destination)
    for _,destination in MOVES:
        assert unreal.EditorAssetLibrary.save_asset(destination,False)
    print('AI asset moves completed')

if __name__=='__main__':run()

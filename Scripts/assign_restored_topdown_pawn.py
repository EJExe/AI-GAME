import unreal

PLAYER_PATH = '/Game/Blueprints/Characters/BP_PlayerCharacter_TopDown'
GAMEMODE_PATH = '/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode'
LEVEL = '/Game/Maps/L_Level01_BellCourtyard'

player_bp = unreal.load_asset(PLAYER_PATH)
game_mode_bp = unreal.load_asset(GAMEMODE_PATH)
if not player_bp or not game_mode_bp:
    raise RuntimeError('Restored player or game mode Blueprint is missing.')

# Compile the recovered Blueprint before it becomes the default playable Pawn.
unreal.BlueprintEditorLibrary.compile_blueprint(player_bp)
unreal.EditorAssetLibrary.save_loaded_asset(player_bp)

gm_cdo = unreal.get_default_object(game_mode_bp.generated_class())
gm_cdo.set_editor_property('default_pawn_class', player_bp.generated_class())
unreal.BlueprintEditorLibrary.compile_blueprint(game_mode_bp)
unreal.EditorAssetLibrary.save_loaded_asset(game_mode_bp)

unreal.EditorLoadingAndSavingUtils.load_map(LEVEL)
world = unreal.EditorLevelLibrary.get_editor_world()
world.get_world_settings().set_editor_property('default_game_mode', game_mode_bp.generated_class())
unreal.EditorLevelLibrary.save_current_level()
unreal.log('RESTORED_TOPDOWN_ASSIGNED pawn={} game_mode={}'.format(player_bp.generated_class(), game_mode_bp.generated_class()))

import unreal

PLAYER_PATH = '/Game/Blueprints/Characters/BP_PlayerCharacter'
GAMEMODE_PATH = '/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode'
LEVEL = '/Game/Maps/L_Level01_BellCourtyard'

player_bp = unreal.load_asset(PLAYER_PATH)
game_mode_bp = unreal.load_asset(GAMEMODE_PATH)
if not player_bp or not game_mode_bp:
    raise RuntimeError('The stock Third Person Blueprint assets are missing.')

# BP_PlayerCharacter is a clean child of the Third Person template. It keeps the
# template's Enhanced Input WASD graph while using a fixed, top-down camera.
player_cdo = unreal.get_default_object(player_bp.generated_class())
player_cdo.set_editor_property('use_controller_rotation_yaw', False)
for component in player_cdo.get_components_by_class(unreal.SpringArmComponent):
    component.set_editor_property('target_arm_length', 1800.0)
    component.set_editor_property('relative_rotation', unreal.Rotator(-58.0, 0.0, 0.0))
    component.set_editor_property('use_pawn_control_rotation', False)
    component.set_editor_property('do_collision_test', False)
for component in player_cdo.get_components_by_class(unreal.CameraComponent):
    component.set_editor_property('use_pawn_control_rotation', False)
unreal.BlueprintEditorLibrary.compile_blueprint(player_bp)
unreal.EditorAssetLibrary.save_loaded_asset(player_bp)

# Use this known-good Pawn and bypass the broken BP_PlayerCharacter_TopDown.
gm_cdo = unreal.get_default_object(game_mode_bp.generated_class())
gm_cdo.set_editor_property('default_pawn_class', player_bp.generated_class())
unreal.BlueprintEditorLibrary.compile_blueprint(game_mode_bp)
unreal.EditorAssetLibrary.save_loaded_asset(game_mode_bp)

# The new level explicitly uses the stock Third Person game mode, avoiding a map override.
unreal.EditorLoadingAndSavingUtils.load_map(LEVEL)
world = unreal.EditorLevelLibrary.get_editor_world()
world_settings = world.get_world_settings()
world_settings.set_editor_property('default_game_mode', game_mode_bp.generated_class())
unreal.EditorLevelLibrary.save_current_level()

unreal.log('RESTORE_CONTROLS pawn={} game_mode={} level={}'.format(player_bp.generated_class(), game_mode_bp.generated_class(), LEVEL))

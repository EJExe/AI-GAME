import unreal

ROOT = '/Game'
ASSETS = unreal.AssetToolsHelpers.get_asset_tools()
EDITOR = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

def ensure_folder(path):
    if not unreal.EditorAssetLibrary.does_directory_exist(path):
        unreal.EditorAssetLibrary.make_directory(path)

for folder in ['/Game/Maps', '/Game/Blueprints', '/Game/Blueprints/Characters', '/Game/UI']:
    ensure_folder(folder)

# Blueprint wrapper deliberately has the name specified in the production plan.
source = unreal.load_asset('/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter')
target_path = '/Game/Blueprints/Characters/BP_PlayerCharacter'
if not unreal.EditorAssetLibrary.does_asset_exist(target_path):
    ASSETS.duplicate_asset('BP_PlayerCharacter', '/Game/Blueprints/Characters', source)
player_bp = unreal.load_asset(target_path)
player_class = player_bp.generated_class()
player_cdo = unreal.get_default_object(player_class)

# Fixed isometric camera; controller rotation is not used by either arm or camera.
for component in player_cdo.get_components_by_class(unreal.SpringArmComponent):
    component.set_editor_property('target_arm_length', 1800.0)
    component.set_editor_property('relative_rotation', unreal.Rotator(-58.0, 0.0, 0.0))
    component.set_editor_property('use_pawn_control_rotation', False)
    component.set_editor_property('do_collision_test', False)
for component in player_cdo.get_components_by_class(unreal.CameraComponent):
    component.set_editor_property('use_pawn_control_rotation', False)
player_cdo.set_editor_property('use_controller_rotation_yaw', False)
unreal.BlueprintEditorLibrary.compile_blueprint(player_bp)
unreal.EditorAssetLibrary.save_loaded_asset(player_bp)

# Keep a named widget asset ready for the combat-day UI expansion.
hud_path = '/Game/UI/WBP_PlayerHUD'
if not unreal.EditorAssetLibrary.does_asset_exist(hud_path):
    factory = unreal.WidgetBlueprintFactory()
    ASSETS.create_asset('WBP_PlayerHUD', '/Game/UI', unreal.WidgetBlueprint, factory)

level_path = '/Game/Maps/L_Prototype'
if unreal.EditorAssetLibrary.does_asset_exist(level_path):
    unreal.log_warning('L_Prototype already exists; the script will not overwrite it.')
    raise RuntimeError('L_Prototype already exists. Delete it manually only if you intend to regenerate the greybox.')
unreal.EditorLevelLibrary.new_level(level_path)

cube = unreal.load_asset('/Engine/BasicShapes/Cube')
def block(name, loc, scale):
    actor = EDITOR.spawn_actor_from_object(cube, unreal.Vector(*loc))
    actor.set_actor_label(name)
    actor.set_actor_scale3d(unreal.Vector(*scale))
    return actor

# 40x30m sealed greybox: floor, four boundaries (east has a visible passage), central column.
block('Floor', (0, 0, -55), (40, 30, .5))
block('North_Wall', (0, 3000, 250), (40, .5, 3))
block('South_Wall', (0, -3000, 250), (40, .5, 3))
block('West_Wall', (-4000, 0, 250), (.5, 30, 3))
block('East_Wall_North', (4000, 1650, 250), (.5, 13.5, 3))
block('East_Wall_South', (4000, -1650, 250), (.5, 13.5, 3))
block('Center_Column', (300, 250, 350), (2.0, 2.0, 4.0))
block('Passage_Wall_A', (-1200, -800, 250), (8, .5, 3))
block('Passage_Wall_B', (-1200, -2000, 250), (8, .5, 3))

start = EDITOR.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(-2500, 1200, 100))
start.set_actor_label('PlayerStart_Day1')
unreal.EditorLevelLibrary.save_current_level()
unreal.log('DAY 1: L_Prototype and BP_PlayerCharacter created successfully.')

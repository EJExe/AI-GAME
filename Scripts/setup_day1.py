import unreal

ASSET_ROOT = "/Game"

def ensure_folder(path):
    unreal.EditorAssetLibrary.make_directory(path)

for folder in [
    "/Game/Blueprints/Characters", "/Game/Blueprints/Enemies", "/Game/Blueprints/Components",
    "/Game/Blueprints/Interactables", "/Game/AI", "/Game/Animations", "/Game/Maps",
    "/Game/Materials", "/Game/VFX", "/Game/Audio", "/Game/Data", "/Game/UI"
]:
    ensure_folder(folder)

# HUD asset is deliberately minimal on Day 1: it establishes the named UI asset and can be
# filled visually in UMG while the native HUD provides the two runtime bars when compiled.
hud_path = "/Game/UI/WBP_PlayerHUD"
if not unreal.EditorAssetLibrary.does_asset_exist(hud_path):
    factory = unreal.WidgetBlueprintFactory()
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    tools.create_asset("WBP_PlayerHUD", "/Game/UI", unreal.WidgetBlueprint, factory)

# Make the prototype map deterministic and free of template level actors.
level_path = "/Game/Maps/L_Prototype"
if not unreal.EditorAssetLibrary.does_asset_exist(level_path):
    unreal.EditorLevelLibrary.new_level(level_path)
else:
    unreal.EditorLevelLibrary.load_level(level_path)

world = unreal.EditorLevelLibrary.get_editor_world()

for actor in unreal.EditorLevelLibrary.get_all_level_actors():
    if isinstance(actor, unreal.StaticMeshActor) or isinstance(actor, unreal.PlayerStart) or actor.get_actor_label().startswith("Day1_"):
        unreal.EditorLevelLibrary.destroy_actor(actor)

cube = unreal.load_asset("/Engine/BasicShapes/Cube.Cube")
material = unreal.load_asset("/Game/LevelPrototyping/Materials/MI_PrototypeGrid_Gray.MI_PrototypeGrid_Gray")

def block(name, loc, scale):
    actor = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(*loc))
    actor.set_actor_label(name)
    comp = actor.static_mesh_component
    comp.set_static_mesh(cube)
    if material:
        comp.set_material(0, material)
    actor.set_actor_scale3d(unreal.Vector(*scale))
    return actor

# Closed 36 x 28 m room, a central column, and a narrow two-sided passage.
block("Floor", (0, 0, -50), (18, 14, 0.5))
block("North_Wall", (0, 1400, 150), (18, 0.5, 2.5))
block("South_Wall", (0, -1400, 150), (18, 0.5, 2.5))
block("West_Wall", (-1800, 0, 150), (0.5, 14, 2.5))
block("East_Wall_North", (1800, 950, 150), (0.5, 4.5, 2.5))
block("East_Wall_South", (1800, -950, 150), (0.5, 4.5, 2.5))
block("Column", (280, 180, 210), (1.35, 1.35, 3.1))
block("Passage_West", (-650, 700, 140), (0.5, 7, 2.4))
block("Passage_East", (-650, -700, 140), (0.5, 7, 2.4))

start = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(-1250, 0, 120))
start.set_actor_label("PlayerStart_Day1")

# The old map was fully unlit, which rendered as a black screen at runtime.
sun = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 900))
sun.set_actor_label("Day1_KeyLight")
sun.set_actor_rotation(unreal.Rotator(-52, -35, 0), False)
sun.light_component.set_editor_property("intensity", 8.0)
sun.light_component.set_editor_property("light_color", unreal.Color(161, 191, 255, 255))
sky = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 700))
sky.set_actor_label("Day1_SkyLight")
sky.light_component.set_editor_property("intensity", 1.2)

unreal.EditorLevelLibrary.save_current_level()
unreal.EditorAssetLibrary.save_asset(hud_path, only_if_is_dirty=False)

# Preserve the pre-existing BP_PlayerCharacter and derive the Day 1 pawn from the working
# Third Person template, so its mesh, input and camera components remain valid.
day1_pawn_path = "/Game/Blueprints/Characters/BP_PlayerCharacter_TopDown"
if not unreal.EditorAssetLibrary.does_asset_exist(day1_pawn_path):
    unreal.EditorAssetLibrary.duplicate_asset(
        "/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter", day1_pawn_path
    )
player_bp = unreal.load_asset(day1_pawn_path)
game_mode_bp = unreal.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode")
controller_bp = unreal.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonPlayerController")
if player_bp and game_mode_bp:
    player_class = unreal.EditorAssetLibrary.load_blueprint_class(day1_pawn_path)
    game_mode_cdo = unreal.get_default_object(game_mode_bp.generated_class())
    game_mode_cdo.set_editor_property("default_pawn_class", player_class)
    unreal.EditorAssetLibrary.save_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode", only_if_is_dirty=False)

if player_bp:
    player_cdo = unreal.get_default_object(player_bp.generated_class())
    player_cdo.set_editor_property("use_controller_rotation_yaw", False)
    movement = player_cdo.get_component_by_class(unreal.CharacterMovementComponent)
    if movement:
        movement.set_editor_property("orient_rotation_to_movement", False)
        movement.set_editor_property("max_walk_speed", 550.0)
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    handles = sds.k2_gather_subobject_data_for_blueprint(player_bp)
    for handle in handles:
        data = unreal.SubobjectDataBlueprintFunctionLibrary.get_data(handle)
        component = unreal.SubobjectDataBlueprintFunctionLibrary.get_associated_object(data)
        if isinstance(component, unreal.SpringArmComponent):
            component.set_editor_property("target_arm_length", 1450.0)
            component.set_editor_property("relative_rotation", unreal.Rotator(pitch=-58.0, yaw=0.0, roll=0.0))
            component.set_editor_property("use_pawn_control_rotation", False)
            component.set_editor_property("do_collision_test", False)
        elif isinstance(component, unreal.CameraComponent):
            component.set_editor_property("use_pawn_control_rotation", False)
    unreal.BlueprintEditorLibrary.compile_blueprint(player_bp)
    unreal.EditorAssetLibrary.save_asset(day1_pawn_path, only_if_is_dirty=False)

if controller_bp:
    controller_cdo = unreal.get_default_object(controller_bp.generated_class())
    controller_cdo.set_editor_property("show_mouse_cursor", True)
    controller_cdo.set_editor_property("enable_click_events", False)
    unreal.EditorAssetLibrary.save_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonPlayerController", only_if_is_dirty=False)

unreal.log("ChumBell Day 1 map and folders created.")

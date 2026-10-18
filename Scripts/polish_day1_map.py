import unreal

level_path = "/Game/Maps/L_Prototype"
unreal.EditorLevelLibrary.load_level(level_path)

def put_in_folder(actor, folder):
    actor.set_folder_path(folder)

actors = unreal.EditorLevelLibrary.get_all_level_actors()
for actor in actors:
    label = actor.get_actor_label()
    if label == "PlayerStart_Day1":
        put_in_folder(actor, "Gameplay/Player")
    elif label.startswith("Day1_"):
        put_in_folder(actor, "Environment/Lighting")
    elif any(word in label for word in ["Floor", "Wall", "Column", "Passage"]):
        put_in_folder(actor, "Environment/Geometry")
    else:
        put_in_folder(actor, "Environment/Props")

# Add the missing atmosphere.  It supplies a visible sky instead of a black background.
if not any(actor.get_actor_label() == "Day1_SkyAtmosphere" for actor in actors):
    atmosphere = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.SkyAtmosphere, unreal.Vector(0, 0, 0))
    atmosphere.set_actor_label("Day1_SkyAtmosphere")
    put_in_folder(atmosphere, "Environment/Lighting")

for actor in unreal.EditorLevelLibrary.get_all_level_actors():
    if actor.get_actor_label() == "Day1_KeyLight":
        actor.light_component.set_editor_property("atmosphere_sun_light", True)
        actor.light_component.set_editor_property("intensity", 5.0)
    if actor.get_actor_label() == "Day1_SkyLight":
        actor.light_component.set_editor_property("intensity", 1.5)

unreal.EditorLevelLibrary.save_current_level()

# Day 1 movement tuning, stored in the playable Blueprint only.
pawn_path = "/Game/Blueprints/Characters/BP_PlayerCharacter_TopDown"
pawn_bp = unreal.load_asset(pawn_path)
pawn_cdo = unreal.get_default_object(pawn_bp.generated_class())
pawn_cdo.set_editor_property("use_controller_rotation_yaw", True)
movement = pawn_cdo.get_component_by_class(unreal.CharacterMovementComponent)
if movement:
    movement.set_editor_property("orient_rotation_to_movement", False)
    movement.set_editor_property("max_walk_speed", 650.0)
    movement.set_editor_property("max_acceleration", 3000.0)
    movement.set_editor_property("braking_deceleration_walking", 2200.0)
    movement.set_editor_property("ground_friction", 8.0)
    movement.set_editor_property("air_control", 0.0)
    movement.set_editor_property("jump_z_velocity", 0.0)
unreal.BlueprintEditorLibrary.compile_blueprint(pawn_bp)
unreal.EditorAssetLibrary.save_asset(pawn_path, only_if_is_dirty=False)
unreal.log("Day 1 folders, sky, lighting and movement tuning saved.")

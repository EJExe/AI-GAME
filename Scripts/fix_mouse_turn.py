import unreal

# Keep the camera fixed while the pawn inherits yaw from the template Look input.
# This modifies only the Day 1 pawn Blueprint; the level is intentionally untouched.
pawn_path = "/Game/Blueprints/Characters/BP_PlayerCharacter_TopDown"
pawn_bp = unreal.load_asset(pawn_path)
pawn_cdo = unreal.get_default_object(pawn_bp.generated_class())
pawn_cdo.set_editor_property("use_controller_rotation_yaw", True)

movement = pawn_cdo.get_component_by_class(unreal.CharacterMovementComponent)
if movement:
    movement.set_editor_property("orient_rotation_to_movement", False)

unreal.BlueprintEditorLibrary.compile_blueprint(pawn_bp)
unreal.EditorAssetLibrary.save_asset(pawn_path, only_if_is_dirty=False)
unreal.log("Mouse yaw enabled on BP_PlayerCharacter_TopDown; map was not edited.")

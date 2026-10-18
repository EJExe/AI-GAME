import unreal

paths = [
    "/Game/Maps/L_Prototype",
    "/Game/Blueprints/Characters/BP_PlayerCharacter",
    "/Game/Blueprints/Characters/BP_PlayerCharacter_TopDown",
    "/Game/UI/WBP_PlayerHUD",
]
for path in paths:
    unreal.log("VERIFY_ASSET {} {}".format(path, unreal.EditorAssetLibrary.does_asset_exist(path)))

unreal.EditorLevelLibrary.load_level("/Game/Maps/L_Prototype")
actors = unreal.EditorLevelLibrary.get_all_level_actors()
labels = [actor.get_actor_label() for actor in actors]
unreal.log("VERIFY_ROOM_ACTORS {}".format(sorted(labels)))

game_mode = unreal.load_asset("/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode")
cdo = unreal.get_default_object(game_mode.generated_class())
unreal.log("VERIFY_PAWN_CLASS {}".format(cdo.get_editor_property("default_pawn_class").get_path_name()))

player = unreal.load_asset("/Game/Blueprints/Characters/BP_PlayerCharacter_TopDown")
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
handles = sds.k2_gather_subobject_data_for_blueprint(player)
for handle in handles:
    data = unreal.SubobjectDataBlueprintFunctionLibrary.get_data(handle)
    component = unreal.SubobjectDataBlueprintFunctionLibrary.get_associated_object(data)
    if isinstance(component, unreal.SpringArmComponent):
        unreal.log("VERIFY_CAMERA ARM={} ROT={} COLLISION={}".format(component.get_editor_property("target_arm_length"), component.get_editor_property("relative_rotation"), component.get_editor_property("do_collision_test")))

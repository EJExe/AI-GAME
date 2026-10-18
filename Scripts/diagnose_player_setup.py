import unreal

bp = unreal.load_asset('/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter')
gm_bp = unreal.load_asset('/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode')
for name, asset in [('Character', bp), ('GameMode', gm_bp)]:
    unreal.log('PLAYER_DIAG {} asset={} class={}'.format(name, asset, asset.generated_class() if asset else None))
if bp:
    cdo = unreal.get_default_object(bp.generated_class())
    unreal.log('PLAYER_DIAG Character use_yaw={} movement={}'.format(cdo.get_editor_property('use_controller_rotation_yaw'), cdo.get_movement_component()))
    for comp in cdo.get_components_by_class(unreal.SpringArmComponent):
        unreal.log('PLAYER_DIAG SpringArm name={} arm={} rot={} use_control={} collision={}'.format(comp.get_name(), comp.get_editor_property('target_arm_length'), comp.get_editor_property('relative_rotation'), comp.get_editor_property('use_pawn_control_rotation'), comp.get_editor_property('do_collision_test')))
    for comp in cdo.get_components_by_class(unreal.CameraComponent):
        unreal.log('PLAYER_DIAG Camera name={} rel={} use_control={}'.format(comp.get_name(), comp.get_editor_property('relative_location'), comp.get_editor_property('use_pawn_control_rotation')))
if gm_bp:
    cdo = unreal.get_default_object(gm_bp.generated_class())
    unreal.log('PLAYER_DIAG GameMode pawn={} controller={}'.format(cdo.get_editor_property('default_pawn_class'), cdo.get_editor_property('player_controller_class')))

"""Editor-only assertions for the real Blueprint instances in PIE.

Call verify(stage) from Unreal Python after arranging the corresponding input.
No mocked gameplay and no runtime Python dependency.
"""
import unreal

def context():
    world = unreal.EditorLevelLibrary.get_game_world()
    assert world, 'Start PIE on L_ElsaEncounter_Test first'
    cls = unreal.load_class(None, '/Game/Blueprints/Companion/BP_Elsa.BP_Elsa_C')
    actors = unreal.GameplayStatics.get_all_actors_of_class(world, cls)
    assert len(actors) == 1, f'Expected one Elsa, got {len(actors)}'
    return world, actors[0]

def verify(stage):
    world, elsa = context()
    get = elsa.get_editor_property
    if stage == 'menu_open':
        assert get('CommandWheelOpen'), 'Holding E must open radial menu'
    elif stage == 'aim_entered':
        assert get('ThrowAiming'), 'Stone command must enter aiming'
        assert unreal.SystemLibrary.is_valid(get('ThrowPreview')), 'Missing trajectory actor'
        assert unreal.SystemLibrary.is_valid(get('ThrowAimWidget')), 'Missing focused aiming input widget'
        assert get('AbilityCooldownRemaining') == 0, 'Aiming must not consume ability'
    elif stage == 'cancelled':
        assert not get('ThrowAiming'), 'Cancel must exit aiming'
        assert not unreal.SystemLibrary.is_valid(get('ThrowPreview')), 'Cancel left trajectory behind'
        assert get('AbilityCooldownRemaining') == 0, 'Cancel must not start cooldown'
    elif stage == 'thrown':
        assert not get('ThrowAiming'), 'Successful throw must exit aiming'
        assert get('AbilityCooldownRemaining') > 0, 'Throw must start cooldown'
        assert not unreal.SystemLibrary.is_valid(get('ThrowPreview')), 'Throw left trajectory behind'
    elif stage == 'offscreen':
        assert not get('ElsaOnScreen'), 'Test requires Elsa outside viewport'
        assert not get('ThrowAiming'), 'Offscreen Elsa must not enter aiming'
    elif stage == 'cooldown_disabled':
        assert get('AbilityCooldownRemaining') > 0, 'Test requires active cooldown'
        assert not get('AbilityAvailable'), 'Cooldown must disable stone'
        assert get('WheelSelection') != 2, 'Disabled sector must not be selectable'
    else:
        raise AssertionError(f'Unknown test stage: {stage}')
    print('PASS Elsa throw:', stage)

def verify_cancel_key(key_name):
    """Exercise the same typed-key handler used by both UMG key events."""
    world, elsa = context()
    elsa.call_method('TryUseAbility')
    verify('aim_entered')
    widget = elsa.get_editor_property('ThrowAimWidget')
    key = unreal.Key()
    key.set_editor_property('key_name', key_name)
    consumed = widget.call_method('HandleAimKey', (key,))
    assert consumed, f'{key_name} must be consumed by the aiming widget'
    verify('cancelled')
    assert not widget.is_in_viewport(), 'Cancelled aiming widget remains in viewport'
    print('PASS cancel key:', key_name)

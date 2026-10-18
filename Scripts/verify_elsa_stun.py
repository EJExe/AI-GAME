"""Editor-only regression checks against actual BP_Enemy instances in PIE."""
import unreal

def verify_hit(enemy):
    handled = enemy.call_method('OnElsaStoneHit', (enemy.get_actor_location(),))
    assert handled, 'Enemy must handle stone impact'
    assert enemy.get_editor_property('HitStunRemaining') >= 3.0, 'Stone must stun for 3 seconds'
    assert enemy.get_editor_property('StoneStunRemaining') >= 3.0
    assert not enemy.get_editor_property('AttackActive')
    assert not enemy.get_editor_property('HeavyHitPending')
    assert not enemy.get_editor_property('LightHitPending')
    widget = next(c for c in enemy.get_components_by_class(unreal.WidgetComponent)
                  if c.get_name() == 'StateIconWidget').get_user_widget_object()
    assert str(widget.get_editor_property('Label').get_text()) == '★', 'Missing stun icon'
    print('PASS stone stun and icon')

def verify_recovery(enemy):
    # Ordinary hit interruption must not shorten the stone's stun duration.
    enemy.call_method('EnemyAIUpdate', (0.5,))
    enemy.call_method('InterruptEnemyActions')
    enemy.call_method('EnemyAIUpdate', (0.5,))
    assert enemy.get_editor_property('HitStunRemaining') >= 1.99
    for _ in range(4):
        enemy.call_method('EnemyAIUpdate', (0.5,))
    assert enemy.get_editor_property('StoneStunRemaining') == 0
    assert enemy.get_editor_property('HitStunRemaining') == 0
    widget = next(c for c in enemy.get_components_by_class(unreal.WidgetComponent)
                  if c.get_name() == 'StateIconWidget').get_user_widget_object()
    assert str(widget.get_editor_property('Label').get_text()) != '★', 'Stale stun icon'
    print('PASS stun duration, resistance to shortening, icon recovery')

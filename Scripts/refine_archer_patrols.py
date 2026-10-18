"""Keep packs on one bank; clear the NE arch pier instead of grazing its capsule."""
import unreal

def run():
    assert not unreal.EditorLevelLibrary.get_game_world()
    act=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in act.get_all_level_actors():
        label=a.get_actor_label()
        if 'PatrolPack_ExitPair_' in label:
            pa=a.get_editor_property('PatrolPointA')+unreal.Vector(120,0,0);pb=a.get_editor_property('PatrolPointB')+unreal.Vector(120,0,0)
        elif 'PatrolPack_EastTriple_' in label:
            index=int(label.split('EastTriple_')[1][0]);offset=(index-1)*150
            pa=unreal.Vector(1100+offset,4700,10);pb=unreal.Vector(1550+offset,4700,10)
        else:continue
        a.set_editor_property('PatrolPointA',pa);a.set_editor_property('PatrolPointB',pb);a.set_actor_location(unreal.Vector(pa.x,pa.y,95),False,False)
    assert unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()

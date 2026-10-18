import unreal

LEVEL = '/Game/Maps/L_Level01_BellCourtyard'
unreal.EditorLoadingAndSavingUtils.load_map(LEVEL)
actors = unreal.EditorLevelLibrary.get_all_level_actors()
folders = set()
labels = set()
bad_collision = []
for actor in actors:
    labels.add(actor.get_actor_label())
    folders.add(str(actor.get_folder_path()))
    if isinstance(actor, unreal.StaticMeshActor):
        profile = actor.static_mesh_component.get_collision_profile_name()
        if str(profile) in ('NoCollision', 'OverlapAll'):
            bad_collision.append(actor.get_actor_label())
required_labels = ['Floor_Entry', 'PlayerStart_Level01', 'Column_Central_01', 'Gate_Final_-310', 'Bell_Main']
required_folders = ['Environment/Geometry', 'Environment/Props', 'Environment/Lighting', 'Gameplay/Player', 'Gameplay/Objectives']
missing_labels = [x for x in required_labels if x not in labels]
missing_folders = [x for x in required_folders if x not in folders]
unreal.log('LEVEL01_VERIFY actors={} folders={} missing_labels={} missing_folders={} bad_collision={}'.format(len(actors), sorted(folders), missing_labels, missing_folders, bad_collision))
if missing_labels or missing_folders or bad_collision:
    raise RuntimeError('Level verification failed')

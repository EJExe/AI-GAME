"""Creates the Day 1 greybox level using only Engine Cube/Cylinder primitives."""
import unreal

LEVEL = '/Game/Maps/L_Level01_BellCourtyard'
ACTORS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
CUBE = unreal.load_object(None, '/Engine/BasicShapes/Cube.Cube')
CYLINDER = unreal.load_object(None, '/Engine/BasicShapes/Cylinder.Cylinder')

def folder(path):
    if not unreal.EditorAssetLibrary.does_directory_exist(path):
        unreal.EditorAssetLibrary.make_directory(path)

def place(mesh, label, position, scale, outliner_folder):
    actor = ACTORS.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(*position))
    actor.static_mesh_component.set_static_mesh(mesh)
    actor.set_actor_label(label)
    actor.set_actor_scale3d(unreal.Vector(*scale))
    actor.set_folder_path(outliner_folder)
    return actor

def floor(label, x, y, width, length):
    # Engine cube is 100 cm: Z=.25 gives the requested 25 cm floor thickness.
    return place(CUBE, label, (x, y, -25), (width / 100.0, length / 100.0, .25), 'Environment/Geometry')

def wall(label, x, y, length, horizontal=True):
    # 50 cm thick and 450 cm high: all walls remain collision blockers.
    scale = (length / 100.0, .5, 4.5) if horizontal else (.5, length / 100.0, 4.5)
    return place(CUBE, label, (x, y, 450), scale, 'Environment/Geometry')

def column(label, x, y, radius=100, height=500, outliner_folder='Environment/Props'):
    return place(CYLINDER, label, (x, y, height / 2), (radius / 50.0, radius / 50.0, height / 100.0), outliner_folder)

def rubble(label, x, y, sx, sy, rot=0):
    actor = place(CUBE, label, (x, y, 90), (sx, sy, .9), 'Environment/Props')
    actor.set_actor_rotation(unreal.Rotator(0, rot, 0), False)
    return actor

for content_folder in ['/Game/Maps', '/Game/Blueprints/Characters', '/Game/UI']:
    folder(content_folder)
if unreal.EditorAssetLibrary.does_asset_exist(LEVEL):
    # The first commandlet created an empty shell; load it and populate it.
    unreal.EditorLoadingAndSavingUtils.load_map(LEVEL)
else:
    unreal.EditorLevelLibrary.new_level(LEVEL)

# 1. Entry: 8x18m corridor, player moves north (+Y).
floor('Floor_Entry', 0, -14500, 800, 1800)
wall('Wall_Entry_A', -425, -14500, 1800, False)
wall('Wall_Entry_B', 425, -14500, 1800, False)
wall('Wall_Entry_South', 0, -15400, 800, True)
player_start = ACTORS.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(0, -15000, 90))
player_start.set_actor_label('PlayerStart_Level01')
player_start.set_folder_path('Gameplay/Player')

# 2. Roll courtyard: 18x18m, with low barriers and 3m connection.
floor('Floor_RollCourtyard', 0, -10000, 1800, 1800)
wall('Wall_Roll_West', -925, -10000, 1800, False)
wall('Wall_Roll_East', 925, -10000, 1800, False)
wall('Wall_Roll_South_A', -650, -10925, 550, True)
wall('Wall_Roll_South_B', 650, -10925, 550, True)
wall('Wall_Roll_North_A', -650, -9075, 550, True)
wall('Wall_Roll_North_B', 650, -9075, 550, True)
rubble('Barrier_Roll_01', -360, -10000, 1.8, .55)
rubble('Barrier_Roll_02', 400, -9700, 1.4, .55)
rubble('Barrier_Roll_03', 120, -10450, .55, 1.3)
rubble('Rubble_Roll_01', -640, -9600, .35, .35, 20)
rubble('Rubble_Roll_02', 670, -10400, .35, .35, -15)

# 3. Trap corridor: 7m wide, 28m long with two 90 degree turns (S route).
floor('Floor_Trap_South', 0, -8150, 700, 1100)
floor('Floor_Trap_EastTurn', 550, -7600, 1100, 700)
floor('Floor_Trap_North', 1100, -6500, 700, 1500)
wall('Wall_Trap_South_West', -375, -8150, 1100, False)
wall('Wall_Trap_South_East', 375, -8450, 500, False)
wall('Wall_Trap_Turn_South', 550, -7950, 1100, True)
wall('Wall_Trap_Turn_North', 550, -7250, 500, True)
wall('Wall_Trap_North_West', 750, -6500, 1500, False)
wall('Wall_Trap_North_East', 1450, -6500, 1500, False)
for i, y in enumerate((-8350, -8100, -7850, -6850, -6550, -6250), 1):
    place(CUBE, 'TrapStrip_{:02d}'.format(i), (0 if y < -7400 else 1100, y, 2), (2.4, .45, .03), 'Environment/Props')
for i, pos in enumerate(((-250, -8250), (250, -7950), (900, -6750), (1300, -6400)), 1):
    place(CUBE, 'TrapSpike_{:02d}'.format(i), (pos[0], pos[1], 55), (.16, .16, .55), 'Environment/Props')
for i, pos in enumerate(((-365, -8100), (365, -7800), (735, -6700), (1465, -6300)), 1):
    rubble('Trap_Niche_{:02d}'.format(i), pos[0], pos[1], .35, .75)

# 4. Central courtyard: 32x28m; outer wall has open 8m southern and northern combat gates.
floor('Floor_CentralCourtyard', 0, 0, 3200, 2800)
wall('Wall_Central_West', -1650, 0, 2800, False)
wall('Wall_Central_East', 1650, 0, 2800, False)
wall('Wall_Central_South_A', -1200, -1450, 400, True)
wall('Wall_Central_South_B', 1200, -1450, 400, True)
wall('Wall_Central_North_A', -1200, 1450, 400, True)
wall('Wall_Central_North_B', 1200, 1450, 400, True)
for i, spec in enumerate(((-850, 560, 115, 520), (620, 450, 130, 600), (-420, -450, 95, 470), (950, -620, 110, 540)), 1):
    column('Column_Central_{:02d}'.format(i), *spec)
rubble('Cover_RuinedWall_01', -950, -250, 4.5, .6, 8)
rubble('Cover_RuinedWall_02', 820, 120, 4.0, .6, -15)
place(CYLINDER, 'Platform_Central', (0, 0, 25), (5.0, 5.0, .25), 'Environment/Geometry')

# Secret east branch and chest placeholder.
floor('Floor_SecretPassage', 2200, 150, 1100, 600)
floor('Floor_SecretDeadEnd', 3000, 150, 600, 900)
wall('Wall_Secret_North', 2700, 625, 1600, True)
wall('Wall_Secret_South', 2700, -325, 1600, True)
wall('Wall_Secret_East', 3300, 150, 900, False)
rubble('Chest_Secret_Placeholder', 3000, 150, .7, .5)
unreal.EditorLevelLibrary.get_selected_level_actors()

# 5. Key room: 16x14m, two supports, pedestal/key and closed final gate.
floor('Floor_KeyRoom', 0, 2600, 1600, 1400)
wall('Wall_Key_West', -850, 2600, 1400, False)
wall('Wall_Key_East', 850, 2600, 1400, False)
wall('Wall_Key_South_A', -600, 1875, 400, True)
wall('Wall_Key_South_B', 600, 1875, 400, True)
wall('Wall_Key_North', 0, 3325, 1600, True)
column('Column_Key_01', -420, 2700, 90, 430)
column('Column_Key_02', 420, 2700, 90, 430)
place(CYLINDER, 'Pedestal_Key', (0, 2600, 70), (1.25, 1.25, 1.4), 'Gameplay/Objectives')
place(CUBE, 'Key_Objective', (0, 2600, 170), (.25, .55, .2), 'Gameplay/Objectives')
for x in (-310, -100, 100, 310):
    place(CUBE, 'Gate_Final_{:+d}'.format(x), (x, 3325, 210), (.12, .18, 2.1), 'Gameplay/Objectives')

# 6. Bell arena: octagonal perimeter and open combat space, approx. 28m across.
floor('Floor_BellArena', 0, 5700, 2800, 2800)
wall('Wall_Arena_North', 0, 7150, 1600, True)
wall('Wall_Arena_South_A', -1100, 4250, 600, True)
wall('Wall_Arena_South_B', 1100, 4250, 600, True)
wall('Wall_Arena_West', -1450, 5700, 1600, False)
wall('Wall_Arena_East', 1450, 5700, 1600, False)
for label, loc, yaw in (('Wall_Arena_NW', (-1050, 6750), 45), ('Wall_Arena_NE', (1050, 6750), -45), ('Wall_Arena_SW', (-1050, 4650), -45), ('Wall_Arena_SE', (1050, 4650), 45)):
    actor = wall(label, loc[0], loc[1], 900, True)
    actor.set_actor_rotation(unreal.Rotator(0, yaw, 0), False)
for i, pos in enumerate(((-900, 6500), (0, 6750), (900, 6500), (-1150, 5700), (1150, 5700), (-900, 4900), (0, 4650), (900, 4900)), 1):
    column('Column_Arena_{:02d}'.format(i), pos[0], pos[1], 80, 460)
place(CYLINDER, 'Platform_Bell', (0, 5700, 50), (4.6, 4.6, 1.0), 'Environment/Geometry')
place(CYLINDER, 'Bell_Main', (0, 5700, 340), (2.1, 2.1, 4.8), 'Gameplay/Objectives')
rubble('Arena_RuinedWall_01', -700, 5250, 3.2, .6, 25)
rubble('Arena_RuinedWall_02', 700, 6150, 3.2, .6, -25)

# Basic non-black sky and neutral greybox lighting.
for actor_class, label, rot in ((unreal.DirectionalLight, 'DirectionalLight_Level01', unreal.Rotator(-52, -28, 0)), (unreal.SkyLight, 'SkyLight_Level01', unreal.Rotator()), (unreal.SkyAtmosphere, 'SkyAtmosphere_Level01', unreal.Rotator())):
    actor = ACTORS.spawn_actor_from_class(actor_class, unreal.Vector(0, 0, 0))
    actor.set_actor_label(label)
    actor.set_actor_rotation(rot, False)
    actor.set_folder_path('Environment/Lighting')

unreal.EditorLevelLibrary.save_current_level()
unreal.log('Created L_Level01_BellCourtyard: collision-ready primitive greybox saved.')

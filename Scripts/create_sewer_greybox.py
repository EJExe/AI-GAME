"""Create the separate sewer cutaway greybox. Original map is never saved/edited."""
import unreal
from collections import defaultdict

LEVEL='/Game/Maps/L_Sewer_Greybox'
ORIGINAL='/Game/Maps/L_Level01_BellCourtyard'
BASE='/Game/Greybox/Sewer'
ACT=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
LEV=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
CUBE=unreal.load_asset('/Engine/BasicShapes/Cube')
CYL=unreal.load_asset('/Engine/BasicShapes/Cylinder')
MATS={k:unreal.load_asset(BASE+'/Materials/M_Sewer_'+k) for k in ['Floor','Wall','Metal','Water','Elsa','Amber','Exit','Combat']}

def actor(cls,label,loc,folder,rot=None):
    a=ACT.spawn_actor_from_class(cls,unreal.Vector(*loc),rot or unreal.Rotator())
    assert a,label
    a.set_actor_label(label);a.set_folder_path(folder)
    return a

def box(label,loc,size,material='Wall',folder='Sewer/Geometry',collision=True,mesh=None,rot=None):
    a=actor(unreal.StaticMeshActor,label,loc,folder,rot)
    c=a.static_mesh_component;c.set_static_mesh(mesh or CUBE)
    c.set_material(0,MATS[material]);a.set_actor_scale3d(unreal.Vector(*(v/100. for v in size)))
    if not collision:c.set_collision_profile_name('NoCollision')
    return a

def sign(label,caption,loc,size=32,color=(.7,.85,.85)):
    a=actor(unreal.TextRenderActor,label,loc,'Sewer/Wayfinding',unreal.Rotator(pitch=54,yaw=180))
    c=a.text_render;c.set_text(unreal.Text(caption));c.set_world_size(size)
    c.set_text_render_color(unreal.Color(*(int(v*255) for v in color),255))
    c.set_horizontal_alignment(unreal.HorizTextAligment.EHTA_CENTER)
    return a

def run():
    assert not unreal.EditorLevelLibrary.get_game_world(),'Stop PIE'
    assert not unreal.EditorAssetLibrary.does_asset_exist(LEVEL),'Refuse to overwrite an existing map'
    assert not unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages(),'Do not close a dirty original map'
    assert LEV.new_level_from_template(LEVEL,ORIGINAL)
    world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    assert world.get_path_name().startswith(LEVEL+'.')
    # Keep only the original navigation brush/data, copied INSIDE THE NEW WORLD.
    # This avoids manufacturing invalid brush geometry from Python.
    for a in list(ACT.get_all_level_actors()):
        if not isinstance(a,(unreal.NavMeshBoundsVolume,unreal.RecastNavMesh,unreal.WorldSettings,unreal.LevelScriptActor)):
            ACT.destroy_actor(a)
    world.get_world_settings().set_editor_property('default_game_mode',unreal.load_class(None,
        '/Game/ThirdPerson/Blueprints/BP_ThirdPersonGameMode.BP_ThirdPersonGameMode_C'))
    cells=set()
    def rect(x0,x1,y0,y1):
        cells.update((x,y) for x in range(x0,x1+1) for y in range(y0,y1+1))
    rect(-1,1,0,5)       # dry arrival gallery
    rect(-3,3,6,10)      # first collector
    rect(2,3,11,14)      # main pressure corridor
    rect(-2,4,15,19)     # pump/combat chamber
    rect(0,1,20,22)      # exit stair/shaft stub
    rect(-6,-5,4,11);rect(-4,-2,4,4);rect(-4,1,11,11) # Elsa bypass A
    rect(6,7,13,21);rect(4,5,13,13);rect(2,5,21,21)   # Elsa bypass B
    water={(x,y) for x in [-1,0,1] for y in [7,9]}
    cells-=water
    # Merge floor rows. Every walkable floor is excluded from the camera fade system.
    rows=defaultdict(list)
    for x,y in cells:rows[y].append(x)
    for y,xs in sorted(rows.items()):
        xs=sorted(xs);start=last=xs[0]
        segments=[]
        for x in xs[1:]:
            if x!=last+1:segments.append((start,last));start=x
            last=x
        segments.append((start,last))
        for start,end in segments:
            a=box('Floor_%02d_%+d'%(y,start),((start+end+1)*200,y*400+200,-20),
                  ((end-start+1)*400,400,40),'Floor')
            a.tags=['CameraKeepVisible','SewerWalkable']
    # Boundary wall segments, with knee-high solid railings around non-enterable channels.
    edges=defaultdict(list)
    for x,y in cells:
        for dx,dy in [(0,-1),(0,1),(-1,0),(1,0)]:
            n=(x+dx,y+dy)
            if n in cells:continue
            height=100 if n in water else 360
            if dx:edges[('V',x+(1 if dx>0 else 0),height)].append(y)
            else:edges[('H',y+(1 if dy>0 else 0),height)].append(x)
    for (axis,line,height),vals in edges.items():
        vals=sorted(set(vals));start=last=vals[0];segments=[]
        for n in vals[1:]:
            if n!=last+1:segments.append((start,last));start=n
            last=n
        segments.append((start,last))
        for start,end in segments:
            center=(start+end+1)*200;length=(end-start+1)*400
            loc=(line*400,center,height/2) if axis=='V' else (center,line*400,height/2)
            size=(40,length+40,height) if axis=='V' else (length+40,40,height)
            box(('Rail' if height==100 else 'Wall')+'_%s_%d_%d'%(axis,line,start),loc,size,
                'Metal' if height==100 else 'Wall')
    for y in [7,9]:
        a=box('Water_Channel_%d'%y,(200,y*400+200,-80),(1200,400,20),'Water',collision=False)
        a.tags=['CameraKeepVisible','AttackHazard']
    # Flat colored markings communicate routes without adding HUD overlays.
    for x,y in [(0,3),(1,5),(2,6),(3,9),(3,12),(2,14),(3,16),(1,19),(1,21)]:
        box('Mark_Main_%d_%d'%(x,y),(x*400+200,y*400+200,2),(90,180,3),'Amber',collision=False)
    for x,y in [(-2,4),(-5,4),(-6,6),(-6,9),(-4,11),(-1,11),(4,13),(6,13),(7,16),(7,19),(4,21)]:
        box('Mark_Elsa_%d_%d'%(x,y),(x*400+200,y*400+200,3),(110,190,4),'Elsa',collision=False)
    # Sewer vocabulary, all Engine primitives: pump blocks, columns, side pipes and grate bridges.
    for i,(x,y) in enumerate([(-1000,2700),(1400,2700),(-1000,4300),(1400,4300),(-600,6300),(1800,6300),(-600,7700),(1800,7700)]):
        box('Pier_%02d'%i,(x,y,170),(100,100,340),'Metal',mesh=CYL)
    for i,(x,y) in enumerate([(-750,3500),(1150,3500),(200,4450),(500,7150)]):
        box('Pump_%02d'%i,(x,y,85),(210,140,170),'Metal','Sewer/Props')
    for i,(x,y,length) in enumerate([(-1080,3500,1300),(1480,3500,1300),(-680,7000,1400),(1880,7000,1400),(-2230,3300,1800),(2980,6900,2200)]):
        box('Pipe_%02d'%i,(x,y,220),(65,65,length),'Metal','Sewer/Props',False,CYL,unreal.Rotator(roll=90))
    for y in [2600,3400,4200]:
        for x in range(-350,801,150):
            box('BridgeGrate_%d_%d'%(y,x),(x,y,5),(18,360,10),'Metal','Sewer/Props',False)
    # Safe initial pocket with the existing protected pawn/game mode and companion.
    actor(unreal.PlayerStart,'PlayerStart_Sewer',(200,500,110),'Sewer/Gameplay',unreal.Rotator(yaw=90))
    actor(unreal.load_class(None,'/Game/Blueprints/Companion/BP_Elsa.BP_Elsa_C'),
          'Elsa_Sewer_Companion',(380,680,100),'Sewer/Gameplay')
    actor(unreal.load_class(None,'/Game/Blueprints/Camera/BP_CameraOcclusionManager.BP_CameraOcclusionManager_C'),
          'Sewer_CameraOcclusion',(0,0,0),'Sewer/Systems')
    enemy=unreal.load_class(None,'/Game/Blueprints/Enemies/BP_Enemy.BP_Enemy_C')
    for name,loc,yaw in [('Collector_West',(-850,3950,85),-90),('Collector_East',(1150,4050,85),-90),
                         ('Pump_Guard',(100,6500,85),90),('Exit_Guard',(1450,7500,85),180)]:
        actor(enemy,'Enemy_'+name,loc,'Sewer/Enemies',unreal.Rotator(yaw=yaw))
    cover=unreal.load_class(None,'/Game/Blueprints/Stealth/BP_StealthCoverZone.BP_StealthCoverZone_C')
    for i,loc in enumerate([(-750,2850,45),(-2100,3500,45),(1650,6100,45)]):
        a=actor(cover,'CoverZone_Sewer_%d'%i,loc,'Sewer/Stealth');a.set_actor_scale3d(unreal.Vector(1.25,1.25,1))
    # Two independent, physical Elsa-only bypass entrances. End connections stay open for backtracking.
    gate_cls=unreal.load_class(None,BASE+'/BP_SewerGate.BP_SewerGate_C')
    switch_cls=unreal.load_class(None,BASE+'/BP_ElsaSewerSwitch.BP_ElsaSewerSwitch_C')
    for name,gate_loc,switch_loc in [('A_Collector',(-600,1800,0),(-340,1800,0)),
                                     ('B_Pump',(1800,5400,0),(1500,5400,0))]:
        gate=actor(gate_cls,'ElsaGate_'+name,gate_loc,'Sewer/ElsaBypasses')
        gate.tags=['CameraKeepVisible','ElsaOnlyGate']
        switch=actor(switch_cls,'ElsaSwitch_'+name,switch_loc,'Sewer/ElsaBypasses')
        switch.set_editor_property('GateActor',gate)
    # One ordinary noise target in the collector supports distraction without opening a gate.
    actor(unreal.load_class(None,'/Game/Blueprints/Interactables/BP_ElsaDistractionTarget.BP_ElsaDistractionTarget_C'),
          'NoisePlate_Collector',(1250,2900,0),'Sewer/Stealth')
    # Large world-space greybox signs, oriented toward the fixed isometric camera.
    # Engine's offline TextRender font lacks Cyrillic; UMG switch labels remain Russian.
    sign('Sign_Entry','SEWERS / GREYBOX\nE: Elsa commands | Space: roll',(200,250,190),30)
    sign('Sign_RouteA','BYPASS A / SERVICE TUNNEL\nElsa > Stone > yellow switch',(-300,1450,220),26,(.1,.85,.95))
    sign('Sign_Collector','01 / COLLECTOR\nPatrols - bridges - distraction',(300,2400,260),32)
    sign('Sign_Cover','CROUCH IN GREEN COVER',(-750,2700,160),20,(.25,.9,.4))
    sign('Sign_RouteB','BYPASS B / DRAINAGE\nElsa-only switch',(1400,5050,250),26,(.1,.85,.95))
    sign('Sign_Pump','02 / PUMP STATION\nAmber: combat | Cyan: bypass',(500,6000,260),30)
    sign('Sign_Exit','EXIT\nEND OF GREYBOX',(400,8950,220),42,(.2,.95,.55))
    box('Exit_Marker',(400,8800,3),(650,220,5),'Exit',collision=False)
    # No ceiling slab: deliberate cutaway for the current fixed camera.
    sun=actor(unreal.DirectionalLight,'Sewer_CutawayLight',(0,0,1500),'Sewer/Lighting',unreal.Rotator(pitch=-60,yaw=-30))
    sun.light_component.set_editor_property('intensity',3.0)
    sky=actor(unreal.SkyLight,'Sewer_Ambient',(0,0,1000),'Sewer/Lighting')
    sky.light_component.set_editor_property('intensity',1.0)
    actor(unreal.SkyAtmosphere,'Sewer_Atmosphere',(0,0,-1000),'Sewer/Lighting')
    for i,(x,y,c) in enumerate([(200,900,'warm'),(-1600,1800,'cool'),(-2100,3300,'cool'),
                                (200,2800,'warm'),(200,4200,'warm'),(1200,5100,'warm'),
                                (2800,6000,'cool'),(2800,8000,'cool'),(400,6600,'warm'),(400,7900,'warm'),(400,8800,'cool')]):
        l=actor(unreal.PointLight,'Sewer_Lamp_%02d'%i,(x,y,300),'Sewer/Lighting')
        lc=l.light_component;lc.set_editor_property('intensity',240.)
        lc.set_editor_property('attenuation_radius',1100.)
        lc.set_editor_property('light_color',unreal.Color(120,210,235,255) if c=='cool' else unreal.Color(255,200,130,255))
        lc.set_editor_property('cast_shadows',False)
    # Rebuild navigation in this world only; runtime generation also updates opened gates.
    navsys=unreal.NavigationSystemV1.get_navigation_system(world)
    for a in ACT.get_all_level_actors():
        if isinstance(a,unreal.NavMeshBoundsVolume):
            a.set_actor_location(unreal.Vector(400,4600,250),False,False)
            a.set_actor_scale3d(unreal.Vector(34,50,7));a.set_folder_path('Sewer/Systems')
            if navsys:navsys.on_navigation_bounds_updated(a)
        if isinstance(a,unreal.RecastNavMesh):
            a.set_editor_property('runtime_generation',unreal.RuntimeGenerationType.DYNAMIC)
            a.set_editor_property('force_rebuild_on_load',True)
            a.set_folder_path('Sewer/Systems')
    unreal.SystemLibrary.execute_console_command(world,'RebuildNavigation')
    assert LEV.save_current_level()
    LEV.set_level_viewport_camera_info(unreal.Vector(-4300,3700,5000),unreal.Rotator(pitch=-50,yaw=0),'None')
    print('SEWER LEVEL SAVED',LEVEL,'walkable cells',len(cells),'actors',len(ACT.get_all_level_actors()))

# Run run() once explicitly. Never clears or overwrites an existing sewer level.

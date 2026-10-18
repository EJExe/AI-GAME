"""Editor-only authoring. Rebuild ONLY L_Sewer_Greybox; runtime remains Blueprint."""
import unreal
import math
from collections import defaultdict
exec(open(r'D:/GAMES/ChumBell/ChumBell/Scripts/create_sewer_assets.py',encoding='utf-8').read())
CAM='/Game/Greybox/Sewer/BP_SewerCameraOcclusion'
PLAYER='/Game/Blueprints/Characters/BP_PlayerCharacter_TopDown'

def refs(bp,g):
    ns=B.get_nodes_in_graph(bp,g);ds=B.get_graph_definition(bp,g)[0]
    assert len(ns)==len(ds)
    return {d.ref:n.node_id for d,n in zip(ds,ns)}

def combat_input():
    # One authoritative Enhanced Input Started event per click. Polling the mouse
    # alongside Started used a tick-released latch and could swallow quick clicks.
    ids=refs(PLAYER,'HandleAttackPress');g=Graph(PLAYER,'HandleAttackPress')
    g.wire(ids['Not_PreBool_1']+'.ReturnValue',ids['Branch_5']+'.Condition');g.build()
    ids=refs(PLAYER,'UpdateAttackInput');g=Graph(PLAYER,'UpdateAttackInput')
    g.wire(ids['entry']+'.then',ids['UpdateAttackBuffer_10']+'.execute');g.build()
    B.set_variable_default_value(PLAYER,'AttackBufferDuration','1.0')
    unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset(PLAYER))
    unreal.EditorAssetLibrary.save_asset(PLAYER,False)

def occlusion():
    # Both trace paths used to bypass their size branches entirely.
    for bp in [CAM,'/Game/Blueprints/Camera/BP_CameraOcclusionManager']:
        ids=refs(bp,'EventGraph');g=Graph(bp,'EventGraph')
        # Extents are HALF height: only architecture taller than 210cm qualifies.
        for r in ['Greater_DoubleDouble_23','Greater_DoubleDouble_37']:
            assert B.set_node_pin_value(bp,'EventGraph',ids[r],'B','105.0')
        source=ids.get('Branch_62',ids['Node_8'])
        g.wire(source+('.then' if 'Branch_62' in ids else '.LoopBody'),ids['Branch_24']+'.execute')
        g.wire(ids['Branch_24']+'.then',ids['Array_AddUnique_33']+'.execute')
        g.wire(ids['Node_40']+'.LoopBody',ids['Branch_38']+'.execute')
        g.wire(ids['Branch_38']+'.then',ids['Array_AddUnique_34']+'.execute')
        g.build();unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset(bp))
        unreal.EditorAssetLibrary.save_asset(bp,False)

def rebuild(layout=None):
    assert not unreal.EditorLevelLibrary.get_game_world()
    act=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    lev=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    assert world.get_path_name().startswith('/Game/Maps/L_Sewer_Greybox.')
    # All old sewer dressing/geometry is backed up. Preserve navigation and camera.
    for a in list(act.get_all_level_actors()):
        if not isinstance(a,(unreal.NavMeshBoundsVolume,unreal.RecastNavMesh,unreal.WorldSettings,unreal.LevelScriptActor)) and a.get_class().get_path_name()!=CAM+'.BP_SewerCameraOcclusion_C':
            act.destroy_actor(a)
    mats={k:material('M_Greybox_'+k,c) for k,c in {
        'Floor':(.28,.28,.28),'Wall':(.46,.46,.46),'Trim':(.34,.34,.34),
        'Water':(.13,.16,.16),'Gate':(.20,.20,.20),'Prop':(.37,.37,.37)}.items()}
    cube=unreal.load_asset('/Engine/BasicShapes/Cube')
    def spawn(cls,name,pos,rot=None):
        a=act.spawn_actor_from_class(cls,unreal.Vector(*pos),rot or unreal.Rotator())
        a.set_actor_label(name);a.set_folder_path('Sewer/CorridorGreybox');return a
    def box(name,pos,size,mat='Wall',collision=True,rot=None,keep=False):
        a=spawn(unreal.StaticMeshActor,name,pos,rot);c=a.static_mesh_component
        c.set_static_mesh(cube);c.set_material(0,mats[mat]);a.set_actor_scale3d(unreal.Vector(*(s/100 for s in size)))
        if not collision:c.set_collision_profile_name('NoCollision')
        if keep or size[2]<210:a.tags=['CameraKeepVisible']
        return a
    cells=set()
    def rect(x0,x1,y0,y1):
        cells.update((x,y) for x in range(x0,x1) for y in range(y0,y1))
    # 12m-wide vaulted collectors: 4m water, 4m dry bank on either side.
    rect(-3,3,0,42)
    for y in [10,22,34]:rect(-15,15,y-3,y+3)
    rect(-15,-9,7,37);rect(9,15,7,37)
    # Two narrow, gated service routes. Their far ends reconnect to the network.
    rect(-19,-3,3,5);rect(-19,-17,3,27);rect(-19,-15,25,27)
    rect(3,19,15,17);rect(17,19,15,41);rect(3,19,39,41)
    if layout:cells=set(layout['cells'])
    water=set()
    for x,y in cells:
        central=x in [-1,0] and not any(abs(y-k)<=2 for k in [2,10,16,22,28,34,40])
        cross=any(y in [k-1,k] for k in [10,22,34]) and -15<=x<15 and not any(abs(x-k)<=2 for k in [-12,0,12])
        side=x in [-13,-12,11,12] and 7<=y<37 and not any(abs(y-k)<=2 for k in [10,16,22,28,34])
        if (layout['water'](x,y) if layout else central or cross or side):water.add((x,y))
    dry=cells-water
    # Merge each row, retaining separate banks and physically traversable bridges.
    for kind,cs,z,h in [('Floor',dry,-20,40),('Water',water,-95,20)]:
        rows=defaultdict(list)
        for x,y in cs:rows[y].append(x)
        for y,xs in rows.items():
            xs=sorted(xs);start=last=xs[0]
            for x in xs[1:]+[10000]:
                if x!=last+1:
                    a=box('%s_%d_%d'%(kind,y,start),((start+last+1)*100,y*200+100,z),((last-start+1)*200,200,h),kind,True,keep=True)
                    if kind=='Water':a.tags=['CameraKeepVisible','AttackHazard']
                    start=x
                last=x
    # Perimeter stone walls and low channel curbs; no rail spans the bridge.
    edges=defaultdict(list)
    for x,y in dry:
        for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:
            n=x+dx,y+dy
            if n in dry:continue
            height=65 if n in water else 380
            axis='V' if dx else 'H';line=x+(dx>0) if dx else y+(dy>0)
            edges[axis,line,height].append(y if dx else x)
    for (axis,line,h),vs in edges.items():
        vs=sorted(set(vs));start=last=vs[0]
        for n in vs[1:]+[10000]:
            if n!=last+1:
                center=(start+last+1)*100;length=(last-start+1)*200
                pos=(line*200,center,h/2) if axis=='V' else (center,line*200,h/2)
                size=(35,length+35,h) if axis=='V' else (length+35,35,h)
                box('Boundary_%s_%d_%d_%d'%(axis,line,h,start),pos,size,'Trim' if h==65 else 'Wall')
                start=n
            last=n
    # Repeated ribs convey the reference's vaulted rhythm, without a solid roof
    # that would constantly obscure the isometric camera.
    for j,(cx,cy,angle) in enumerate(layout['arches'] if layout else [(0,y,0) for y in [1100,3000,5500,7700]]+[(x,y,90) for y in [2000,4400,6800] for x in [-1500,1500]]):
        for i in range(13):
            t=math.pi*i/12;r=520;d=r*math.cos(t)
            pos=(cx+d,cy,260+r*math.sin(t)) if angle==0 else (cx,cy+d,260+r*math.sin(t))
            box('Vault_%d_%d'%(j,i),pos,(140,100,90),'Trim',False,unreal.Rotator(pitch=90+math.degrees(t),yaw=angle))
        for d in [-520,520]:
            pos=(cx+d,cy,130) if angle==0 else (cx,cy+d,130)
            box('VaultPier_%d_%d'%(j,d),pos,(100,100,260),'Trim')
    for i,(x,y) in enumerate(layout['props'] if layout else [(-430,1500),(2800,3600),(-2800,5900),(420,7500)]):
        box('LowCover_%d'%i,(x,y,55),(150,190,110),'Prop',keep=True)
    spawn(unreal.PlayerStart,'PlayerStart_Sewer',layout['start'] if layout else (-400,400,110),unreal.Rotator(yaw=90))
    spawn(unreal.load_class(None,'/Game/Blueprints/Companion/BP_Elsa.BP_Elsa_C'),'Elsa_Sewer',layout['elsa'] if layout else (-380,650,100))
    enemy=unreal.load_class(None,'/Game/Blueprints/Enemies/BP_Enemy.BP_Enemy_C')
    for i,pos in enumerate(layout['enemies'] if layout else [(-400,2900,95),(2700,4200,95),(-2700,6500,95),(400,7400,95)]):
        spawn(enemy,'Enemy_Corridor_%d'%i,pos,unreal.Rotator(yaw=-90))
    cover=unreal.load_class(None,'/Game/Blueprints/Stealth/BP_StealthCoverZone.BP_StealthCoverZone_C')
    for i,pos in enumerate(layout['cover'] if layout else [(-420,1600,45),(2780,3500,45),(-2780,5800,45)]):spawn(cover,'Cover_%d'%i,pos)
    for i,(gatepos,switchpos) in enumerate(layout['gates'] if layout else [((-1000,800,0),(-700,800,0)),((1000,3200,0),(700,3200,0))]):
        gate=spawn(unreal.load_class(None,GATE+'.BP_SewerGate_C'),'ElsaGate_%d'%i,gatepos);gate.tags=['CameraKeepVisible','ElsaOnlyGate']
        sw=spawn(unreal.load_class(None,SWITCH+'.BP_ElsaSewerSwitch_C'),'ElsaLatch_%d'%i,switchpos)
        sw.set_editor_property('GateActor',gate);sw.tags=['CameraKeepVisible']
        for c in sw.get_components_by_class(unreal.WidgetComponent):c.set_visibility(False,True)
    sun=spawn(unreal.DirectionalLight,'GreyboxLight',(0,0,1500),unreal.Rotator(pitch=-65,yaw=-25));sun.light_component.set_editor_property('intensity',3.)
    sun.light_component.set_editor_property('forward_shading_priority',1)
    fill=spawn(unreal.DirectionalLight,'GreyboxFill',(0,0,1500),unreal.Rotator(pitch=-45,yaw=150))
    fill.light_component.set_editor_property('intensity',.65);fill.light_component.set_editor_property('cast_shadows',False)
    sky=spawn(unreal.SkyLight,'GreyboxAmbient',(0,0,1000));sky.light_component.set_editor_property('intensity',.7)
    nav=unreal.NavigationSystemV1.get_navigation_system(world)
    for a in act.get_all_level_actors():
        if isinstance(a,unreal.NavMeshBoundsVolume):
            a.set_actor_location(unreal.Vector(*(layout['navcenter'] if layout else (0,4200,250))),False,False);a.set_actor_scale3d(unreal.Vector(*(layout['navscale'] if layout else (42,46,7))))
            if nav:nav.on_navigation_bounds_updated(a)
    unreal.SystemLibrary.execute_console_command(world,'RebuildNavigation')
    assert lev.save_current_level()
    lev.set_level_viewport_fov(80.,'None')
    lev.set_level_viewport_camera_info(unreal.Vector(*(layout['overview'] if layout else (-6500,4200,8200))),unreal.Rotator(pitch=-54,yaw=0),'None')
    print('Rebuilt corridor sewer:',len(dry),'dry cells,',len(water),'water cells; original map untouched')

"""Editor-only fixes. Runtime remains Blueprint; original level geometry is untouched."""
import unreal, math
exec(open(r'D:/GAMES/ChumBell/ChumBell/Scripts/create_sewer_assets.py',encoding='utf-8').read())
PLAYER='/Game/Blueprints/Characters/BP_PlayerCharacter_TopDown'
ANIM='/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed'

def refs(bp,g):
    ns=B.get_nodes_in_graph(bp,g);ds=B.get_graph_definition(bp,g)[0]
    assert len(ns)==len(ds)
    return {d.ref:n.node_id for d,n in zip(ds,ns)}

def controls():
    ids=refs(PLAYER,'MoveWASD');g=Graph(PLAYER,'MoveWASD')
    g.call('MovementCamera','GameplayStatics','GetPlayerCameraManager')
    g.call('MovementCameraRotation','PlayerCameraManager','GetCameraRotation')
    g.wire('MovementCamera.ReturnValue','MovementCameraRotation.self')
    g.wire('MovementCameraRotation.ReturnValue',ids['BreakRotator_7']+'.InRot');g.build()
    unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset(PLAYER))
    assert unreal.EditorAssetLibrary.save_asset(PLAYER,False)

def enemy_stride():
    ids=refs(ANIM,'UpdateEnemyJogState')
    # Reference speeds are the sample coordinates of the existing locomotion BlendSpace.
    # Slow movement uses walk, not a jogging cycle forced to >=0.8 playback.
    for ref,pin,val in [('MakeLiteralDouble_16','Value','240.0'),
                        ('MakeLiteralDouble_26','Value','40.0'),
                        ('MakeLiteralDouble_32','Value','600.0'),
                        ('MakeLiteralDouble_33','Value','300.0'),('FMax_35','B','0.0')]:
        assert B.set_node_pin_value(ANIM,'UpdateEnemyJogState',ids[ref],pin,val)
    unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset(ANIM))
    assert unreal.EditorAssetLibrary.save_asset(ANIM,False)

def stone_material(name,tint):
    path='/Game/Greybox/Sewer/Materials/'+name
    if unreal.EditorAssetLibrary.does_asset_exist(path):return unreal.load_asset(path)
    edit=unreal.MaterialEditingLibrary
    m=AT.create_asset(name,'/Game/Greybox/Sewer/Materials',unreal.Material,unreal.MaterialFactoryNew())
    pos=edit.create_material_expression(m,unreal.MaterialExpressionWorldPosition,-600,0)
    normal=edit.create_material_expression(m,unreal.MaterialExpressionVertexNormalWS,-600,180)
    custom=edit.create_material_expression(m,unreal.MaterialExpressionCustom,-300,0)
    custom.set_editor_property('output_type',unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    custom.set_editor_property('code',('''
float2 uv = abs(N.z) > 0.6 ? P.xy / 180.0 : float2(abs(N.x)>abs(N.y)?P.y:P.x,P.z)/float2(140,65);
if(abs(N.z)<0.6) uv.x += fmod(floor(uv.y),2)*0.5;
float2 c=floor(uv), f=frac(uv);
float edge=min(min(f.x,1-f.x),min(f.y,1-f.y));
float variation=0.80+0.25*frac(sin(dot(c,float2(12.9898,78.233)))*43758.5453);
return lerp(float3(0.026,0.024,0.020),float3(%f,%f,%f)*variation,smoothstep(0.025,0.055,edge));
'''%tint))
    inputs=[]
    for n in ['P','N']:
        inp=unreal.CustomInput();inp.set_editor_property('input_name',n);inputs.append(inp)
    custom.set_editor_property('inputs',inputs)
    edit.connect_material_expressions(pos,'',custom,'P');edit.connect_material_expressions(normal,'',custom,'N')
    edit.connect_material_property(custom,'',unreal.MaterialProperty.MP_BASE_COLOR)
    rough=edit.create_material_expression(m,unreal.MaterialExpressionConstant,-250,220)
    rough.set_editor_property('r',.95);edit.connect_material_property(rough,'',unreal.MaterialProperty.MP_ROUGHNESS)
    edit.recompile_material(m);unreal.EditorAssetLibrary.save_loaded_asset(m)
    return m

def medieval():
    world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    assert world.get_path_name().startswith('/Game/Maps/L_Sewer_Greybox.')
    actor_sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    mats={
      'stone':stone_material('M_Medieval_Stone',(.20,.17,.125)),
      'paving':stone_material('M_Medieval_Paving',(.115,.115,.095)),
      'wood':material('M_Medieval_Wood',(.105,.055,.022)),
      'iron':material('M_Medieval_Iron',(.045,.035,.025)),
      'cloth':material('M_Medieval_Shroud',(.23,.20,.14)),
      'red':material('M_Medieval_PlagueMark',(.25,.025,.018)),
      'chalk':material('M_Medieval_Chalk',(.30,.27,.18))}
    # Only exact authored industrial pipe actors in the new map are removed.
    pipes={'Pipe_%02d'%i for i in range(6)}
    captions={'Sign_Entry':'PESTIS / 1349\nE: Elsa | Space: roll',
      'Sign_RouteA':'SERVANTS PASSAGE\nElsa: stone > rusted latch',
      'Sign_Collector':'OLD CISTERN\nPatrols - bridges - hiding',
      'Sign_Cover':'CROUCH IN COVER','Sign_RouteB':'THE OLD DRAIN\nElsa opens the side passage',
      'Sign_Pump':'CRYPT OF THE INFECTED\nFight or find another way',
      'Sign_Exit':'TO THE RIVER\nEND OF GREYBOX'}
    for a in list(actor_sub.get_all_level_actors()):
        label=a.get_actor_label()
        if label in pipes:actor_sub.destroy_actor(a);continue
        if isinstance(a,unreal.StaticMeshActor):
            mat=None
            if label.startswith('Floor_'):mat=mats['paving']
            elif label.startswith(('Wall_','Pier_')):mat=mats['stone']
            elif label.startswith(('Pump_','BridgeGrate_')):
                mat=mats['wood']
                if label.startswith('Pump_'):a.set_actor_label(label.replace('Pump_','Ossuary_Platform_'))
            elif label.startswith('Rail_'):mat=mats['iron']
            elif label.startswith(('Mark_','Exit_Marker')):mat=mats['chalk']
            if mat:a.static_mesh_component.set_material(0,mat)
        if label in captions:a.text_render.set_text(unreal.Text(captions[label]))
        if isinstance(a,unreal.PointLight):
            a.light_component.set_editor_property('light_color',unreal.Color(r=255,g=165,b=75,a=255))
            a.light_component.set_editor_property('intensity',190.)
        if isinstance(a,unreal.SkyLight):a.light_component.set_editor_property('intensity',.55)
    # Change only the sewer-specific gate asset, not the shared companion/player.
    for i in range(9):component(GATE,'Bar_%02d'%i).set_material(0,mats['iron'])
    unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset(GATE));unreal.EditorAssetLibrary.save_asset(GATE,False)
    cube=unreal.load_asset('/Engine/BasicShapes/Cube');cylinder=unreal.load_asset('/Engine/BasicShapes/Cylinder')
    def prop(name,loc,size,mat,mesh=None,rot=None,collision=True):
        a=actor_sub.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(*loc),rot or unreal.Rotator())
        a.set_actor_label(name);a.set_folder_path('Sewer/MedievalGreybox')
        a.static_mesh_component.set_static_mesh(mesh or cube);a.static_mesh_component.set_material(0,mats[mat])
        a.set_actor_scale3d(unreal.Vector(*(s/100 for s in size)))
        if not collision:a.static_mesh_component.set_collision_profile_name('NoCollision')
        return a
    existing={a.get_actor_label() for a in actor_sub.get_all_level_actors()}
    assert 'Medieval_Arch_0_0' not in existing,'Do not append the dressing twice'
    for j,(cx,cy,r) in enumerate([(200,1150,400),(1200,4900,330),(400,8250,330)]):
        for i in range(11):
            t=math.pi*i/10
            prop('Medieval_Arch_%d_%d'%(j,i),(cx+r*math.cos(t),cy,220+r*math.sin(t)),
                 (100,130,75),'stone',rot=unreal.Rotator(pitch=90+math.degrees(t)),collision=False)
        for dx in [-r,r]:prop('Medieval_ArchPier_%d_%d'%(j,int(dx)),(cx+dx,cy,110),(95,145,220),'stone')
    for j,(x,y) in enumerate([(-950,4250),(1350,4300),(-450,7650)]):
        prop('Plague_Bier_%d'%j,(x,y,35),(230,100,35),'wood')
        prop('Plague_Shroud_%d'%j,(x,y,68),(190,70,42),'cloth')
        for z in [0,1]:prop('BierLeg_%d_%d'%(j,z),(x+(-75 if z==0 else 75),y,18),(28,85,36),'wood')
    for j,(x,y) in enumerate([(-200,1350),(1200,4750),(400,8000)]):
        prop('Brazier_Stand_%d'%j,(x,y,35),(48,48,70),'iron',cylinder)
        prop('Brazier_Bowl_%d'%j,(x,y,75),(90,90,35),'iron',cylinder)
        prop('Brazier_Coals_%d'%j,(x,y,91),(65,65,8),'red',cylinder,collision=False)
    for j,(x,y) in enumerate([(650,2300),(1550,6100)]):
        prop('Quarantine_Board_%d'%j,(x,y,130),(14,160,140),'wood',collision=False)
        prop('Quarantine_CrossV_%d'%j,(x-10,y,135),(6,18,100),'red',collision=False)
        prop('Quarantine_CrossH_%d'%j,(x-11,y,150),(6,90,18),'red',collision=False)
    assert unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    print('Medieval plague dressing saved; original level untouched')

# Explicit calls: controls(), enemy_stride(), then medieval() on the sewer map.

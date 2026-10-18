"""Editor-only authoring. Gameplay logic is saved in Blueprint."""
import unreal
exec(open(r'D:/GAMES/ChumBell/ChumBell/Scripts/rebuild_corridor_sewer.py',encoding='utf-8').read())
E='/Game/Blueprints/Enemies/BP_Enemy'

def arches():
    assert not unreal.EditorLevelLibrary.get_game_world()
    world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    assert world.get_path_name().startswith('/Game/Maps/L_Sewer_Greybox.')
    count=0
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if not a.get_actor_label().startswith(('Vault_','VaultPier_')):continue
        a.tags=[t for t in a.tags if str(t) not in ['CameraKeepVisible','CameraArch']]+['CameraArch']
        if a.get_actor_label().startswith('Vault_'):
            c=a.static_mesh_component
            c.set_collision_enabled(unreal.CollisionEnabled.QUERY_ONLY)
            c.set_collision_response_to_all_channels(unreal.CollisionResponseType.ECR_IGNORE)
            c.set_collision_response_to_channel(unreal.CollisionChannel.ECC_CAMERA,unreal.CollisionResponseType.ECR_BLOCK)
            c.set_collision_response_to_channel(unreal.CollisionChannel.ECC_VISIBILITY,unreal.CollisionResponseType.ECR_BLOCK)
        count+=1
    for bp in [CAM,'/Game/Blueprints/Camera/BP_CameraOcclusionManager']:
        ids=refs(bp,'EventGraph');g=Graph(bp,'EventGraph')
        for prefix,hit,size,branch in [('Body','BreakHitResult_4','Greater_DoubleDouble_23','Branch_24'),('Center','BreakHitResult_41','Greater_DoubleDouble_37','Branch_38')]:
            g.call(prefix+'Arch','Actor','ActorHasTag');g.val(prefix+'Arch','Tag','CameraArch')
            g.call(prefix+'SizeOrArch','KismetMathLibrary','BooleanOR')
            g.wire(ids[hit]+'.HitActor',prefix+'Arch.self');g.wire(prefix+'Arch.ReturnValue',prefix+'SizeOrArch.A')
            g.wire(ids[size]+'.ReturnValue',prefix+'SizeOrArch.B');g.wire(prefix+'SizeOrArch.ReturnValue',ids[branch]+'.Condition')
        g.build();unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset(bp));unreal.EditorAssetLibrary.save_asset(bp,False)
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    print('Arch pieces registered for occlusion',count)

def poise():
    assert B.add_member_variable(E,'WeaponStaggerImmuneUntil','float','0')
    assert B.add_member_variable(E,'WeaponStaggerImmunityDuration','float','1.6',instance_editable=True)
    assert B.create_function_graph(E,'StartWeaponStagger')
    g=Graph(E,'StartWeaponStagger');g.node('entry','function_entry',existing='true')
    g.call('interrupt',E,'InterruptEnemyActions');g.call('time','GameplayStatics','GetTimeSeconds')
    g.node('duration','variable_get',variable='WeaponStaggerImmunityDuration');g.call('expiry','KismetMathLibrary','Add_DoubleDouble')
    g.node('store','variable_set',variable='WeaponStaggerImmuneUntil')
    for a,b in [('entry.then','interrupt.execute'),('interrupt.then','store.execute'),('time.ReturnValue','expiry.A'),('duration.WeaponStaggerImmunityDuration','expiry.B'),('expiry.ReturnValue','store.WeaponStaggerImmuneUntil')]:g.wire(a,b)
    g.build();unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset(E))
    ids=refs(E,'ReactToDamageInterrupt');g=Graph(E,'ReactToDamageInterrupt')
    g.call('time','GameplayStatics','GetTimeSeconds');g.node('expiry','variable_get',variable='WeaponStaggerImmuneUntil')
    g.call('ready','KismetMathLibrary','GreaterEqual_DoubleDouble');g.node('gate','branch')
    g.node('stun','variable_get',variable='HitStunRemaining');g.call('notstunned','KismetMathLibrary','LessEqual_DoubleDouble');g.val('notstunned','B',0)
    g.call('allowed','KismetMathLibrary','BooleanAND')
    for a,b in [(ids['entry']+'.then','gate.execute'),('time.ReturnValue','ready.A'),('expiry.WeaponStaggerImmuneUntil','ready.B'),('stun.HitStunRemaining','notstunned.A'),('ready.ReturnValue','allowed.A'),('notstunned.ReturnValue','allowed.B'),('allowed.ReturnValue','gate.Condition'),('gate.then',ids['Branch_2']+'.execute')]:g.wire(a,b)
    for name,source in [('Light',ids['Branch_8']+'.then'),('Idle',ids['Branch_12']+'.then')]:
        g.call(name+'Stagger',E,'StartWeaponStagger');g.wire(source,name+'Stagger.execute')
    g.build();unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset(E));unreal.EditorAssetLibrary.save_asset(E,False)

def tactical_clock():
    # A service can tick on search start as well as on its interval. Use elapsed
    # game time, not the frame delta supplied on repeated search starts.
    assert B.add_member_variable(E,'LastTacticalUpdateTime','float','0')
    ids=refs(E,'UpdateTacticalMemory');d=B.get_graph_definition(E,'UpdateTacticalMemory')
    links=[(str(c.from_),str(c.to)) for c in d[1]]
    g=Graph(E,'UpdateTacticalMemory')
    g.call('clock','GameplayStatics','GetTimeSeconds')
    g.node('last','variable_get',variable='LastTacticalUpdateTime')
    g.call('elapsed','KismetMathLibrary','Subtract_DoubleDouble')
    g.call('clamp','KismetMathLibrary','FClamp');g.val('clamp','Min',0);g.val('clamp','Max',.5)
    g.node('stamp','variable_set',variable='LastTacticalUpdateTime')
    for a,b in [('clock.ReturnValue','elapsed.A'),('last.LastTacticalUpdateTime','elapsed.B'),('elapsed.ReturnValue','clamp.Value'),('clock.ReturnValue','stamp.LastTacticalUpdateTime')]:g.wire(a,b)
    # Evaluate elapsed before storing the timestamp: cache it in a local member.
    assert B.add_member_variable(E,'TacticalElapsed','float','0')
    g.node('cache','variable_set',variable='TacticalElapsed');g.node('delta','variable_get',variable='TacticalElapsed')
    g.wire('clamp.ReturnValue','cache.TacticalElapsed');g.wire(ids['entry']+'.then','cache.execute');g.wire('cache.then','stamp.execute')
    for a,b in links:
        if a=='entry.then':g.wire('stamp.then',ids[b.split('.')[0]]+'.'+b.split('.',1)[1])
        if a=='entry.DeltaSeconds':g.wire('delta.TacticalElapsed',ids[b.split('.')[0]]+'.'+b.split('.',1)[1])
    g.build();unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset(E));unreal.EditorAssetLibrary.save_asset(E,False)

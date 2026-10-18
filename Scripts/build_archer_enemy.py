"""Editor authoring only. Archer, arrows and UI run entirely in Blueprints."""
import unreal
import math
exec(open(r'D:/GAMES/ChumBell/ChumBell/Scripts/rebuild_corridor_sewer.py',encoding='utf-8').read())
E='/Game/Blueprints/Enemies/BP_Enemy'
AR='/Game/Blueprints/Enemies/BP_EnemyArcher'
PR='/Game/Blueprints/Enemies/BP_EnemyArrow'
UI='/Game/UI/WBP_ArcherReload'
P='/Game/Blueprints/Characters/BP_PlayerCharacter_TopDown'

def bp(path,parent):
    if not unreal.EditorAssetLibrary.does_asset_exist(path):
        folder,name=path.rsplit('/',1);f=unreal.BlueprintFactory();f.set_editor_property('parent_class',parent)
        assert unreal.AssetToolsHelpers.get_asset_tools().create_asset(name,folder,unreal.Blueprint,f)

def var(path,name,kind,value='',editable=False):
    if not any(v.variable_name==name for v in B.list_variables(path)):assert B.add_member_variable(path,name,kind,value,instance_editable=editable)

def fn(path,name,inputs=()):
    if not any(f.function_name==name for f in B.get_blueprint_info(path).functions):assert B.create_function_graph(path,name)
    for n,t in inputs:
        if not any(n+':' in x for f in B.get_blueprint_info(path).functions if f.function_name==name for x in f.parameters):assert B.add_function_parameter(path,name,n,t)

def graph(path,name):
    g=Graph(path,name);g.node('entry','function_entry',existing='true');return g

def chain(g,items):
    for a,b in zip(items,items[1:]):g.wire(a+'.then',b+'.execute')

def setv(g,r,v,value=None):
    g.node(r,'variable_set',variable=v)
    if value is not None:g.val(r,v,value)

def getv(g,r,v):g.node(r,'variable_get',variable=v)

def build():
    assert not unreal.EditorLevelLibrary.get_game_world()
    bp(AR,unreal.load_class(None,E+'.BP_Enemy_C'));bp(PR,unreal.Actor)
    if not unreal.EditorAssetLibrary.does_asset_exist(UI):
        f=unreal.WidgetBlueprintFactory();f.set_editor_property('parent_class',unreal.UserWidget)
        assert unreal.AssetToolsHelpers.get_asset_tools().create_asset('WBP_ArcherReload','/Game/UI',unreal.WidgetBlueprint,f)
        assert unreal.WidgetService.add_component(UI,'ProgressBar','ReloadProgress').success
        unreal.WidgetService.set_property(UI,'ReloadProgress','Percent','1.0')
        unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset(UI));unreal.EditorAssetLibrary.save_asset(UI,False)
    for n,t,v in [('ArrowDamage','float','10'),('Shooter','AActor','')]:var(PR,n,t,v)
    for n,t,v in [('ReloadSeconds','float','1.6'),('HeavyReloadSeconds','float','2.2'),('HeavyWindupSeconds','float','1.15'),('NormalWindupSeconds','float','0.35'),('ArcherWindup','float','0'),('ArcherChargeDuration','float','1'),('ArcherLastReload','float','1.6'),('ArcherShotIndex','int','0'),('ArcherShotRotation','FRotator',''),('ArcherHeavy','bool','false'),('ArcherShotsFired','int','0')]:var(AR,n,t,v,n.endswith('Seconds'))
    for name,inputs in [('ArcherTick',[('DeltaSeconds','float')]),('BeginArcherShot',[]),('FireArcherShot',[]),('SpawnArcherArrow',[('YawOffset','float'),('Damage','float')]),('CompleteArcherShot',[]),('UpdateArcherReloadUI',[])]:fn(AR,name,inputs)
    # Projectile: native swept sphere movement; visuals use primitives only.
    if not component_exists(PR,'ArrowCollision'):
        assert B.add_component(PR,'SphereComponent','ArrowCollision');assert B.set_root_component(PR,'ArrowCollision')
        assert B.add_component(PR,'StaticMeshComponent','ArrowShaft','ArrowCollision')
        assert B.add_component(PR,'StaticMeshComponent','ArrowHead','ArrowCollision')
        assert B.add_component(PR,'ProjectileMovementComponent','ArrowMovement')
    c=component(PR,'ArrowCollision');c.set_sphere_radius(7);c.set_collision_enabled(unreal.CollisionEnabled.QUERY_AND_PHYSICS)
    c.set_collision_response_to_all_channels(unreal.CollisionResponseType.ECR_IGNORE)
    for ch in [unreal.CollisionChannel.ECC_WORLD_STATIC,unreal.CollisionChannel.ECC_WORLD_DYNAMIC,unreal.CollisionChannel.ECC_PAWN]:c.set_collision_response_to_channel(ch,unreal.CollisionResponseType.ECR_BLOCK)
    c.set_notify_rigid_body_collision(True)
    shaft=component(PR,'ArrowShaft');shaft.set_static_mesh(unreal.load_asset('/Engine/BasicShapes/Cube'));shaft.set_editor_property('relative_scale3d',unreal.Vector(.65,.035,.035));shaft.set_collision_profile_name('NoCollision')
    head=component(PR,'ArrowHead');head.set_static_mesh(unreal.load_asset('/Engine/BasicShapes/Cone'));head.set_editor_property('relative_scale3d',unreal.Vector(.10,.10,.14));head.set_editor_property('relative_location',unreal.Vector(37,0,0));head.set_editor_property('relative_rotation',unreal.Rotator(pitch=90));head.set_collision_profile_name('NoCollision')
    pm=component(PR,'ArrowMovement')
    for k,v in [('initial_speed',2100.),('max_speed',2100.),('projectile_gravity_scale',0.),('rotation_follows_velocity',True),('initial_velocity_in_local_space',True),('velocity',unreal.Vector(2100,0,0)),('force_sub_stepping',True)]:pm.set_editor_property(k,v)
    # CDO tag keeps arrows out of camera occlusion queries.
    unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset(PR));unreal.get_default_object(unreal.load_class(None,PR+'.BP_EnemyArrow_C')).set_editor_property('tags',['CameraKeepVisible','EnemyProjectile'])
    g=Graph(PR,'EventGraph');g.node('begin','event',event='ReceiveBeginPlay');getv(g,'col','ArrowCollision');getv(g,'owner','Shooter')
    g.call('ignore','PrimitiveComponent','IgnoreActorWhenMoving');g.val('ignore','bShouldIgnore','true');g.wire('col.ArrowCollision','ignore.self');g.wire('owner.Shooter','ignore.Actor')
    g.call('life','Actor','SetLifeSpan');g.val('life','InLifespan',3.);chain(g,['begin','ignore','life'])
    g.node('hit','event',event='ReceiveHit');g.node('cast','cast',target_class='BP_PlayerCharacter_TopDown_C');g.wire('hit.then','cast.execute');g.wire('hit.Other','cast.Object')
    getv(g,'damage','ArrowDamage');g.call('loc','Actor','K2_GetActorLocation');g.call('hurt',P,'ReceiveEnemyHit');g.wire('cast.then','hurt.execute');g.wire('cast.AsBP Player Character Top Down','hurt.self');g.wire('damage.ArrowDamage','hurt.Amount');g.wire('loc.ReturnValue','hurt.Origin')
    g.call('destroy','Actor','K2_DestroyActor');g.wire('hurt.then','destroy.execute');g.call('destroyWorld','Actor','K2_DestroyActor');g.wire('cast.CastFailed','destroyWorld.execute');g.build()
    unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset(PR))
    # Screen-space UMG reload bar, plus three flat warning ribbons.
    if not component_exists(AR,'ArcherReloadWidget'):
        assert B.add_component(AR,'WidgetComponent','ArcherReloadWidget','CollisionCylinder')
        assert B.add_component(AR,'SceneComponent','ArcherWarningRoot','CollisionCylinder')
        for i in range(3):assert B.add_component(AR,'StaticMeshComponent','ArcherLane%d'%i,'ArcherWarningRoot')
        assert B.add_component(AR,'StaticMeshComponent','BowPrimitive','CharacterMesh0')
    widget=component(AR,'ArcherReloadWidget');widget.set_editor_property('widget_class',unreal.load_class(None,UI+'.WBP_ArcherReload_C'));widget.set_editor_property('space',unreal.WidgetSpace.SCREEN);widget.set_draw_size(unreal.Vector2D(90,9));widget.set_editor_property('relative_location',unreal.Vector(0,0,135));widget.set_collision_profile_name('NoCollision')
    amber=material('M_ArcherWarning',(.85,.19,.025))
    for i,angle in enumerate([-12,0,12]):
        lane=component(AR,'ArcherLane%d'%i);lane.set_static_mesh(unreal.load_asset('/Engine/BasicShapes/Cube'));lane.set_material(0,amber);lane.set_collision_profile_name('NoCollision');lane.set_editor_property('cast_shadow',False)
        t=math.radians(angle);lane.set_editor_property('relative_location',unreal.Vector(770*math.cos(t),770*math.sin(t),-89));lane.set_editor_property('relative_rotation',unreal.Rotator(yaw=angle));lane.set_editor_property('relative_scale3d',unreal.Vector(14,.32,.025))
    root=component(AR,'ArcherWarningRoot');root.set_editor_property('visible',False)
    bow=component(AR,'BowPrimitive');bow.set_static_mesh(unreal.load_asset('/Engine/BasicShapes/Cube'));bow.set_collision_profile_name('NoCollision');bow.set_editor_property('relative_scale3d',unreal.Vector(.06,.08,.8));bow.set_editor_property('relative_location',unreal.Vector(20,-35,120))
    unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset(AR))
    for n,v in [('AttackRange','1350'),('AttackRange_0','1350'),('IsBlocking','false'),('GuardTimeRemaining','0')]:B.set_variable_default_value(AR,n,v)
    B.override_function(AR,'BeginTreeAttack');ids=refs(AR,'BeginTreeAttack');g=Graph(AR,'BeginTreeAttack');g.call('archer',AR,'BeginArcherShot');g.wire(ids['entry']+'.then','archer.execute');g.build()
    # Preserve parent BeginPlay and Tick; append only archer-specific work.
    ids=refs(AR,'EventGraph');g=Graph(AR,'EventGraph');g.call('tickArcher',AR,'ArcherTick');g.wire(ids['ReceiveTick_1']+'.then','tickArcher.execute');g.wire(ids['ReceiveTick']+'.DeltaSeconds','tickArcher.DeltaSeconds');g.build()
    build_begin();build_fire();build_tick();build_ui();build_spawn()
    for path in [PR,AR,UI]:unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset(path));assert unreal.EditorAssetLibrary.save_asset(path,False)
    print('Archer Blueprints saved')

def component_exists(path,name):
    try:return bool(component(path,name))
    except AssertionError:return False

def build_begin():
    g=graph(AR,'BeginArcherShot');getv(g,'active','AttackActive');g.call('not','KismetMathLibrary','Not_PreBool');g.wire('active.AttackActive','not.A');g.node('gate','branch');g.wire('entry.then','gate.execute');g.wire('not.ReturnValue','gate.Condition')
    g.call('stop',E,'StopEnemyNavigation');g.wire('gate.then','stop.execute')
    g.call('me','Actor','K2_GetActorLocation');g.call('player','GameplayStatics','GetPlayerCharacter');g.call('target','Actor','K2_GetActorLocation');g.wire('player.ReturnValue','target.self')
    g.call('aim','KismetMathLibrary','FindLookAtRotation');g.wire('me.ReturnValue','aim.Start');g.wire('target.ReturnValue','aim.Target')
    setv(g,'saveAim','ArcherShotRotation');g.wire('aim.ReturnValue','saveAim.ArcherShotRotation')
    g.call('yaw','KismetMathLibrary','BreakRotator');g.wire('aim.ReturnValue','yaw.InRot');g.call('flat','KismetMathLibrary','MakeRotator');g.wire('yaw.Yaw','flat.Yaw');g.call('face','Actor','K2_SetActorRotation');g.wire('flat.ReturnValue','face.NewRotation')
    getv(g,'idx','ArcherShotIndex');g.call('mod','KismetMathLibrary','Percent_IntInt');g.val('mod','B',3);g.wire('idx.ArcherShotIndex','mod.A');g.call('isHeavy','KismetMathLibrary','EqualEqual_IntInt');g.val('isHeavy','B',2);g.wire('mod.ReturnValue','isHeavy.A')
    setv(g,'heavy','ArcherHeavy');g.wire('isHeavy.ReturnValue','heavy.ArcherHeavy');setv(g,'hp','HeavyHitPending');g.wire('isHeavy.ReturnValue','hp.HeavyHitPending');g.call('light','KismetMathLibrary','Not_PreBool');g.wire('isHeavy.ReturnValue','light.A');setv(g,'lp','LightHitPending');g.wire('light.ReturnValue','lp.LightHitPending');setv(g,'activeSet','AttackActive','true')
    g.call('duration','KismetMathLibrary','SelectFloat');getv(g,'heavyTime','HeavyWindupSeconds');getv(g,'lightTime','NormalWindupSeconds');g.wire('heavyTime.HeavyWindupSeconds','duration.A');g.wire('lightTime.NormalWindupSeconds','duration.B');g.wire('isHeavy.ReturnValue','duration.bPickA')
    setv(g,'windup','ArcherWindup');g.wire('duration.ReturnValue','windup.ArcherWindup');setv(g,'charge','ArcherChargeDuration');g.wire('duration.ReturnValue','charge.ArcherChargeDuration')
    chain(g,['stop','saveAim','face','heavy','hp','lp','activeSet','windup','charge']);g.build()

def build_fire():
    g=graph(AR,'FireArcherShot');getv(g,'heavy','ArcherHeavy');g.node('branch','branch');g.wire('entry.then','branch.execute');g.wire('heavy.ArcherHeavy','branch.Condition')
    for name,offset,damage in [('left',-12,22),('middle',0,22),('right',12,22),('single',0,10)]:g.call(name,AR,'SpawnArcherArrow');g.val(name,'YawOffset',offset);g.val(name,'Damage',damage)
    g.wire('branch.then','left.execute');chain(g,['left','middle','right']);g.wire('branch.else','single.execute');g.call('complete',AR,'CompleteArcherShot');g.wire('right.then','complete.execute');g.wire('single.then','complete.execute');g.build()
    g=graph(AR,'CompleteArcherShot')
    for r,v in [('active','AttackActive'),('hp','HeavyHitPending'),('lp','LightHitPending'),('block','IsBlocking')]:setv(g,r,v,'false')
    getv(g,'heavy','ArcherHeavy');getv(g,'reload','ReloadSeconds');getv(g,'heavyReload','HeavyReloadSeconds');g.call('select','KismetMathLibrary','SelectFloat');g.wire('heavyReload.HeavyReloadSeconds','select.A');g.wire('reload.ReloadSeconds','select.B');g.wire('heavy.ArcherHeavy','select.bPickA')
    setv(g,'cd','AttackCooldown');setv(g,'last','ArcherLastReload');g.wire('select.ReturnValue','cd.AttackCooldown');g.wire('select.ReturnValue','last.ArcherLastReload')
    getv(g,'idx','ArcherShotIndex');g.call('plus','KismetMathLibrary','Add_IntInt');g.val('plus','B',1);g.wire('idx.ArcherShotIndex','plus.A');setv(g,'count','ArcherShotIndex');g.wire('plus.ReturnValue','count.ArcherShotIndex');chain(g,['entry','active','hp','lp','block','cd','last','count']);g.build()

def build_tick():
    g=graph(AR,'ArcherTick');setv(g,'block','IsBlocking','false');getv(g,'shield','ShieldVisual');g.call('hideShield','SceneComponent','SetVisibility');g.val('hideShield','bNewVisibility','false');g.wire('shield.ShieldVisual','hideShield.self')
    getv(g,'warning','ArcherWarningRoot');g.call('show','SceneComponent','SetVisibility');g.val('show','bPropagateToChildren','true');g.wire('warning.ArcherWarningRoot','show.self')
    getv(g,'active','AttackActive');getv(g,'hp','HeavyHitPending');g.call('visible','KismetMathLibrary','BooleanAND');g.wire('active.AttackActive','visible.A');g.wire('hp.HeavyHitPending','visible.B');g.wire('visible.ReturnValue','show.bNewVisibility')
    g.call('ui',AR,'UpdateArcherReloadUI');g.node('branch','branch');g.wire('active.AttackActive','branch.Condition');chain(g,['entry','block','hideShield','show','ui','branch'])
    getv(g,'remaining','ArcherWindup');g.call('minus','KismetMathLibrary','Subtract_DoubleDouble');g.wire('remaining.ArcherWindup','minus.A');g.wire('entry.DeltaSeconds','minus.B');setv(g,'windup','ArcherWindup');g.wire('minus.ReturnValue','windup.ArcherWindup');g.wire('branch.then','windup.execute')
    g.call('ready','KismetMathLibrary','LessEqual_DoubleDouble');g.wire('minus.ReturnValue','ready.A');g.val('ready','B',0);g.node('fireGate','branch');g.wire('windup.then','fireGate.execute');g.wire('ready.ReturnValue','fireGate.Condition');g.call('fire',AR,'FireArcherShot');g.wire('fireGate.then','fire.execute');g.build()

def build_ui():
    g=graph(AR,'UpdateArcherReloadUI');getv(g,'widget','ArcherReloadWidget');g.call('object','WidgetComponent','GetUserWidgetObject');g.wire('widget.ArcherReloadWidget','object.self');g.node('cast','cast',target_class='WBP_ArcherReload_C');g.wire('entry.then','cast.execute');g.wire('object.ReturnValue','cast.Object')
    g.node('progress','member_get',member='ReloadProgress',**{'class':'WBP_ArcherReload_C'});g.wire('cast.AsWBP Archer Reload','progress.self');g.call('percent','ProgressBar','SetPercent');g.wire('cast.then','percent.execute');g.wire('progress.ReloadProgress','percent.self')
    getv(g,'cd','AttackCooldown');getv(g,'duration','ArcherLastReload');g.call('divide','KismetMathLibrary','Divide_DoubleDouble');g.wire('cd.AttackCooldown','divide.A');g.wire('duration.ArcherLastReload','divide.B');g.call('inverse','KismetMathLibrary','Subtract_DoubleDouble');g.val('inverse','A',1);g.wire('divide.ReturnValue','inverse.B');g.call('clamp','KismetMathLibrary','FClamp');g.val('clamp','Min',0);g.val('clamp','Max',1);g.wire('inverse.ReturnValue','clamp.Value');g.wire('clamp.ReturnValue','percent.InPercent');g.build()

def build_spawn():
    g=graph(AR,'SpawnArcherArrow');g.call('me','Actor','K2_GetActorLocation');g.call('up','KismetMathLibrary','Add_VectorVector');g.wire('me.ReturnValue','up.A');g.val('up','B','(X=0,Y=0,Z=20)')
    getv(g,'aim','ArcherShotRotation');g.call('rot','KismetMathLibrary','BreakRotator');g.wire('aim.ArcherShotRotation','rot.InRot');g.call('yaw','KismetMathLibrary','Add_DoubleDouble');g.wire('rot.Yaw','yaw.A');g.wire('entry.YawOffset','yaw.B');g.call('newRot','KismetMathLibrary','MakeRotator');g.wire('yaw.ReturnValue','newRot.Yaw');g.wire('rot.Pitch','newRot.Pitch')
    g.call('forward','KismetMathLibrary','GetForwardVector');g.wire('newRot.ReturnValue','forward.InRot');g.call('offset','KismetMathLibrary','Multiply_VectorFloat');g.wire('forward.ReturnValue','offset.A');g.val('offset','B',80);g.call('muzzle','KismetMathLibrary','Add_VectorVector');g.wire('up.ReturnValue','muzzle.A');g.wire('offset.ReturnValue','muzzle.B')
    g.call('transform','KismetMathLibrary','MakeTransform');g.wire('muzzle.ReturnValue','transform.Location');g.wire('newRot.ReturnValue','transform.Rotation');g.val('transform','Scale','(X=1,Y=1,Z=1)')
    g.call('spawn','GameplayStatics','BeginDeferredActorSpawnFromClass');g.val('spawn','ActorClass',PR+'.BP_EnemyArrow_C');g.val('spawn','CollisionHandlingOverride','AlwaysSpawn');g.wire('transform.ReturnValue','spawn.SpawnTransform');g.wire('entry.then','spawn.execute')
    g.node('cast','cast',target_class='BP_EnemyArrow_C');g.wire('spawn.then','cast.execute');g.wire('spawn.ReturnValue','cast.Object');g.node('damage','member_set',member='ArrowDamage',**{'class':'BP_EnemyArrow_C'});g.wire('cast.then','damage.execute');g.wire('cast.AsBP Enemy Arrow','damage.self');g.wire('entry.Damage','damage.ArrowDamage')
    g.node('self','spawner_key',key='NODE K2Node_Self');g.node('shooter','member_set',member='Shooter',**{'class':'BP_EnemyArrow_C'});g.wire('damage.then','shooter.execute');g.wire('cast.AsBP Enemy Arrow','shooter.self');g.wire('self.self','shooter.Shooter');g.call('finish','GameplayStatics','FinishSpawningActor');g.wire('shooter.then','finish.execute');g.wire('spawn.ReturnValue','finish.Actor');g.wire('transform.ReturnValue','finish.SpawnTransform')
    getv(g,'count','ArcherShotsFired');g.call('plus','KismetMathLibrary','Add_IntInt');g.val('plus','B',1);g.wire('count.ArcherShotsFired','plus.A');setv(g,'save','ArcherShotsFired');g.wire('plus.ReturnValue','save.ArcherShotsFired');g.wire('finish.then','save.execute');g.build()

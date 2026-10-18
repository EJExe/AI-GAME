"""Archer-specific BT holds a firing position during reload instead of melee chase."""
import unreal
exec(open(r'D:/GAMES/ChumBell/ChumBell/Scripts/build_archer_enemy.py',encoding='utf-8').read())

def run():
    BB='/Game/AI/Blackboards/BB_Enemy';BT='/Game/AI/BehaviorTrees/BT_EnemyArcher'
    if 'ArcherInRange' not in [str(k.name) for k in unreal.BlackboardService.get_blackboard_keys(BB)]:assert not unreal.BlackboardService.add_blackboard_key(BB,'ArcherInRange','Bool')
    exec(open(r'D:/GAMES/ChumBell/ChumBell/Scripts/build_ai_lecture_trees.py',encoding='utf-8').read(),globals())
    tree=enemy_tree();alert=tree['children'][0]['children'][2]
    hold=node('BTComposite_Sequence','Hold firing range while reloading',decorators=[condition('ArcherInRange')],children=[task('BTT_AIStop'),wait(.15)])
    alert['children'].insert(1,hold)
    if not unreal.EditorAssetLibrary.does_asset_exist(BT):assert not unreal.BehaviorTreeService.create_behavior_tree(BT,BB)
    # build_archer_enemy.build and build_ai_lecture_trees.build share the name;
    # only call the tree build helper here.
    build(BT,tree)
    fn(AR,'UpdateArcherRange');fn(AR,'SetupArcherTree')
    g=graph(AR,'UpdateArcherRange');g.call('controller','Pawn','GetController');g.call('bb','AIBlueprintHelperLibrary','GetBlackboard');g.wire('controller.ReturnValue','bb.Target')
    g.call('player','GameplayStatics','GetPlayerCharacter');g.call('distance','Actor','GetDistanceTo');g.wire('player.ReturnValue','distance.OtherActor');g.call('range','KismetMathLibrary','LessEqual_DoubleDouble');g.wire('distance.ReturnValue','range.A');g.val('range','B',1250)
    getv(g,'los','HasVisualContact');g.call('and','KismetMathLibrary','BooleanAND');g.wire('range.ReturnValue','and.A');g.wire('los.HasVisualContact','and.B')
    g.call('valid','KismetSystemLibrary','IsValid');g.wire('bb.ReturnValue','valid.Object');g.node('branch','branch');g.wire('entry.then','branch.execute');g.wire('valid.ReturnValue','branch.Condition')
    g.call('key','KismetSystemLibrary','MakeLiteralName');g.val('key','Value','ArcherInRange')
    g.call('set','BlackboardComponent','SetValueAsBool');g.wire('branch.then','set.execute');g.wire('bb.ReturnValue','set.self');g.wire('key.ReturnValue','set.KeyName');g.wire('and.ReturnValue','set.BoolValue');g.build()
    g=graph(AR,'SetupArcherTree');g.call('controller','Pawn','GetController');g.node('cast','cast',target_class='AIController');g.wire('controller.ReturnValue','cast.Object');g.wire('entry.then','cast.execute');g.call('run','AIController','RunBehaviorTree');g.wire('cast.then','run.execute');g.wire('cast.AsAIController','run.self');g.val('run','BTAsset',BT+'.BT_EnemyArcher');g.build()
    unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset(AR))
    ids=refs(AR,'EventGraph');g=Graph(AR,'EventGraph');g.call('setupArcher',AR,'SetupArcherTree');g.wire(ids['ReceiveBeginPlay_0']+'.then','setupArcher.execute');g.build()
    ids=refs(AR,'ArcherTick');g=Graph(AR,'ArcherTick');g.call('rangeUpdate',AR,'UpdateArcherRange')
    # Active path currently: visibility -> UI -> attack timer.
    definitions=B.get_graph_definition(AR,'ArcherTick')[0]
    ui=next(n.ref for n in definitions if dict(n.params).get('function')=='UpdateArcherReloadUI')
    show=next(n.ref for n in definitions if dict(n.params).get('function')=='SetVisibility')
    # Last SetVisibility in this graph is the warning root, not shield.
    shows=[n.ref for n in definitions if dict(n.params).get('function')=='SetVisibility'];show=shows[-1]
    g.wire(ids[show]+'.then','rangeUpdate.execute');g.wire('rangeUpdate.then',ids[ui]+'.execute');g.build()
    unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset(AR));unreal.EditorAssetLibrary.save_asset(AR,False)
    print('Archer ranged hold tree saved')

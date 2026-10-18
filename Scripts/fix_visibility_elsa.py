"""Editor authoring only; all resulting gameplay logic is Blueprint."""
import unreal
B=unreal.BlueprintService
E='/Game/Blueprints/Enemies/BP_Enemy'
O='/Game/Blueprints/Camera/BP_CameraOcclusionManager'
A='/Game/Characters/Mannequins/Anims/Unarmed/ABP_Unarmed'

class Graph:
    def __init__(self,bp,name):self.bp,self.name,self.nodes,self.links,self.defaults=bp,name,[],[],[]
    def node(self,ref,kind,**params):
        self.nodes.append(dict(ref=ref,type=kind,params=params));return ref
    def call(self,ref,cls,fn):return self.node(ref,'function_call',**{'class':cls,'function':fn})
    def var(self,ref,name):return self.node(ref,'variable_get',variable=name)
    def wire(self,a,b):self.links.append(dict(from_=a,to=b))
    def value(self,n,p,v):self.defaults.append(dict(node_ref=n,pin_name=p,value=str(v)))
    def build(self):
        r=B.build_graph(self.bp,self.name,self.nodes,self.links,self.defaults,True,False)
        assert r.success,(self.name,list(r.errors),list(r.warnings))
        print('BUILT',self.name)

def refs(bp,g):
    ns=B.get_nodes_in_graph(bp,g)
    ds=B.get_graph_definition(bp,g)[0]
    assert len(ns)==len(ds)
    return {d.ref:n.node_id for d,n in zip(ds,ns)}

def visibility():
    g=Graph(E,'TestPlayerVisibility');old=refs(E,g.name)
    g.var('RetainState','EnemyState');g.call('IsConfirmed','KismetMathLibrary','EqualEqual_ByteByte')
    g.value('IsConfirmed','B',2);g.wire('RetainState.EnemyState','IsConfirmed.A')
    g.call('RetentionRange','KismetMathLibrary','SelectFloat')
    g.value('RetentionRange','A',2200);g.wire(old['Get_VisionRange_20']+'.VisionRange','RetentionRange.B')
    g.wire('IsConfirmed.ReturnValue','RetentionRange.bPickA')
    g.wire('RetentionRange.ReturnValue',old['Multiply_DoubleDouble_21']+'.A')
    g.call('RetentionAngle','KismetMathLibrary','SelectFloat')
    g.value('RetentionAngle','A',110)
    g.wire(old['Get_VisionHalfAngle_24']+'.VisionHalfAngle','RetentionAngle.B')
    g.wire('IsConfirmed.ReturnValue','RetentionAngle.bPickA')
    g.wire('RetentionAngle.ReturnValue',old['DegCos_25']+'.A')
    # Confirmed combat uses the wider explicit cone/range AND the existing obstacle trace.
    g.call('NotConfirmed','KismetMathLibrary','Not_PreBool')
    g.wire('IsConfirmed.ReturnValue','NotConfirmed.A')
    g.call('InitialSensorGate','KismetMathLibrary','BooleanAND')
    g.wire(old['BooleanAND_10']+'.ReturnValue','InitialSensorGate.A')
    g.wire('NotConfirmed.ReturnValue','InitialSensorGate.B')
    g.wire('InitialSensorGate.ReturnValue',old['Branch_11']+'.Condition');g.build()
    assert B.set_variable_default_value(E,'LoseSightGrace','3.0')

def animation():
    # These nodes execute only after a successful BP_Enemy cast, never for the player.
    ids=refs(A,'UpdateEnemyJogState')
    for ref,pin,value in [('MakeLiteralDouble_32','Value','420.0'),
                          ('MakeLiteralDouble_33','Value','220.0'),('FMax_35','B','0.8')]:
        assert B.set_node_pin_value(A,'UpdateEnemyJogState',ids[ref],pin,value)
    g=Graph(A,'UpdateEnemyJogState')
    g.call('StateAsInt','KismetMathLibrary','Conv_ByteToInt')
    g.call('IsAlertGait','KismetMathLibrary','EqualEqual_IntInt');g.value('IsAlertGait','B',2)
    g.wire(ids['Get_EnemyState_11']+'.EnemyState','StateAsInt.InByte')
    g.wire('StateAsInt.ReturnValue','IsAlertGait.A')
    g.wire('IsAlertGait.ReturnValue',ids['BooleanAND_20']+'.A');g.build()

def create_function(bp,name,params):
    if B.function_exists(bp,name):
        for n in B.get_nodes_in_graph(bp,name):
            if n.node_type not in ['K2Node_FunctionEntry','K2Node_FunctionResult']:
                assert B.delete_node(bp,name,n.node_id)
    else:
        assert B.create_function_graph(bp,name)
        for param,kind,out in params:assert B.add_function_parameter(bp,name,param,kind,out)

def occlusion():
    for name,kind in [('OcclusionMemoryActors','AActor'),('OcclusionMemoryUntil','float')]:
        if not B.variable_exists(O,name):assert B.add_member_variable(O,name,kind,is_array=True)
    create_function(O,'RememberOccluder',[('Occluder','AActor',False)])
    g=Graph(O,'RememberOccluder');g.node('entry','function_entry',existing='true')
    g.var('actors','OcclusionMemoryActors');g.var('until','OcclusionMemoryUntil')
    g.call('add','KismetArrayLibrary','Array_AddUnique')
    g.call('time','GameplayStatics','GetTimeSeconds');g.call('expiry','KismetMathLibrary','Add_DoubleDouble')
    g.call('store','KismetArrayLibrary','Array_Set')
    for a,b in [('entry.then','add.execute'),('actors.OcclusionMemoryActors','add.TargetArray'),
                ('entry.Occluder','add.NewItem'),('add.then','store.execute'),
                ('until.OcclusionMemoryUntil','store.TargetArray'),('add.ReturnValue','store.Index'),
                ('time.ReturnValue','expiry.A'),('expiry.ReturnValue','store.Item')]:g.wire(a,b)
    g.value('expiry','B',0.3);g.value('store','bSizeToFit','true');g.build()
    unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset(O))
    create_function(O,'KeepOccluderHidden',[('Occluder','AActor',False),('Keep','bool',True)])
    g=Graph(O,'KeepOccluderHidden');g.node('entry','function_entry',existing='true')
    g.node('result','function_result',existing='true')
    g.var('detected','DetectedOccluders');g.var('actors','OcclusionMemoryActors');g.var('until','OcclusionMemoryUntil')
    g.call('contains','KismetArrayLibrary','Array_Contains');g.node('seen','branch')
    g.call('remember','BP_CameraOcclusionManager_C','RememberOccluder')
    g.call('find','KismetArrayLibrary','Array_Find');g.call('missing','KismetMathLibrary','Less_IntInt')
    g.value('missing','B',0);g.node('unknown','branch')
    g.call('get','KismetArrayLibrary','Array_Get');g.call('time','GameplayStatics','GetTimeSeconds')
    g.call('held','KismetMathLibrary','Less_DoubleDouble')
    for a,b in [('entry.then','seen.execute'),('entry.Occluder','contains.ItemToFind'),
                ('detected.DetectedOccluders','contains.TargetArray'),('contains.ReturnValue','seen.Condition'),
                ('seen.then','remember.execute'),('entry.Occluder','remember.Occluder'),
                ('remember.then','result.execute'),('seen.else','unknown.execute'),
                ('actors.OcclusionMemoryActors','find.TargetArray'),('entry.Occluder','find.ItemToFind'),
                ('find.ReturnValue','missing.A'),('missing.ReturnValue','unknown.Condition'),
                ('unknown.then','remember.execute'),('unknown.else','result.execute'),
                ('until.OcclusionMemoryUntil','get.TargetArray'),('find.ReturnValue','get.Index'),
                ('get.Item','held.B'),('time.ReturnValue','held.A'),('held.ReturnValue','result.Keep')]:g.wire(a,b)
    g.build()
    for n in B.get_nodes_in_graph(O,'KeepOccluderHidden'):
        if n.node_type=='K2Node_FunctionResult':
            assert B.refresh_node(O,'KeepOccluderHidden',n.node_id,False)
    unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset(O))
    # Complete traces first. Never reveal an actor just to trace it (hidden actors still collide).
    old=refs(O,'EventGraph');g=Graph(O,'EventGraph')
    g.call('KeepExisting','BP_CameraOcclusionManager_C','KeepOccluderHidden')
    g.node('KeepBranch','branch');g.call('RetainExisting','KismetArrayLibrary','Array_AddUnique')
    for a,b in [(old['Array_Clear_5']+'.then',old['Array_Clear_31']+'.execute'),
                (old['Node_49']+'.Completed',old['Node_7']+'.Exec'),
                (old['Node_7']+'.LoopBody','KeepExisting.execute'),
                (old['Node_7']+'.Array Element','KeepExisting.Occluder'),
                ('KeepExisting.then','KeepBranch.execute'),('KeepExisting.Keep','KeepBranch.Condition'),
                ('KeepBranch.then','RetainExisting.execute'),
                (old['Get_DetectedOccluders_25']+'.DetectedOccluders','RetainExisting.TargetArray'),
                (old['Node_7']+'.Array Element','RetainExisting.NewItem'),
                ('KeepBranch.else',old['SetActorHiddenInGame_11']+'.execute'),
                (old['Node_7']+'.Completed',old['Node_29']+'.Exec')]:g.wire(a,b)
    g.build()

def restore_elsa():
    world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    assert world.get_path_name().startswith('/Game/Maps/L_Level01_BellCourtyard.')
    cls=unreal.load_class(None,'/Game/Blueprints/Companion/BP_Elsa.BP_Elsa_C')
    actors=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    existing=[a for a in actors.get_all_level_actors() if a.get_class()==cls]
    if not existing:
        elsa=actors.spawn_actor_from_class(cls,unreal.Vector(180,-12150,100),unreal.Rotator(yaw=90))
        assert elsa;elsa.set_actor_label('Elsa_Companion')
    print('ELSA COUNT',len(existing) if existing else 1)

def keep_minimal_hud():
    bp='/Game/Blueprints/Companion/BP_Elsa';old=refs(bp,'SetupElsa')
    assert B.connect_nodes(bp,'SetupElsa',old['Set_HUDWidget_31'],'then',
                           old['UpdateStatus_35'],'execute')

assert not unreal.EditorLevelLibrary.get_game_world(),'Stop PIE before editing'
# Call visibility(), animation(), occlusion(), restore_elsa(), keep_minimal_hud() explicitly.

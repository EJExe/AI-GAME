"""New sewer-only assets. Does not edit shared player/AI or the original level."""
import unreal
B=unreal.BlueprintService
AT=unreal.AssetToolsHelpers.get_asset_tools()
BASE='/Game/Greybox/Sewer'
GATE=BASE+'/BP_SewerGate'
SWITCH=BASE+'/BP_ElsaSewerSwitch'

class Graph:
    def __init__(self,bp,name):self.bp,self.name,self.nodes,self.links,self.defaults=bp,name,[],[],[]
    def node(self,r,t,**p):self.nodes.append(dict(ref=r,type=t,params=p))
    def call(self,r,c,f):self.node(r,'function_call',**{'class':c,'function':f})
    def wire(self,a,b):self.links.append(dict(from_=a,to=b))
    def val(self,r,p,v):self.defaults.append(dict(node_ref=r,pin_name=p,value=str(v)))
    def build(self):
        r=B.build_graph(self.bp,self.name,self.nodes,self.links,self.defaults,True,False)
        assert r.success,(self.name,list(r.errors),list(r.warnings))
        for n in B.get_nodes_in_graph(self.bp,self.name):
            if n.node_type=='K2Node_FunctionResult':B.refresh_node(self.bp,self.name,n.node_id,False)

def material(name,color):
    path=BASE+'/Materials/'+name
    if unreal.EditorAssetLibrary.does_asset_exist(path):return unreal.load_asset(path)
    m=AT.create_asset(name,BASE+'/Materials',unreal.Material,unreal.MaterialFactoryNew())
    edit=unreal.MaterialEditingLibrary
    c=edit.create_material_expression(m,unreal.MaterialExpressionConstant3Vector,-250,0)
    c.set_editor_property('constant',unreal.LinearColor(*color,1))
    edit.connect_material_property(c,'',unreal.MaterialProperty.MP_BASE_COLOR)
    r=edit.create_material_expression(m,unreal.MaterialExpressionConstant,-250,180)
    r.set_editor_property('r',.85);edit.connect_material_property(r,'',unreal.MaterialProperty.MP_ROUGHNESS)
    edit.recompile_material(m);unreal.EditorAssetLibrary.save_loaded_asset(m)
    return m

def component(bp,name):
    ss=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    lib=unreal.SubobjectDataBlueprintFunctionLibrary
    for h in ss.k2_gather_subobject_data_for_blueprint(unreal.load_asset(bp)):
        data=ss.k2_find_subobject_data_from_handle(h)
        if str(lib.get_variable_name(data))==name:return lib.get_object(data)
    raise AssertionError(name)

def prepare_assets():
    assert not unreal.EditorLevelLibrary.get_game_world()
    mats={n:material('M_Sewer_'+n,c) for n,c in dict(
        Floor=(.23,.25,.25),Wall=(.34,.36,.34),Metal=(.07,.10,.11),
        Water=(.025,.11,.075),Elsa=(.035,.42,.53),Amber=(.65,.38,.035),
        Exit=(.10,.48,.27),Combat=(.42,.12,.08)).items()}
    cube=unreal.load_asset('/Engine/BasicShapes/Cube')
    assert not unreal.EditorAssetLibrary.does_asset_exist(GATE),'Do not overwrite an existing gate'
    factory=unreal.BlueprintFactory();factory.set_editor_property('parent_class',unreal.Actor)
    gate=AT.create_asset('BP_SewerGate',BASE,unreal.Blueprint,factory);assert gate
    assert B.add_component(GATE,'StaticMeshComponent','Blocker','DefaultSceneRoot')
    blocker=component(GATE,'Blocker');blocker.set_static_mesh(cube)
    blocker.set_editor_property('relative_scale3d',unreal.Vector(.45,4,3.5))
    blocker.set_editor_property('relative_location',unreal.Vector(0,0,175))
    blocker.set_editor_property('mobility',unreal.ComponentMobility.MOVABLE)
    blocker.set_editor_property('hidden_in_game',True)
    blocker.set_collision_profile_name('BlockAll')
    for i in range(9):
        name='Bar_%02d'%i;assert B.add_component(GATE,'StaticMeshComponent',name,'DefaultSceneRoot')
        c=component(GATE,name);c.set_static_mesh(cube);c.set_material(0,mats['Elsa'])
        c.set_editor_property('relative_location',unreal.Vector(0,-180+i*45,175))
        c.set_editor_property('relative_scale3d',unreal.Vector(.28,.12,3.5))
        c.set_editor_property('mobility',unreal.ComponentMobility.MOVABLE)
        c.set_collision_profile_name('NoCollision')
    unreal.BlueprintEditorLibrary.compile_blueprint(gate)
    unreal.EditorAssetLibrary.save_asset(GATE,False)
    assert not unreal.EditorAssetLibrary.does_asset_exist(SWITCH)
    switch=unreal.EditorAssetLibrary.duplicate_asset('/Game/Blueprints/Interactables/BP_ElsaDistractionTarget',SWITCH)
    assert switch
    assert B.add_member_variable(SWITCH,'GateActor','AActor',instance_editable=True)
    assert B.add_member_variable(SWITCH,'Activated','bool','false')
    assert B.create_function_graph(SWITCH,'OpenSewerGate')
    g=Graph(SWITCH,'OpenSewerGate');g.node('entry','function_entry',existing='true')
    g.node('gate','variable_get',variable='GateActor');g.node('active','variable_get',variable='Activated')
    g.call('valid','KismetSystemLibrary','IsValid');g.call('notactive','KismetMathLibrary','Not_PreBool')
    g.call('can','KismetMathLibrary','BooleanAND');g.node('branch','branch')
    g.node('activate','variable_set',variable='Activated');g.val('activate','Activated','true')
    g.call('collision','Actor','SetActorEnableCollision');g.val('collision','bNewActorEnableCollision','false')
    g.call('hide','Actor','SetActorHiddenInGame');g.val('hide','bNewHidden','true')
    g.node('hits','variable_get',variable='HitCount');g.call('plus','KismetMathLibrary','Add_IntInt');g.val('plus','B',1)
    g.node('sethits','variable_set',variable='HitCount')
    g.call('loc','Actor','K2_GetActorLocation')
    # Only the Elsa-stone interface reaches this method; ordinary player hits do not.
    for a,b in [('entry.then','branch.execute'),('gate.GateActor','valid.Object'),
                ('active.Activated','notactive.A'),('valid.ReturnValue','can.A'),
                ('notactive.ReturnValue','can.B'),('can.ReturnValue','branch.Condition'),
                ('branch.then','activate.execute'),('activate.then','collision.execute'),
                ('gate.GateActor','collision.self'),('collision.then','hide.execute'),
                ('gate.GateActor','hide.self'),('hide.then','sethits.execute'),
                ('hits.HitCount','plus.A'),('plus.ReturnValue','sethits.HitCount')]:g.wire(a,b)
    g.build();unreal.BlueprintEditorLibrary.compile_blueprint(switch)
    finish_switch()

def finish_switch():
    switch=unreal.load_asset(SWITCH)
    unreal.load_class(None,'/Game/UI/WBP_WorldLabel.WBP_WorldLabel_C')
    # Replace only the duplicated interface implementation, leaving the original noise plate intact.
    graph='OnElsaStoneHit'
    for n in B.get_nodes_in_graph(SWITCH,graph):
        if n.node_type not in ['K2Node_FunctionEntry','K2Node_FunctionResult']:B.delete_node(SWITCH,graph,n.node_id)
    g=Graph(SWITCH,graph);g.node('entry','function_entry',existing='true');g.node('result','function_result',existing='true')
    g.call('open','BP_ElsaSewerSwitch_C','OpenSewerGate')
    g.call('loc','Actor','K2_GetActorLocation');g.call('noise','BP_ElsaSewerSwitch_C','AlertNearbyEnemies')
    g.node('widget','variable_get',variable='PromptWidget');g.node('cast','cast',target_class='WBP_WorldLabel_C')
    g.call('label','/Game/UI/WBP_WorldLabel','SetLabel');g.call('text','KismetSystemLibrary','MakeLiteralString')
    g.call('astext','KismetTextLibrary','Conv_StringToText')
    g.val('text','Value','ОБХОД ОТКРЫТ');g.val('result','Handled','true')
    for a,b in [('entry.then','open.execute'),('open.then','noise.execute'),('loc.ReturnValue','noise.NoisePoint'),
                ('noise.then','cast.execute'),('widget.PromptWidget','cast.Object'),
                ('cast.then','label.execute'),('cast.AsWBP World Label','label.self'),
                ('text.ReturnValue','astext.InString'),('astext.ReturnValue','label.Caption'),
                ('label.then','result.execute'),('cast.CastFailed','result.execute')]:g.wire(a,b)
    g.build()
    # Small screen-space label at the primitive switch, not an extra persistent HUD.
    label=next(n.node_id for n in B.get_nodes_in_graph(SWITCH,'ResetTarget') if 'Set Label' in n.node_title)
    g=Graph(SWITCH,'ResetTarget');g.call('Hint','KismetSystemLibrary','MakeLiteralString')
    g.call('HintText','KismetTextLibrary','Conv_StringToText')
    g.val('Hint','Value','Эльза: камень → открыть обход')
    g.wire('Hint.ReturnValue','HintText.InString');g.wire('HintText.ReturnValue',label+'.Caption');g.build()
    unreal.BlueprintEditorLibrary.compile_blueprint(switch)
    unreal.EditorAssetLibrary.save_asset(SWITCH,False)
    print('SEWER ASSETS READY',GATE,SWITCH)

# Run prepare_assets() once explicitly.

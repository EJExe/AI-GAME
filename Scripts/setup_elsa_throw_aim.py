"""Editor-only scaffolding for Blueprint stone aiming; never a runtime dependency."""
import unreal

S = unreal.BlueprintService
AT = unreal.AssetToolsHelpers.get_asset_tools()
E = '/Game/Blueprints/Companion/BP_Elsa'
P = '/Game/Blueprints/Companion/BP_ElsaThrowPreview'
W = '/Game/UI/Elsa/WBP_ElsaCommandWheel'

if not unreal.EditorAssetLibrary.does_asset_exist(P):
    factory = unreal.BlueprintFactory()
    factory.set_editor_property('parent_class', unreal.Actor)
    AT.create_asset('BP_ElsaThrowPreview', '/Game/Blueprints/Companion', unreal.Blueprint, factory)
    assert S.add_component(P, 'InstancedStaticMeshComponent', 'ArcDots', 'DefaultSceneRoot')
    assert S.add_component(P, 'StaticMeshComponent', 'LandingMarker', 'DefaultSceneRoot')
for comp,mesh in [('ArcDots','Sphere'),('LandingMarker','Cylinder')]:
    assert S.set_component_property(P,comp,'StaticMesh',f'/Engine/BasicShapes/{mesh}.{mesh}')
    assert S.set_component_property(P,comp,'CastShadow','False')
    assert S.set_component_property(P,comp,'bReceivesDecals','False')
    assert S.set_component_property(P,comp,'BodyInstance','(CollisionProfileName="NoCollision",CollisionEnabled=NoCollision)')
S.set_component_property(P,'LandingMarker','RelativeScale3D','(X=0.55,Y=0.55,Z=0.012)')

def variable(bp,name,kind,default=''):
    if not any(v.variable_name==name for v in S.list_variables(bp)):
        assert S.add_member_variable(bp,name,kind,default),(bp,name)

def function(bp,name,params=(),outputs=()):
    existing=[f.function_name for f in S.get_blueprint_info(bp).functions]
    if name not in existing:
        assert S.create_function_graph(bp,name),(bp,name)
        for key,kind in params:assert S.add_function_parameter(bp,name,key,kind),(name,key)
        for key,kind in outputs:assert S.add_function_parameter(bp,name,key,kind,is_output=True),(name,key)

for name,kind,default in [
    ('ThrowAiming','bool','false'),('ThrowInputArmed','bool','false'),
    ('ThrowTargetValid','bool','false'),('ElsaOnScreen','bool','false'),
    ('AbilityAvailable','bool','false'),('ThrowPreview','AActor',''),
    ('ThrowHasCursorHit','bool','false'),('ThrowInRange','bool','false'),
    ('ThrowPathClear','bool','false'),('ThrowArcStopped','bool','false'),
    ('ThrowStart','FVector',''),('ThrowPrevious','FVector',''),
    ('ThrowArcPoint','FVector',''),('ThrowImpactPoint','FVector',''),
    ('ThrowImpactAlpha','float','1'),('ThrowStatus','string',''),
    ('ThrowAimRefresh','float','0')]:variable(E,name,kind,default)
for name,params in [
    ('UpdateAbilityAvailability',()),('RefreshWheelAbility',()),
    ('BeginStoneAim',()),('UpdateStoneAim',[('DeltaSeconds','float')]),
    ('RefreshStoneAim',()),('TraceThrowSegment',[('Index','int')]),
    ('DrawStonePreview',()),('ConfirmStoneAim',()),('CancelStoneAim',()),
    ('EndStoneAim',()),('LockThrowInput',()),('RestoreThrowInput',()),
    ('ReportAbilityUnavailable',()),('CleanupThrowPreview',()),
    ('PollStoneAimInput',()),('FinishStoneAim',())]:function(E,name,params)
function(P,'UpdatePreview',[('Start','FVector'),('End','FVector'),('Impact','FVector'),('Valid','bool'),('StopAlpha','float')])
function(W,'SetAbilityAvailability',[('Cooldown','float'),('Available','bool')])

for name,color in [('M_ThrowReady',(0.08,0.85,0.65)),('M_ThrowBlocked',(1.0,0.12,0.06))]:
    path='/Game/Materials/Companion/'+name
    if not unreal.EditorAssetLibrary.does_asset_exist(path):
        m=AT.create_asset(name,'/Game/Materials/Companion',unreal.Material,unreal.MaterialFactoryNew())
        m.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_UNLIT)
        rgb=unreal.MaterialEditingLibrary.create_material_expression(m,unreal.MaterialExpressionConstant3Vector,0,0)
        rgb.set_editor_property('constant',unreal.LinearColor(*color,1))
        unreal.MaterialEditingLibrary.connect_material_property(rgb,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR)
        unreal.MaterialEditingLibrary.recompile_material(m)
        unreal.EditorAssetLibrary.save_loaded_asset(m)

unreal.WidgetService.set_property(W,'AbilityText','Position Y','250')
unreal.WidgetService.set_property(W,'AbilityText','Position X','225')
unreal.WidgetService.set_property(W,'AbilityText','Size X','160')
unreal.WidgetService.set_property(W,'AbilityText','Size Y','75')
font=unreal.WidgetFontInfo();font.font_family='/Engine/EngineFonts/Roboto.Roboto';font.size=17;font.outline_size=1
unreal.WidgetService.set_font(W,'AbilityText',font)
unreal.WidgetService.set_property(W,'HelpText','Text','Удерживай E · выбери мышью\nОтпусти E или нажми ЛКМ\nКамень — перейти к прицеливанию')
print('Stone aiming scaffolding ready')

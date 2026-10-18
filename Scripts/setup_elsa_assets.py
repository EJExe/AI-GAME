"""One-time editor asset scaffolding. Gameplay is authored in Blueprint graphs.

Do not re-run over existing assets; the saved .uasset graphs are authoritative.
"""
import unreal

S = unreal.BlueprintService
ROOT = '/Game/Blueprints/'
ELSA = ROOT+'Companion/BP_Elsa'
STONE = ROOT+'Companion/BP_ElsaStone'
PLATE = ROOT+'Interactables/BP_ElsaDistractionTarget'
SCENE = ROOT+'Companion/BP_ElsaEncounter'

def variable(bp, name, kind, value='', array=False):
    assert S.add_member_variable(bp, name, kind, value, array), (bp,name)

def function(bp, name, params=()):
    assert S.create_function_graph(bp,name), (bp,name)
    for key,kind in params:
        assert S.add_function_parameter(bp,name,key,kind), (name,key)

for name,kind,value in [
    ('CommandState','byte','0'),('IsUsingAbility','bool','false'),
    ('RepathRemaining','float','0'),('AbilityCooldownRemaining','float','0'),
    ('AbilityCooldown','float','20'),('AbilityRange','float','800'),
    ('FollowStopDistance','float','160'),('HUDRefreshRemaining','float','0'),
    ('HUDWidget','UUserWidget',''),('AimActor','AActor',''),
    ('AimPoint','FVector',''),('LastMessage','string',''),('MessageRemaining','float','0')]:
    variable(ELSA,name,kind,value)
variable(ELSA,'AbilityIgnoreActors','AActor','',True)
for name,params in [
    ('SetupElsa',()),('UpdateElsa',[('DeltaSeconds','float')]),('FollowPlayer',()),
    ('CommandFollow',()),('CommandWait',()),('StopNavigation',()),
    ('PollFollowCommand',()),('PollWaitCommand',()),('PollAbilityCommand',()),
    ('TryUseAbility',()),('RequestStoneAtAim',()),('LaunchStone',()),('FinishAbility',()),
    ('UpdateStatus',()),('CleanupHUD',())]: function(ELSA,name,params)

for name,kind,value in [('Origin','FVector',''),('Destination','FVector',''),
    ('ExpectedTarget','AActor',''),('Age','float','0'),('FlightDuration','float','0.45'),
    ('Initialized','bool','false'),('Resolved','bool','false')]:variable(STONE,name,kind,value)
for name,params in [('InitializeStone',[('Start','FVector'),('End','FVector'),('Target','AActor')]),
    ('UpdateStone',[('DeltaSeconds','float')]),
    ('CompleteImpact',[('ImpactActor','AActor'),('ImpactPoint','FVector')]),
    ('EmitNoise',[('NoisePoint','FVector')])]:function(STONE,name,params)

for name,kind,value in [('HitCount','int','0'),('NoiseRadius','float','650'),('PromptWidget','UUserWidget','')]:variable(PLATE,name,kind,value)
for name,params in [('SetupTarget',()),('ResetTarget',()),('AlertNearbyEnemies',[('NoisePoint','FVector')])]:function(PLATE,name,params)

for name,kind,value in [('UsedCover','bool','false'),('UsedElsa','bool','false'),
    ('WonFight','bool','false'),('InitialEnemyCount','int','0'),
    ('HUDWidget','UUserWidget',''),('RefreshRemaining','float','0')]:variable(SCENE,name,kind,value)
for name,params in [('SetupEncounter',()),('UpdateEncounter',[('DeltaSeconds','float')]),
    ('CheckCover',()),('CheckElsa',()),('CheckCombat',()),('RefreshObjectives',()),('CleanupHUD',())]:function(SCENE,name,params)

for bp,comp,kind,parent in [
    (ELSA,'Body','StaticMeshComponent','CapsuleComponent'),
    (ELSA,'Head','StaticMeshComponent','CapsuleComponent'),
    (ELSA,'StateWidget','WidgetComponent','CapsuleComponent'),
    (STONE,'CollisionSphere','SphereComponent',''),
    (STONE,'StoneVisual','StaticMeshComponent','CollisionSphere'),
    (PLATE,'PlateVisual','StaticMeshComponent','DefaultSceneRoot'),
    (PLATE,'StandVisual','StaticMeshComponent','DefaultSceneRoot'),
    (PLATE,'Prompt','WidgetComponent','DefaultSceneRoot')]:
    assert S.add_component(bp,kind,comp,parent), (bp,comp)
assert S.set_root_component(STONE,'CollisionSphere')

properties = [
 (ELSA,'Body','StaticMesh',"/Engine/BasicShapes/Cylinder.Cylinder"),
 (ELSA,'Body','RelativeScale3D','(X=0.42,Y=0.42,Z=0.9)'),
 (ELSA,'Body','RelativeLocation','(X=0,Y=0,Z=-17)'),
 (ELSA,'Head','StaticMesh',"/Engine/BasicShapes/Sphere.Sphere"),
 (ELSA,'Head','RelativeScale3D','(X=0.33,Y=0.33,Z=0.33)'),
 (ELSA,'Head','RelativeLocation','(X=0,Y=0,Z=44)'),
 (STONE,'StoneVisual','StaticMesh',"/Engine/BasicShapes/Sphere.Sphere"),
 (STONE,'StoneVisual','RelativeScale3D','(X=0.18,Y=0.18,Z=0.18)'),
 (STONE,'CollisionSphere','SphereRadius','9'),
 (PLATE,'PlateVisual','StaticMesh',"/Engine/BasicShapes/Cube.Cube"),
 (PLATE,'PlateVisual','RelativeScale3D','(X=0.12,Y=0.75,Z=0.75)'),
 (PLATE,'PlateVisual','RelativeLocation','(X=0,Y=0,Z=90)'),
 (PLATE,'StandVisual','StaticMesh',"/Engine/BasicShapes/Cube.Cube"),
 (PLATE,'StandVisual','RelativeScale3D','(X=0.1,Y=0.1,Z=1.8)'),
 (PLATE,'StandVisual','RelativeLocation','(X=0,Y=0,Z=90)')]
for bp,comp,prop,value in properties:
    assert S.set_component_property(bp,comp,prop,value),(comp,prop)
for bp,comp in [(ELSA,'Body'),(ELSA,'Head'),(STONE,'StoneVisual'),(PLATE,'Prompt'),(ELSA,'StateWidget')]:
    S.set_component_property(bp,comp,'bCanEverAffectNavigation','False')

for bp in [ELSA,STONE,PLATE,SCENE]:unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset(bp))
cdo=unreal.get_default_object(unreal.load_class(None,ELSA+'.BP_Elsa_C'))
cdo.set_editor_property('auto_possess_ai',unreal.AutoPossessAI.PLACED_IN_WORLD_OR_SPAWNED)
cdo.set_editor_property('ai_controller_class',unreal.load_class(None,'/Game/AI/Controllers/BP_ElsaAIController.BP_ElsaAIController_C'))
cdo.set_editor_property('use_controller_rotation_yaw',False)
cdo.character_movement.set_editor_property('orient_rotation_to_movement',True)
cdo.character_movement.set_editor_property('max_walk_speed',320.0)
cdo.capsule_component.set_capsule_size(25,62,False)

at=unreal.AssetToolsHelpers.get_asset_tools()
for name,color in [('M_ElsaPrototype',(.1,.55,.85,1)),('M_ElsaStone',(.4,.45,.5,1)),('M_ElsaPlate',(.9,.5,.1,1))]:
    mat=at.create_asset(name,'/Game/Materials/Companion',unreal.Material,unreal.MaterialFactoryNew())
    node=unreal.MaterialEditingLibrary.create_material_expression(mat,unreal.MaterialExpressionConstant3Vector,-200,0)
    node.set_editor_property('constant',unreal.LinearColor(*color))
    unreal.MaterialEditingLibrary.connect_material_property(node,'',unreal.MaterialProperty.MP_BASE_COLOR)
    unreal.MaterialEditingLibrary.recompile_material(mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mat)

for name in ['WBP_ElsaStatus','WBP_ElsaObjectives']:
    assert unreal.EditorAssetLibrary.duplicate_asset('/Game/UI/WBP_WorldLabel','/Game/UI/'+name)
    font=unreal.WidgetFontInfo();font.font_family='/Engine/EngineFonts/Roboto.Roboto';font.size=15;font.outline_size=1
    unreal.WidgetService.set_font('/Game/UI/'+name,'Label',font)
print('Elsa asset scaffolding ready')

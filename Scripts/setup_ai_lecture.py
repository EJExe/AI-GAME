"""Editor scaffolding only. Blueprint assets own all runtime logic."""
import unreal
S=unreal.BlueprintService
AT=unreal.AssetToolsHelpers.get_asset_tools()
E='/Game/Blueprints/Enemies/BP_Enemy'
A='/Game/Blueprints/Companion/BP_Elsa'
C='/Game/AI/Controllers/BP_EnemyAIController'

def blueprint(path,parent):
    if not unreal.EditorAssetLibrary.does_asset_exist(path):
        folder,name=path.rsplit('/',1)
        factory=unreal.BlueprintFactory()
        factory.set_editor_property('parent_class',parent)
        assert AT.create_asset(name,folder,unreal.Blueprint,factory)

def variable(bp,name,kind,value=''):
    if not any(v.variable_name==name for v in S.list_variables(bp)):
        assert S.add_member_variable(bp,name,kind,value,False),(bp,name)

def function(bp,name,inputs=(),outputs=()):
    if name not in [f.function_name for f in S.get_blueprint_info(bp).functions]:
        assert S.create_function_graph(bp,name),(bp,name)
        for key,kind in inputs: assert S.add_function_parameter(bp,name,key,kind),(name,key,kind)
        for key,kind in outputs: assert S.add_function_parameter(bp,name,key,kind,is_output=True)

for name in ['BTT_EnemyPreparePatrol','BTT_EnemyPrepareInvestigation','BTT_EnemyArrived',
             'BTT_EnemyAttack','BTT_AIStop','BTT_ElsaInteract']:
    blueprint('/Game/AI/Tasks/'+name,unreal.BTTask_BlueprintBase)
for name in ['BTS_EnemyDecision','BTS_ElsaDecision']:
    blueprint('/Game/AI/Services/'+name,unreal.BTService_BlueprintBase)

for bp in [E,A]: variable(bp,'UseTacticalTree','bool','false')
for name,kind,value in [('PerceptionSight','bool','false'),('LastSeenLocation','FVector',''),
                        ('InvestigationLocation','FVector',''),('HomeLocation','FVector',''),
                        ('StimulusType','byte','0'),('NavGoalValid','bool','false'),
                        ('AIServiceTicks','int','0'),('AIFootstepClock','float','0')]:
    variable(E,name,kind,value)
for name,inputs,outputs in [
    ('PreparePatrolGoal',[],[('Success','bool')]),
    ('PrepareInvestigationGoal',[],[('Success','bool')]),
    ('CompleteInvestigationLeg',[],[]),('EndInvestigation',[],[]),
    ('PrepareNavigationGoal',[('Point','FVector')],[('Success','bool')]),
    ('UpdateTacticalMemory',[('DeltaSeconds','float')],[]),
    ('HandleHeardNoise',[('Point','FVector'),('NoiseTag','name')],[]),
    ('RefreshDecisionKeys',[],[]),('HandlePerception',[('Actor','AActor'),('Stimulus','FAIStimulus')],[]),
    ('BeginTreeAttack',[],[]),('ReceivePlayerNoise',[('Point','FVector')],[])]:
    function(E,name,inputs,outputs)
function(A,'UpdateCompanionDecision')
function(A,'IsRetreatPointSafe',[('Point','FVector')],[('Safe','bool')])
variable(A,'RetreatUnsafe','bool','false')
variable(A,'InteractionObject','AActor')
variable(A,'InteractionRequested','bool','false')
function(A,'RequestObjectInteraction',[('Target','AActor')])
function(A,'CompleteObjectInteraction',[],[('Success','bool')])

BB=unreal.BlackboardService
for path,parent,keys in [
 ('/Game/AI/Blackboards/BB_Enemy','/Game/AI/Blackboards/BB_EnemyBase',[
  ('IsDead','Bool'),('IsStunned','Bool'),('IsAlert','Bool'),('IsSuspicious','Bool'),
  ('AttackReady','Bool'),('LastSeenLocation','Vector'),('InvestigationLocation','Vector'),
  ('MoveGoal','Vector'),('HomeLocation','Vector'),('PatrolLocation','Vector'),
  ('Awareness','Float'),('StimulusType','Int'),('AttackActive','Bool')]),
 ('/Game/AI/Blackboards/BB_Elsa','',[
  ('PlayerActor','Object'),('ModalAction','Bool'),('WaitCommand','Bool'),
  ('AvoidCombat','Bool'),('RetreatLocation','Vector'),('NeedsFollow','Bool'),
  ('InteractionRequested','Bool'),('InteractionObject','Object'),('InteractionLocation','Vector'),
  ('AbilityCooldown','Float')])]:
    if not unreal.EditorAssetLibrary.does_asset_exist(path): assert BB.create_blackboard(path,parent)
    existing=[str(k.name) for k in BB.get_blackboard_keys(path)]
    for key,kind in keys:
        if key not in existing:
            error=BB.add_blackboard_key(path,key,kind)
            assert not error,(path,key,error)
for bt,bb in [('/Game/AI/BehaviorTrees/BT_Enemy','/Game/AI/Blackboards/BB_Enemy'),
              ('/Game/AI/BehaviorTrees/BT_Elsa','/Game/AI/Blackboards/BB_Elsa')]:
    if not unreal.EditorAssetLibrary.does_asset_exist(bt):
        assert not unreal.BehaviorTreeService.create_behavior_tree(bt,bb)
for key in ['PlayerActor','InteractionObject']:
    assert not BB.set_blackboard_key_object_class('/Game/AI/Blackboards/BB_Elsa',key,'/Script/Engine.Actor')
assert not BB.set_blackboard_key_object_class('/Game/AI/Blackboards/BB_EnemyBase',
                                            'TargetActor','/Script/Engine.Actor')
print('AI lecture scaffolding ready; active controllers still unchanged')

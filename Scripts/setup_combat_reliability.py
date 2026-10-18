"""Idempotent editor scaffolding. Saved Blueprint graphs own all gameplay."""
import unreal
S=unreal.BlueprintService
P='/Game/Blueprints/Characters/BP_PlayerCharacter_TopDown'
E='/Game/Blueprints/Enemies/BP_Enemy'

def variable(bp,name,kind,value='',array=False,editable=False):
    if not any(v.variable_name==name for v in S.list_variables(bp)):
        assert S.add_member_variable(bp,name,kind,value,array,instance_editable=editable),(bp,name)

def function(bp,name,inputs=(),outputs=()):
    if name not in [f.function_name for f in S.get_blueprint_info(bp).functions]:
        assert S.create_function_graph(bp,name),(bp,name)
        for key,kind in inputs:assert S.add_function_parameter(bp,name,key,kind)
        for key,kind in outputs:assert S.add_function_parameter(bp,name,key,kind,is_output=True)

for name,kind,value in [
 ('AttackPressLatched','bool','false'),('CombatInputSuppressed','bool','false'),
 ('AttackBufferRemaining','float','0'),('AttackBufferDuration','float','0.8'),
 ('AttackRequestCount','int','0'),('AttackStartCount','int','0'),
 ('AttackWindupDuration','float','0.22'),('AttackActiveDuration','float','0.12'),
 ('AttackRecoveryDuration','float','0.65'),('AttackAssistRange','float','330'),
 ('AttackAssistHalfAngle','float','25'),('AttackAssistBestDistance','float','100000'),
 ('AttackTrackAngle','float','30'),('AttackTrackSpeed','float','240'),
 ('AttackLungeRemaining','float','0'),('AttackLungeMax','float','45'),
 ('AttackLungeSpeed','float','260'),('AttackLungeStopDistance','float','235'),
 ('AttackHitHalfAngle','float','50.4'),('AttackForgivingRange','float','1.08'),
 ('AttackForgivingRadius','float','1.12'),('EnemyHurtboxPadding','float','35'),
 ('AttackWindowOpen','bool','false'),('AttackStepUnsafe','bool','false'),
 ('AttackStepOrigin','FVector',''),('AttackSavedOrientToMovement','bool','true'),
 ('AttackCapsuleRadius','float','34'),('AttackCapsuleHalfHeight','float','88')]:
    variable(P,name,kind,value)
variable(P,'AttackTraceIgnore','AActor','',True)
variable(P,'AttackHitActors','AActor','',True)
variable(P,'AttackHazardObjectTypes','EObjectTypeQuery',
 '(ObjectTypeQuery1,ObjectTypeQuery2,ObjectTypeQuery3,ObjectTypeQuery4,ObjectTypeQuery5,ObjectTypeQuery6)',True)
for name,inputs,outputs in [
 ('CanPlayerAttack',[],[('Alive','bool')]),
 ('HandleAttackPress',[],[]),('UpdateAttackInput',[('DeltaSeconds','float')],[]),
 ('SetCombatInputSuppressed',[('Suppressed','bool')],[]),
 ('PrepareAttack',[],[]),('BeginAttackAssist',[],[]),
 ('UpdateAttackMagnetism',[('DeltaSeconds','float')],[]),
 ('TryAttackStep',[('Candidate','FVector')],[('Moved','bool')]),
 ('IsSafeAttackStep',[('Candidate','FVector')],[('Safe','bool')]),
 ('HasSafeAttackFloor',[('Point','FVector'),('FeetZ','float')],[('Safe','bool')]),
 ('IsAttackHazard',[('Actor','AActor')],[('Danger','bool')]),
 ('TryForgivingHit',[('Enemy','AActor')],[]),
 ('CloseAttackHitWindow',[],[]),('ResetAttackAssistance',[],[]),
 ('UpdateAttackBuffer',[('DeltaSeconds','float')],[]),
 ('ActorCanBeHit',[('Target','AActor')],[('Alive','bool')]),
 ('CanSeeAttackTarget',[('Target','AActor')],[('Visible','bool')]),
 ('CacheAttackCapsule',[],[])]:function(P,name,inputs,outputs)

variable(E,'StoneRecoveryRemaining','float','0')
variable(E,'StoneImpactPoint','FVector')
function(E,'FinishStoneStun')
function(E,'UpdateCloseContactUnlessRecovering')
function(E,'UpdateAwarenessUnlessRecovering',[('DeltaSeconds','float')])
function('/Game/Blueprints/Companion/BP_Elsa','SyncPlayerCombatInput',[('Suppressed','bool')])
print('Combat reliability scaffolding ready')

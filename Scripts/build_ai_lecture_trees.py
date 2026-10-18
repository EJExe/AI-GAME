"""Build editor EdGraphs, not transient runtime RootNode objects."""
import json
import unreal

def node(cls,name='',children=(),decorators=(),services=(),**properties):
    if name:properties['NodeName']=name
    return dict(**{'class':cls},properties=properties,children=list(children),
                decorators=list(decorators),services=list(services))

def condition(key):
    return node('BTDecorator_Blackboard',BlackboardKey=f'(SelectedKeyName="{key}")',
                BasicOperation='Set',FlowAbortMode='Both',NotifyObserver='ResultChange')

def task(name):return node('/Game/AI/Tasks/'+name+'.'+name+'_C')
def wait(seconds):return node('BTTask_Wait',WaitTime=f'(DefaultValue={seconds})',RandomDeviation='(DefaultValue=0.02)')
def move(key,radius=70):
    return node('BTTask_MoveTo',BlackboardKey=f'(SelectedKeyName="{key}")',
                AcceptableRadius=f'(DefaultValue={radius})',
                bAllowPartialPath='(DefaultValue=False)',bReachTestIncludesAgentRadius='(DefaultValue=False)',
                bReachTestIncludesGoalRadius='(DefaultValue=False)',bProjectGoalLocation='(DefaultValue=True)')

def enemy_tree():
    dead=node('BTComposite_Sequence','Dead',decorators=[condition('IsDead')],
              children=[task('BTT_AIStop'),wait(1)])
    stun=node('BTComposite_Sequence','Stunned',decorators=[condition('IsStunned')],
              children=[task('BTT_AIStop'),wait(.1)])
    attack=task('BTT_EnemyAttack');attack['decorators']=[condition('AttackReady')]
    # Track a visible actor continuously instead of chasing successive stale snapshots.
    # TargetActor is published only with real visual contact: no tracking through cover.
    chase=move('TargetActor',155)
    chase['properties'].update(NodeName='Chase visible player',bIgnoreRestartSelf='True')
    chase['decorators']=[condition('HasLineOfSight')]
    last_seen=node('BTComposite_Sequence','Reach last seen position',
                   children=[move('LastSeenLocation',155),wait(.1)])
    alert=node('BTComposite_Selector','Alert',decorators=[condition('IsAlert')],
               children=[attack,chase,last_seen,wait(.3)])
    investigate=node('BTComposite_Sequence','Suspicious investigate and search',
                     decorators=[condition('IsSuspicious')],children=[
                         task('BTT_EnemyPrepareInvestigation'),move('MoveGoal'),
                         task('BTT_EnemyArrived'),wait(.5)])
    patrol=node('BTComposite_Sequence','Calm patrol',children=[
        task('BTT_EnemyPreparePatrol'),move('MoveGoal'),wait(1.25)])
    service=node('/Game/AI/Services/BTS_EnemyDecision.BTS_EnemyDecision_C',
                 Interval='0.1',RandomDeviation='0.02',bCallTickOnSearchStart='True')
    return node('',children=[node('BTComposite_Selector',children=[dead,stun,alert,investigate,patrol,wait(.3)],services=[service])])

def elsa_tree():
    hold=lambda key,name:node('BTComposite_Sequence',name,decorators=[condition(key)],
                              children=[task('BTT_AIStop'),wait(.15)])
    retreat=node('BTComposite_Sequence','Avoid combat lane',decorators=[condition('AvoidCombat')],
                 children=[move('RetreatLocation',65),wait(.2)])
    interact=node('BTComposite_Sequence','Use requested object',decorators=[condition('InteractionRequested')],
                  children=[move('InteractionLocation',130),task('BTT_ElsaInteract'),wait(.2)])
    follow=node('BTComposite_Sequence','Follow player',decorators=[condition('NeedsFollow')],
                children=[move('PlayerActor',150),wait(.2)])
    service=node('/Game/AI/Services/BTS_ElsaDecision.BTS_ElsaDecision_C',
                 Interval='0.2',RandomDeviation='0.02',bCallTickOnSearchStart='True')
    return node('',children=[node('BTComposite_Selector',children=[
        hold('ModalAction','Aim or ability'),hold('WaitCommand','Explicit Wait'),retreat,interact,follow,wait(.25)],services=[service])])

def build(path,tree):
    old=json.loads(unreal.BehaviorTreeService.get_tree(path))
    result=unreal.BehaviorTreeService.build_tree(path,json.dumps(tree),bool(old.get('children')))
    print('BUILD',path,'success',result.success,'error',result.error)
    assert result.success, str(result)

# Call build(path, enemy_tree()) / build(path, elsa_tree()) explicitly after Blueprint tasks compile.

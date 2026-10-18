"""Blueprint authoring: mouse capture restoration and persistent offscreen retreat."""
import unreal
exec(open(r'D:/GAMES/ChumBell/ChumBell/Scripts/rebuild_corridor_sewer.py',encoding='utf-8').read())
P=PLAYER;E='/Game/Blueprints/Companion/BP_Elsa'

def mouse_capture():
    for name,ref in [('RestoreWheelInput','SetInputMode_GameOnly_19'),('RestoreThrowInput','SetInputMode_GameOnly_13')]:
        ids=refs(E,name);g=Graph(E,name)
        g.call('RestoreClickCapture','GameplayStatics','SetViewportMouseCaptureMode')
        g.val('RestoreClickCapture','MouseCaptureMode','CapturePermanently_IncludingInitialMouseDown')
        g.wire(ids[ref]+'.then','RestoreClickCapture.execute');g.build()
    # Recovery lasts for the entire 1s montage played at 1.4x, not 0.65s.
    # Starting a second montage during the previous blend-out could suppress its windup.
    B.set_variable_default_value(P,'AttackRecoveryDuration','0.74')
    B.set_variable_default_value(P,'AttackBufferDuration','1.1')
    unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset(P))
    unreal.EditorAssetLibrary.save_asset(P,False)

def retreat():
    assert B.add_member_variable(E,'WaitingForRecall','bool','false')
    assert B.create_function_graph(E,'RetreatPointOffscreen')
    assert B.add_function_parameter(E,'RetreatPointOffscreen','Point','FVector',False)
    assert B.add_function_parameter(E,'RetreatPointOffscreen','Offscreen','bool',True)
    g=Graph(E,'RetreatPointOffscreen');g.node('entry','function_entry',existing='true');g.node('result','function_result',existing='true')
    g.call('pc','GameplayStatics','GetPlayerController');g.call('project','GameplayStatics','ProjectWorldToScreen')
    g.call('size','PlayerController','GetViewportSize');g.call('xy','KismetMathLibrary','BreakVector2D')
    g.wire('pc.ReturnValue','project.Player');g.wire('entry.Point','project.WorldPosition')
    g.wire('pc.ReturnValue','size.self');g.wire('project.ScreenPosition','xy.InVec')
    g.call('width','KismetMathLibrary','Add_DoubleDouble');g.val('width','B',120)
    g.call('height','KismetMathLibrary','Add_DoubleDouble');g.val('height','B',120)
    g.wire('size.SizeX','width.A');g.wire('size.SizeY','height.A')
    for n,pin,fn,b in [('left','X','Less_DoubleDouble',-120),('right','X','Greater_DoubleDouble',None),('top','Y','Less_DoubleDouble',-120),('bottom','Y','Greater_DoubleDouble',None)]:
        g.call(n,'KismetMathLibrary',fn);g.wire('xy.'+pin,n+'.A')
        if b is not None:g.val(n,'B',b)
    g.wire('width.ReturnValue','right.B');g.wire('height.ReturnValue','bottom.B')
    g.call('orx','KismetMathLibrary','BooleanOR');g.call('ory','KismetMathLibrary','BooleanOR');g.call('outside','KismetMathLibrary','BooleanOR')
    for a,b in [('left.ReturnValue','orx.A'),('right.ReturnValue','orx.B'),('top.ReturnValue','ory.A'),('bottom.ReturnValue','ory.B'),('orx.ReturnValue','outside.A'),('ory.ReturnValue','outside.B'),('outside.ReturnValue','result.Offscreen'),('entry.then','result.execute')]:g.wire(a,b)
    g.build();unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset(E))
    ids=refs(E,'EvaluateRetreatPoint');g=Graph(E,'EvaluateRetreatPoint')
    g.call('Offscreen','BP_Elsa_C','RetreatPointOffscreen');g.node('OffscreenGate','branch')
    g.wire(ids['Branch_69']+'.then','Offscreen.execute');g.wire(ids['Get_RetreatCandidate_71']+'.RetreatCandidate','Offscreen.Point')
    g.wire('Offscreen.then','OffscreenGate.execute');g.wire('Offscreen.Offscreen','OffscreenGate.Condition')
    g.wire('OffscreenGate.then',ids['Set_RetreatBestScore_70']+'.execute');g.build()
    # Search a broad ring, project onto real navigable banks, reject blocked paths.
    ids=refs(E,'UpdateCombatAvoidance')
    for r,p,v in [('MakeLiteralDouble_31','Value',2200),('MakeLiteralDouble_34','Value',2200),('MakeLiteralDouble_28','Value',5.625),('Node_26','LastIndex',63),('MakeLiteralDouble_18','Value',4000)]:
        assert B.set_node_pin_value(E,'UpdateCombatAvoidance',ids[r],p,str(v))
    ids=refs(E,'EvaluateRetreatPoint')
    for p in ['X','Y']:assert B.set_node_pin_value(E,'EvaluateRetreatPoint',ids['MakeVector_37'],p,'500.0')
    # Latch the retreat across the end of combat. Explicit Follow is the only reset.
    ids=refs(E,'UpdateCompanionDecision');g=Graph(E,'UpdateCompanionDecision')
    g.node('LatchRetreat','branch');g.node('RememberRetreat','variable_set',variable='WaitingForRecall');g.val('RememberRetreat','WaitingForRecall','true')
    g.wire(ids['UpdateCombatAvoidance_8']+'.then','LatchRetreat.execute');g.wire(ids['UpdateCombatAvoidance_8']+'.Active','LatchRetreat.Condition')
    g.wire('LatchRetreat.then','RememberRetreat.execute');g.wire('RememberRetreat.then',ids['Set_MaxWalkSpeed_15']+'.execute');g.wire('LatchRetreat.else',ids['Set_MaxWalkSpeed_15']+'.execute')
    g.node('Recall','variable_get',variable='WaitingForRecall');g.call('NotRetreating','KismetMathLibrary','Not_PreBool');g.call('WaitAfterCombat','KismetMathLibrary','BooleanAND');g.call('WaitOrRecall','KismetMathLibrary','BooleanOR')
    g.wire(ids['UpdateCombatAvoidance_8']+'.Active','NotRetreating.A');g.wire('NotRetreating.ReturnValue','WaitAfterCombat.A');g.wire('Recall.WaitingForRecall','WaitAfterCombat.B')
    g.wire(ids['EqualEqual_ByteByte_27']+'.ReturnValue','WaitOrRecall.A');g.wire('WaitAfterCombat.ReturnValue','WaitOrRecall.B');g.wire('WaitOrRecall.ReturnValue',ids['SetValueAsBool_29']+'.BoolValue')
    g.build()
    ids=refs(E,'CommandFollow');g=Graph(E,'CommandFollow');g.node('ClearRecall','variable_set',variable='WaitingForRecall');g.val('ClearRecall','WaitingForRecall','false')
    g.wire(ids['entry']+'.then','ClearRecall.execute');g.wire('ClearRecall.then',ids['Set_CommandState_0']+'.execute');g.build()
    unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset(E));unreal.EditorAssetLibrary.save_asset(E,False)

# mouse_capture(); retreat() once, after making an asset backup.

def finish_retreat_before_wait():
    ids=refs(E,'UpdateCompanionDecision');g=Graph(E,'UpdateCompanionDecision')
    g.call('SelfLocation','Actor','K2_GetActorLocation')
    g.call('AlreadyOutside','BP_Elsa_C','RetreatPointOffscreen');g.call('StillVisible','KismetMathLibrary','Not_PreBool')
    g.node('RecallPending','variable_get',variable='WaitingForRecall');g.call('FinishLeavingScreen','KismetMathLibrary','BooleanAND')
    g.call('RetreatOrFinish','KismetMathLibrary','BooleanOR');g.node('EffectiveRetreat','variable_set',variable='CombatAvoidanceActive')
    for a,b in [(ids['UpdateCombatAvoidance_8']+'.then','AlreadyOutside.execute'),
                ('SelfLocation.ReturnValue','AlreadyOutside.Point'),('AlreadyOutside.Offscreen','StillVisible.A'),
                ('StillVisible.ReturnValue','FinishLeavingScreen.A'),('RecallPending.WaitingForRecall','FinishLeavingScreen.B'),
                (ids['UpdateCombatAvoidance_8']+'.Active','RetreatOrFinish.A'),('FinishLeavingScreen.ReturnValue','RetreatOrFinish.B'),
                ('RetreatOrFinish.ReturnValue','EffectiveRetreat.CombatAvoidanceActive'),('AlreadyOutside.then','EffectiveRetreat.execute'),
                ('EffectiveRetreat.then',ids['Branch_58']+'.execute'),
                ('EffectiveRetreat.Output_Get',ids['Branch_58']+'.Condition'),
                ('EffectiveRetreat.Output_Get',ids['Not_PreBool_61']+'.A'),
                ('EffectiveRetreat.Output_Get',ids['SetValueAsBool_31']+'.BoolValue')]:g.wire(a,b)
    # An explicit Wait cannot strand Elsa in the melee lane before she escapes.
    g.call('WaitWhenSafe','KismetMathLibrary','BooleanAND')
    g.wire(ids['EqualEqual_ByteByte_27']+'.ReturnValue','WaitWhenSafe.A');g.wire(ids['Not_PreBool_61']+'.ReturnValue','WaitWhenSafe.B')
    g.wire('WaitWhenSafe.ReturnValue',ids['BooleanOR_63']+'.A');g.build()
    unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset(E));unreal.EditorAssetLibrary.save_asset(E,False)

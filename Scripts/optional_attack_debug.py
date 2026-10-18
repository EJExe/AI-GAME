"""Keep optional hitbox visualization without stacking trace debug during normal play."""
import unreal
exec(open(r'D:/GAMES/ChumBell/ChumBell/Scripts/rebuild_corridor_sewer.py',encoding='utf-8').read())

def install():
    P=PLAYER
    assert B.add_member_variable(P,'ShowAttackHitbox','bool','false',instance_editable=True)
    assert B.create_function_graph(P,'DrawOptionalAttackHitbox')
    for name,kind in [('Start','FVector'),('End','FVector'),('Radius','float')]:assert B.add_function_parameter(P,'DrawOptionalAttackHitbox',name,kind,False)
    g=Graph(P,'DrawOptionalAttackHitbox');g.node('entry','function_entry',existing='true')
    g.node('enabled','variable_get',variable='ShowAttackHitbox');g.node('branch','branch')
    g.call('sum','KismetMathLibrary','Add_VectorVector');g.call('center','KismetMathLibrary','Multiply_VectorFloat');g.val('center','B',.5)
    g.call('distance','KismetMathLibrary','Vector_Distance');g.call('half','KismetMathLibrary','Multiply_DoubleDouble');g.val('half','B',.5)
    g.call('height','KismetMathLibrary','Add_DoubleDouble');g.call('delta','KismetMathLibrary','Subtract_VectorVector');g.call('rot','KismetMathLibrary','MakeRotFromZ')
    g.call('draw','KismetSystemLibrary','DrawDebugCapsule');g.val('draw','Duration',.15);g.val('draw','Thickness',1.)
    g.val('draw','LineColor','(R=0.2,G=1.0,B=0.2,A=1.0)')
    for a,b in [('entry.then','branch.execute'),('enabled.ShowAttackHitbox','branch.Condition'),('branch.then','draw.execute'),('entry.Start','sum.A'),('entry.End','sum.B'),('sum.ReturnValue','center.A'),('center.ReturnValue','draw.Center'),('entry.Start','distance.V1'),('entry.End','distance.V2'),('distance.ReturnValue','half.A'),('half.ReturnValue','height.A'),('entry.Radius','height.B'),('height.ReturnValue','draw.HalfHeight'),('entry.Radius','draw.Radius'),('entry.End','delta.A'),('entry.Start','delta.B'),('delta.ReturnValue','rot.Z'),('rot.ReturnValue','draw.Rotation')]:g.wire(a,b)
    g.build();unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset(P))
    ids=refs(P,'PerformAttackTrace');assert B.set_node_pin_value(P,'PerformAttackTrace',ids['SphereTraceSingle_18'],'DrawDebugType','None')
    g=Graph(P,'PerformAttackTrace');g.call('OptionalHitbox',P,'DrawOptionalAttackHitbox')
    for a,b in [(ids['SphereTraceSingle_18']+'.then','OptionalHitbox.execute'),('OptionalHitbox.then',ids['GetAllActorsOfClass_19']+'.execute'),(ids['K2_GetActorLocation_7']+'.ReturnValue','OptionalHitbox.Start'),(ids['Add_VectorVector_13']+'.ReturnValue','OptionalHitbox.End'),(ids['Multiply_DoubleDouble_16']+'.ReturnValue','OptionalHitbox.Radius')]:g.wire(a,b)
    g.build();unreal.BlueprintEditorLibrary.compile_blueprint(unreal.load_asset(P));unreal.EditorAssetLibrary.save_asset(P,False)

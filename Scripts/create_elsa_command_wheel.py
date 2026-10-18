"""One-time native UMG/material authoring; no runtime Python dependency."""
import unreal

at=unreal.AssetToolsHelpers.get_asset_tools()
edit=unreal.MaterialEditingLibrary
base='/Game/UI/Elsa'
mat=unreal.load_asset(base+'/M_ElsaRadialSector') if unreal.EditorAssetLibrary.does_asset_exist(base+'/M_ElsaRadialSector') else at.create_asset('M_ElsaRadialSector',base,unreal.Material,unreal.MaterialFactoryNew())
edit.delete_all_material_expressions(mat)
mat.set_editor_property('material_domain',unreal.MaterialDomain.MD_UI)
mat.set_editor_property('blend_mode',unreal.BlendMode.BLEND_TRANSLUCENT)
uv=edit.create_material_expression(mat,unreal.MaterialExpressionTextureCoordinate,-600,0)
center=edit.create_material_expression(mat,unreal.MaterialExpressionScalarParameter,-600,160)
center.set_editor_property('parameter_name','Center');center.set_editor_property('default_value',90.0)
selected=edit.create_material_expression(mat,unreal.MaterialExpressionScalarParameter,-600,300)
selected.set_editor_property('parameter_name','Selected');selected.set_editor_property('default_value',0.0)
custom=edit.create_material_expression(mat,unreal.MaterialExpressionCustom,-250,0)
custom.set_editor_property('output_type',unreal.CustomMaterialOutputType.CMOT_FLOAT4)
custom.set_editor_property('code','''
float2 p=(UV-0.5)*2.0;
float r=length(p);
float angle=atan2(-p.y,p.x)*57.2957795;
float delta=abs(fmod(angle-Center+540.0,360.0)-180.0);
float opacity=smoothstep(0.30,0.32,r)*(1.0-smoothstep(0.96,0.98,r))*(1.0-smoothstep(56.5,58.0,delta));
float3 color=lerp(float3(0.045,0.07,0.10),float3(0.08,0.48,0.63),Selected);
float edge=step(0.94,r)+step(delta,0.8);
color=lerp(color,float3(0.23,0.65,0.75),saturate(edge)*0.55);
return float4(color,opacity*0.96);
''')
inputs=[]
for name in ['UV','Center','Selected']:
    item=unreal.CustomInput();item.set_editor_property('input_name',name);inputs.append(item)
custom.set_editor_property('inputs',inputs)
for source,name in [(uv,'UV'),(center,'Center'),(selected,'Selected')]:assert edit.connect_material_expressions(source,'',custom,name)
mask=edit.create_material_expression(mat,unreal.MaterialExpressionComponentMask,0,150)
for name,value in [('r',False),('g',False),('b',False),('a',True)]:mask.set_editor_property(name,value)
assert edit.connect_material_expressions(custom,'',mask,'')
assert edit.connect_material_property(custom,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR)
assert edit.connect_material_property(mask,'',unreal.MaterialProperty.MP_OPACITY)
edit.recompile_material(mat);unreal.EditorAssetLibrary.save_loaded_asset(mat)
for name,angle in [('Follow',90),('Wait',210),('Ability',330)]:
    mi=at.create_asset('MI_ElsaWheel_'+name,base,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
    edit.set_material_instance_parent(mi,mat);edit.set_material_instance_scalar_parameter_value(mi,'Center',angle)
    unreal.EditorAssetLibrary.save_loaded_asset(mi)

factory=unreal.WidgetBlueprintFactory()
bp=at.create_asset('WBP_ElsaCommandWheel',base,unreal.WidgetBlueprint,factory)
path=bp.get_path_name();W=unreal.WidgetService
def add(kind,name,parent=''):
    result=W.add_component(path,kind,name,parent,True)
    assert result.success,(kind,name)
def prop(name,key,value):assert W.set_property(path,name,key,str(value)),(name,key,value)
def rect(name,x,y,width,height):
    for key,value in [('Position X',x),('Position Y',y),('Size X',width),('Size Y',height)]:prop(name,key,value)
def text(name,caption,x,y,width,height,size=20):
    add('TextBlock',name,'Wheel');rect(name,x,y,width,height);prop(name,'Text',caption)
    prop(name,'Justification','Center');prop(name,'Visibility','HitTestInvisible')
    font=unreal.WidgetFontInfo();font.font_family='/Engine/EngineFonts/Roboto.Roboto';font.size=size;font.outline_size=1
    assert W.set_font(path,name,font)

add('CanvasPanel','Root')
add('Button','ClickCapture','Root')
for key,value in [('Anchor Min X',0),('Anchor Min Y',0),('Anchor Max X',1),('Anchor Max Y',1)]:prop('ClickCapture',key,value)
rect('ClickCapture',0,0,0,0);prop('ClickCapture','IsFocusable','False')
prop('ClickCapture','BackgroundColor','(R=0.01,G=0.015,B=0.025,A=0.55)')
add('CanvasPanel','Wheel','Root')
for key,value in [('Anchor Min X',.5),('Anchor Min Y',.5),('Anchor Max X',.5),('Anchor Max Y',.5),('Alignment X',.5),('Alignment Y',.5)]:prop('Wheel',key,value)
rect('Wheel',0,0,400,400);prop('Wheel','Visibility','SelfHitTestInvisible')
for name in ['Follow','Wait','Ability']:
    add('Image','Sector'+name,'Wheel');rect('Sector'+name,0,0,400,400)
    prop('Sector'+name,'Brush.ResourceObject',base+'/MI_ElsaWheel_'+name+'.MI_ElsaWheel_'+name)
    prop('Sector'+name,'Visibility','HitTestInvisible')
text('FollowText','Следуй',120,66,160,40)
text('WaitText','Жди',35,265,120,40)
text('AbilityText','Камень',245,265,120,40)
text('SelectionText','ЭЛЬЗА',130,174,140,55,17)
text('HelpText','Удерживай E · выбери мышью\nОтпусти E или нажми ЛКМ\nВ центре — отмена',-100,420,600,90,14)

S=unreal.BlueprintService
S.add_member_variable(path,'ElsaOwner','AActor')
S.create_function_graph(path,'InitializeWheel');S.add_function_parameter(path,'InitializeWheel','OwnerActor','AActor')
S.create_function_graph(path,'SetSelection');S.add_function_parameter(path,'SetSelection','Selected','int')
S.create_function_graph(path,'ConfirmClicked')
assert W.bind_event(path,'ClickCapture','OnPressed','ConfirmClicked')
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
unreal.EditorAssetLibrary.save_loaded_asset(bp)
print('Created circular UMG wheel',path)

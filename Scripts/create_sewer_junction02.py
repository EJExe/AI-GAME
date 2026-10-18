"""New, isolated greybox from the second supplied sewer plan. Editor authoring only.
Image coordinates are transcribed below; north is +Y, 1 image pixel = 10cm.
Never rebuilds either existing level or changes shared gameplay Blueprints.
"""
import unreal
import math

DEST='/Game/Maps/L_Sewer_Junction02'
BASE='/Game/Greybox/SewerJunction02/Meshes/V2/'
SOURCE='/Game/Maps/L_Sewer_Greybox'
def xy(p):return ((p[0]-740)*10,(1050-p[1])*10)
def vec(p,z=0):return unreal.Vector(*xy(p),z)

# Centre lines follow the reference's actual connections, not a rectangular maze.
WET=[
 [(100,1005),(100,900),(125,860),(220,860),(265,815),(265,635),(300,585),(360,575),(430,575),(480,550),(620,550),(740,535)],
 [(740,535),(940,550),(1000,525),(1140,525),(1190,490),(1205,420),(1205,300),(1240,270),(1240,145),(1300,145),(1350,160),(1350,325),(1320,355),(1280,355)],
 [(740,535),(700,440),(630,350),(630,80)],
 [(630,330),(535,330),(450,345),(375,345),(340,290),(280,290),(270,235),(270,125)],
 [(740,535),(740,750),(740,800),(780,840),(900,840),(970,850),(985,895),(985,940)],
 [(350,575),(365,520),(365,460),(420,460),(480,465),(515,510),(630,510)],
 [(740,535),(830,445),(845,390),(845,315),(885,290),(885,145),(875,110)],
 [(255,670),(165,670)],
 [(270,200),(180,215),(115,215)],
 [(430,575),(430,685),(465,705)],
 [(940,550),(940,650),(915,695)],
 [(1140,525),(1140,675),(1060,675)],
 [(1270,545),(1360,620),(1360,680),(1330,710)],
 ]
DRY=[
 [(265,790),(380,790),(410,850),(560,850),(590,820),(590,600)],
 [(590,820),(590,920)],
 [(365,460),(300,450),(170,450),(170,355),(120,350),(85,355)],
 [(170,450),(170,515),(80,525)],
 [(280,210),(380,210),(410,270),(480,270),(495,320)],
 [(885,290),(980,290),(980,250),(1030,215),(1060,215),(1060,300),(1195,305)],
 [(885,95),(980,105),(980,145),(1010,145),(1010,195)],
 [(970,315),(970,380),(1015,395),(1015,465),(1110,465),(1140,450),(1195,450)],
 [(1135,600),(1200,600),(1260,545)],
 [(980,850),(1170,850),(1210,805),(1325,805),(1355,760),(1355,710)],
 [(800,860),(800,955),(900,955),(900,885)],
 ]
ROOMS=[(100,990,75,60),(270,120,46,42),(150,205,75,40),
 (85,355,42,34),(75,525,40,40),(165,655,35,35),
 (465,695,34,35),(590,920,45,40),(875,115,48,60),(965,105,48,30),
 (630,90,78,70),(715,325,45,45),(910,695,45,35),(1055,675,38,32),
 (810,950,48,38),(980,930,40,36),(1350,690,55,60),(1350,125,62,100)]
BRIDGES=[(100,920,0),(200,860,90),(265,780,0),(430,575,90),(365,440,0),
 (680,535,0),(800,535,0),(740,475,90),(740,595,90),
 (630,205,0),(650,350,-35),(710,425,-20),(740,760,0),
 (905,840,90),(1080,525,90),(1235,555,-45),(1280,355,90)]

def run(resume=False):
    assert not unreal.EditorLevelLibrary.get_game_world()
    lev=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if not resume:
        assert not unreal.EditorAssetLibrary.does_asset_exist(DEST),'Refuse to overwrite existing level'
        assert lev.new_level_from_template(DEST,SOURCE)
    world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    assert world.get_path_name().startswith(DEST+'.')
    act=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    cam='/Game/Greybox/Sewer/BP_SewerCameraOcclusion.BP_SewerCameraOcclusion_C'
    # Delete only the newly created template copy's actors.
    for a in list(act.get_all_level_actors()):
        if isinstance(a,(unreal.NavMeshBoundsVolume,unreal.RecastNavMesh,unreal.WorldSettings,unreal.LevelScriptActor)) or a.get_class().get_path_name()==cam:continue
        act.destroy_actor(a)
    lib=unreal.GeometryScript_PolygonList
    def poly(pts):
        if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(pts,pts[1:]+pts[:1]))<0:pts=list(reversed(pts))
        return unreal.GeometryScript_SimplePolygon.conv_array_of_vector2d_to_geometry_script_simple_polygon([unreal.Vector2D(*p) for p in pts])
    def one(pts):return lib.create_polygon_list_from_single_polygon(poly(pts),[])
    def circle(c,r,n=24):return one([(c[0]+r*math.cos(i*2*math.pi/n),c[1]+r*math.sin(i*2*math.pi/n)) for i in range(n)])
    def union(parts):
        p=unreal.GeometryScriptGeneralPolygonList()
        for q in parts:p=lib.append_polygon_list(p,q)
        return lib.polygons_union(p)
    def smooth(points,cut=200):
        pts=[xy(p) for p in points];out=[pts[0]]
        for i,p in enumerate(pts[1:-1],1):
            a,b=pts[i-1],pts[i+1];la=math.dist(a,p);lb=math.dist(b,p);d=min(cut,la*.3,lb*.3)
            enter=tuple(p[j]+(a[j]-p[j])*d/la for j in [0,1]);leave=tuple(p[j]+(b[j]-p[j])*d/lb for j in [0,1])
            for k in range(5):
                t=k/4;u=1-t;out.append(tuple(u*u*enter[j]+2*u*t*p[j]+t*t*leave[j] for j in [0,1]))
        return out+[pts[-1]]
    def tube(points,r):
        pieces=[]
        for a,b in zip(points,points[1:]):
            dx,dy=b[0]-a[0],b[1]-a[1];l=math.hypot(dx,dy)
            if l<.01:continue
            nx,ny=-dy/l*r,dx/l*r
            pieces.append(one([(a[0]+nx,a[1]+ny),(a[0]-nx,a[1]-ny),(b[0]-nx,b[1]-ny),(b[0]+nx,b[1]+ny)]))
        pieces.extend(circle(p,r,12) for p in points)
        return union(pieces)
    wet=[smooth(p) for p in WET];drylines=[smooth(p,120) for p in DRY]
    footprint=union([tube(p,540) for p in wet]+[tube(p,280) for p in drylines]+
        [one([xy((x-rx,y-ry)),xy((x+rx,y-ry)),xy((x+rx,y+ry)),xy((x-rx,y+ry))]) for x,y,rx,ry in ROOMS]+[circle(xy((740,535)),1160,64)])
    # Continuous channels, with solid walkable decks at every marked crossing.
    channels=union([lib.polygons_difference(union([tube(p,170) for p in wet]),circle(xy((740,535)),800,64)),lib.polygons_difference(circle(xy((740,535)),785,64),circle(xy((740,535)),390,48))])
    decks=[]
    for x,y,angle in BRIDGES:
        cx,cy=xy((x,y));t=math.radians(angle);dx,dy=math.cos(t),math.sin(t);nx,ny=-dy,dx
        decks.append(one([(cx+dx*a+nx*b,cy+dy*a+ny*b) for a,b in [(-560,-135),(560,-135),(560,135),(-560,135)]]))
    channels=lib.polygons_difference(lib.polygons_intersection(channels,footprint),union(decks))
    floor=lib.polygons_difference(footprint,channels)
    mats={k:unreal.load_asset('/Game/Greybox/Sewer/Materials/M_Greybox_'+k) for k in ['Floor','Water','Wall','Trim','Prop']}
    def mesh_asset(polys,name):
        dm=unreal.DynamicMesh()
        dm,error=unreal.GeometryScript_Primitives.append_polygon_list_triangulation(dm,unreal.GeometryScriptPrimitiveOptions(),unreal.Transform(),polys,unreal.GeometryScriptPolygonsTriangulationOptions());assert not error,name
        opts=unreal.GeometryScriptCreateNewStaticMeshAssetOptions();opts.set_editor_property('collision_mode',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        asset,outcome=unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm,BASE+name,opts);assert asset,outcome
        return asset
    def spawn(cls,label,p,rot=None,folder='Structure'):
        a=act.spawn_actor_from_class(cls,p,rot or unreal.Rotator());a.set_actor_label(label);a.set_folder_path('Junction02/'+folder);return a
    cube=unreal.load_asset('/Engine/BasicShapes/Cube')
    def box(label,p,size,mat='Wall',yaw=0,keep=False):
        a=spawn(unreal.StaticMeshActor,label,p,unreal.Rotator(yaw=yaw));a.static_mesh_component.set_static_mesh(cube);a.static_mesh_component.set_material(0,mats[mat]);a.set_actor_scale3d(unreal.Vector(*(s/100 for s in size)))
        if keep:a.tags=['CameraKeepVisible']
        return a
    for polygons,name,z,mat,tags in [(floor,'Floor_Junction02',0,'Floor',['CameraKeepVisible','SewerWalkable']),(channels,'Water_Junction02',-85,'Water',['CameraKeepVisible','AttackHazard'])]:
        asset=mesh_asset(polygons,'SM_'+name);asset.set_material(0,mats[mat]);unreal.EditorAssetLibrary.save_loaded_asset(asset)
        a=spawn(unreal.StaticMeshActor,name,unreal.Vector(0,0,z));a.static_mesh_component.set_static_mesh(asset);a.tags=tags
    def loop(polys,index,hole=-1):
        n,valid=lib.get_polygon_vertex_count(polys,index,hole);assert valid
        return [(lib.get_polygon_vertex(polys,j,index,hole)[0].x,lib.get_polygon_vertex(polys,j,index,hole)[0].y) for j in range(n)]
    def boundary(polys,prefix,height,width):
        count=0
        for i in range(lib.get_polygon_count(polys)):
            holes,valid=lib.get_polygon_hole_count(polys,i)
            for h in [-1]+list(range(holes)):
                pts=loop(polys,i,h)
                for a,b in zip(pts,pts[1:]+pts[:1]):
                    dx,dy=b[0]-a[0],b[1]-a[1];l=math.hypot(dx,dy)
                    if l<2:continue
                    box(prefix+'_%04d'%count,unreal.Vector((a[0]+b[0])/2,(a[1]+b[1])/2,height/2),(l+2,width,height),'Trim' if height<100 else 'Wall',math.degrees(math.atan2(dy,dx)),height<100);count+=1
        return count
    walls=boundary(footprint,'Wall',380,32);banks=boundary(channels,'Bank',45,8)
    # Deck markings are neutral primitives, not textured props or signs.
    for i,(x,y,angle) in enumerate(BRIDGES):box('Bridge_%02d'%i,vec((x,y),2),(1040,245,8),'Trim',angle,True)
    for j,(x,y,angle) in enumerate([(265,700,0),(265,820,0),(500,550,90),(630,160,0),(740,700,0),(900,840,90),(1205,380,0),(1350,240,0)]):
        cx,cy=xy((x,y));t0=math.radians(angle)
        for i in range(13):
            t=math.pi*i/12;d=520*math.cos(t)
            a=box('Arch_%d_%d'%(j,i),unreal.Vector(cx+d*math.cos(t0),cy+d*math.sin(t0),260+520*math.sin(t)),(130,90,85),'Trim')
            a.set_actor_rotation(unreal.Rotator(pitch=90+math.degrees(t),yaw=angle),False);a.tags=['CameraArch']
            c=a.static_mesh_component;c.set_collision_enabled(unreal.CollisionEnabled.QUERY_ONLY);c.set_collision_response_to_all_channels(unreal.CollisionResponseType.ECR_IGNORE)
            for ch in [unreal.CollisionChannel.ECC_CAMERA,unreal.CollisionChannel.ECC_VISIBILITY]:c.set_collision_response_to_channel(ch,unreal.CollisionResponseType.ECR_BLOCK)
        for d in [-520,520]:
            a=box('ArchPier_%d_%d'%(j,d),unreal.Vector(cx+d*math.cos(t0),cy+d*math.sin(t0),130),(75,75,260),'Trim');a.tags=['CameraArch']
    spawn(unreal.PlayerStart,'PlayerStart_Junction02',vec((140,990),110),unreal.Rotator(yaw=90),'Gameplay')
    spawn(unreal.load_class(None,'/Game/Blueprints/Companion/BP_Elsa.BP_Elsa_C'),'Elsa_Junction02',vec((140,965),100),folder='Gameplay')
    for i,p in enumerate([(300,675),(450,605),(810,400),(1170,390),(1310,185)]):
        spawn(unreal.load_class(None,'/Game/Blueprints/Enemies/BP_Enemy.BP_Enemy_C'),'Enemy_Junction02_%d'%i,vec(p,95),unreal.Rotator(yaw=-90),'Gameplay')
    # Two service-loop gates reuse existing Elsa interaction, no shared BP edits.
    for i,(g,s,yaw) in enumerate([((410,825),(380,790),0),((1015,420),(1015,450),90)]):
        gate=spawn(unreal.load_class(None,'/Game/Greybox/Sewer/BP_SewerGate.BP_SewerGate_C'),'ElsaGate_J02_%d'%i,vec(g),unreal.Rotator(yaw=yaw),'ElsaPassages');gate.tags=['CameraKeepVisible','ElsaOnlyGate']
        switch=spawn(unreal.load_class(None,'/Game/Greybox/Sewer/BP_ElsaSewerSwitch.BP_ElsaSewerSwitch_C'),'ElsaLatch_J02_%d'%i,vec(s),folder='ElsaPassages');switch.set_editor_property('GateActor',gate);switch.tags=['CameraKeepVisible']
        for c in switch.get_components_by_class(unreal.WidgetComponent):c.set_visibility(False,True)
    for i,p in enumerate([(300,720),(500,600),(1160,560)]):
        spawn(unreal.load_class(None,'/Game/Blueprints/Stealth/BP_StealthCoverZone.BP_StealthCoverZone_C'),'Cover_J02_%d'%i,vec(p,45),folder='Gameplay')
    sun=spawn(unreal.DirectionalLight,'GreyboxLight',unreal.Vector(0,0,1500),unreal.Rotator(pitch=-65,yaw=-25),'Lighting');sun.light_component.set_editor_property('intensity',3.);sun.light_component.set_editor_property('forward_shading_priority',1)
    fill=spawn(unreal.DirectionalLight,'GreyboxFill',unreal.Vector(0,0,1500),unreal.Rotator(pitch=-45,yaw=150),'Lighting');fill.light_component.set_editor_property('intensity',.65);fill.light_component.set_editor_property('cast_shadows',False)
    sky=spawn(unreal.SkyLight,'GreyboxAmbient',unreal.Vector(0,0,1000),folder='Lighting');sky.light_component.set_editor_property('intensity',.7)
    nav=unreal.NavigationSystemV1.get_navigation_system(world)
    for a in act.get_all_level_actors():
        if isinstance(a,unreal.NavMeshBoundsVolume):
            a.set_actor_location(unreal.Vector(0,5100,250),False,False);a.set_actor_scale3d(unreal.Vector(78,60,7))
            if nav:nav.on_navigation_bounds_updated(a)
    unreal.SystemLibrary.execute_console_command(world,'RebuildNavigation')
    assert lev.save_current_level()
    lev.set_level_viewport_camera_info(unreal.Vector(0,5100,15500),unreal.Rotator(pitch=-90,yaw=90),'None')
    print('NEW LEVEL',DEST,'walls',walls,'banks',banks,'floor polygons',lib.get_polygon_count(floor))

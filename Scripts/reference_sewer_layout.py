"""User's map transcribed to a 200cm greybox grid, north = +Y."""
import unreal
import math
exec(open(r'D:/GAMES/ChumBell/ChumBell/Scripts/rebuild_corridor_sewer.py',encoding='utf-8').read())

def xy(px,py):return ((px-740)*10,(1050-py)*10)
def pos(px,py,z=95):return (*xy(px,py),z)

def layout():
    cells=set();channels=set();secret=set();bridges=[];arches=[]
    def room(px,py,rx,ry):
        x,y=xy(px,py)
        for gx in range(math.floor((x-rx)/200),math.ceil((x+rx)/200)):
            for gy in range(math.floor((y-ry)/200),math.ceil((y+ry)/200)):cells.add((gx,gy))
    def route(points,width=1200,wet=True,hidden=False):
        for a,b in zip(points,points[1:]):
            ax,ay=xy(*a);bx,by=xy(*b);dx,dy=bx-ax,by-ay;l=dx*dx+dy*dy
            for gx in range(math.floor((min(ax,bx)-width/2)/200),math.ceil((max(ax,bx)+width/2)/200)):
                for gy in range(math.floor((min(ay,by)-width/2)/200),math.ceil((max(ay,by)+width/2)/200)):
                    x,y=gx*200+100,gy*200+100;t=max(0,min(1,((x-ax)*dx+(y-ay)*dy)/l))
                    dist=math.hypot(x-ax-dx*t,y-ay-dy*t)
                    if dist<=width/2:
                        cells.add((gx,gy))
                        if hidden:secret.add((gx,gy))
                        if wet and dist<175:channels.add((gx,gy))
    # Main route enters SW, climbs the west spine and reaches the central hub.
    route([(120,960),(100,850),(250,850),(250,590),(350,570),(630,570),(740,550)])
    room(120,950,800,700)
    # Circular junction/river and two routes to the northeast exit.
    hx,hy=xy(740,550)
    for gx in range(-6,6):
        for gy in range(math.floor((hy-1100)/200),math.ceil((hy+1100)/200)):
            if math.hypot(gx*200+100-hx,gy*200+100-hy)<1100:cells.add((gx,gy))
    route([(740,550),(830,480),(850,340),(890,290),(950,290),(1010,220),(1060,220),(1060,300),(1220,300),(1220,170),(1350,170),(1350,90)])
    route([(740,550),(1000,550),(1160,520),(1230,450),(1230,300)])
    room(1350,100,650,650)
    # Northern drainage, old storage, side branches and deliberately blocked ends.
    route([(740,550),(700,420),(630,330),(630,100)])
    route([(630,330),(420,360),(280,300),(280,160),(200,160)],1000)
    room(185,160,950,700)
    route([(250,590),(350,500),(350,450),(170,450),(170,350),(100,350)],1000)
    route([(170,450),(100,450),(100,500)],900)
    route([(350,450),(490,450),(550,510),(650,510)],1000)
    route([(890,290),(890,170),(940,120)],1100)
    room(940,110,850,650)
    route([(740,550),(740,740),(800,830),(990,830),(990,930)],1200)
    room(910,940,1100,650)
    route([(990,830),(1170,830)],1000)
    route([(740,550),(600,650),(600,870)],900)
    route([(1000,550),(950,650)],900)
    # Four dashed-purple passages from the supplied map. Narrow and dry.
    route([(320,780),(400,780),(430,850),(550,850),(600,780)],400,False,True)
    route([(320,240),(390,240),(400,260),(500,260),(500,330)],400,False,True)
    route([(950,330),(950,390),(1020,410),(1020,480),(1110,480),(1160,520)],400,False,True)
    route([(1170,830),(1210,780),(1330,780),(1340,690),(1340,640),(1230,560),(1230,450)],400,False,True)
    # Dry bridge crossings break long channels, not arbitrary repeated holes.
    for px,py in [(250,720),(420,570),(630,330),(700,420),(740,550),(990,550),(1230,400),(890,220),(740,730),(990,830),(280,200),(350,450)]:
        bridges.append(xy(px,py))
    def water(gx,gy):
        # Four bridges cross a circular channel around the hub's central island.
        x,y=gx*200+100,gy*200+100
        radius=math.hypot(x-hx,y-hy)
        if radius<900:return 450<radius<700 and min(abs(x-hx),abs(y-hy))>170
        if (gx,gy) not in channels or (gx,gy) in secret:return False
        return not any(math.hypot(x-bx,y-by)<420 for bx,by in bridges)
    for px,py,angle in [(250,650,0),(250,780,0),(500,570,90),(630,200,0),(850,390,0),(1110,300,90),(1230,240,0),(740,680,0)]:
        arches.append((*xy(px,py),angle))
    dry=[(gx*200+100,gy*200+100) for gx,gy in cells if not water(gx,gy)]
    def safe(px,py,z=95):
        x,y=xy(px,py);sx,sy=min(dry,key=lambda p:(p[0]-x)**2+(p[1]-y)**2)
        return sx,sy,z
    return dict(cells=cells,water=water,arches=arches,start=safe(150,990,110),elsa=safe(140,950,100),
        enemies=[safe(350,535),safe(885,400),safe(1265,430),safe(970,120)],
        props=[xy(200,900),xy(400,460),xy(900,970),xy(1000,150)],
        cover=[pos(250,790,45),pos(480,570,45),pos(1160,540,45)],
        gates=[(pos(360,780,0),pos(330,780,0)),(pos(360,240,0),pos(330,240,0)),
               (pos(1020,440,0),pos(1020,470,0)),(pos(1270,780,0),pos(1240,780,0))],
        navcenter=(0,5100,250),navscale=(78,58,7),overview=(-10500,5100,14500))

def run_reference():
    rebuild(layout())
    act=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    # Gates 2 and 3 lie across north/south passages.
    for a in act.get_all_level_actors():
        if a.get_actor_label().startswith('ElsaGate_'):a.set_actor_scale3d(unreal.Vector(1,1.5,1))
        if a.get_actor_label()=='ElsaGate_2':a.set_actor_rotation(unreal.Rotator(yaw=90),False)
    cube=unreal.load_asset('/Engine/BasicShapes/Cube');mat=unreal.load_asset('/Game/Greybox/Sewer/Materials/M_Greybox_Trim')
    for j,(px,py) in enumerate([(100,505),(600,870),(950,650),(700,210)]):
        for i in range(5):
            a=act.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(*pos(px+(i-2)*15,py+(i%2)*8,60+(i%3)*30)))
            a.set_actor_label('Blocked_Rubble_%d_%d'%(j,i));a.set_folder_path('Sewer/BlockedEnds')
            a.static_mesh_component.set_static_mesh(cube);a.static_mesh_component.set_material(0,mat)
            a.set_actor_scale3d(unreal.Vector(2.3,2.4,1.7));a.tags=['CameraKeepVisible']
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()

"""Replace box-chain contours with continuous, mitred, smoothly shaded strips.
Only the newly authored Junction02 map is in scope. No gameplay BP changes.
"""
import unreal
import math
import textwrap

ROOT='/Game/Greybox/SewerJunction02/ContinuousV2/'

def run():
    assert not unreal.EditorLevelLibrary.get_game_world()
    world=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    assert world.get_path_name().startswith('/Game/Maps/L_Sewer_Junction02.')
    act=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    actors=list(act.get_all_level_actors())
    for a in list(actors):
        if isinstance(a,unreal.StaticMeshActor) and a.static_mesh_component.static_mesh and a.static_mesh_component.static_mesh.get_path_name().startswith(ROOT):
            act.destroy_actor(a);actors.remove(a)
    def extract(prefix):
        old=[a for a in actors if a.get_actor_label().startswith(prefix)]
        edges={}
        def key(p):return tuple(round(v,2) for v in p)
        for a in old:
            c=a.get_actor_location();half=(a.get_actor_scale3d().x*100-2)/2;t=math.radians(a.get_actor_rotation().yaw)
            p=(c.x-half*math.cos(t),c.y-half*math.sin(t));q=(c.x+half*math.cos(t),c.y+half*math.sin(t))
            assert key(p) not in edges,'Nonmanifold contour'
            edges[key(p)]=(p,q)
        loops=[]
        while edges:
            k=next(iter(edges));start=k;pts=[]
            while True:
                p,q=edges.pop(k);pts.append(p);k=key(q)
                if math.dist(k,start)<3:break
                if k not in edges:
                    nearest=min(edges,key=lambda v:math.dist(k,v))
                    if math.dist(k,nearest)<3:k=nearest
                assert k in edges,('Open contour',k)
            if len(pts)>2:loops.append(pts)
        return old,loops
    oldwalls=[a for a in actors if a.get_actor_label().startswith(('Wall_','ContinuousWall_'))]
    oldbanks=[a for a in actors if a.get_actor_label().startswith(('Bank_','ContinuousBank_'))]
    # Recover the exact original mathematical contours, not tessellated cube ends.
    source=open(r'D:/GAMES/ChumBell/ChumBell/Scripts/create_sewer_junction02.py',encoding='utf-8').read()
    namespace={};exec(source,namespace)
    geometry='    lib=unreal.GeometryScript_PolygonList'+source.split('    lib=unreal.GeometryScript_PolygonList',1)[1].split('    mats=',1)[0]
    exec(textwrap.dedent(geometry),namespace)
    lib=unreal.GeometryScript_PolygonList
    def loops_of(polys):
        result=[]
        for i in range(lib.get_polygon_count(polys)):
            holes,valid=lib.get_polygon_hole_count(polys,i)
            for h in [-1]+list(range(holes)):
                n,valid=lib.get_polygon_vertex_count(polys,i,h)
                result.append([(lib.get_polygon_vertex(polys,j,i,h)[0].x,lib.get_polygon_vertex(polys,j,i,h)[0].y) for j in range(n)])
        return result
    wallloops=loops_of(namespace['footprint']);bankloops=loops_of(namespace['channels'])
    def simplify(pts):
        def dist(p,a,b):
            dx,dy=b[0]-a[0],b[1]-a[1];l=dx*dx+dy*dy
            t=0 if l<.001 else max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/l))
            return math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dy)
        def rdp(p):
            if len(p)<3:return p
            d,k=max((dist(v,p[0],p[-1]),i) for i,v in enumerate(p[1:-1],1))
            if d<20:return [p[0],p[-1]]
            return rdp(p[:k+1])[:-1]+rdp(p[k:])
        far=max(range(len(pts)),key=lambda i:math.dist(pts[0],pts[i]))
        return rdp(pts[:far+1])[:-1]+rdp(pts[far:]+pts[:1])[:-1]
    def curve(pts,cut):
        pts=simplify(pts)
        out=[]
        for i,p in enumerate(pts):
            a,b=pts[i-1],pts[(i+1)%len(pts)];la=math.dist(a,p);lb=math.dist(b,p)
            d=min(cut,la*.33,lb*.33)
            enter=tuple(p[j]+(a[j]-p[j])*d/la for j in [0,1]);leave=tuple(p[j]+(b[j]-p[j])*d/lb for j in [0,1])
            for k in range(7):
                t=k/6;u=1-t;out.append(tuple(u*u*enter[j]+2*u*t*p[j]+t*t*leave[j] for j in [0,1]))
        # Resampling also keeps collision tessellation consistent on long straights.
        fine=[]
        for a,b in zip(out,out[1:]+out[:1]):
            n=max(1,math.ceil(math.dist(a,b)/40))
            for k in range(n):
                p=tuple(a[j]+(b[j]-a[j])*k/n for j in [0,1])
                if not fine or math.dist(p,fine[-1])>.01:fine.append(p)
        return fine
    def useful(p):return len(simplify(p))>=3 and abs(sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(p,p[1:]+p[:1])))>100
    walls=[curve(p,100) for p in wallloops if useful(p)];banks=[curve(p,60) for p in bankloops if useful(p)]
    matwall=unreal.load_asset('/Game/Greybox/Sewer/Materials/M_Greybox_Wall')
    matbank=unreal.load_asset('/Game/Greybox/Sewer/Materials/M_Greybox_Trim')
    opts=unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    opts.set_editor_property('collision_mode',unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    opts.set_editor_property('enable_recompute_normals',False)
    opts.set_editor_property('enable_nanite',False)
    created=[]
    def asset(dm,name,mat):
        path=ROOT+name
        if unreal.EditorAssetLibrary.does_asset_exist(path):return unreal.load_asset(path)
        result,outcome=unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(dm,path,opts);assert result,outcome
        result.set_material(0,mat);assert unreal.EditorAssetLibrary.save_loaded_asset(result)
        return result
    def spawn(mesh,label,origin,keep):
        origin.z-=5
        a=act.spawn_actor_from_class(unreal.StaticMeshActor,origin);a.set_actor_label(label);a.set_folder_path('Junction02/ContinuousContours');a.static_mesh_component.set_static_mesh(mesh)
        h=45 if keep else 380;a.set_actor_scale3d(unreal.Vector(1,1,(h+5)/h))
        if keep:a.tags=['CameraKeepVisible']
        else:a.tags=['CameraOccluder']
        created.append(a)
    def strip(loops,prefix,height,width,mat):
        count=0;seam_error=0.
        for pts in loops:
            n=len(pts);left=[];right=[];normals=[]
            for i,p in enumerate(pts):
                a,b=pts[i-1],pts[(i+1)%n]
                va=(p[0]-a[0],p[1]-a[1]);vb=(b[0]-p[0],b[1]-p[1]);la=math.hypot(*va);lb=math.hypot(*vb)
                na=(-va[1]/la,va[0]/la);nb=(-vb[1]/lb,vb[0]/lb)
                m=(na[0]+nb[0],na[1]+nb[1]);ml=math.hypot(*m);m=(m[0]/ml,m[1]/ml)
                offset=width/2/max(.25,m[0]*na[0]+m[1]*na[1])
                left.append((p[0]+m[0]*offset,p[1]+m[1]*offset));right.append((p[0]-m[0]*offset,p[1]-m[1]*offset));normals.append(m)
            start=0
            while start<n:
                end=start+1;length=math.dist(pts[start],pts[end%n])
                while end<n and length<800:
                    length+=math.dist(pts[end%n],pts[(end+1)%n]);end+=1
                ids=list(range(start,end+1));cx,cy=pts[start];vertices=[];ns=[];tris=[];uv=[]
                def quad(v,norm):
                    k=len(vertices)
                    vertices.extend(unreal.Vector(p[0]-cx,p[1]-cy,p[2]) for p in v)
                    ns.extend(unreal.Vector(*m) for m in norm);uv.extend([unreal.Vector2D(0,0),unreal.Vector2D(1,0),unreal.Vector2D(1,1),unreal.Vector2D(0,1)])
                    # UE front-face winding is opposite the cross-product of
                    # the authored outward normals (same as Engine Cube).
                    tris.extend([unreal.IntVector(k,k+2,k+1),unreal.IntVector(k,k+3,k+2)])
                for j in range(start,end):
                    i,k=j%n,(j+1)%n;l,r=left[i],right[i];ll,rr=left[k],right[k];ni,nk=normals[i],normals[k]
                    quad([(*l,0),(*l,height),(*ll,height),(*ll,0)],[(ni[0],ni[1],0)]*2+[(nk[0],nk[1],0)]*2)
                    quad([(*r,0),(*rr,0),(*rr,height),(*r,height)],[(-ni[0],-ni[1],0),(-nk[0],-nk[1],0),(-nk[0],-nk[1],0),(-ni[0],-ni[1],0)])
                    quad([(*l,height),(*r,height),(*rr,height),(*ll,height)],[(0,0,1)]*4)
                    quad([(*l,0),(*ll,0),(*rr,0),(*r,0)],[(0,0,-1)]*4)
                for index,sign in [(start,-1),(end,1)]:
                    i=index%n;p=pts[i];a=pts[(i-1)%n];b=pts[(i+1)%n];dx,dy=b[0]-a[0],b[1]-a[1];dl=math.hypot(dx,dy)
                    l,r=left[i],right[i];v=[(*l,0),(*r,0),(*r,height),(*l,height)]
                    if sign>0:v=list(reversed(v))
                    quad(v,[(sign*dx/dl,sign*dy/dl,0)]*4)
                buffers=unreal.GeometryScriptSimpleMeshBuffers(vertices=vertices,normals=ns,triangles=tris,uv0=uv)
                dm=unreal.DynamicMesh();dm,newtris=unreal.GeometryScript_MeshEdits.append_buffers_to_mesh(dm,buffers)
                label=prefix+'_%03d'%count;spawn(asset(dm,'SM_'+label,mat),label,unreal.Vector(cx,cy,0),height<100)
                count+=1;start=end
        return count
    wc=strip(walls,'ContinuousWall',380,32,matwall);bc=strip(banks,'ContinuousBank',45,8,matbank)
    # Trim floor and water to the same smoothed contours, avoiding floor slivers.
    lib=unreal.GeometryScript_PolygonList
    def polygon(pts):return unreal.GeometryScript_SimplePolygon.conv_array_of_vector2d_to_geometry_script_simple_polygon([unreal.Vector2D(*p) for p in pts])
    def region(loops):
        positive=[];negative=[]
        for p in loops:
            area=sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(p,p[1:]+p[:1]))
            (positive if area>0 else negative).append(p if area>0 else list(reversed(p)))
        def union(items):
            result=unreal.GeometryScriptGeneralPolygonList()
            for p in items:result=lib.append_polygon_list(result,lib.create_polygon_list_from_single_polygon(polygon(p),[]))
            return lib.polygons_union(result)
        return lib.polygons_difference(union(positive),union(negative))
    footprint=region(walls);water=region(banks);floor=lib.polygons_difference(footprint,water)
    assert lib.get_polygon_count(floor)==1,'Dry network must stay connected'
    for polys,label,mat in [(floor,'Floor_Junction02','Floor'),(water,'Water_Junction02','Water')]:
        dm=unreal.DynamicMesh();dm,error=unreal.GeometryScript_Primitives.append_polygon_list_triangulation(dm,unreal.GeometryScriptPrimitiveOptions(),unreal.Transform(),polys,unreal.GeometryScriptPolygonsTriangulationOptions());assert not error,label
        new=asset(dm,'SM_Continuous_'+label,unreal.load_asset('/Game/Greybox/Sewer/Materials/M_Greybox_'+mat))
        old=next(a for a in actors if a.get_actor_label()==label);old.static_mesh_component.set_static_mesh(new)
    # Remove old overlapping boxes only after the replacement geometry is complete.
    for a in oldwalls+oldbanks:act.destroy_actor(a)
    unreal.SystemLibrary.execute_console_command(world,'RebuildNavigation')
    assert unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    print('CONTINUOUS CONTOURS',wc,'wall sections',bc,'bank sections; replaced',len(oldwalls)+len(oldbanks),'boxes; floor connected')

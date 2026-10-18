"""Remove only the three water pockets circled by the user near the north fork."""
import unreal

def run_cleanup():
    wrapper=open(r'D:/GAMES/ChumBell/ChumBell/Scripts/fix_junction02_two_pinches.py',encoding='utf-8').read()
    wrapper=wrapper.replace("ns={};exec(source,ns);ns['run']()",'return source')
    ns={};exec(wrapper,ns);source=ns['run_two_pinches']()
    source=source.replace('/Game/Greybox/SewerJunction02/TwoPinches/','/Game/Greybox/SewerJunction02/PocketCleanup/')
    anchor='    floor2=lib.polygons_difference(footprint,water2)'
    patch='''    cleaned=unreal.GeometryScriptGeneralPolygonList()
    removed=[]
    targets=[(-1450,-1340,7300,7375),(-1125,-475,6415,6765),(-730,-337,6000,6260)]
    for index in range(lib.get_polygon_count(water2)):
        def ring(hole=-1):
            n,valid=lib.get_polygon_vertex_count(water2,index,hole);assert valid
            return [(lib.get_polygon_vertex(water2,j,index,hole)[0].x,lib.get_polygon_vertex(water2,j,index,hole)[0].y) for j in range(n)]
        pts=ring();xs=[p[0] for p in pts];ys=[p[1] for p in pts]
        if any(x0<=min(xs)<=max(xs)<=x1 and y0<=min(ys)<=max(ys)<=y1 for x0,x1,y0,y1 in targets):
            removed.append(index);continue
        holes,valid=lib.get_polygon_hole_count(water2,index)
        cleaned=lib.append_polygon_list(cleaned,lib.create_polygon_list_from_single_polygon(simple(pts),[simple(ring(h)) for h in range(holes)]))
    assert len(removed)==3,removed
    water2=lib.polygons_union(cleaned)
    print('Removed marked water polygons',removed)
    floor2=lib.polygons_difference(footprint,water2)'''
    assert anchor in source;source=source.replace(anchor,patch)
    ns={};exec(source,ns);ns['run']()

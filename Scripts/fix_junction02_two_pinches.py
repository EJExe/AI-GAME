"""Two user-identified sites only. Preserve hub clearance and high walls."""
import unreal

def run_two_pinches():
    source=open(r'D:/GAMES/ChumBell/ChumBell/Scripts/fix_junction02_clearance.py',encoding='utf-8').read()
    source=source.replace("ROOT='/Game/Greybox/SewerJunction02/ClearanceHub/'","ROOT='/Game/Greybox/SewerJunction02/TwoPinches/'")
    replacement='''    def capsule(a,b,r):
        dx,dy=b[0]-a[0],b[1]-a[1];length=math.hypot(dx,dy);nx,ny=-dy/length*r,dx/length*r
        rect=one([(a[0]+nx,a[1]+ny),(a[0]-nx,a[1]-ny),(b[0]-nx,b[1]-ny),(b[0]+nx,b[1]+ny)])
        circles=[one([(p[0]+r*math.cos(i*2*math.pi/32),p[1]+r*math.sin(i*2*math.pi/32)) for i in range(32)]) for p in [a,b]]
        return union([rect]+circles)
    # Screenshot 1: long spine between two near-parallel channels.
    patch_a=capsule((-2750,5205),(-980,5205),130)
    # Screenshot 2: narrow Y-junction beside the oblique northern deck.
    patch_b=capsule((-1640,7340),(-840,6720),140)
    water2=lib.polygons_difference(water,union([hub_band,patch_a,patch_b]))'''
    assert '    water2=lib.polygons_difference(water,hub_band)' in source
    source=source.replace('    water2=lib.polygons_difference(water,hub_band)',replacement)
    ns={};exec(source,ns);ns['run']()

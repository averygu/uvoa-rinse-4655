"""Check three parts of the rinse from the native mesh. Standard library only."""
from collections import Counter
from pathlib import Path
import csv, gzip, math, struct

CACHE=Path(__file__).resolve().parents[1]/"03_cache"

def demand(p,message):
    if not p:
        raise ValueError(message)

def verify(sample):
    frame,bake,n,tri,components,detached,neg,pos=map(int,sample)
    demand(frame==696+bake and 1<=bake<=252,"Check bake frame")
    path=CACHE/'Bath'/'bath'/'mesh'/('fluid_mesh_%04d.bobj.gz'%bake)
    # Read no more than the declared data plus a byte, even on a damaged archive.
    demand(0<n<100000 and 0<tri<200000,"Unexpected vertex count")
    expected=12+24*n+12*tri
    with gzip.open(path,'rb') as f:
        buf=f.read(expected+1)
    demand(len(buf)==expected,"Unexpected mesh length")
    for at,expected_count in [(0,n),(4+12*n,n),(8+24*n,tri)]:
        demand(struct.unpack_from('<I',buf,at)[0]==expected_count,"Mesh header mismatch")
    # Long axis of the FLIP domain is 56 mm, centre is z=9.6 mm.
    pts=[(56*x,56*y,56*z+9.6) for x,y,z in struct.iter_unpack('<fff',buf[4:4+12*n])]
    links=list(range(n))
    def root(p):
        while p!=links[p]:
            links[p]=links[links[p]]
            p=links[p]
        return p
    for a,b,c in struct.iter_unpack('<III',buf[12+24*n:]):
        demand(max(a,b,c)<n,"Mesh index outside range")
        ra=root(a)
        for v in (b,c):
            links[root(v)]=ra
    keys=[root(v) for v in range(n)]
    sizes=Counter(keys)
    demand(len(sizes)==components,"Connected components differ")
    body=sizes.most_common(1)[0][0]
    water=[pts[i] for i,k in enumerate(keys) if k==body]
    # Work strictly inside the inscribed circle of the 32-sided inlet.
    radius=1.85*math.cos(math.pi/32)
    inside=sum(31.14<z<35.14 and (x+.86)**2+(y+.18)**2<radius**2 for x,y,z in water)
    left=sum(z< -2.55 and y< -6 for x,y,z in water)
    right=sum(z< -2.55 and y>6 for x,y,z in water)
    demand((left,right)==(neg,pos),"Side counts do not match the surface table")
    demand(min(left,right)>100,"Two wet sides expected")
    if frame in (786,798):
        demand(inside>0,"No mesh vertex inside the inflow")
    else:
        demand(inside==0 and max(z for x,y,z in pts)<31.14,"No inlet contact expected after shutoff")
    print(f"F{frame}   bake={bake:03d}   inside={inside}   -Y={left}   +Y={right}")

def main():
    with (CACHE/'Surface'/'surface.csv').open(encoding='utf-8',newline='') as file:
        rows=list(csv.reader(file))[1:]
    demand(len(rows)==252,"Expected 252 baked surfaces")
    for n in (786,798,924):
        demand(int(rows[n-697][0])==n,"Unexpected scene frame")
        verify(rows[n-697])

if __name__=='__main__':
    main()

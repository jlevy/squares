"""Check the rational pose inequalities for the local endpoint argument."""
import sys
from fractions import Fraction as F
from pathlib import Path
from s27_feasibility import BOARD, CORE, marks


def box(lo, hi=None):
    return (F(lo), F(lo if hi is None else hi))


def minus(a, b):
    return a[0]-b[1], a[1]-b[0]


def plus(a, b):
    return a[0]+b[0], a[1]+b[1]


def times(a, b):
    ends = [x*y for x in a for y in b]
    return min(ends), max(ends)


def within(bounds, lo, hi):
    assert F(lo) <= bounds[0] <= bounds[1] <= F(hi), bounds


def read_poses(lines):
    poses = {}
    for line in lines:
        tag, owner, *values = line.split()
        assert tag=='MARK' and len(values)==6
        v = [F(int(x),100000) for x in values]
        assert all(v[i]<=v[i+1] for i in (0,2,4))
        assert int(owner) not in poses
        poses[int(owner)] = (v[:2],v[2:4],v[4:])
    return poses


def check_corner(poses, northeast=True, middle=None, rows=None):
    if not northeast:
        poses = {mark: (minus(box(BOARD),x), minus(box(BOARD),y), tilt)
                 for mark,(x,y,tilt) in poses.items()}
    if middle is None:
        middle = 25 if northeast else 6
    if rows is None:
        rows = ((30,29,28,27),(26,15,10,4)) if northeast else ((1,2,3,4),(5,16,21,27))
    assert len(rows)==2 and all(len(row)==4 for row in rows)
    assert len({middle,*rows[0],*rows[1]})==9
    x,y,fold = poses[middle]
    mid_x,mid_y=minus(box(BOARD),x),minus(box(BOARD),y)
    # Unit length then bounds the other component by 81/100.
    assert fold[0]>=F('.59') and 1-F('.59')**2 <= F('.81')**2
    selected = []
    for ids,swap in zip(rows,(False,True)):
        def corner(i):
            x,y,tilt=poses[i]
            if swap: x,y=y,x
            return x,minus(box(BOARD),y),tilt[1]
        anchor_x,anchor_y,smax=corner(ids[0])
        assert smax<=F(7,100)
        # sqrt(1-s²) >= 1-s² for a positive cosine.
        c=box(1-smax**2,1)
        s=box(-smax,smax)
        tip_x=plus(anchor_x,times(box("0.5"),minus(c,s)))
        tip_y=plus(anchor_y,times(box("0.5"),plus(c,s)))
        along,across=(mid_y,mid_x) if swap else (mid_x,mid_y)
        # Distances between the actual tiles are invariant under centered
        # resizing. Both references to the half-width cancel in each offset.
        within(minus(minus(box(BOARD),tip_x),along),0,'.61')
        within(minus(across,tip_y),0,'.61')

        def chord_height(sine):
            constraints = []
            # The anchor is exactly (0,0,1,0) in its own frame and all
            # trial heights lie strictly within its vertical half-width.
            for i,owner in enumerate(ids[1:],1):
                U,V,tmax=corner(owner)
                dx,dy=minus(U,anchor_x),minus(V,anchor_y)
                tx=plus(times(c,dx),times(sine,dy))
                ty=minus(times(c,dy),times(sine,dx))
                rel_s=smax+tmax
                rel_c=c[0]*(1-tmax**2)-smax*tmax
                assert rel_c>=F('.99')
                constraints.append((i,tx,ty,rel_s,rel_c))
            for height in [F(1,4),F(8,25),F(7,20),*(F(j,1000) for j in range(251,350))]:
                if smax > F(12,25)*F(59,100)*(F(1,2)-height):
                    continue
                for i,tx,ty,rel_s,rel_c in constraints:
                    offset=minus(ty,box(height))
                    m=plus(tx,times(offset,box(-rel_s/rel_c,rel_s/rel_c)))
                    if (max(abs(z) for z in offset)/rel_c + rel_s/2 >= F(1,2) or
                        m[0] < -i-F(1,4) or m[1] > -i+F(1,4)):
                        break
                else:
                    return height
            return None

        height = chord_height(s)
        if height is None:
            negative,positive = chord_height(box(-smax,0)),chord_height(box(0,smax))
            assert negative is not None and positive is not None, ('no common chord height',ids)
            height = f'{negative} for s<=0, {positive} for s>=0'
        selected.append(height)
    return selected


def find_corner(poses):
    """Select candidate roles by centre, then prove all nine exact pose conditions."""
    for name, flip_x, flip_y in [('northeast',False,False),('southwest',True,True),
                                 ('northwest',True,False),('southeast',False,True)]:
        mapped = {i: (minus(box(BOARD),x) if flip_x else x,
                      minus(box(BOARD),y) if flip_y else y, tilt)
                  for i,(x,y,tilt) in poses.items()}
        centers = {i: ((x[0]+x[1])/2,(y[0]+y[1])/2) for i,(x,y,_) in mapped.items()}
        def nearest(x,y):
            return min(centers,key=lambda i:(centers[i][0]-x)**2+(centers[i][1]-y)**2)
        middle = nearest(BOARD-F('1.43'),BOARD-F('1.43'))
        row = tuple(nearest(F('3.5')-i, BOARD-F('0.5')) for i in range(4))
        column = tuple(nearest(BOARD-F('0.5'), F('3.5')-i) for i in range(4))
        try:
            heights = check_corner(mapped,middle=middle,rows=(row,column))
        except AssertionError:
            continue
        return name, middle, row, column, heights
    return None


def verify(path):
    lines = path.read_text().splitlines()
    assert len(lines)==28 and lines[-1].startswith('ACCEPT PROJECTION ')
    check_corner(read_poses(lines[:-1]))
    print('Both offset rows and the northeastern middle square satisfy the endpoint inequalities.')


def owner_controls():
    for y,k,owner in [('2.20','0',6),('2.2071','0',12),('2.2071','-.025',6),('2.2071','.09',6)]:
        y,k=F(y),F(k)
        delta=[(F('1.5')-u,y-v) for u,v in marks()]
        distances=[max(abs(dx+k*dy),abs(dy-k*dx)) for dx,dy in delta]
        assert [i for i,d in enumerate(distances) if d==min(distances)]==[owner]
        assert min(distances)**2 <= (CORE/2)**2*(1+k*k)


if __name__=='__main__':
    if not __debug__: raise SystemExit('Run with assertions enabled')
    owner_controls()
    verify(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_suffix('.receipt'))

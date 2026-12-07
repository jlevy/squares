"""Exact endpoint control with two separated diamonds. Requires SymPy."""
import json
from pathlib import Path
from s27_endpoints import ROOT, FIELD, HALF, Q, H, sign, lift, check_packing, controls
from s27_feasibility import marks, permutations
from s27_endpoint_replay import VACANCIES


def layout():
    h = HALF
    a, b, c, d, e = [FIELD(i) + h for i in range(5)]
    A, B, C, D, E = [H-t for t in (a, b, c, d, e)]
    t = FIELD.one + Q/2
    coords = [(a,a),(b,a),(C,a),(B,a),(A,a),
              (a,b),(b,D),(t+1,t),(C,D),(B,b),(A,b),
              (B,c),(A,c),(a,C),(b,C),(c,C),(a,B),(b,B),(c,B),
              (d,d),(t+3,t+3),(A,d),(a,A),(b,A),(c,A),(d,A),(A,A)]
    return [(x,y,i in (7,20)) for i,(x,y) in enumerate(coords)]


def check():
    tiles = layout()
    check_packing(tiles)
    points = [(lift(x),lift(y)) for x,y in marks()]
    for swap in (False,True):
        poses = [(y,x,k) if swap else (x,y,k) for x,y,k in tiles]
        classes = sorted(set(controls(poses,points,permutations(marks()))))
        expected = (7,11,13,19,20) if swap else (6,8,11,20,24)
        assert classes == [expected] and VACANCIES not in classes
        print("Transposed" if swap else "Original", classes)
    shifted = tiles.copy()
    x,y,k = shifted[13]
    shifted[13] = (x,y-FIELD(7)/10,k)
    check_packing(shifted)
    classes = set(controls(shifted,points,permutations(marks())))
    assert classes == {(6,8,16,20,24)}
    print("Shifted left-wall tile", sorted(classes))
    # A pair [a,b] encodes the exact coordinate (a+b*sqrt(2))/4.
    data = json.loads(Path(__file__).with_name('s27_additional_witnesses.json').read_text())
    def coordinate(pair):
        a,b = pair
        return (FIELD(a)+FIELD(b)*ROOT)/4
    for name,rows in data.items():
        witness = [(coordinate(x),coordinate(y),diamond) for x,y,diamond in rows]
        check_packing(witness)
        orbit = set(controls(witness,points,permutations(marks())))
        assert tuple(map(int,name.split('-'))) in orbit
        print("Discrete two-diamond witness", sorted(orbit))
    # A half-turn puts the northeastern diamond into the theorem's middle box.
    transformed = {(H-x,H-y,k) for x,y,k in tiles}
    for i in range(4):
        v = FIELD(i)+HALF
        assert (H-v,HALF,False) in transformed and (HALF,H-v,False) in transformed
    mid = H-(FIELD(4)+Q/2)
    assert (mid,mid,True) in transformed
    assert sign(mid-FIELD(13)/10)>=0 and sign(FIELD(156)/100-mid)>=0
    print("All 351 pairs and board walls checked. The northeastern chart applies.")


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    check()

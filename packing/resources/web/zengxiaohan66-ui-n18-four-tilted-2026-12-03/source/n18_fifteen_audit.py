"""Check the coverage tree and replay only the final infeasible subproblems."""
from argparse import ArgumentParser
from collections import Counter
from concurrent.futures import ProcessPoolExecutor,as_completed
from itertools import combinations_with_replacement
from pathlib import Path
import csv
import json
from n18_fifteen_census import HOLES,THIRD_EDGES,check,census,kind,representative
from n18_fifteen_refine import GROUPS,refinements,run_one,unpack
from n18_fifteen_pinned import POSES,pairs,test

VERSION="15flat-L4.82288-v1"


def load_rows(folder,stage,selector=None):
    data={}
    for line in (folder/f"n18_fifteen_{stage}.jsonl").read_text(encoding="utf-8").splitlines():
        r=json.loads(line)
        key=(unpack(r),tuple(r[selector])) if selector else unpack(r)
        if key in data:
            raise ValueError(f"Repeated {stage} key: {key}")
        data[key]=r["status"]
    return data


def index_jobs():
    ordered=list(census())
    assert len(ordered)==len(set(ordered))==241
    assert [sum(x==h for x,_ in ordered) for h in HOLES]==[165,56,20]
    reps=sorted({(h,representative(h,c)) for h,c in ordered})
    assert len(reps)==161
    assert {p for g in GROUPS for p in g}==set(range(len(POSES)))
    assert sum(map(len,GROUPS))==len(POSES)
    return ordered,reps


def leaves_for(job,rows):
    first,second,grouped,pinned=rows
    if first[job]=="INFEASIBLE":
        return [("base",())]
    if second[job]=="INFEASIBLE":
        return [("strong",())]
    result=[]
    all_pairs=[]
    for g in refinements(job):
        ps=pairs(g)
        all_pairs.extend(ps)
        if grouped[job,g]=="INFEASIBLE":
            result.append(("group",g))
        else:
            for p in ps:
                if pinned.get((job,p))!="INFEASIBLE":
                    raise ValueError(f"No exclusion for {job}, pair {p}")
                result.append(("pair",p))
    assert sorted(all_pairs)==list(combinations_with_replacement(range(len(POSES)),2))
    return result


def solve_leaf(job,leaf,seconds):
    mode,key=leaf
    if mode=="base":
        return check(job,seconds,128)
    if mode=="strong":
        return check(job,seconds,128,THIRD_EDGES,True)
    if mode=="group":
        return run_one(job,key,seconds,512)
    if mode=="pair":
        return test(job,key,seconds,512)
    raise ValueError(mode)


def check_fresh(path,leaves):
    verified={}
    for line in path.read_text(encoding="utf-8").splitlines():
        row=json.loads(line)
        key=unpack(row),(row["mode"],tuple(row["key"]))
        if key in verified or row["status"]!="INFEASIBLE":
            raise ValueError(f"Duplicated or unverified: {key}")
        verified[key]=True
    if set(verified)!=set(leaves):
        raise ValueError("The final replay does not match the complete cover.")
    print(f"All {len(verified)} fresh outcomes checked against the enumerated leaves.",flush=True)


def prior_group(types):
    n=types.count("O")
    if n>=2:
        return "前期普通缝至多一块的限制"
    if n==0:
        return "先前52项未含：三块都在短带"
    if types.count("R")==2 or types.count("C")==2:
        return "先前52项未含：两块只借同一方向"
    return "前期逐项核验的52项"


def lane_label(short,lane):
    if lane[0]<short<lane[1]:
        return "短带"
    return f"满线{lane[0]+1}与{lane[1]+1}之间"


def write_census(path,ordered,reps,tree):
    ids={job:f"G{i:03d}" for i,job in enumerate(reps,1)}
    with path.open("w",encoding="utf-8-sig",newline="") as out:
        writer=csv.writer(out)
        writer.writerow(["编号","空标记","方块一（横坐标 / 纵坐标）","方块二","方块三","类型","与前期对账","核验代表","变换","最终核验分支数"])
        for i,(h,cells) in enumerate(ordered,1):
            rep=h,representative(h,cells)
            types="".join(sorted(kind(h,c) for c in cells))
            names=[" / ".join(lane_label(short,lane) for short,lane in zip(h,c)) for c in cells]
            writer.writerow([i,{(0,0):"角上",(0,1):"边上",(1,1):"内部"}[h],*names,types,prior_group(types),
                             ids[rep],"原位" if rep[1]==cells else "沿主对角线对换",len(tree[rep])])


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--records",type=Path,default=Path(__file__).parent)
    p.add_argument("--inventory",type=Path)
    p.add_argument("--check-replay",type=Path)
    p.add_argument("--replay",type=Path,help="write a fresh verdict for every final subproblem")
    p.add_argument("--workers",type=int,default=8)
    p.add_argument("--seconds",type=int,default=100)
    args=p.parse_args()
    folder=args.records
    pin=load_rows(folder,"pinned","pair")
    other=load_rows(folder,"pinned_ordinary","pair")
    assert pin.keys().isdisjoint(other)
    rows=load_rows(folder,"first"),load_rows(folder,"second"),load_rows(folder,"refine","groups"),pin|other
    ordered,reps=index_jobs()
    assert set(rows[0])==set(reps)
    tree={job:leaves_for(job,rows) for job in reps}
    leaf_list=[(job,leaf) for job in reps for leaf in tree[job]]
    print(VERSION, "raw",len(ordered),"symmetry representatives",len(reps),
          "final subproblems",len(leaf_list),dict(Counter(leaf[0] for _,leaf in leaf_list)),flush=True)
    if args.inventory:
        write_census(args.inventory,ordered,reps,tree)
    if args.check_replay:
        check_fresh(args.check_replay,leaf_list)
    if args.replay:
        counts=Counter()
        with ProcessPoolExecutor(args.workers) as pool,args.replay.open("w",encoding="utf-8") as out:
            futures={pool.submit(solve_leaf,job,leaf,args.seconds):(job,leaf) for job,leaf in leaf_list}
            for f in as_completed(futures):
                (h,cells),(mode,key)=futures[f]
                verdict=f.result()
                counts[verdict]+=1
                print(json.dumps(dict(hole=h,cells=cells,mode=mode,key=key,status=verdict)),file=out,flush=True)
        print("Fresh replay",dict(counts),flush=True)
        if counts["INFEASIBLE"]==len(leaf_list):
            check_fresh(args.replay,leaf_list)
        raise SystemExit(0 if counts["INFEASIBLE"]==len(leaf_list) else 1)

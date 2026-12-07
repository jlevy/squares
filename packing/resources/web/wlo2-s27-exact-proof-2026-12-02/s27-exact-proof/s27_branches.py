"""Replay a projection tree and report closed coordinate branches of a vacancy class."""
import argparse
import gzip
from pathlib import Path
import shutil
import subprocess
import tempfile

from s27_endpoint_replay import VACANCIES
from s27_feasibility import BOARD, CORE, marks
from s27_opposite import check_corner, find_corner, read_poses


def read_tree(path, vacancies):
    # Traverse in the same low-child/high-child order as e1check. Both
    # coordinate clips keep equality. Ignore cuts only after exact replay.
    pending = [()]
    leaves = []
    with path.open() as src:
        tiles = None
        for line in src:
            if line.startswith('TILES '):
                tiles = list(map(int,line.split()[2:]))
            if line.strip() == 'PROOF':
                break
        assert tiles == sorted(set(range(32))-set(vacancies))
        for line in src:
            if not line.strip() or line.startswith('C '):
                continue
            tag,*args=line.split()
            path_to_node = pending.pop()
            if tag=='S':
                idx,kind,value=map(int,args)
                assert kind in (0,1)
                variable='xy'[kind]+str(tiles[idx])
                for op in ('>=','<='):
                    pending.append(path_to_node+(f'{variable}{op}{value}/1024',))
            else:
                assert tag in ('P','G','E')
                leaves.append((path_to_node,tag))
    assert not pending
    return leaves


def replay(checker, archive, require_complete, vacancies=VACANCIES):
    with tempfile.TemporaryDirectory() as tmp:
        directory=Path(tmp)
        tree=directory/'tree'
        with gzip.open(archive,'rb') as src, tree.open('wb') as out:
            shutil.copyfileobj(src,out)
        replay_plain(checker,tree,require_complete,vacancies)


def replay_plain(checker, tree, require_complete, vacancies, check_pose=None):
    with tempfile.TemporaryDirectory() as tmp:
        cfg=Path(tmp)/'config'
        cfg.write_text(f'L {BOARD}\nRHO {CORE/2}\nN 27\nMARKS 32\n'+
                       ''.join(f'{x} {y}\n' for x,y in marks()))
        run=subprocess.run([checker.resolve(),cfg,tree,','.join(map(str,vacancies))],
                           capture_output=True,text=True,check=True)
        output=run.stdout.splitlines()
        key=','.join(map(str,vacancies))
        assert output[-1].startswith(f'ACCEPT PROJECTION {tree} U={key} ')
        leaves=read_tree(tree,vacancies)
        data=output[:-1]
        assert len(data)==27*sum(tag=='G' for _,tag in leaves)
        pending = 0
        for path,tag in leaves:
            status={'P':'unresolved','E':'infeasible','G':'unresolved projection'}[tag]
            if tag=='G':
                poses=read_poses(data[:27])
                assert set(poses)==set(range(32))-set(vacancies)
                data=data[27:]
                if check_pose is not None:
                    check_pose(poses)
                for northeast in (True,False):
                    needed = ((25,30,29,28,27,26,15,10,4) if northeast else
                              (6,1,2,3,4,5,16,21,27))
                    if not all(mark in poses for mark in needed):
                        continue
                    try:
                        heights = check_corner(poses,northeast)
                    except AssertionError:
                        continue
                    status='northeast endpoint' if northeast else 'southwest endpoint'
                    status += ' (row heights ' + ', '.join(map(str,heights)) + ')'
                    break
                if status=='unresolved projection':
                    found = find_corner(poses)
                    if found:
                        name,middle,row,column,heights = found
                        status=f'{name} endpoint (middle {middle}, rows {row} and {column}, heights {heights})'
            pending += status.startswith('unresolved')
            print(' AND '.join(path) or 'root', '|', status)
        print(output[-1].replace(str(tree),'tree'))
        if require_complete and pending:
            raise SystemExit(f'{pending} unresolved leaves')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('checker',type=Path)
    parser.add_argument('archive',type=Path)
    parser.add_argument('--require-complete',action='store_true')
    parser.add_argument('--vacancies',type=int,nargs=5,default=VACANCIES)
    options=parser.parse_args()
    if len(set(options.vacancies)) != 5 or any(i not in range(32) for i in options.vacancies):
        parser.error('expected five distinct mark indices between 0 and 31')
    replay(options.checker,options.archive,options.require_complete,sorted(options.vacancies))

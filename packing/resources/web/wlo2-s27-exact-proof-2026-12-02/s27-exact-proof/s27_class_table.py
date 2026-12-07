"""Write one row per canonical vacancy class, with the certificate that covers it.

    python3 -B s27_class_table.py s27_classes.csv

Columns: the five vacant marks, the status, the manifest and row of the covering recipe, its
orientation bins, its node limit or extra split depth, and the SHA-256 of the certificate it
regenerates.  The status is one of
  excluded                 a certificate accepted by the stock checker excludes the class
  projection-infeasible    a projection tree whose leaves are all infeasible (patched checker)
  projection-bound         a projection tree: every packing has side at least 5 + sqrt(2)/2
  attained                 the stored certificate of a class in which that side is attained
The first covering support in the order archive, then the manifests of `s27_verify_all.py`, is
listed.  The statuses of the projection rows are those of the replay receipt `s27_pass9.receipt`.
"""
import csv
import hashlib
import re
import sys
from itertools import combinations
from pathlib import Path
from zipfile import ZipFile

from s27_feasibility import census, marks, permutations
from s27_verify_all import (ARCHIVE, ATTAINED_CERTIFICATES, EXCLUSION_MANIFESTS, HERE,
                            PROJECTION_MANIFESTS, RECIPES)


def main(out):
    points = marks()
    perms = permutations(points)
    classes = census(points)
    canon = lambda v: min(tuple(sorted(p[i] for i in v)) for p in perms)
    rows = {}
    supports = []
    with ZipFile(HERE/ARCHIVE) as archive:
        for name in archive.namelist():
            data = archive.read(name)
            supports.append((tuple(map(int, name[:-5].split('-'))), ARCHIVE, name,
                             '', '', hashlib.sha256(data).hexdigest()))
    for manifest in EXCLUSION_MANIFESTS:
        number = 0
        for line in (RECIPES/manifest).read_text().splitlines():
            if line and not line.startswith('#'):
                number += 1
                bins, nodes, digest, *raw = line.split()
                supports.append((tuple(map(int, raw)), manifest, str(number), bins, nodes, digest))
    for core, source, row, bins, nodes, digest in supports:
        free = [i for i in range(32) if i not in core]
        for v in combinations(free, 5):
            c = canon(v)
            rows.setdefault(c, ('excluded', source, row, bins, nodes, digest))
    receipt = (HERE/'s27_portable.receipt').read_text()
    infeasible = set()
    for block in re.split(r'^== ', receipt, flags=re.M)[1:]:
        lines = block.splitlines()
        leaves = [l for l in lines[1:] if ' | ' in l]
        if leaves and all(l.endswith('| infeasible') for l in leaves):
            infeasible.add(tuple(map(int, lines[0].split(','))))
    projected = {}
    for manifest in PROJECTION_MANIFESTS:
        number = 0
        for line in (RECIPES/manifest).read_text().splitlines():
            if line and not line.startswith('#'):
                number += 1
                key, bins, extra, digest = line.split()
                v = tuple(map(int, key.split(',')))
                projected[v] = (manifest, str(number), bins, extra, digest)
    table = []
    for v in classes:
        if v in rows:
            status, *rest = rows[v]
            assert v not in projected
        elif v in projected:
            status = 'projection-infeasible' if v in infeasible else 'projection-bound'
            rest = list(projected[v])
        elif v in ATTAINED_CERTIFICATES:
            name = ATTAINED_CERTIFICATES[v]
            status, rest = 'attained', [name, '', '', '', hashlib.sha256((HERE/name).read_bytes()).hexdigest()]
        else:
            raise SystemExit(f'class {v} is not covered')
        table.append((','.join(map(str, v)), status, *rest))
    with open(out, 'w', newline='') as dst:
        writer = csv.writer(dst, lineterminator='\n')
        writer.writerow(['vacancies', 'status', 'source', 'row', 'bins', 'nodes_or_extra', 'sha256'])
        writer.writerows(table)
    counts = {}
    for row in table:
        counts[row[1]] = counts.get(row[1], 0) + 1
    print(len(table), 'classes', counts)


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled')
    main(sys.argv[1])

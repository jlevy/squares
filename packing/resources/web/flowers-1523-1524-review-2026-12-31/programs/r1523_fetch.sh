#!/usr/bin/env bash
# Custody of the three certificates of issues 1523 and 1524, by lane-r1523: 53.txt of
# issue 1523, 54.txt of the body of issue 1524, and the 54.txt of the comment of
# 31 December 01:34Z on issue 1524, written here as 54b.txt.
# Clones each gist without a checkout, reads the pinned revision and writes the blob out
# with `git cat-file`; nothing of a gist is executed and no working tree is made.
#
# Usage: r1523_fetch.sh FRESH_DIR > identity.txt    (FRESH_DIR must not exist)
set -euo pipefail
dir=$1
[ ! -e "$dir" ] || { echo "$dir exists" >&2; exit 2; }
mkdir -p "$dir/data"
echo "fetched: $(date -u +%FT%TZ)"
while read -r label n where gist rev; do
  git clone --quiet --no-checkout "https://gist.github.com/$gist.git" "$dir/gist-$label"
  cd "$dir/gist-$label"
  echo
  echo "== $where: $n.txt of gist $gist, kept here as $label.txt"
  echo "pinned revision: $rev ($(git cat-file -t "$rev"))"
  echo "remote refs:"
  git ls-remote origin | sed 's/^/  /'
  echo "commits reachable from every ref: $(git rev-list --all | wc -l)"
  git log --all --format='  %H  parents:%P  %an  %aI' | sed 's/parents: /parents:none /'
  echo "pinned revision is the head of the gist: $([ "$(git rev-parse origin/HEAD 2>/dev/null || git rev-parse HEAD)" = "$rev" ] && echo yes || echo no)"
  echo "tree: $(git rev-parse "$rev^{tree}")"
  echo "files at the pinned revision:"
  git ls-tree -r -l "$rev" | sed 's/^/  /'
  git cat-file blob "$rev:$n.txt" > "$dir/data/$label.txt"
  echo "$label.txt: $(wc -c < "$dir/data/$label.txt") bytes, $(wc -l < "$dir/data/$label.txt") lines, SHA-256 $(sha256sum "$dir/data/$label.txt" | cut -d' ' -f1)"
  echo "bytes other than digits, spaces and newlines: $(LC_ALL=C tr -d '0-9 \n' < "$dir/data/$label.txt" | wc -c)"
  echo "first line: $(head -n 1 "$dir/data/$label.txt")"
  cd - > /dev/null
done <<'PINS'
53 53 issue-1523 d71a6955ec0bd4a1b359a011ad6e8da4 011450de83379489d34b4acc8722c6b9caa03eac
54 54 issue-1524-body 28024d4f7749cddb268b18a0348ca6f9 a918fa06ada821e18fcf938b070588c6bd4fe8f3
54b 54 issue-1524-comment-8240735412 ec7f67cfa3b8e268b2f6d08d5124b8b4 ab0351d229e594fdf90f30379d0af7d0cd022766
PINS

#!/usr/bin/env bash
# Save the work of every helper worktree in one branch on GitHub, without touching the worktrees.
#   tools/dev/backup_helpers.sh <folder of worktrees> <backup branch>
# Each helper's branch, plus a snapshot of its uncommitted source files, becomes a parent of one commit on the
# backup branch; docs/rounds/<round>/BACKUP.tsv in that commit lists helper, last commit and snapshot.
# To take a helper's work up again:  git fetch origin <backup branch>;  git switch -c <name> <snapshot or commit>
set -euo pipefail
trees=$1; branch=$2; round=${3:-v3.21}
keep=(tools docs content/coverage content/reviews/log lib test integration_test content/images content/reference
      assets/images content/exams/*/exam.yaml content/exams/*/skills.yaml)
list=$(mktemp); parents=(); printf 'helper\tbranch\tcommit\tsnapshot\tuncommitted files\n' > "$list"
old=$(git rev-parse -q --verify "refs/heads/$branch" || true); [ -n "$old" ] && parents+=(-p "$old")
parents+=(-p "$(git rev-parse HEAD)")
for w in "$trees"/*/; do
  name=$(basename "$w"); head=$(git -C "$w" rev-parse HEAD); index=$(mktemp -u)
  cp "$(git -C "$w" rev-parse --path-format=absolute --git-path index)" "$index"     # with its record of unchanged files: fast
  ( cd "$w"; export GIT_INDEX_FILE=$index
    for k in "${keep[@]}"; do [ -e "$k" ] && git add -A -- "$k" 2>/dev/null || true; done
    git write-tree ) > "$list.tree"
  tree=$(cat "$list.tree"); rm -f "$index"
  if [ "$tree" = "$(git -C "$w" rev-parse 'HEAD^{tree}')" ]; then snap=$head; n=0
  else snap=$(git commit-tree "$tree" -p "$head" -m "Snapshot of $name's uncommitted work"); n=$(git diff --name-only "$head" "$snap" | wc -l); fi
  parents+=(-p "$snap"); printf '%s\t%s\t%s\t%s\t%s\n' "$name" "$(git -C "$w" branch --show-current)" "${head:0:12}" "${snap:0:12}" "$n" >> "$list"
done
index=$(mktemp -u); export GIT_INDEX_FILE=$index; git read-tree HEAD
blob=$(git hash-object -w "$list"); git update-index --add --cacheinfo "100644,$blob,docs/rounds/$round/BACKUP.tsv"
tree=$(git write-tree); unset GIT_INDEX_FILE; rm -f "$index"
commit=$(git commit-tree "$tree" "${parents[@]}" -m "Backup of every helper's work, $(date -u '+%Y-%m-%d %H:%M') UTC [skip ci]")
git update-ref "refs/heads/$branch" "$commit"
git push -q origin "$branch" 2>&1 | grep -v negotiat || true
cat "$list"; echo "pushed $(git rev-parse --short "$branch") to $branch"

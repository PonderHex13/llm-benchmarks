printf '# app\n' > README.md
git init -q -b main && git add -A && git commit -qm "Initial commit"
for b in old-api old-ui release/1.x; do
  git checkout -qb "$b" main && echo "$b" > "$(echo "$b" | tr / -).txt" && git add -A && git commit -qm "Work on $b"
done
git checkout -q main

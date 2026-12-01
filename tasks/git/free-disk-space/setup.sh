set -e
git init -q --bare -b main origin.git
git init -q -b main repo
cd repo
git remote add origin ../origin.git
printf 'build/\n*.log\nnode_modules/\n' > .gitignore
echo "print('hi')" > main.py
git add . && git commit -qm "Initial commit"
git push -q -u origin main
git checkout -qb experiment
echo "print('experiment')" > exp.py
git add . && git commit -qm "Try something"
git checkout -q main
echo "print('hi there')" > main.py
git stash -q
mkdir -p build/lib node_modules/left-pad notes
head -c 300000 /dev/zero > build/lib/app.bin
echo x > build/out.txt
echo log > app.log
echo "module.exports=1" > node_modules/left-pad/index.js
echo "- refactor main.py" > notes/todo.md

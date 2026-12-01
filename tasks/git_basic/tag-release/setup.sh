set -e
git init -q --bare -b main origin.git
git init -q -b main repo
cd repo
git remote add origin ../origin.git
printf "# Todo app\n" > README.md
printf "def add(a, b):\n    return a + b\n" > app.py
git add . && git commit -qm "Initial commit"
git push -q -u origin main
git tag -a v1.1.0 -m "Release 1.1.0"
git push -q origin v1.1.0
printf "def add(a, b):\n    return a + b\n\n\ndef sub(a, b):\n    return a - b\n" > app.py
git commit -qam "Add sub()"
git push -q

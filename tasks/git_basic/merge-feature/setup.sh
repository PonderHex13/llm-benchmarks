set -e
git init -q --bare -b main origin.git
git init -q -b main repo
cd repo
git remote add origin ../origin.git
printf "# Todo app\n" > README.md
printf "def add(a, b):\n    return a + b\n" > app.py
git add . && git commit -qm "Initial commit"
git push -q -u origin main
git checkout -qb feature/readme
printf "# Contributing\n\nOpen a pull request.\n" > CONTRIBUTING.md
git add . && git commit -qm "Add contributing guide"
git push -q -u origin feature/readme
git checkout -q main
printf "def add(a, b):\n    return a + b\n\n\ndef mul(a, b):\n    return a * b\n" > app.py
git commit -qam "Add mul()"
git push -q

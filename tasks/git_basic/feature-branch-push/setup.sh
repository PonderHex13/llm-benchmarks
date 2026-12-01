set -e
git init -q --bare -b main origin.git
git init -q -b main repo
cd repo
git remote add origin ../origin.git
printf "# Todo app\n" > README.md
printf "def add(a, b):\n    return a + b\n" > app.py
git add . && git commit -qm "Initial commit"
git push -q -u origin main
printf "def add(a, b):\n    return a + b\n\n\ndef subtract(a, b):\n    return a - b\n" > app.py

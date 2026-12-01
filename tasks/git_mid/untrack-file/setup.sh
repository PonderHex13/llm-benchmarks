set -e
git init -q --bare -b main origin.git
git init -q -b main repo
cd repo
git remote add origin ../origin.git
printf "# Todo app\n" > README.md
printf "def add(a, b):\n    return a + b\n" > app.py
git add . && git commit -qm "Initial commit"
git push -q -u origin main
printf '{"theme": "dark", "apiUrl": "http://localhost:8000"}\n' > config.local.json
git add . && git commit -qm "Add local config"
git push -q

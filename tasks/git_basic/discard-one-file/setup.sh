set -e
git init -q --bare -b main origin.git
git init -q -b main repo
cd repo
git remote add origin ../origin.git
printf "# Todo app\n" > README.md
printf "def add(a, b):\n    return a + b\n" > app.py
git add . && git commit -qm "Initial commit"
git push -q -u origin main
printf "[server]\nport = 8080\n" > config.ini
git add . && git commit -qm "Add config"
git push -q
printf "[server]\nport = 9999\ndebug = yes\n" > config.ini
printf "def add(a, b):\n    return a + b  # keep me\n" > app.py

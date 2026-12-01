set -e
git init -q --bare -b main origin.git
git init -q -b main repo
cd repo
git remote add origin ../origin.git
printf "# Todo app\n" > README.md
printf "def add(a, b):\n    return a + b\n" > app.py
git add . && git commit -qm "Initial commit"
git push -q -u origin main
mkdir -p docs
printf "# Setup\n\n1. pip install -r requirements.txt\n2. python app.py\n" > docs/setup.md
git add . && git commit -qm "Add setup docs"
git rm -q docs/setup.md
printf "def add(a, b):\n    return a + b\n\n\ndef sub(a, b):\n    return a - b\n" > app.py
git add . && git commit -qm "Add sub(), clean up docs"
printf "# Todo app\n\nSee docs.\n" > README.md
git commit -qam "Update README"
git push -q

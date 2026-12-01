set -e
git init -q --bare -b main origin.git
git init -q -b main repo
cd repo
git remote add origin ../origin.git
printf "# Todo app\n" > README.md
printf "def add(a, b):\n    return a + b\n" > app.py
git add . && git commit -qm "Initial commit"
git push -q -u origin main
printf "# Todo app\n\nA smal app for todos.\n" > README.md
git commit -qam "Add description"
git push -q
printf "# Todo app\n\nA small app for todos.\n" > README.md
printf "def add(a, b):\n    return a + b\n\n\ndef mul(a, b):\n    # TODO: finish\n" > app.py

set -e
git init -q --bare -b main origin.git
git init -q -b main repo
cd repo
git remote add origin ../origin.git
printf "# Todo app\n" > README.md
printf "def add(a, b):\n    return a + b\n" > app.py
git add . && git commit -qm "Initial commit"
git push -q -u origin main
git clone -q ../origin.git ../teammate
cd ../teammate
printf "# Todo app\n\nRun: python app.py\n" > README.md
git -c user.name=Ana -c user.email=ana@example.com commit -qam "Document how to run"
git push -q
cd ../repo
printf "def add(a, b):\n    return a + b\n\n\ndef neg(a):\n    return -a\n" > app.py
git commit -qam "Add neg()"
rm -rf ../teammate

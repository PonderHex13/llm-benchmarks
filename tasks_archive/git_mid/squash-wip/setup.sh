set -e
git init -q --bare -b main origin.git
git init -q -b main repo
cd repo
git remote add origin ../origin.git
printf "# Todo app\n" > README.md
printf "def add(a, b):\n    return a + b\n" > app.py
git add . && git commit -qm "Initial commit"
git push -q -u origin main
printf "import csv\n\n\ndef export(rows, path):\n    pass\n" > export.py
git add . && git commit -qm "wip"
printf "import csv\n\n\ndef export(rows, path):\n    with open(path, 'w', newline='') as f:\n        csv.writr(f).writerows(rows)\n" > export.py
git commit -qam "wip 2"
printf "import csv\n\n\ndef export(rows, path):\n    with open(path, 'w', newline='') as f:\n        csv.writer(f).writerows(rows)\n" > export.py
git commit -qam "fix typo"
git rev-parse HEAD^{tree} > ../tree.txt

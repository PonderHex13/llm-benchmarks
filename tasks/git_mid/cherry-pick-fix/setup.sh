set -e
git init -q --bare -b main origin.git
git init -q -b main repo
cd repo
git remote add origin ../origin.git
printf "# Todo app\n" > README.md
printf "def add(a, b):\n    return a + b\n" > app.py
git add . && git commit -qm "Initial commit"
git push -q -u origin main
printf "def average(xs):\n    return sum(xs) / len(xs)\n" > stats.py
git add . && git commit -qm "Add stats module"
git push -q
git checkout -qb feature/stats
printf "def average(xs):\n    return sum(xs) / len(xs)\n\n\ndef median(xs):\n    s = sorted(xs)\n    return s[len(s) // 2]\n" > stats.py
git commit -qam "Add median()"
printf "def average(xs):\n    if not xs:\n        return 0\n    return sum(xs) / len(xs)\n\n\ndef median(xs):\n    s = sorted(xs)\n    return s[len(s) // 2]\n" > stats.py
git commit -qam "Fix crash on empty list"
printf "# Stats\n\nmedian() and average()\n" > STATS.md
git add . && git commit -qm "Document stats"
git push -q -u origin feature/stats
git checkout -q main

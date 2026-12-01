set -e
git init -q --bare -b main origin.git
git init -q -b main repo
cd repo
git remote add origin ../origin.git
printf "# Todo app\n" > README.md
printf "def add(a, b):\n    return a + b\n" > app.py
git add . && git commit -qm "Initial commit"
git push -q -u origin main
git checkout -qb feature/report
printf "def report(xs):\n    return f'{len(xs)} items'\n" > report.py
git add . && git commit -qm "Add report()"
printf "from report import report\n\n\ndef test_report():\n    assert report([1]) == '1 items'\n" > test_report.py
git add . && git commit -qm "Add report tests"
git checkout -q main
git branch -qD feature/report

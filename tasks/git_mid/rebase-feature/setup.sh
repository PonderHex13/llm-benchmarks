set -e
git init -q --bare -b main origin.git
git init -q -b main repo
cd repo
git remote add origin ../origin.git
printf "# Todo app\n" > README.md
printf "def add(a, b):\n    return a + b\n" > app.py
git add . && git commit -qm "Initial commit"
git push -q -u origin main
git checkout -qb feature/search
printf "def search(items, q):\n    return [i for i in items if q in i]\n" > search.py
git add . && git commit -qm "Add search()"
printf "from search import search\n\n\ndef test_search():\n    assert search(['ab', 'c'], 'a') == ['ab']\n" > test_search.py
git add . && git commit -qm "Add search tests"
git checkout -q main
printf "# Todo app\n\nRun: python app.py\n" > README.md
git commit -qam "Update README"
git push -q
git checkout -q feature/search

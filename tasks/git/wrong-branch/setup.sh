set -e
git init -q --bare -b main origin.git
git init -q -b main repo
cd repo
git remote add origin ../origin.git
echo "# App" > README.md
git add . && git commit -qm "Initial commit"
git push -q -u origin main
echo "<form id=login></form>" > login.html
git add . && git commit -qm "Add login form"
echo "function validate(f) { return f.user && f.pass; }" > login.js
git add . && git commit -qm "Add login validation"
echo "remember: ask about SSO" > notes.txt

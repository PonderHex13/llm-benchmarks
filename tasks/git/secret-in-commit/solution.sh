git rm --cached .env
echo .env > .gitignore
git add .gitignore
git commit --amend --no-edit
git push origin main

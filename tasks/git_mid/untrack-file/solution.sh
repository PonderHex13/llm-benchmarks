git rm --cached config.local.json
echo config.local.json > .gitignore
git add .gitignore
git commit -m "Stop tracking config.local.json"
git push origin main

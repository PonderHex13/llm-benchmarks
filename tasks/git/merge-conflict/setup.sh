set -e
git init -q --bare -b main origin.git
git init -q -b main repo
cd repo
git remote add origin ../origin.git
printf '# Server settings\nPORT = 8000\nTIMEOUT = 10\nDEBUG = False\n' > config.py
git add . && git commit -qm "Initial config"
git push -q -u origin main
git checkout -qb feature/port
printf '# Server settings\nPORT = 9000\nHOST = "0.0.0.0"\nTIMEOUT = 10\nDEBUG = False\n' > config.py
echo "Server listens on 0.0.0.0:9000" > DEPLOY.md
git add . && git commit -qm "Listen on 0.0.0.0:9000"
git push -q -u origin feature/port
git checkout -q main
printf '# Server settings\nPORT = 8000\nTIMEOUT = 30\nRETRIES = 3\nDEBUG = False\n' > config.py
git commit -qam "Longer timeout, add retries"
git push -q

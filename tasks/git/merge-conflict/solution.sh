git merge feature/port || true
printf '# Server settings\nPORT = 9000\nHOST = "0.0.0.0"\nTIMEOUT = 30\nRETRIES = 3\nDEBUG = False\n' > config.py
git add config.py
git commit --no-edit
git push origin main

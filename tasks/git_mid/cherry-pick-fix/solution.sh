git cherry-pick feature/stats~1 || true
printf "def average(xs):\n    if not xs:\n        return 0\n    return sum(xs) / len(xs)\n" > stats.py
git add stats.py
git -c core.editor=true cherry-pick --continue
git push origin main

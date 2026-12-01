set -e
git init -q --bare -b main origin.git
git init -q -b main repo
cd repo
git remote add origin ../origin.git
printf 'def total(xs):\n    return sum(xs)\n' > calc.py
echo "# Calc" > README.md
git add . && git commit -qm "Initial calc module"
printf 'def total(xs):\n    return sum(xs)\n\n\ndef avg(xs):\n    return total(xs) / len(xs)\n' > calc.py
git commit -qam "Add avg()"
printf 'import logging\n\nlogging.basicConfig(level=logging.DEBUG)\n\n\ndef total(xs):\n    logging.debug("total %%s", xs)\n    return sum(xs) + 1\n\n\ndef avg(xs):\n    return total(xs) / len(xs)\n' > calc.py
git commit -qam "Add debug logging"
echo "Release notes: avg() added." >> README.md
git commit -qam "Update README"
git push -q -u origin main

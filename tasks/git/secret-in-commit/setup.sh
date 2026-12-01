set -e
git init -q --bare -b main origin.git
git init -q -b main repo
cd repo
git remote add origin ../origin.git
echo "# Shop" > README.md
git add . && git commit -qm "Initial commit"
git push -q -u origin main
printf 'import os\n\nAPI_KEY = os.environ["PAY_API_KEY"]\n\n\ndef charge(amount):\n    return {"amount": amount, "key": API_KEY[:4]}\n' > payment.py
echo "PAY_API_KEY=sk_live_51HxQ9EXAMPLEKEY" > .env
git add . && git commit -qm "Add payment client"

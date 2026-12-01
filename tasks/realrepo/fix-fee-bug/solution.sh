sed -i 's/spent = sum(p\["quantity"\] \* p\["price"\] for p in purchases)/spent = sum(p["quantity"] * p["price"] + p["fee"] for p in purchases)/' app/calc.py

python3 -c "import sqlite3; c = sqlite3.connect('shop.db'); c.execute(\"DELETE FROM orders WHERE customer = 'test@example.com'\"); c.commit()"

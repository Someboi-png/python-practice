import sqlite3

conn = sqlite3.connect('fleet.db')
cursor = conn.cursor()

cursor.execute("SELECT name, length FROM ships"
               " WHERE name NOT LIKE '%r%' "
               "ORDER BY length DESC")
rows = cursor.fetchall()

for row in rows:
    print(f"{row[0]} -> {row[1]}")

conn.close()


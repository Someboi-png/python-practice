import sqlite3

conn = sqlite3.connect("fleet.db")
cursor = conn.cursor()

cursor.execute("CREATE TABLE IF NOT EXISTS ports (id INTEGER PRIMARY KEY, name TEXT, distance INTEGER)")

conn.commit()
conn.close()

print("Таблица создана")
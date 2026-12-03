import sqlite3

conn = sqlite3.connect("movies.db")
cur = conn.cursor()

cur.execute("SELECT * FROM movies")
rows = cur.fetchall()

for row in rows:
    print(row)

conn.close()

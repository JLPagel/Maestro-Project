import sqlite3

title = "' OR '1'='1"  # or any real title in your DB

conn = sqlite3.connect("movies.db")
cur = conn.cursor()

# UNSAFE HACKABLE VERSION
# INJECTION=
# query = f"SELECT * FROM movies WHERE title = '{title}'"
# print("QUERY:", query)

# SAFE VERSION
query = "SELECT * FROM movies WHERE title = ?"
cur.execute(query, (title,))
rows = cur.fetchall()

print("RESULT ROWS:", len(rows))
for row in rows:
    print(row)

conn.close()
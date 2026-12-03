import sqlite3

conn = sqlite3.connect("movies.db")
cur = conn.cursor()

# INSERT a clearly fake test movie
title = "TEST_MOVIE_123"
year = 2099
rating = 5.0

insert_sql = """
    INSERT INTO movies (title, year, rating)
    VALUES (?, ?, ?)
"""
cur.execute(insert_sql, (title, year, rating))
conn.commit()

# verify it was inserted
rows = cur.execute(
    "SELECT id, title, year, rating FROM movies WHERE title = ?",
    (title,),
).fetchall()

print("AFTER INSERT:", rows)

conn.close()
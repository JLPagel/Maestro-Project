import sqlite3

with sqlite3.connect("movies.db") as conn:
    conn.row_factory = sqlite3.Row

    cur = conn.cursor()
    cur.execute("""
        SELECT
            movies.id,
            movies.title,
            movies.year,
            directors.name AS director_name,
            directors.country AS director_country
        FROM movies
        JOIN directors
            ON movies.director_id = directors.id
    """)

    for row in cur:
        movie = dict(row)
        print(movie)
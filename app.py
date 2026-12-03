from flask import Flask, jsonify, g, request
import sqlite3
import os

print("USING THIS APP FILE!!!")
print("__file__ is:", __file__)

print("APP STARTED, cwd =", os.getcwd())

app = Flask(__name__)

DATABASE = "movies.db"

import os
from pymongo import MongoClient

client = MongoClient(os.environ["MONGODB_URI"])
db = client["movies_db"]
movies = db["movies"]

# 1) INSERT ONE
insert_result = movies.insert_one({
    "title": "Inception",
    "year": 2010
})
movie_id = insert_result.inserted_id
print("Inserted:", movie_id)

# 2) FIND WITH SINGLE-KEY FILTER
for doc in movies.find({"title": "Inception"}):
    print("Found:", doc)

# 3) UPDATE ONE (FIRST MATCH, USING _id FOR SAFETY)
movies.update_one(
    {"_id": movie_id},
    {"$set": {"year": 2011}}
)

# 4) DELETE ONE (FIRST MATCH, USING _id FOR SAFETY)
movies.delete_one({"_id": movie_id})

def get_db():
    if "db" not in g:
        print("Opening DB at:", os.path.abspath(DATABASE))
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()

@app.route("/movies/<int:movie_id>")
def get_movie(movie_id):
    db = get_db()
    cursor = db.execute("SELECT * FROM movies WHERE id = ?", (movie_id,))
    row = cursor.fetchone()

    if row is None:
        return jsonify({"error": "movie not found"}), 404

    movie = dict(row)
    return jsonify(movie)

@app.route("/movies")
def list_movies():
    db = get_db()
    cursor = db.execute("SELECT * FROM movies")
    rows = cursor.fetchall()

    movies = [dict(row) for row in rows]

    return jsonify(movies), 200

@app.patch("/movies/<int:movie_id>")
def update_movie(movie_id):
    data = request.get_json()

    if not data or "title" not in data:
        return jsonify({"error": "malformed request"}), 400

    db = get_db()
    cursor = db.execute(
        "UPDATE movies SET title = ? WHERE id = ?",
        (data["title"], movie_id)
    )
    db.commit()

    if cursor.rowcount == 0:
        # no movie with that id
        return jsonify({"error": "movie not found"}), 404

    # success: return the updated movie
    cursor = db.execute("SELECT * FROM movies WHERE id = ?", (movie_id,))
    row = cursor.fetchone()
    movie = dict(row)

    return jsonify(movie), 200

@app.delete("/movies/<int:movie_id>")
def delete_movie(movie_id):
    db = get_db()

    cursor = db.execute(
        "DELETE FROM movies WHERE id = ?",
        (movie_id,)
    )
    db.commit()

    if cursor.rowcount == 0:
        return jsonify({"error": "movie not found"}), 404

    return "", 204

@app.route("/movies", methods=["POST"])
def create_movie():
    data = request.get_json()

    # basic validation → 400 for bad input
    if not data or "title" not in data or "director_id" not in data:
        return jsonify({"error": "malformed request"}), 400

    db = get_db()

    title = data.get("title")
    year = data.get("year")  # optional is fine
    director_id = data.get("director_id")

    try:
        cur = db.execute(
            "INSERT INTO movies (title, year, director_id) VALUES (?, ?, ?)",
            (title, year, director_id),
        )
        db.commit()
    except sqlite3.IntegrityError:
        # UNIQUE(title, year) or bad foreign key → 409
        return jsonify({"error": "conflict"}), 409

    movie_id = cur.lastrowid
    new_movie = {
        "id": movie_id,
        "title": title,
        "year": year,
        "rating": None,
        "director_id": director_id,
    }
    return jsonify(new_movie), 201

@app.route("/directors/<int:director_id>/movies")
def get_director_with_movies(director_id):
    db = get_db()
    # get the director
    cursor = db.execute("SELECT * FROM directors WHERE id = ?", (director_id,))
    director_row = cursor.fetchone()

    if director_row is None:
        return jsonify({"error": "director not found"}), 404

    director = dict(director_row)

    # get that director's movies
    movies_cursor = db.execute(
        "SELECT * FROM movies WHERE director_id = ?",
        (director_id,)
    )
    movie_rows = movies_cursor.fetchall()
    movies = [dict(row) for row in movie_rows]

    # attach movies list
    director["movies"] = movies

    return jsonify(director), 200

if __name__ == "__main__":
    app.run(debug=True)
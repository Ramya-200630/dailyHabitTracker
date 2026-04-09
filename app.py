from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from datetime import date

app = Flask(__name__)

def get_db_connection():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

def create_table():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS habits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            habit_name TEXT NOT NULL,
            habit_date TEXT NOT NULL,
            status TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

create_table()

@app.route("/")
def index():
    today = date.today().strftime("%Y-%m-%d")
    conn = get_db_connection()
    habits = conn.execute("SELECT * FROM habits WHERE habit_date=?", (today,)).fetchall()
    conn.close()
    return render_template("index.html", habits=habits, today=today)

@app.route("/add", methods=["GET", "POST"])
def add_habit():
    today = date.today().strftime("%Y-%m-%d")
    if request.method == "POST":
        habit_name = request.form["habit_name"]
        habit_date = request.form["habit_date"]
        status = "Not Completed"

        conn = get_db_connection()
        conn.execute("INSERT INTO habits (habit_name, habit_date, status) VALUES (?, ?, ?)",
                     (habit_name, habit_date, status))
        conn.commit()
        conn.close()

        return redirect(url_for("index"))

    return render_template("add_habit.html", today=today)

@app.route("/complete/<int:id>")
def complete_habit(id):
    conn = get_db_connection()
    conn.execute("UPDATE habits SET status='Completed' WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for("index"))

@app.route("/update/<int:id>", methods=["GET", "POST"])
def update_habit(id):
    conn = get_db_connection()
    habit = conn.execute("SELECT * FROM habits WHERE id=?", (id,)).fetchone()

    if request.method == "POST":
        new_name = request.form["habit_name"]
        conn.execute("UPDATE habits SET habit_name=? WHERE id=?", (new_name, id))
        conn.commit()
        conn.close()
        return redirect(url_for("index"))

    conn.close()
    return render_template("update_habit.html", habit=habit)

@app.route("/delete/<int:id>")
def delete_habit(id):
    conn = get_db_connection()
    conn.execute("DELETE FROM habits WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=False)

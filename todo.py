from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

DATABASE = "todo.db"


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def create_table():
    conn = get_db()

    conn.execute("""
    CREATE TABLE IF NOT EXISTS tasks(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        priority TEXT,
        due_date TEXT,
        completed INTEGER DEFAULT 0
    )
    """)

    conn.commit()
    conn.close()


create_table()


@app.route("/")
def index():
    conn = get_db()
    tasks = conn.execute("SELECT * FROM tasks ORDER BY completed,due_date").fetchall()
    conn.close()
    return render_template("index.html", tasks=tasks)


@app.route("/add", methods=["POST"])
def add():
    title = request.form["title"]
    priority = request.form["priority"]
    due_date = request.form["due_date"]

    conn = get_db()

    conn.execute(
        "INSERT INTO tasks(title,priority,due_date) VALUES(?,?,?)",
        (title, priority, due_date),
    )

    conn.commit()
    conn.close()

    return redirect(url_for("index"))


@app.route("/delete/<int:id>")
def delete(id):
    conn = get_db()
    conn.execute("DELETE FROM tasks WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect(url_for("index"))


@app.route("/complete/<int:id>")
def complete(id):
    conn = get_db()

    task = conn.execute(
        "SELECT completed FROM tasks WHERE id=?", (id,)
    ).fetchone()

    new_status = 0 if task["completed"] else 1

    conn.execute(
        "UPDATE tasks SET completed=? WHERE id=?",
        (new_status, id),
    )

    conn.commit()
    conn.close()

    return redirect(url_for("index"))


@app.route("/edit/<int:id>")
def edit(id):
    conn = get_db()
    task = conn.execute(
        "SELECT * FROM tasks WHERE id=?", (id,)
    ).fetchone()
    conn.close()

    return render_template("edit.html", task=task)


@app.route("/update/<int:id>", methods=["POST"])
def update(id):

    title = request.form["title"]
    priority = request.form["priority"]
    due_date = request.form["due_date"]

    conn = get_db()

    conn.execute(
        """
        UPDATE tasks
        SET title=?,priority=?,due_date=?
        WHERE id=?
        """,
        (title, priority, due_date, id),
    )

    conn.commit()
    conn.close()

    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
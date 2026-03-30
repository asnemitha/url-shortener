from flask import Flask, request, redirect, render_template
import sqlite3
import string
import random
from urllib.parse import urlparse

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS urls
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  original TEXT,
                  short TEXT UNIQUE,
                  clicks INTEGER DEFAULT 0,
                  created_at TEXT)''')
    conn.commit()
    conn.close()

init_db()

def generate_short_code(length=6):
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(length))

def is_valid_url(url):
    parsed = urlparse(url)
    return all([parsed.scheme, parsed.netloc])

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        original = request.form["url"]

        if not is_valid_url(original):
            return "Invalid URL"

        conn = sqlite3.connect("database.db")
        c = conn.cursor()

        short = generate_short_code()
        while c.execute("SELECT * FROM urls WHERE short=?", (short,)).fetchone():
            short = generate_short_code()

        c.execute("INSERT INTO urls (original, short, created_at) VALUES (?, ?, datetime('now'))", (original, short))
        conn.commit()
        conn.close()

        return f"Short URL: http://127.0.0.1:5000/{short}"

    return render_template("index.html")

@app.route("/<short>")
def redirect_url(short):
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    result = c.execute("SELECT original, clicks FROM urls WHERE short=?", (short,)).fetchone()

    if result:
        original, clicks = result
        c.execute("UPDATE urls SET clicks=? WHERE short=?", (clicks + 1, short))
        conn.commit()
        conn.close()
        return redirect(original)

    return "URL not found"

@app.route("/dashboard")
def dashboard():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    data = c.execute("SELECT original, short, clicks, created_at FROM urls").fetchall()
    conn.close()

    return render_template("dashboard.html", data=data)

if __name__ == "__main__":
    app.run(debug=True)
import os
import sqlite3
import bcrypt
from flask import Flask, jsonify, redirect, render_template, request, session, url_for

app = Flask(__name__)
app.secret_key = "cse412-group30-key" 
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "database", "health_app_database.db")

def get_db():
    connect = sqlite3.connect(DB_PATH)
    connect.row_factory = sqlite3.Row         
    connect.execute("PRAGMA foreign_keys = ON")
    return connect

def get_states():
    conn = get_db()
    states = conn.execute("SELECT s_abbrev, s_name FROM state WHERE s_abbrev NOT IN ('US', 'NA') ORDER BY s_name").fetchall()
    conn.close()
    return states

@app.route("/")
def index():
    return render_template("index.html", states=get_states())

@app.route("/health_info")

def health_info():
    if "user_id" not in session:
        return redirect(url_for("index"))
    return render_template("health_info.html")

@app.route("/account")
def account():
    if "user_id" not in session:
        return redirect(url_for("index"))
    connect = get_db()
    user = connect.execute("SELECT u_username, u_email, s_name FROM user, state WHERE u_stateid = s_id AND u_id = ?",(session["user_id"],),).fetchone()
    connect.close()

    return render_template("account.html",user=user, states=get_states())


@app.route("/signup", methods=["POST"])
def signup():
    data = request.get_json()
    username= data.get("username")
    password= data.get("password")
    email= data.get("email")
    state= data.get("state")
    if not (username and password and email and state):
        return jsonify(error="Please fill in all fields."), 400
    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

    conn = get_db()
    try:
        cur = conn.execute(
            "INSERT INTO user (u_username, u_password, u_email, u_stateid) "
            "VALUES (?, ?, ?, (SELECT s_id FROM state WHERE s_abbrev = ?))",
            (username, hashed, email, state),
        )
        conn.commit()
    except sqlite3.IntegrityError:   
        return jsonify(error="An account with that email already exists."), 409
    finally:
        conn.close()
    session["user_id"] = cur.lastrowid   

    return jsonify(message="Account created!",redirect=url_for("health_info")), 201


@app.route("/login",methods=["POST"])
def login():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")
    if not (email and password):
        return jsonify(error="Please enter your email and password."), 400

    conn = get_db()
    user = conn.execute("SELECT u_id, u_password FROM user WHERE u_email = ?", (email,)).fetchone()
    conn.close()
    if user is None or not bcrypt.checkpw(password.encode(), user["u_password"].encode()):
        return jsonify(error="Incorrect email or password."), 401

    session["user_id"] = user["u_id"]
    return jsonify(message="Signed in!", redirect=url_for("health_info"))

@app.route("/logout", methods=["POST"])

def logout():
    session.clear()
    return jsonify(message="Logged out.", redirect=url_for("index"))

@app.route("/account/update", methods=["POST"])
def update_account():
    if "user_id" not in session:
        return jsonify(error="You must be logged in."), 401
    state = request.get_json().get("state")
    conn = get_db()
    state_row = conn.execute("SELECT s_id, s_name FROM state WHERE s_abbrev = ?", (state,)).fetchone()
    if state_row is None:
        conn.close()
        return jsonify(error="Please select a valid state."), 400

    conn.execute("UPDATE user SET u_stateid = ? WHERE u_id = ?", (state_row["s_id"], session["user_id"]))
    conn.commit()
    conn.close()

    return jsonify(message="Home state updated!", state_name=state_row["s_name"])


@app.route("/account/delete", methods=["POST"])

def delete_account():
    if "user_id" not in session:
        return jsonify(error="You must be logged in."), 401

    conn = get_db()
    conn.execute("DELETE FROM user WHERE u_id = ?", (session["user_id"],))
    conn.commit()
    conn.close()

    session.clear()
    return jsonify(message="Account deleted.", redirect=url_for("index"))


# [Search Routes]

@app.route("/search/air",methods=["POST"])
def search_air():
    if "user_id" not in session:
        return jsonify(error="You must be logged in."), 401
    data = request.get_json()
    mode = data.get("mode")
    state = (data.get("state") or "").strip().upper()
    year = (data.get("year") or "").strip()

    if mode in ("state", "both") and not state:
        return jsonify(error="Please enter a state abbreviation."), 400
    if mode in ("year", "both") and not year.isdigit():
        return jsonify(error="Please enter a full year (Ex: 2026)."), 400

    sql = ("SELECT s_abbrev, a_year, COUNT(a_id) AS monitors, "
    "AVG(a_ozonelevel) AS ozone, AVG(a_carbonmonoxide) AS co "
    "FROM state, airquality WHERE s_id = a_stateid")
    params = []
    if mode in("state", "both"):
        sql += " AND s_abbrev = ?"
        params.append(state)
    if mode in ("year", "both"):
        sql += " AND a_year = ?"
        params.append(int(year))
    sql += " GROUP BY s_abbrev, a_year ORDER BY ozone DESC LIMIT 5"

    conn = get_db()
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    if not rows:
        return jsonify(results="No air quality data found. (Our data covers 2026.)")

    lines = []
    for r in rows:
        ozone = f"{r['ozone']:.4f} ppm" if r["ozone"] is not None else "no monitor"
        co = f"{r['co']:.3f} ppm" if r["co"] is not None else "no monitor"
        lines.append(f"{r['s_abbrev']} {r['a_year']}: ozone {ozone}, carbon monoxide {co}, {r['monitors']} monitors")
    return jsonify(results="\n".join(lines))

@app.route("/search/chronic", methods=["POST"])
def search_chronic():
    if "user_id" not in session:
        return jsonify(error="You must be logged in."), 401
    data = request.get_json()
    mode = data.get("mode")
    state = (data.get("state") or "").strip().upper()
    start = (data.get("start_year") or "").strip()
    end = (data.get("end_year") or "").strip()
    topic = (data.get("topic") or "").strip()

    if mode in ("state", "all") and not state:
        return jsonify(error="Please enter a state abbreviation."), 400
    if mode in ("year", "all") and not (start.isdigit() and end.isdigit()):
        return jsonify(error="Please enter a start year and an end year (Ex: 2021 and 2023)."), 400
    if mode in ("topic", "all") and not topic:
        return jsonify(error="Please enter a topic (Ex: Asthma)."), 400

    sql = ("SELECT s_abbrev, c_startyear, c_question, c_datatype, c_datavalue, c_dataunit "
           "FROM state, chronicdisease WHERE s_id = c_stateid")
    params = []
    if mode in ("state", "all"):
        sql += " AND s_abbrev = ?"
        params.append(state)
    if mode in ("year", "all"):
        sql += " AND c_startyear BETWEEN ? AND ?"
        params += [int(start), int(end)]
    if mode in ("topic", "all"):
        sql += " AND c_topic = ? COLLATE NOCASE"
        params.append(topic)
    sql += " ORDER BY c_startyear DESC, s_abbrev, c_question LIMIT 5"

    conn = get_db()
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    if not rows:
        return jsonify(results="No chronic disease data found for that search.")

    lines = []
    for r in rows:
        lines.append(f"{r['s_abbrev']} {r['c_startyear']}: {r['c_question']} "
                     f"({r['c_datatype']}) = {r['c_datavalue']} {r['c_dataunit']}")
    return jsonify(results="\n".join(lines))
    

if __name__ == "__main__":
    app.run(debug=True)
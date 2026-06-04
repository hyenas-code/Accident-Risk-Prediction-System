from flask import Flask, render_template, request, redirect, session
import sqlite3
import joblib
import pandas as pd
from datetime import datetime
from database import init_db

app = Flask(__name__)
app.secret_key = "secret123"

init_db()

model = joblib.load("model.pkl")
df = pd.read_csv("accident_risk_dataset_5555.csv")

# ---------- AUTH ----------

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = request.form['username']
        pwd = request.form['password']

        conn = sqlite3.connect("database.db")
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?", (user, pwd))
        result = c.fetchone()
        conn.close()

        if result:
            session['user'] = user
            return redirect('/dashboard')
        else:
            return render_template("login.html", error="Invalid Credentials")

    return render_template("login.html")


@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        user = request.form['username']
        pwd = request.form['password']

        conn = sqlite3.connect("database.db")
        c = conn.cursor()
        c.execute("INSERT INTO users (username,password) VALUES (?,?)", (user, pwd))
        conn.commit()
        conn.close()

        return redirect('/')

    return render_template("signup.html")



import pandas as pd

@app.route('/parameters')
def parameters():
    if 'user' not in session:
        return redirect('/')

    # Accuracy
    with open("accuracy.txt") as f:
        acc = f.read()

    # Load classification report
    report_df = pd.read_csv("static/classification_report.csv")

    # Convert to HTML table
    report_table = report_df.to_html(classes="table table-bordered", index=False)

    return render_template("parameters.html",
                           accuracy=acc,
                           report_table=report_table)

# ---------- DASHBOARD ----------

@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect('/')

    risk_counts = df["risk"].value_counts().sort_index().tolist()

    with open("accuracy.txt") as f:
        acc = f.read()

    return render_template("dashboard.html",
                           accuracy=acc,
                           risk_data=risk_counts,
                           user=session['user'])

# ---------- PREDICT ----------

@app.route('/predict', methods=['POST'])
def predict():
    if 'user' not in session:
        return redirect('/')

    speed = float(request.form['speed'])
    traffic = float(request.form['traffic'])
    weather = int(request.form['weather'])
    road = int(request.form['road'])

    data = [speed, traffic, weather, road]
    pred = model.predict([data])[0]

    labels = ["Low Risk", "Medium Risk", "High Risk"]
    result = labels[pred]

    # Save to DB
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute('''
        INSERT INTO history (username,speed,traffic,weather,road,prediction,date_time)
        VALUES (?,?,?,?,?,?,?)
    ''', (session['user'], speed, traffic, weather, road, result, datetime.now()))
    conn.commit()
    conn.close()

    # Send result directly (NO redirect)
    risk_counts = df["risk"].value_counts().sort_index().tolist()

    with open("accuracy.txt") as f:
        acc = f.read()

    return render_template("dashboard.html",
                           prediction=result,
                           accuracy=acc,
                           risk_data=risk_counts,
                           user=session['user'])
# ---------- HISTORY ----------

@app.route('/history')
def history():
    if 'user' not in session:
        return redirect('/')

    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("SELECT * FROM history WHERE username=?", (session['user'],))
    data = c.fetchall()
    conn.close()

    return render_template("history.html", data=data)

# ---------- LOGOUT ----------

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/')

if __name__ == "__main__":
    app.run(debug=True)
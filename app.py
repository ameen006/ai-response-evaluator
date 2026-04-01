from flask import Flask, render_template, request, jsonify
import sqlite3
import datetime
import os

app = Flask(__name__)
DB = "evaluations.db"

def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS evaluations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        question TEXT NOT NULL,
        ai_response TEXT NOT NULL,
        accuracy_score INTEGER NOT NULL,
        clarity_score INTEGER NOT NULL,
        helpfulness_score INTEGER NOT NULL,
        feedback TEXT,
        evaluator TEXT,
        created_at TEXT NOT NULL
    )''')
    conn.commit()
    conn.close()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/submit', methods=['POST'])
def submit():
    data = request.json
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('''INSERT INTO evaluations 
        (question, ai_response, accuracy_score, clarity_score, helpfulness_score, feedback, evaluator, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
        (data['question'], data['ai_response'],
         data['accuracy'], data['clarity'], data['helpfulness'],
         data['feedback'], data['evaluator'],
         datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    conn.close()
    return jsonify({"status": "success", "message": "Evaluation saved!"})

@app.route('/results')
def results():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('''SELECT id, question, ai_response, accuracy_score, clarity_score, 
                 helpfulness_score, feedback, evaluator, created_at FROM evaluations ORDER BY id DESC''')
    rows = c.fetchall()
    conn.close()
    evaluations = []
    for r in rows:
        avg = round((r[3] + r[4] + r[5]) / 3, 1)
        evaluations.append({
            "id": r[0], "question": r[1], "ai_response": r[2],
            "accuracy": r[3], "clarity": r[4], "helpfulness": r[5],
            "feedback": r[6], "evaluator": r[7], "date": r[8], "average": avg
        })
    return jsonify(evaluations)

@app.route('/stats')
def stats():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('SELECT COUNT(*), AVG(accuracy_score), AVG(clarity_score), AVG(helpfulness_score) FROM evaluations')
    row = c.fetchone()
    conn.close()
    return jsonify({
        "total": row[0] or 0,
        "avg_accuracy": round(row[1] or 0, 1),
        "avg_clarity": round(row[2] or 0, 1),
        "avg_helpfulness": round(row[3] or 0, 1)
    })

if __name__ == '__main__':
    init_db()
    app.run(debug=True)

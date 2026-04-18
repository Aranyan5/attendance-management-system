from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'super_secret_key_change_in_production'

def get_db_connection():
    conn = sqlite3.connect('attendance.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username = ? AND password = ?', (username, password)).fetchone()
        conn.close()

        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            session['full_name'] = user['full_name']
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password', 'error')

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    attendance_records = []
    
    if session['role'] == 'Student':
        attendance_records = conn.execute(
            'SELECT a.date, a.course_name, a.status FROM attendance a WHERE a.student_id = ? ORDER BY a.date DESC',
            (session['user_id'],)
        ).fetchall()
    elif session['role'] == 'Faculty':
        attendance_records = conn.execute(
            'SELECT a.date, a.course_name, u.full_name as student_name, a.status FROM attendance a JOIN users u ON a.student_id = u.id ORDER BY a.date DESC'
        ).fetchall()
        
    conn.close()
    return render_template('dashboard.html', records=attendance_records)

@app.route('/mark_attendance', methods=['GET', 'POST'])
def mark_attendance():
    if 'user_id' not in session or session['role'] != 'Faculty':
        return redirect(url_for('dashboard'))

    conn = get_db_connection()
    students = conn.execute('SELECT * FROM users WHERE role = "Student"').fetchall()

    if request.method == 'POST':
        course_name = request.form['course_name']
        date = request.form['date']
        
        cursor = conn.cursor()
        for student in students:
            status = request.form.get(f'status_{student["id"]}')
            if status:
                cursor.execute(
                    'INSERT INTO attendance (course_name, date, student_id, status) VALUES (?, ?, ?, ?)',
                    (course_name, date, student['id'], status)
                )
        conn.commit()
        flash('Attendance marked successfully!', 'success')
        return redirect(url_for('dashboard'))

    conn.close()
    return render_template('mark_attendance.html', students=students, today=datetime.today().strftime('%Y-%m-%d'))

if __name__ == '__main__':
    app.run(debug=True)

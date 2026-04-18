import sqlite3

def init_db():
    conn = sqlite3.connect('attendance.db')
    cursor = conn.cursor()

    # Drop tables if they exist
    cursor.execute('DROP TABLE IF EXISTS attendance')
    cursor.execute('DROP TABLE IF EXISTS users')

    # Create users table
    cursor.execute('''
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            role TEXT NOT NULL,
            full_name TEXT NOT NULL
        )
    ''')

    # Create attendance table
    cursor.execute('''
        CREATE TABLE attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_name TEXT NOT NULL,
            date DATE NOT NULL,
            student_id INTEGER NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY (student_id) REFERENCES users(id)
        )
    ''')

    # Insert sample users
    users = [
        ('admin', 'admin123', 'Admin', 'System Administrator'),
        ('teacher', 'teach123', 'Faculty', 'John Doe'),
        ('student1', 'stu123', 'Student', 'Alice Smith'),
        ('student2', 'stu456', 'Student', 'Bob Johnson')
    ]
    cursor.executemany('INSERT INTO users (username, password, role, full_name) VALUES (?, ?, ?, ?)', users)

    conn.commit()
    conn.close()
    print("Database initialized successfully!")

if __name__ == '__main__':
    init_db()

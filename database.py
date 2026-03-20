print("🔵 database.py is running...")
import sqlite3

import os

# This creates database file in your project folder
DB_PATH = "campus_sync.db"

print("🚀 Starting database setup...")

def get_connection():
    """Get connection to SQLite database"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_database():
    """Create all tables if they don't exist"""
    print("📦 Connecting to database...")
    conn = get_connection()
    cursor = conn.cursor()
    
    # Create users table
    print("📁 Creating users table...")
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            full_name TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create subject attendance table
    print("📁 Creating subject_attendance table...")
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS subject_attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            subject_name TEXT NOT NULL,
            total_classes INTEGER DEFAULT 0,
            attended_classes INTEGER DEFAULT 0,
            FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
        )
    ''')
    
    # Create attendance adjustments table
    print("📁 Creating attendance_adjustments table...")
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS attendance_adjustments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            subject_id INTEGER,
            adjustment_type TEXT,
            start_date TEXT,
            end_date TEXT,
            reason TEXT,
            counts_as_present INTEGER DEFAULT 1,
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (subject_id) REFERENCES subject_attendance (id)
        )
    ''')
    
    # Create assignment tracker table
    print("📁 Creating assignment_tracker table...")
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS assignment_tracker (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            subject_id INTEGER NOT NULL,
            title TEXT,
            description TEXT,
            deadline TEXT,
            status TEXT DEFAULT 'pending',
            priority TEXT DEFAULT 'medium',
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (subject_id) REFERENCES subject_attendance (id)
        )
    ''')
    
    # Create exam schedule table
    print("📁 Creating exam_schedule table...")
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS exam_schedule (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            subject_id INTEGER NOT NULL,
            exam_type TEXT,
            exam_date TEXT,
            start_time TEXT,
            end_time TEXT,
            room TEXT,
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (subject_id) REFERENCES subject_attendance (id)
        )
    ''')
    
    # Create library records table
    print("📁 Creating library_records table...")
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS library_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            book_title TEXT,
            borrowed_date TEXT,
            due_date TEXT,
            fine_per_day REAL DEFAULT 1.00,
            status TEXT DEFAULT 'borrowed',
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    # Create reminder alerts table
    print("📁 Creating reminder_alerts table...")
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS reminder_alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT,
            description TEXT,
            reminder_date TEXT,
            is_completed INTEGER DEFAULT 0,
            reminder_type TEXT,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    conn.commit()
    conn.close()
    print("✅" + "="*50)
    print("✅ SUCCESS! All tables created successfully!")
    print("✅ Database file: campus_sync.db")
    print("✅" + "="*50)

def create_user(username, password, full_name):
    """Add a new user to database"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Hash the password (security!)
    import bcrypt
    salt = bcrypt.gensalt()
    password_hash = bcrypt.hashpw(password.encode('utf-8'), salt)
    
    try:
        cursor.execute('''
            INSERT INTO users (username, password_hash, full_name)
            VALUES (?, ?, ?)
        ''', (username, password_hash, full_name))
        conn.commit()
        return True
    except:
        # Username might already exist
        return False
    finally:
        conn.close()
def check_login(username, password):
    """Verify username and password"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Get user from database
    cursor.execute('''
        SELECT * FROM users WHERE username = ?
    ''', (username,))
    
    user = cursor.fetchone()
    conn.close()
    
    if user:
        # Check password
        import bcrypt
        stored_hash = user['password_hash']
        
        # Compare passwords
        if bcrypt.checkpw(password.encode('utf-8'), stored_hash):
            return user  # Login successful
        else:
            return None  # Wrong password
    else:
        return None  # User not found

# ============= ATTENDANCE FUNCTIONS =============

def add_subject(user_id, subject_name):
    """Add a new subject for user"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO subject_attendance (user_id, subject_name)
        VALUES (?, ?)
    ''', (user_id, subject_name))
    
    conn.commit()
    subject_id = cursor.lastrowid
    conn.close()
    return subject_id

def get_subjects(user_id):
    """Get all subjects for a user"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT * FROM subject_attendance 
        WHERE user_id = ?
        ORDER BY subject_name
    ''', (user_id,))
    
    subjects = cursor.fetchall()
    conn.close()
    return subjects

def mark_attendance(subject_id, attended):
    """Mark a class as attended (1) or missed (0)"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # First, get current values
    cursor.execute('''
        SELECT total_classes, attended_classes 
        FROM subject_attendance 
        WHERE id = ?
    ''', (subject_id,))
    
    subject = cursor.fetchone()
    
    if subject:
        total = subject['total_classes'] + 1
        attended_count = subject['attended_classes']
        
        if attended == 1:  # Marked as present
            attended_count += 1
        
        # Update the record
        cursor.execute('''
            UPDATE subject_attendance 
            SET total_classes = ?, attended_classes = ?
            WHERE id = ?
        ''', (total, attended_count, subject_id))
        
        conn.commit()
    
    conn.close()
    return True

def add_attendance_adjustment(user_id, subject_id, adj_type, start_date, end_date, reason, counts_as_present):
    """Add medical leave, event, teacher leave, etc."""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO attendance_adjustments 
        (user_id, subject_id, adjustment_type, start_date, end_date, reason, counts_as_present)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (user_id, subject_id, adj_type, start_date, end_date, reason, counts_as_present))
    
    conn.commit()
    conn.close()
    
    # If this adjustment counts as present, update attendance
    if counts_as_present == 1 and subject_id:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE subject_attendance 
            SET attended_classes = attended_classes + 1
            WHERE id = ?
        ''', (subject_id,))
        
        conn.commit()
        conn.close()
    
    return True

def calculate_attendance_percentage(subject):
    """Calculate actual attendance % considering adjustments"""
    # Basic percentage from subject table
    if subject['total_classes'] == 0:
        return 0
    
    # Start with regular attendance
    effective_attended = subject['attended_classes']
    effective_total = subject['total_classes']
    
    # We'll subtract teacher leaves from total later
    # For now, simple calculation
    return (effective_attended / effective_total) * 100

def get_bunk_prediction(subject, target_percent=75):
    """Calculate how many classes can be bunked"""
    if subject['total_classes'] == 0:
        return 0
    
    current_percent = calculate_attendance_percentage(subject)
    
    if current_percent < target_percent:
        # Need to attend more
        needed = (target_percent * subject['total_classes'] - 100 * subject['attended_classes']) / (100 - target_percent)
        return f"⚠️ Need to attend {needed:.0f} more classes to reach {target_percent}%"
    else:
        # Can bunk some
        can_bunk = (subject['attended_classes'] * 100 - target_percent * subject['total_classes']) / target_percent
        return f"✅ You can bunk {can_bunk:.0f} classes and still maintain {target_percent}%"

# ============= ASSIGNMENT FUNCTIONS =============

def add_assignment(user_id, subject_id, title, description, deadline, priority):
    """Add a new assignment"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO assignment_tracker 
        (user_id, subject_id, title, description, deadline, priority)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (user_id, subject_id, title, description, deadline, priority))
    
    conn.commit()
    conn.close()
    return True

def get_assignments(user_id, filter_status="all"):
    """Get assignments for user"""
    conn = get_connection()
    cursor = conn.cursor()
    
    if filter_status == "pending":
        cursor.execute('''
            SELECT a.*, s.subject_name 
            FROM assignment_tracker a
            JOIN subject_attendance s ON a.subject_id = s.id
            WHERE a.user_id = ? AND a.status = 'pending'
            ORDER BY a.deadline
        ''', (user_id,))
    elif filter_status == "completed":
        cursor.execute('''
            SELECT a.*, s.subject_name 
            FROM assignment_tracker a
            JOIN subject_attendance s ON a.subject_id = s.id
            WHERE a.user_id = ? AND a.status = 'completed'
            ORDER BY a.deadline
        ''', (user_id,))
    else:
        cursor.execute('''
            SELECT a.*, s.subject_name 
            FROM assignment_tracker a
            JOIN subject_attendance s ON a.subject_id = s.id
            WHERE a.user_id = ?
            ORDER BY a.deadline
        ''', (user_id,))
    
    assignments = cursor.fetchall()
    conn.close()
    return assignments

def update_assignment_status(assignment_id, status):
    """Mark assignment as completed/pending"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        UPDATE assignment_tracker 
        SET status = ?
        WHERE id = ?
    ''', (status, assignment_id))
    
    conn.commit()
    conn.close()
    return True

def delete_assignment(assignment_id):
    """Delete an assignment"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('DELETE FROM assignment_tracker WHERE id = ?', (assignment_id,))
    
    conn.commit()
    conn.close()
    return True

def days_until_deadline(deadline_str):
    """Calculate days left until deadline"""
    from datetime import datetime
    
    try:
        deadline = datetime.strptime(deadline_str, "%Y-%m-%d")
        today = datetime.now()
        days_left = (deadline - today).days
        
        if days_left < 0:
            return f"⚠️ OVERDUE by {abs(days_left)} days"
        elif days_left == 0:
            return "🔥 DUE TODAY!"
        else:
            return f"⏳ {days_left} days left"
    except:
        return "📅 Date format error"

# ============= EXAM FUNCTIONS =============

def add_exam(user_id, subject_id, exam_type, exam_date, start_time, end_time, room):
    """Add a new exam"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO exam_schedule 
        (user_id, subject_id, exam_type, exam_date, start_time, end_time, room)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (user_id, subject_id, exam_type, exam_date, start_time, end_time, room))
    
    conn.commit()
    conn.close()
    return True

def get_exams(user_id, filter_by="upcoming"):
    """Get exams for user"""
    from datetime import date
    conn = get_connection()
    cursor = conn.cursor()
    
    today = date.today().isoformat()
    
    if filter_by == "upcoming":
        # Show future exams
        cursor.execute('''
            SELECT e.*, s.subject_name 
            FROM exam_schedule e
            JOIN subject_attendance s ON e.subject_id = s.id
            WHERE e.user_id = ? AND e.exam_date >= ?
            ORDER BY e.exam_date
        ''', (user_id, today))
    elif filter_by == "past":
        # Show past exams
        cursor.execute('''
            SELECT e.*, s.subject_name 
            FROM exam_schedule e
            JOIN subject_attendance s ON e.subject_id = s.id
            WHERE e.user_id = ? AND e.exam_date < ?
            ORDER BY e.exam_date DESC
        ''', (user_id, today))
    else:
        # Show all
        cursor.execute('''
            SELECT e.*, s.subject_name 
            FROM exam_schedule e
            JOIN subject_attendance s ON e.subject_id = s.id
            WHERE e.user_id = ?
            ORDER BY e.exam_date
        ''', (user_id,))
    
    exams = cursor.fetchall()
    conn.close()
    return exams

def delete_exam(exam_id):
    """Delete an exam"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('DELETE FROM exam_schedule WHERE id = ?', (exam_id,))
    
    conn.commit()
    conn.close()
    return True

def days_until_exam(exam_date_str):
    """Calculate days until exam"""
    from datetime import datetime
    
    try:
        exam_date = datetime.strptime(exam_date_str, "%Y-%m-%d")
        today = datetime.now()
        days_left = (exam_date - today).days
        
        if days_left < 0:
            return "✅ Completed"
        elif days_left == 0:
            return "🔥 TODAY!"
        elif days_left == 1:
            return "⚠️ TOMORROW!"
        elif days_left <= 7:
            return f"⏰ {days_left} days left (Soon!)"
        else:
            return f"📅 {days_left} days left"
    except:
        return "📅 Date format error"
# ============= LIBRARY FUNCTIONS =============

def add_book(user_id, book_title, borrowed_date, due_date=None, fine_per_day=2.00):
    """Add a borrowed book with 14-day default issue period"""
    conn = get_connection()
    cursor = conn.cursor()
    
    # If due date not provided, calculate 14 days from borrowed date
    if not due_date:
        from datetime import datetime, timedelta
        borrowed = datetime.strptime(borrowed_date, "%Y-%m-%d")
        due = borrowed + timedelta(days=14)
        due_date = due.strftime("%Y-%m-%d")
        print(f"📅 Due date set to: {due_date} (14 days issue period)")
    
    cursor.execute('''
        INSERT INTO library_records 
        (user_id, book_title, borrowed_date, due_date, fine_per_day, status)
        VALUES (?, ?, ?, ?, ?, 'borrowed')
    ''', (user_id, book_title, borrowed_date, due_date, fine_per_day))
    
    conn.commit()
    conn.close()
    return True

def get_books(user_id, filter_by="borrowed"):
    """Get books for user"""
    from datetime import date
    conn = get_connection()
    cursor = conn.cursor()
    
    if filter_by == "borrowed":
        cursor.execute('''
            SELECT * FROM library_records 
            WHERE user_id = ? AND status = 'borrowed'
            ORDER BY due_date
        ''', (user_id,))
    elif filter_by == "returned":
        cursor.execute('''
            SELECT * FROM library_records 
            WHERE user_id = ? AND status = 'returned'
            ORDER BY due_date DESC
        ''', (user_id,))
    else:
        cursor.execute('''
            SELECT * FROM library_records 
            WHERE user_id = ?
            ORDER BY due_date
        ''', (user_id,))
    
    books = cursor.fetchall()
    conn.close()
    return books

def return_book(book_id):
    """Mark book as returned"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        UPDATE library_records 
        SET status = 'returned'
        WHERE id = ?
    ''', (book_id,))
    
    conn.commit()
    conn.close()
    return True

def delete_book(book_id):
    """Delete a book record"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('DELETE FROM library_records WHERE id = ?', (book_id,))
    
    conn.commit()
    conn.close()
    return True

def calculate_fine(due_date_str, fine_per_day=2.00):
    """Calculate fine for late return (₹2 per day default)"""
    from datetime import date
    from datetime import datetime
    
    try:
        due_date = datetime.strptime(due_date_str, "%Y-%m-%d").date()
        today = date.today()
        
        if today > due_date:
            days_late = (today - due_date).days
            fine = days_late * fine_per_day
            return fine, days_late
        else:
            return 0, 0
    except:
        return 0, 0

def get_book_status(book):
    """Get status of book with fine if late"""
    from datetime import date
    from datetime import datetime
    
    if book['status'] == 'returned':
        return "✅ Returned"
    
    try:
        due_date = datetime.strptime(book['due_date'], "%Y-%m-%d").date()
        today = date.today()
        
        if today > due_date:
            days_late = (today - due_date).days
            fine = days_late * book['fine_per_day']
            return f"⚠️ OVERDUE by {days_late} days (Fine: ₹{fine:.2f})"
        else:
            days_left = (due_date - today).days
            if days_left <= 2:
                return f"⏰ Due in {days_left} days!"
            else:
                return f"📖 Due in {days_left} days"
    except:
        return "📅 Date error"

def get_days_remaining(due_date_str):
    """Calculate days remaining until due date"""
    from datetime import date
    from datetime import datetime
    
    try:
        due_date = datetime.strptime(due_date_str, "%Y-%m-%d").date()
        today = date.today()
        days_left = (due_date - today).days
        return days_left
    except:
        return 0

def is_book_overdue(due_date_str):
    """Check if book is overdue"""
    from datetime import date
    from datetime import datetime
    
    try:
        due_date = datetime.strptime(due_date_str, "%Y-%m-%d").date()
        today = date.today()
        return today > due_date
    except:
        return False
    
# ============= REMINDER FUNCTIONS =============

def add_reminder(user_id, title, description, reminder_date, reminder_type="custom"):
    """Add a new reminder"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO reminder_alerts 
        (user_id, title, description, reminder_date, reminder_type, is_completed)
        VALUES (?, ?, ?, ?, ?, 0)
    ''', (user_id, title, description, reminder_date, reminder_type))
    
    conn.commit()
    conn.close()
    return True

def get_reminders(user_id, filter_by="pending"):
    """Get reminders for user"""
    from datetime import date
    conn = get_connection()
    cursor = conn.cursor()
    
    today = date.today().isoformat()
    
    if filter_by == "pending":
        cursor.execute('''
            SELECT * FROM reminder_alerts 
            WHERE user_id = ? AND is_completed = 0
            ORDER BY reminder_date
        ''', (user_id,))
    elif filter_by == "completed":
        cursor.execute('''
            SELECT * FROM reminder_alerts 
            WHERE user_id = ? AND is_completed = 1
            ORDER BY reminder_date DESC
        ''', (user_id,))
    elif filter_by == "today":
        cursor.execute('''
            SELECT * FROM reminder_alerts 
            WHERE user_id = ? AND reminder_date = ? AND is_completed = 0
            ORDER BY reminder_date
        ''', (user_id, today))
    else:
        cursor.execute('''
            SELECT * FROM reminder_alerts 
            WHERE user_id = ?
            ORDER BY reminder_date
        ''', (user_id,))
    
    reminders = cursor.fetchall()
    conn.close()
    return reminders

def mark_reminder_completed(reminder_id):
    """Mark reminder as completed"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        UPDATE reminder_alerts 
        SET is_completed = 1
        WHERE id = ?
    ''', (reminder_id,))
    
    conn.commit()
    conn.close()
    return True

def delete_reminder(reminder_id):
    """Delete a reminder"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('DELETE FROM reminder_alerts WHERE id = ?', (reminder_id,))
    
    conn.commit()
    conn.close()
    return True

def check_upcoming_deadlines(user_id):
    """Auto-generate reminders for upcoming deadlines"""
    from datetime import date, datetime, timedelta
    
    today = date.today()
    next_week = today + timedelta(days=7)
    
    conn = get_connection()
    cursor = conn.cursor()
    
    # Check assignments due in next 7 days
    cursor.execute('''
        SELECT a.*, s.subject_name 
        FROM assignment_tracker a
        JOIN subject_attendance s ON a.subject_id = s.id
        WHERE a.user_id = ? AND a.status = 'pending' 
        AND a.deadline BETWEEN ? AND ?
    ''', (user_id, today.isoformat(), next_week.isoformat()))
    
    assignments = cursor.fetchall()
    
    # Create reminders for assignments
    for ass in assignments:
        # Check if reminder already exists
        cursor.execute('''
            SELECT * FROM reminder_alerts 
            WHERE user_id = ? AND title = ? AND reminder_type = 'assignment' AND is_completed = 0
        ''', (user_id, f"Assignment: {ass['title']}"))
        
        if not cursor.fetchone():
            days_left = (datetime.strptime(ass['deadline'], "%Y-%m-%d").date() - today).days
            if days_left == 0:
                desc = f"⚠️ DUE TODAY: {ass['subject_name']}"
            elif days_left == 1:
                desc = f"⚠️ DUE TOMORROW: {ass['subject_name']}"
            else:
                desc = f"📝 Due in {days_left} days: {ass['subject_name']}"
            
            cursor.execute('''
                INSERT INTO reminder_alerts (user_id, title, description, reminder_date, reminder_type)
                VALUES (?, ?, ?, ?, 'assignment')
            ''', (user_id, f"Assignment: {ass['title']}", desc, ass['deadline']))
    
    # Check exams in next 7 days
    cursor.execute('''
        SELECT e.*, s.subject_name 
        FROM exam_schedule e
        JOIN subject_attendance s ON e.subject_id = s.id
        WHERE e.user_id = ? AND e.exam_date BETWEEN ? AND ?
    ''', (user_id, today.isoformat(), next_week.isoformat()))
    
    exams = cursor.fetchall()
    
    # Create reminders for exams
    for ex in exams:
        cursor.execute('''
            SELECT * FROM reminder_alerts 
            WHERE user_id = ? AND title = ? AND reminder_type = 'exam' AND is_completed = 0
        ''', (user_id, f"Exam: {ex['subject_name']}"))
        
        if not cursor.fetchone():
            days_left = (datetime.strptime(ex['exam_date'], "%Y-%m-%d").date() - today).days
            if days_left == 0:
                desc = f"🔥 EXAM TODAY: {ex['subject_name']} at {ex['start_time']} in {ex['room']}"
            elif days_left == 1:
                desc = f"⚠️ EXAM TOMORROW: {ex['subject_name']} at {ex['start_time']}"
            else:
                desc = f"📚 Exam in {days_left} days: {ex['subject_name']}"
            
            cursor.execute('''
                INSERT INTO reminder_alerts (user_id, title, description, reminder_date, reminder_type)
                VALUES (?, ?, ?, ?, 'exam')
            ''', (user_id, f"Exam: {ex['subject_name']}", desc, ex['exam_date']))
    
    # Check library books due in next 3 days
    cursor.execute('''
        SELECT * FROM library_records 
        WHERE user_id = ? AND status = 'borrowed' 
        AND due_date BETWEEN ? AND ?
    ''', (user_id, today.isoformat(), (today + timedelta(days=3)).isoformat()))
    
    books = cursor.fetchall()
    
    # Create reminders for books
    for book in books:
        cursor.execute('''
            SELECT * FROM reminder_alerts 
            WHERE user_id = ? AND title = ? AND reminder_type = 'library' AND is_completed = 0
        ''', (user_id, f"Book: {book['book_title']}"))
        
        if not cursor.fetchone():
            days_left = (datetime.strptime(book['due_date'], "%Y-%m-%d").date() - today).days
            if days_left == 0:
                desc = f"⚠️ BOOK DUE TODAY: {book['book_title']} (Fine ₹2/day after today)"
            elif days_left == 1:
                desc = f"⚠️ Book due tomorrow: {book['book_title']}"
            else:
                desc = f"📖 Book due in {days_left} days: {book['book_title']}"
            
            cursor.execute('''
                INSERT INTO reminder_alerts (user_id, title, description, reminder_date, reminder_type)
                VALUES (?, ?, ?, ?, 'library')
            ''', (user_id, f"Book: {book['book_title']}", desc, book['due_date']))
    
    conn.commit()
    conn.close()
    return True

def get_reminder_status(reminder):
    """Get status of reminder with urgency"""
    from datetime import date, datetime
    
    try:
        reminder_date = datetime.strptime(reminder['reminder_date'], "%Y-%m-%d").date()
        today = date.today()
        days_left = (reminder_date - today).days
        
        if reminder['is_completed'] == 1:
            return "✅ Completed"
        elif days_left < 0:
            return "❌ Overdue"
        elif days_left == 0:
            return "🔥 TODAY!"
        elif days_left == 1:
            return "⚠️ Tomorrow!"
        elif days_left <= 3:
            return f"⏰ {days_left} days left"
        else:
            return f"⏳ {days_left} days left"
    except:
        return "📅 Date error"
        
# Run this when file is executed
if __name__ == "__main__":
    init_database()
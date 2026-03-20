import streamlit as st
import database as db
from datetime import date, datetime, timedelta
import pandas as pd

# Page configuration
st.set_page_config(
    page_title="Campus Sync",
    page_icon="🎓",
    layout="wide"
)

# Initialize session state
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.user_id = None
    st.session_state.username = None
    st.session_state.full_name = None

# Title
st.title("🎓 Campus Sync - College Life Manager")

# Sidebar
with st.sidebar:
    st.markdown("## 📚 Navigation")
    
    if st.session_state.logged_in:
        st.success(f"Welcome, {st.session_state.full_name}!")
        
        menu = st.radio(
            "Go to:",
            ["Dashboard", "Attendance", "Assignments", "Exams", "Library", "Reminders", "Logout"]
        )
    else:
        menu = st.radio(
            "Go to:",
            ["Login", "Register"]
        )

# ============= LOGIN PAGE =============
if not st.session_state.logged_in:
    if menu == "Login":
        st.header("🔐 Login")
        
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submit = st.form_submit_button("Login")
            
            if submit:
                user = db.check_login(username, password)
                if user:
                    st.session_state.logged_in = True
                    st.session_state.user_id = user['id']
                    st.session_state.username = user['username']
                    st.session_state.full_name = user['full_name']
                    st.success("Login successful!")
                    st.rerun()
                else:
                    st.error("Invalid username or password")
    
    elif menu == "Register":
        st.header("📝 Register New Account")
        
        with st.form("register_form"):
            username = st.text_input("Choose Username")
            password = st.text_input("Choose Password", type="password")
            full_name = st.text_input("Your Full Name")
            submit = st.form_submit_button("Register")
            
            if submit:
                if username and password and full_name:
                    success = db.create_user(username, password, full_name)
                    if success:
                        st.success("Registration successful! Please login.")
                    else:
                        st.error("Username already exists!")
                else:
                    st.warning("Please fill all fields")

# ============= MAIN APP (LOGGED IN) =============
else:
    # ============= DASHBOARD =============
    if menu == "Dashboard":
        st.header(f"👋 Welcome, {st.session_state.full_name}!")
        
        # Stats cards
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            subjects = db.get_subjects(st.session_state.user_id)
            st.metric("📚 Subjects", len(subjects))
        
        with col2:
            assignments = db.get_assignments(st.session_state.user_id, "pending")
            st.metric("📝 Pending Assignments", len(assignments))
        
        with col3:
            exams = db.get_exams(st.session_state.user_id, "upcoming")
            st.metric("📅 Upcoming Exams", len(exams))
        
        with col4:
            books = db.get_books(st.session_state.user_id, "borrowed")
            st.metric("📖 Borrowed Books", len(books))
        
        # Today's reminders
        st.subheader("🔥 Today's Reminders")
        db.check_upcoming_deadlines(st.session_state.user_id)
        reminders = db.get_reminders(st.session_state.user_id, "today")
        
        if reminders:
            for r in reminders:
                st.info(f"⏰ {r['title']}: {r['description']}")
        else:
            st.success("No reminders for today! 🎉")
        
        # Quick stats table
        st.subheader("📊 Attendance Snapshot")
        if subjects:
            data = []
            for s in subjects:
                percent = db.calculate_attendance_percentage(s)
                data.append({"Subject": s['subject_name'], "Attendance %": f"{percent:.1f}%"})
            st.table(data)

    # ============= ATTENDANCE =============
    elif menu == "Attendance":
        st.header("📊 Attendance Tracker")
        
        # Add new subject
        with st.expander("➕ Add New Subject"):
            with st.form("add_subject"):
                subject_name = st.text_input("Subject Name")
                submit = st.form_submit_button("Add Subject")
                if submit and subject_name:
                    db.add_subject(st.session_state.user_id, subject_name)
                    st.success(f"✅ Added {subject_name}")
                    st.rerun()
        
        # View subjects
        subjects = db.get_subjects(st.session_state.user_id)
        if not subjects:
            st.info("No subjects yet. Add one above!")
        else:
            for subject in subjects:
                with st.container():
                    st.markdown(f"### 📖 {subject['subject_name']}")
                    
                    # Display stats
                    col1, col2, col3 = st.columns([1,1,2])
                    with col1:
                        st.write(f"**Total:** {subject['total_classes']}")
                        st.write(f"**Attended:** {subject['attended_classes']}")
                    with col2:
                        percent = db.calculate_attendance_percentage(subject)
                        if percent >= 75:
                            st.success(f"**Attendance:** {percent:.1f}% ✅")
                        elif percent >= 60:
                            st.warning(f"**Attendance:** {percent:.1f}% ⚠️")
                        else:
                            st.error(f"**Attendance:** {percent:.1f}% ❌")
                    
                    # Buttons
                    with col3:
                        # Mark Attendance Button
                        with st.popover("✅ Mark Today's Attendance"):
                            present = st.radio("Were you present?", ["Yes", "No"], key=f"radio_{subject['id']}")
                            if st.button("Submit", key=f"submit_{subject['id']}"):
                                db.mark_attendance(subject['id'], 1 if present == "Yes" else 0)
                                st.success("Attendance marked!")
                                st.rerun()
                        
                        # Medical/Event Leave Button
                        with st.popover("🏥 Medical/Event Leave"):
                            st.write("**📋 Attendance Adjustments**")
                            adj_type = st.selectbox(
                                "Adjustment Type",
                                ["Medical Leave", "College Event", "Teacher Leave", "Holiday"],
                                key=f"adj_type_{subject['id']}"
                            )
                            start_date = st.date_input("Start Date", key=f"start_{subject['id']}")
                            end_date = st.date_input("End Date", key=f"end_{subject['id']}")
                            reason = st.text_input("Reason", key=f"reason_{subject['id']}")
                            
                            counts_as_present = adj_type in ["Medical Leave", "College Event"]
                            if counts_as_present:
                                st.info("✅ Counts as PRESENT")
                            else:
                                st.warning("⚠️ Does NOT count as present")
                            
                            if st.button("Add Adjustment", key=f"add_adj_{subject['id']}"):
                                adj_type_db = adj_type.lower().replace(" ", "_")
                                db.add_attendance_adjustment(
                                    st.session_state.user_id,
                                    subject['id'],
                                    adj_type_db,
                                    start_date.isoformat(),
                                    end_date.isoformat(),
                                    reason,
                                    1 if counts_as_present else 0
                                )
                                st.success("✅ Adjustment added!")
                                st.rerun()
                        
                        # Bunk Calculator
                        if st.button(f"🔢 Bunk Calculator", key=f"bunk_{subject['id']}"):
                            result = db.get_bunk_prediction(subject)
                            st.info(result)
                    
                    st.divider()

    # ============= ASSIGNMENTS =============
    elif menu == "Assignments":
        st.header("📝 Assignment Manager")
        
        # Add new assignment
        with st.expander("➕ Add New Assignment"):
            subjects = db.get_subjects(st.session_state.user_id)
            if not subjects:
                st.warning("No subjects found. Add subjects in Attendance page first!")
            else:
                with st.form("add_assignment"):
                    subject_options = {s['id']: s['subject_name'] for s in subjects}
                    subject_id = st.selectbox("Subject", options=list(subject_options.keys()), format_func=lambda x: subject_options[x])
                    title = st.text_input("Assignment Title")
                    description = st.text_area("Description (optional)")
                    deadline = st.date_input("Deadline")
                    priority = st.selectbox("Priority", ["high", "medium", "low"])
                    
                    if st.form_submit_button("Add Assignment"):
                        if title:
                            db.add_assignment(st.session_state.user_id, subject_id, title, description, deadline.isoformat(), priority)
                            st.success("✅ Assignment added!")
                            st.rerun()
        
        # View assignments
        tab1, tab2, tab3 = st.tabs(["⏳ Pending", "✅ Completed", "📋 All"])
        
        with tab1:
            assignments = db.get_assignments(st.session_state.user_id, "pending")
            if not assignments:
                st.info("No pending assignments! 🎉")
            else:
                for a in assignments:
                    days_left = db.days_until_deadline(a['deadline'])
                    priority_emoji = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(a['priority'], "⚪")
                    
                    with st.container():
                        col1, col2, col3 = st.columns([3,1,1])
                        with col1:
                            st.write(f"**{priority_emoji} {a['title']}**")
                            st.write(f"📚 {a['subject_name']}")
                            st.write(f"📅 Deadline: {a['deadline']} ({days_left})")
                        with col2:
                            if st.button(f"✅ Complete", key=f"complete_{a['id']}"):
                                db.update_assignment_status(a['id'], "completed")
                                st.rerun()
                        with col3:
                            if st.button(f"🗑️ Delete", key=f"del_assign_{a['id']}"):
                                db.delete_assignment(a['id'])
                                st.rerun()
                        st.divider()
        
        with tab2:
            assignments = db.get_assignments(st.session_state.user_id, "completed")
            if not assignments:
                st.info("No completed assignments yet.")
            else:
                for a in assignments:
                    st.write(f"✅ **{a['title']}** - {a['subject_name']} (Due: {a['deadline']})")
        
        with tab3:
            assignments = db.get_assignments(st.session_state.user_id, "all")
            if not assignments:
                st.info("No assignments yet.")
            else:
                for a in assignments:
                    status = "✅" if a['status'] == 'completed' else "⏳"
                    st.write(f"{status} **{a['title']}** - {a['subject_name']} (Due: {a['deadline']})")

    # ============= EXAMS =============
    elif menu == "Exams":
        st.header("📚 Exam Schedule")
        
        # Add new exam
        with st.expander("➕ Add New Exam"):
            subjects = db.get_subjects(st.session_state.user_id)
            if not subjects:
                st.warning("No subjects found. Add subjects in Attendance page first!")
            else:
                with st.form("add_exam"):
                    subject_options = {s['id']: s['subject_name'] for s in subjects}
                    subject_id = st.selectbox("Subject", options=list(subject_options.keys()), format_func=lambda x: subject_options[x])
                    exam_type = st.selectbox("Exam Type", ["midterm", "final", "quiz", "internal"])
                    exam_date = st.date_input("Exam Date")
                    start_time = st.time_input("Start Time")
                    end_time = st.time_input("End Time")
                    room = st.text_input("Room Number")
                    
                    if st.form_submit_button("Add Exam"):
                        db.add_exam(st.session_state.user_id, subject_id, exam_type, exam_date.isoformat(), 
                                   start_time.strftime("%H:%M"), end_time.strftime("%H:%M"), room)
                        st.success("✅ Exam added!")
                        st.rerun()
        
        # View exams
        tab1, tab2 = st.tabs(["📅 Upcoming Exams", "📜 Past Exams"])
        
        with tab1:
            exams = db.get_exams(st.session_state.user_id, "upcoming")
            if not exams:
                st.success("No upcoming exams! 🎉")
            else:
                for e in exams:
                    days_left = db.days_until_exam(e['exam_date'])
                    type_emoji = {"midterm": "📝", "final": "📚", "quiz": "📋", "internal": "🔬"}.get(e['exam_type'], "📅")
                    
                    with st.container():
                        st.write(f"**{type_emoji} {e['subject_name']} - {e['exam_type'].upper()}**")
                        st.write(f"📅 Date: {e['exam_date']} ({days_left})")
                        st.write(f"⏰ Time: {e['start_time']} to {e['end_time']}")
                        st.write(f"🏠 Room: {e['room']}")
                        if st.button(f"🗑️ Delete", key=f"del_exam_{e['id']}"):
                            db.delete_exam(e['id'])
                            st.rerun()
                        st.divider()
        
        with tab2:
            exams = db.get_exams(st.session_state.user_id, "past")
            if not exams:
                st.info("No past exams.")
            else:
                for e in exams:
                    st.write(f"✅ **{e['subject_name']}** - {e['exam_type']} on {e['exam_date']}")

    # ============= LIBRARY =============
    elif menu == "Library":
        st.header("📖 Library Records")
        st.caption("📋 Rules: 14-day issue period | ₹2 fine per day late")
        
        # Borrow new book
        with st.expander("➕ Borrow New Book"):
            with st.form("borrow_book"):
                book_title = st.text_input("Book Title")
                borrowed_date = st.date_input("Borrowed Date", value=date.today())
                due_date = st.date_input("Due Date (leave empty for auto 14 days)", value=None)
                st.info("💰 Fine: ₹2 per day if returned late")
                
                if st.form_submit_button("Borrow Book"):
                    if book_title:
                        due = due_date.isoformat() if due_date else None
                        db.add_book(st.session_state.user_id, book_title, borrowed_date.isoformat(), due, 2.00)
                        st.success("✅ Book added!")
                        st.rerun()
        
        # Tabs for borrowed, returned, fines
        tab1, tab2, tab3 = st.tabs(["📖 Borrowed", "📜 Returned", "💰 Fines"])
        
        with tab1:
            books = db.get_books(st.session_state.user_id, "borrowed")
            if not books:
                st.info("No borrowed books.")
            else:
                for b in books:
                    days_left = db.get_days_remaining(b['due_date'])
                    fine, days_late = db.calculate_fine(b['due_date'], 2.00)
                    
                    with st.container():
                        col1, col2, col3 = st.columns([2,1,1])
                        with col1:
                            st.write(f"**📖 {b['book_title']}**")
                            st.write(f"Borrowed: {b['borrowed_date']}")
                            st.write(f"Due: {b['due_date']}")
                        with col2:
                            if days_late > 0:
                                st.error(f"⚠️ OVERDUE by {days_late} days\nFine: ₹{fine:.2f}")
                            else:
                                st.success(f"✅ {days_left} days remaining")
                        with col3:
                            if fine > 0:
                                if st.button(f"Pay ₹{fine:.2f} & Return", key=f"pay_{b['id']}"):
                                    db.return_book(b['id'])
                                    st.rerun()
                            else:
                                if st.button(f"Return", key=f"return_{b['id']}"):
                                    db.return_book(b['id'])
                                    st.rerun()
                        st.divider()
        
        with tab2:
            books = db.get_books(st.session_state.user_id, "returned")
            if not books:
                st.info("No returned books.")
            else:
                for b in books:
                    st.write(f"✅ **{b['book_title']}** - Borrowed: {b['borrowed_date']} - Returned")
        
        with tab3:
            books = db.get_books(st.session_state.user_id, "borrowed")
            total_fine = 0
            for b in books:
                fine, days = db.calculate_fine(b['due_date'], 2.00)
                if fine > 0:
                    st.warning(f"⚠️ {b['book_title']}: {days} days late - Fine: ₹{fine:.2f}")
                    total_fine += fine
                else:
                    st.success(f"✅ {b['book_title']}: On time")
            st.markdown(f"### 💰 **Total Fine Payable: ₹{total_fine:.2f}**")

    # ============= REMINDERS =============
    elif menu == "Reminders":
        st.header("⏰ Reminder Alerts")
        
        # Add custom reminder
        with st.expander("➕ Add Custom Reminder"):
            with st.form("add_reminder"):
                title = st.text_input("Reminder Title")
                description = st.text_input("Description")
                reminder_date = st.date_input("Reminder Date")
                reminder_type = st.selectbox("Type", ["assignment", "exam", "library", "event", "custom"])
                
                if st.form_submit_button("Add Reminder"):
                    if title:
                        db.add_reminder(st.session_state.user_id, title, description, reminder_date.isoformat(), reminder_type)
                        st.success("✅ Reminder added!")
                        st.rerun()
        
        # Auto-generate reminders button
        with st.expander("🔄 Auto-Generate Reminders"):
            if st.button("Check Deadlines"):
                db.check_upcoming_deadlines(st.session_state.user_id)
                st.success("Reminders generated for upcoming deadlines!")
                st.rerun()
        
        # Tabs for pending and completed reminders
        tab1, tab2 = st.tabs(["⏳ Pending", "✅ Completed"])
        
        with tab1:
            reminders = db.get_reminders(st.session_state.user_id, "pending")
            if not reminders:
                st.success("No pending reminders! 🎉")
            else:
                for r in reminders:
                    status = db.get_reminder_status(r)
                    type_emoji = {"assignment": "📝", "exam": "📚", "library": "📖", "event": "🎉", "custom": "⏰"}.get(r['reminder_type'], "⏰")
                    
                    with st.container():
                        col1, col2, col3 = st.columns([3,1,1])
                        with col1:
                            st.write(f"**{type_emoji} {r['title']}**")
                            st.write(f"{r['description']}")
                            st.write(f"📅 {r['reminder_date']} ({status})")
                        with col2:
                            if st.button(f"✓ Complete", key=f"complete_rem_{r['id']}"):
                                db.mark_reminder_completed(r['id'])
                                st.rerun()
                        with col3:
                            if st.button(f"🗑️ Delete", key=f"del_rem_{r['id']}"):
                                db.delete_reminder(r['id'])
                                st.rerun()
                        st.divider()
        
        with tab2:
            reminders = db.get_reminders(st.session_state.user_id, "completed")
            if not reminders:
                st.info("No completed reminders.")
            else:
                for r in reminders:
                    st.write(f"✅ **{r['title']}** - {r['reminder_date']}")

    # ============= LOGOUT =============
    elif menu == "Logout":
        st.session_state.logged_in = False
        st.session_state.user_id = None
        st.session_state.username = None
        st.session_state.full_name = None
        st.success("Logged out successfully!")
        st.rerun()
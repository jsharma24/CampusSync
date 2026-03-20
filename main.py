import database
from datetime import date, datetime, timedelta
import bcrypt

def main_menu():
    """Display main menu"""
    print("\n" + "="*50)
    print("         CAMPUS SYNC - College Manager")
    print("="*50)
    print("1. 👤 Register")
    print("2. 🔑 Login")
    print("3. ❌ Exit")
    print("="*50)
    
    choice = input("Enter your choice (1-3): ")
    return choice

def register():
    """Handle new user registration"""
    print("\n" + "-"*40)
    print("📝 NEW USER REGISTRATION")
    print("-"*40)
    
    # Get user details
    username = input("Choose username: ")
    password = input("Choose password: ")
    full_name = input("Enter your full name: ")
    
    # Try to create user
    success = database.create_user(username, password, full_name)
    
    if success:
        print("\n✅ Registration successful! You can now login.")
    else:
        print("\n❌ Registration failed! Username might already exist.")

def login():
    """Handle user login"""
    print("\n" + "-"*40)
    print("🔐 USER LOGIN")
    print("-"*40)
    
    username = input("Username: ")
    password = input("Password: ")
    
    # Check login
    user = database.check_login(username, password)
    
    if user:
        print("\n✅ Login successful!")
        print(f"👋 Welcome back, {user['full_name']}!")
        # After login, show main features menu
        after_login_menu(user)
    else:
        print("\n❌ Login failed! Wrong username or password.")

def after_login_menu(user):
    """Show menu after successful login"""
    while True:
        print("\n" + "="*50)
        print(f"         Welcome {user['full_name']}!")
                # Check for today's reminders
        today_reminders = database.get_reminders(user['id'], "today")
        if today_reminders:
            print(f"\n🔥 You have {len(today_reminders)} reminder(s) for today!")
        else:
            print("\n✅ No reminders for today.")
        print("="*50)
        print("1. 📊 Attendance Tracker")
        print("2. 📝 Assignment Manager")
        print("3. 📚 Exam Schedule")
        print("4. 📖 Library Records")
        print("5. ⏰ Reminder Alerts")
        print("6. 🚪 Logout")
        print("="*50)
        
        choice = input("Enter your choice (1-6): ")
        
        if choice == "1":
            attendance_menu(user['id'])
        elif choice == "2":
            assignment_menu(user['id'])
        elif choice == "3":
            exam_menu(user['id'])
        elif choice == "4":
            library_menu(user['id'])
        elif choice == "5":
            reminder_menu(user['id'])
        elif choice == "6":
            print("\n👋 Logging out...")
            break
        else:
            print("\n❌ Invalid choice!")

def attendance_menu(user_id):
    """Attendance tracking menu"""
    while True:
        print("\n" + "-"*40)
        print("📊 ATTENDANCE TRACKER")
        print("-"*40)
        print("1. ➕ Add New Subject")
        print("2. 📋 View All Subjects")
        print("3. ✅ Mark Attendance")
        print("4. 📈 View Attendance %")
        print("5. 🔢 Bunk Calculator")
        print("6. 🏥 Add Medical/Event Leave")
        print("7. 🔙 Back to Main Menu")
        print("-"*40)
        
        choice = input("Enter your choice (1-7): ")
        
        if choice == "1":
            # Add new subject
            name = input("Enter subject name: ")
            subject_id = database.add_subject(user_id, name)
            print(f"✅ Subject '{name}' added successfully!")
            
        elif choice == "2":
            # View all subjects
            subjects = database.get_subjects(user_id)
            if not subjects:
                print("📭 No subjects yet. Add one first!")
            else:
                print("\n📚 Your Subjects:")
                for s in subjects:
                    print(f"   {s['id']}. {s['subject_name']} - Total: {s['total_classes']}, Attended: {s['attended_classes']}")
                    
        elif choice == "3":
            # Mark attendance
            subjects = database.get_subjects(user_id)
            if not subjects:
                print("📭 No subjects yet. Add one first!")
                continue
                
            print("\nSelect subject:")
            for s in subjects:
                print(f"   {s['id']}. {s['subject_name']}")
            
            try:
                sub_id = int(input("Enter subject ID: "))
                present = input("Present? (y/n): ").lower()
                attended = 1 if present == 'y' else 0
                
                database.mark_attendance(sub_id, attended)
                print("✅ Attendance marked!")
            except:
                print("❌ Invalid input!")
                
        elif choice == "4":
            # View attendance percentages
            subjects = database.get_subjects(user_id)
            if not subjects:
                print("📭 No subjects yet. Add one first!")
                continue
                
            print("\n📈 Attendance Percentages:")
            for s in subjects:
                percent = database.calculate_attendance_percentage(s)
                if percent >= 75:
                    status = "✅ Safe"
                elif percent >= 60:
                    status = "⚠️ Warning"
                else:
                    status = "❌ Risk"
                    
                print(f"   {s['subject_name']}: {percent:.1f}% - {status}")
                
        elif choice == "5":
            # Bunk calculator
            subjects = database.get_subjects(user_id)
            if not subjects:
                print("📭 No subjects yet. Add one first!")
                continue
                
            print("\nSelect subject:")
            for s in subjects:
                print(f"   {s['id']}. {s['subject_name']}")
            
            try:
                sub_id = int(input("Enter subject ID: "))
                target = input("Target percentage? (default 75): ")
                target = int(target) if target else 75
                
                for s in subjects:
                    if s['id'] == sub_id:
                        result = database.get_bunk_prediction(s, target)
                        print(result)
                        break
            except:
                print("❌ Invalid input!")
                
        elif choice == "6":
            # Add adjustment (medical/event)
            subjects = database.get_subjects(user_id)
            
            print("\nAdjustment Type:")
            print("1. 🏥 Medical Leave")
            print("2. 🎉 College Event")
            print("3. 👨‍🏫 Teacher Leave")
            print("4. 🌧️ Holiday")
            
            adj_choice = input("Choose type (1-4): ")
            adj_types = {
                "1": "medical",
                "2": "event",
                "3": "teacher_leave",
                "4": "holiday"
            }
            adj_type = adj_types.get(adj_choice, "other")
            
            # Does this count as present?
            counts = 1 if adj_type in ["medical", "event"] else 0
            
            if subjects:
                print("\nSelect subject (or 0 for all):")
                for s in subjects:
                    print(f"   {s['id']}. {s['subject_name']}")
                sub_id = input("Enter subject ID: ")
                sub_id = int(sub_id) if sub_id.isdigit() and int(sub_id) > 0 else None
            else:
                sub_id = None
            
            start = input("Start date (YYYY-MM-DD): ")
            end = input("End date (YYYY-MM-DD): ")
            reason = input("Reason: ")
            
            database.add_attendance_adjustment(user_id, sub_id, adj_type, start, end, reason, counts)
            print("✅ Adjustment added!")
            
        elif choice == "7":
            print("🔙 Returning to main menu...")
            break
        else:
            print("❌ Invalid choice!")

def assignment_menu(user_id):
    """Assignment management menu"""
    while True:
        print("\n" + "-"*40)
        print("📝 ASSIGNMENT MANAGER")
        print("-"*40)
        print("1. ➕ Add New Assignment")
        print("2. 📋 View All Assignments")
        print("3. ⏳ View Pending Only")
        print("4. ✅ View Completed")
        print("5. ✓ Mark as Completed")
        print("6. ❌ Delete Assignment")
        print("7. 🔙 Back to Main Menu")
        print("-"*40)
        
        choice = input("Enter your choice (1-7): ")
        
        if choice == "1":
            # Add new assignment
            subjects = database.get_subjects(user_id)
            if not subjects:
                print("📭 No subjects yet. Add subjects in Attendance menu first!")
                continue
            
            print("\nSelect subject:")
            for s in subjects:
                print(f"   {s['id']}. {s['subject_name']}")
            
            try:
                sub_id = int(input("Enter subject ID: "))
                title = input("Assignment title: ")
                desc = input("Description (optional): ")
                deadline = input("Deadline (YYYY-MM-DD): ")
                
                print("\nPriority:")
                print("   1. 🔴 High")
                print("   2. 🟡 Medium")
                print("   3. 🟢 Low")
                p_choice = input("Choose priority (1-3): ")
                
                priority_map = {"1": "high", "2": "medium", "3": "low"}
                priority = priority_map.get(p_choice, "medium")
                
                database.add_assignment(user_id, sub_id, title, desc, deadline, priority)
                print("✅ Assignment added!")
            except Exception as e:
                print(f"❌ Error: {e}")
                
        elif choice == "2":
            # View all assignments
            assignments = database.get_assignments(user_id, "all")
            if not assignments:
                print("📭 No assignments yet!")
            else:
                print("\n📋 ALL ASSIGNMENTS:")
                for a in assignments:
                    status_icon = "✅" if a['status'] == 'completed' else "⏳"
                    priority_icon = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(a['priority'], "⚪")
                    days_left = database.days_until_deadline(a['deadline'])
                    
                    print(f"\n   {status_icon} ID: {a['id']} - {a['title']}")
                    print(f"      Subject: {a['subject_name']}")
                    print(f"      Priority: {priority_icon} {a['priority'].upper()}")
                    print(f"      Deadline: {a['deadline']} ({days_left})")
                    if a['description']:
                        print(f"      Notes: {a['description']}")
                        
        elif choice == "3":
            # View pending only
            assignments = database.get_assignments(user_id, "pending")
            if not assignments:
                print("📭 No pending assignments! 🎉")
            else:
                print("\n⏳ PENDING ASSIGNMENTS:")
                for a in assignments:
                    priority_icon = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(a['priority'], "⚪")
                    days_left = database.days_until_deadline(a['deadline'])
                    
                    print(f"\n   ID: {a['id']} - {a['title']}")
                    print(f"      Subject: {a['subject_name']}")
                    print(f"      Priority: {priority_icon} {a['priority'].upper()}")
                    print(f"      Deadline: {a['deadline']} ({days_left})")
                    
        elif choice == "4":
            # View completed
            assignments = database.get_assignments(user_id, "completed")
            if not assignments:
                print("📭 No completed assignments yet. Get working! 💪")
            else:
                print("\n✅ COMPLETED ASSIGNMENTS:")
                for a in assignments:
                    print(f"   ✅ ID: {a['id']} - {a['title']} ({a['subject_name']})")
                    
        elif choice == "5":
            # Mark as completed
            assignments = database.get_assignments(user_id, "pending")
            if not assignments:
                print("📭 No pending assignments to mark!")
                continue
            
            print("\nPending assignments:")
            for a in assignments:
                print(f"   ID: {a['id']} - {a['title']} ({a['subject_name']})")
            
            try:
                a_id = int(input("Enter assignment ID to mark completed: "))
                database.update_assignment_status(a_id, "completed")
                print("✅ Assignment marked as completed!")
            except:
                print("❌ Invalid ID!")
                
        elif choice == "6":
            # Delete assignment
            assignments = database.get_assignments(user_id, "all")
            if not assignments:
                print("📭 No assignments to delete!")
                continue
            
            print("\nAll assignments:")
            for a in assignments:
                status = "✅" if a['status'] == 'completed' else "⏳"
                print(f"   {status} ID: {a['id']} - {a['title']}")
            
            try:
                a_id = int(input("Enter assignment ID to delete: "))
                confirm = input("Are you sure? (y/n): ").lower()
                if confirm == 'y':
                    database.delete_assignment(a_id)
                    print("✅ Assignment deleted!")
            except:
                print("❌ Invalid ID!")
                
        elif choice == "7":
            print("🔙 Returning to main menu...")
            break
        else:
            print("❌ Invalid choice!")

def handle_choice(choice):
    """Handle user menu choice"""
    if choice == "1":
        register()
    elif choice == "2":
        login()
    elif choice == "3":
        print("\n👋 Goodbye!")
        return False
    else:
        print("\n❌ Invalid choice! Please try again.")
    return True
def exam_menu(user_id):
    """Exam schedule menu"""
    while True:
        print("\n" + "-"*40)
        print("📚 EXAM SCHEDULE")
        print("-"*40)
        print("1. ➕ Add New Exam")
        print("2. 📋 View Upcoming Exams")
        print("3. 📜 View Past Exams")
        print("4. 📅 View All Exams")
        print("5. ❌ Delete Exam")
        print("6. 🔙 Back to Main Menu")
        print("-"*40)
        
        choice = input("Enter your choice (1-6): ")
        
        if choice == "1":
            # Add new exam
            subjects = database.get_subjects(user_id)
            if not subjects:
                print("📭 No subjects yet. Add subjects in Attendance menu first!")
                continue
            
            print("\nSelect subject:")
            for s in subjects:
                print(f"   {s['id']}. {s['subject_name']}")
            
            try:
                sub_id = int(input("Enter subject ID: "))
                
                print("\nExam type:")
                print("   1. 📝 Midterm")
                print("   2. 📚 Final")
                print("   3. 📋 Quiz")
                print("   4. 🔬 Internal")
                t_choice = input("Choose type (1-4): ")
                
                exam_types = {
                    "1": "midterm",
                    "2": "final", 
                    "3": "quiz",
                    "4": "internal"
                }
                exam_type = exam_types.get(t_choice, "exam")
                
                exam_date = input("Exam date (YYYY-MM-DD): ")
                start_time = input("Start time (HH:MM, 24hr format): ")
                end_time = input("End time (HH:MM, 24hr format): ")
                room = input("Room number/location: ")
                
                database.add_exam(user_id, sub_id, exam_type, exam_date, start_time, end_time, room)
                print("✅ Exam added!")
            except Exception as e:
                print(f"❌ Error: {e}")
                
        elif choice == "2":
            # View upcoming exams
            exams = database.get_exams(user_id, "upcoming")
            if not exams:
                print("🎉 No upcoming exams! Enjoy your break!")
            else:
                print("\n📋 UPCOMING EXAMS:")
                for e in exams:
                    days_left = database.days_until_exam(e['exam_date'])
                    
                    # Add emoji based on exam type
                    type_emoji = {
                        "midterm": "📝", 
                        "final": "📚", 
                        "quiz": "📋",
                        "internal": "🔬"
                    }.get(e['exam_type'], "📅")
                    
                    print(f"\n   {type_emoji} {e['subject_name']} - {e['exam_type'].upper()}")
                    print(f"      Date: {e['exam_date']} ({days_left})")
                    print(f"      Time: {e['start_time']} to {e['end_time']}")
                    print(f"      Room: {e['room']}")
                    
        elif choice == "3":
            # View past exams
            exams = database.get_exams(user_id, "past")
            if not exams:
                print("📭 No past exams yet.")
            else:
                print("\n📜 PAST EXAMS:")
                for e in exams:
                    print(f"\n   ✅ {e['subject_name']} - {e['exam_type']}")
                    print(f"      Date: {e['exam_date']}")
                    print(f"      Room: {e['room']}")
                    
        elif choice == "4":
            # View all exams
            exams = database.get_exams(user_id, "all")
            if not exams:
                print("📭 No exams scheduled.")
            else:
                print("\n📅 ALL EXAMS:")
                for e in exams:
                    status = "✅" if e['exam_date'] < date.today().isoformat() else "⏳"
                    print(f"\n   {status} {e['subject_name']} - {e['exam_type']}")
                    print(f"      Date: {e['exam_date']}")
                    print(f"      Time: {e['start_time']} to {e['end_time']}")
                    print(f"      Room: {e['room']}")
                    
        elif choice == "5":
            # Delete exam
            exams = database.get_exams(user_id, "all")
            if not exams:
                print("📭 No exams to delete!")
                continue
            
            print("\nAll exams:")
            for e in exams:
                print(f"   ID: {e['id']} - {e['subject_name']} ({e['exam_date']})")
            
            try:
                e_id = int(input("Enter exam ID to delete: "))
                confirm = input("Are you sure? (y/n): ").lower()
                if confirm == 'y':
                    database.delete_exam(e_id)
                    print("✅ Exam deleted!")
            except:
                print("❌ Invalid ID!")
                
        elif choice == "6":
            print("🔙 Returning to main menu...")
            break
        else:
            print("❌ Invalid choice!")
def library_menu(user_id):
    """Library records menu with ₹2 fine and 14-day issue period"""
    while True:
        print("\n" + "-"*40)
        print("📖 LIBRARY RECORDS")
        print("-"*40)
        print("1. ➕ Borrow New Book")
        print("2. 📋 View Borrowed Books")
        print("3. ✅ Return a Book")
        print("4. 📜 View Returned Books")
        print("5. 💰 Check Fines (₹2/day)")
        print("6. ❌ Delete Record")
        print("7. 🔙 Back to Main Menu")
        print("-"*40)
        
        choice = input("Enter your choice (1-7): ")
        
        if choice == "1":
            # Borrow new book with 14-day rule
            print("\n➕ BORROW NEW BOOK")
            print("📋 College Library Rules:")
            print("   • Issue period: 14 days")
            print("   • Fine: ₹2 per day late")
            print("-"*30)
            
            title = input("Book title: ")
            borrowed = input("Borrowed date (YYYY-MM-DD) [Enter for today]: ")
            
            if not borrowed:
                from datetime import date
                borrowed = date.today().isoformat()
                print(f"📅 Using today's date: {borrowed}")
            
            # Ask for due date (optional)
            due = input("Due date (YYYY-MM-DD) [Enter for auto 14 days]: ")
            
            # Fine is fixed at ₹2
            fine = 2.00
            print(f"💰 Fine per day: ₹{fine}")
            
            database.add_book(user_id, title, borrowed, due if due else None, fine)
            print("✅ Book added to your library!")
            
        elif choice == "2":
            # View borrowed books
            books = database.get_books(user_id, "borrowed")
            if not books:
                print("📭 No borrowed books. Visit library! 📚")
            else:
                print("\n📋 CURRENTLY BORROWED BOOKS:")
                for b in books:
                    status = database.get_book_status(b)
                    days_left = database.get_days_remaining(b['due_date'])
                    fine, days_late = database.calculate_fine(b['due_date'], 2.00)
                    
                    print(f"\n   📖 ID: {b['id']} - {b['book_title']}")
                    print(f"      Borrowed: {b['borrowed_date']}")
                    print(f"      Due: {b['due_date']}")
                    
                    if days_late > 0:
                        print(f"      Status: ⚠️ OVERDUE by {days_late} days")
                        print(f"      Fine so far: ₹{fine:.2f}")
                    else:
                        print(f"      Status: ✅ {days_left} days remaining")
                    
        elif choice == "3":
            # Return a book
            books = database.get_books(user_id, "borrowed")
            if not books:
                print("📭 No books to return!")
                continue
            
            print("\n📋 Books to return:")
            for b in books:
                days_left = database.get_days_remaining(b['due_date'])
                if days_left < 0:
                    print(f"   ⚠️ ID: {b['id']} - {b['book_title']} (OVERDUE by {abs(days_left)} days)")
                else:
                    print(f"   📖 ID: {b['id']} - {b['book_title']} ({days_left} days left)")
            
            try:
                b_id = int(input("\nEnter book ID to return: "))
                
                # Check for fine before returning
                for b in books:
                    if b['id'] == b_id:
                        fine, days = database.calculate_fine(b['due_date'], 2.00)
                        if fine > 0:
                            print(f"\n⚠️ Book is {days} days late!")
                            print(f"💰 Fine amount to pay: ₹{fine:.2f} (₹2 × {days} days)")
                            confirm = input("Pay fine and return? (y/n): ").lower()
                            if confirm != 'y':
                                print("❌ Return cancelled")
                                break
                            else:
                                print(f"✅ Fine of ₹{fine:.2f} paid")
                        else:
                            print(f"✅ No fine, book returned on time")
                
                database.return_book(b_id)
                print("✅ Book marked as returned!")
            except Exception as e:
                print(f"❌ Invalid ID! {e}")
                
        elif choice == "4":
            # View returned books
            books = database.get_books(user_id, "returned")
            if not books:
                print("📭 No returned books yet.")
            else:
                print("\n📜 RETURNED BOOKS:")
                for b in books:
                    print(f"\n   ✅ {b['book_title']}")
                    print(f"      Borrowed: {b['borrowed_date']}")
                    print(f"      Due: {b['due_date']}")
                    print(f"      Returned: ✓")
                    
        elif choice == "5":
            # Check fines (₹2 per day)
            books = database.get_books(user_id, "borrowed")
            if not books:
                print("📭 No borrowed books. No fines! ✅")
            else:
                total_fine = 0
                print("\n💰 FINE SUMMARY (₹2 per day):")
                print("-"*30)
                
                for b in books:
                    fine, days = database.calculate_fine(b['due_date'], 2.00)
                    days_left = database.get_days_remaining(b['due_date'])
                    
                    if fine > 0:
                        print(f"\n   ⚠️ {b['book_title']}")
                        print(f"      Due: {b['due_date']} ({days} days late)")
                        print(f"      Fine: ₹{fine:.2f} (₹2 × {days} days)")
                        total_fine += fine
                    else:
                        print(f"\n   ✅ {b['book_title']}")
                        print(f"      Due: {b['due_date']} ({days_left} days left)")
                        print(f"      Fine: ₹0 (on time)")
                
                print("-"*30)
                print(f"\n   💰 TOTAL FINE PAYABLE: ₹{total_fine:.2f}")
                
                if total_fine > 0:
                    print("\n   ⚠️ Please return overdue books to avoid more fines!")
                
        elif choice == "6":
            # Delete book record
            books = database.get_books(user_id, "all")
            if not books:
                print("📭 No books to delete!")
                continue
            
            print("\nAll books:")
            for b in books:
                status = "✅" if b['status'] == 'returned' else "📖"
                fine, days = database.calculate_fine(b['due_date'], 2.00)
                if fine > 0 and b['status'] == 'borrowed':
                    status = "⚠️"
                print(f"   {status} ID: {b['id']} - {b['book_title']} ({b['status']})")
            
            try:
                b_id = int(input("Enter book ID to delete: "))
                
                # Check if book has unpaid fine
                for b in books:
                    if b['id'] == b_id:
                        fine, days = database.calculate_fine(b['due_date'], 2.00)
                        if fine > 0 and b['status'] == 'borrowed':
                            print(f"⚠️ This book has an unpaid fine of ₹{fine:.2f}")
                            confirm = input("Delete anyway? (y/n): ").lower()
                            if confirm != 'y':
                                print("❌ Deletion cancelled")
                                return
                
                confirm = input("Are you sure? (y/n): ").lower()
                if confirm == 'y':
                    database.delete_book(b_id)
                    print("✅ Book record deleted!")
            except:
                print("❌ Invalid ID!")
                
        elif choice == "7":
            print("🔙 Returning to main menu...")
            break
        else:
            print("❌ Invalid choice!")
def reminder_menu(user_id):
    """Reminder alerts menu"""
    while True:
        print("\n" + "-"*40)
        print("⏰ REMINDER ALERTS")
        print("-"*40)
        print("1. ➕ Add Custom Reminder")
        print("2. 📋 View All Pending Reminders")
        print("3. 🔥 View Today's Reminders")
        print("4. ✅ View Completed Reminders")
        print("5. ✓ Mark Reminder as Completed")
        print("6. 🔄 Auto-Generate Deadlines")
        print("7. ❌ Delete Reminder")
        print("8. 🔙 Back to Main Menu")
        print("-"*40)
        
        choice = input("Enter your choice (1-8): ")
        
        if choice == "1":
            # Add custom reminder
            print("\n➕ ADD CUSTOM REMINDER")
            title = input("Reminder title: ")
            desc = input("Description: ")
            reminder_date = input("Date (YYYY-MM-DD): ")
            
            print("\nReminder type:")
            print("   1. 📝 Assignment")
            print("   2. 📚 Exam")
            print("   3. 📖 Library")
            print("   4. 🎉 Event")
            print("   5. ⚡ Other")
            
            t_choice = input("Choose type (1-5): ")
            type_map = {
                "1": "assignment",
                "2": "exam", 
                "3": "library",
                "4": "event",
                "5": "custom"
            }
            r_type = type_map.get(t_choice, "custom")
            
            database.add_reminder(user_id, title, desc, reminder_date, r_type)
            print("✅ Reminder added!")
            
        elif choice == "2":
            # View pending reminders
            reminders = database.get_reminders(user_id, "pending")
            if not reminders:
                print("🎉 No pending reminders! You're all caught up!")
            else:
                print("\n📋 PENDING REMINDERS:")
                for r in reminders:
                    status = database.get_reminder_status(r)
                    
                    # Type emoji
                    type_emoji = {
                        "assignment": "📝",
                        "exam": "📚",
                        "library": "📖",
                        "event": "🎉",
                        "custom": "⏰"
                    }.get(r['reminder_type'], "⏰")
                    
                    print(f"\n   {type_emoji} ID: {r['id']} - {r['title']}")
                    print(f"      {r['description']}")
                    print(f"      Date: {r['reminder_date']} ({status})")
                    
        elif choice == "3":
            # View today's reminders
            reminders = database.get_reminders(user_id, "today")
            if not reminders:
                print("🎉 No reminders for today! Enjoy your day!")
            else:
                print("\n🔥 TODAY'S REMINDERS:")
                for r in reminders:
                    type_emoji = {
                        "assignment": "📝",
                        "exam": "📚",
                        "library": "📖",
                        "event": "🎉",
                        "custom": "⏰"
                    }.get(r['reminder_type'], "⏰")
                    
                    print(f"\n   {type_emoji} {r['title']}")
                    print(f"      {r['description']}")
                    
        elif choice == "4":
            # View completed reminders
            reminders = database.get_reminders(user_id, "completed")
            if not reminders:
                print("📭 No completed reminders yet.")
            else:
                print("\n✅ COMPLETED REMINDERS:")
                for r in reminders:
                    print(f"\n   ✅ {r['title']} - {r['reminder_date']}")
                    
        elif choice == "5":
            # Mark reminder as completed
            reminders = database.get_reminders(user_id, "pending")
            if not reminders:
                print("📭 No pending reminders to mark!")
                continue
            
            print("\nPending reminders:")
            for r in reminders:
                print(f"   ID: {r['id']} - {r['title']} ({r['reminder_date']})")
            
            try:
                r_id = int(input("Enter reminder ID to mark completed: "))
                database.mark_reminder_completed(r_id)
                print("✅ Reminder marked as completed!")
            except:
                print("❌ Invalid ID!")
                
        elif choice == "6":
            # Auto-generate deadlines
            print("🔄 Checking for upcoming deadlines...")
            database.check_upcoming_deadlines(user_id)
            print("✅ Auto-reminders generated for:")
            print("   • Assignments due in 7 days")
            print("   • Exams in next 7 days")
            print("   • Library books due in 3 days")
            
        elif choice == "7":
            # Delete reminder
            reminders = database.get_reminders(user_id, "all")
            if not reminders:
                print("📭 No reminders to delete!")
                continue
            
            print("\nAll reminders:")
            for r in reminders:
                status = "✅" if r['is_completed'] == 1 else "⏳"
                print(f"   {status} ID: {r['id']} - {r['title']}")
            
            try:
                r_id = int(input("Enter reminder ID to delete: "))
                confirm = input("Are you sure? (y/n): ").lower()
                if confirm == 'y':
                    database.delete_reminder(r_id)
                    print("✅ Reminder deleted!")
            except:
                print("❌ Invalid ID!")
                
        elif choice == "8":
            print("🔙 Returning to main menu...")
            break
        else:
            print("❌ Invalid choice!")

# Main program loop
if __name__ == "__main__":
    print("🚀 Starting Campus Sync...")
    database.init_database()
    
    running = True
    while running:
        choice = main_menu()
        running = handle_choice(choice)
    
    print("\n📁 Database saved at: campus_sync.db")
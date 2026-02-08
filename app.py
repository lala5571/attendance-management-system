from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import date
import os

# ------------------ Initialize App ------------------
app = Flask(__name__)
app.secret_key = 'secret123'

# ------------------ Database Setup ------------------
basedir = os.path.abspath(os.path.dirname(__file__))
db_path = os.path.join(basedir, 'instance', 'attendance.db')
os.makedirs(os.path.join(basedir, 'instance'), exist_ok=True)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + db_path
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# ------------------ Models ------------------
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    reg_no = db.Column(db.String(50), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # admin / teacher / student
    password = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(20), default='active')

class Class(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    teacher_id = db.Column(db.Integer, db.ForeignKey('user.id'))

class StudentClass(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    class_id = db.Column(db.Integer, db.ForeignKey('class.id'))

class Attendance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    class_id = db.Column(db.Integer, db.ForeignKey('class.id'))
    date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(10), nullable=False)  # Present / Absent

# ------------------ Routes ------------------

@app.route('/')
def home():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        reg_no = request.form['reg_no']
        password = request.form['password']
        user = User.query.filter_by(reg_no=reg_no, password=password).first()
        if user:
            if user.role == 'admin':
                return redirect(url_for('admin_dashboard'))
            elif user.role == 'teacher':
                return redirect(url_for('teacher_dashboard'))
            else:
                return redirect(url_for('student_dashboard', student_id=user.id))
        else:
            flash('Invalid login credentials!')
    return render_template('login.html')

@app.route('/logout')
def logout():
    flash('Logged out successfully!')
    return redirect(url_for('login'))

# ------------------ Admin Routes ------------------
@app.route('/admin_dashboard')
def admin_dashboard():
    users = User.query.all()
    return render_template('admin_dashboard.html', users=users)

@app.route('/add_user', methods=['GET', 'POST'])
def add_user():
    if request.method == 'POST':
        reg_no = request.form['reg_no']
        name = request.form['name']
        role = request.form['role']
        password = request.form['password']
        new_user = User(reg_no=reg_no, name=name, role=role, password=password)
        db.session.add(new_user)
        db.session.commit()
        flash('User added successfully!')
        return redirect(url_for('admin_dashboard'))
    return render_template('add_user.html')

@app.route('/edit_user/<int:user_id>', methods=['GET', 'POST'])
def edit_user(user_id):
    user = User.query.get_or_404(user_id)
    if request.method == 'POST':
        user.name = request.form['name']
        user.password = request.form['password']
        db.session.commit()
        flash('User updated successfully!')
        return redirect(url_for('admin_dashboard'))
    return render_template('edit_user.html', user=user)

@app.route('/delete_user/<int:user_id>')
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    flash('User deleted successfully!')
    return redirect(url_for('admin_dashboard'))

# ------------------ Teacher Routes ------------------
@app.route('/teacher_dashboard')
def teacher_dashboard():
    students = User.query.filter_by(role='student').all()
    return render_template('teacher_dashboard.html', students=students)

@app.route('/mark_attendance/<int:student_id>', methods=['GET', 'POST'])
def mark_attendance(student_id):
    student = User.query.get_or_404(student_id)
    if request.method == 'POST':
        status = request.form['status']
        record = Attendance(student_id=student.id, date=date.today(), status=status)
        db.session.add(record)
        db.session.commit()
        flash('Attendance marked successfully!')
        return redirect(url_for('teacher_dashboard'))
    return render_template('mark_attendance.html', student=student)

# ------------------ Student Routes ------------------
@app.route('/student_dashboard/<int:student_id>')
def student_dashboard(student_id):
    student = User.query.get_or_404(student_id)
    attendance_records = Attendance.query.filter_by(student_id=student.id).all()
    return render_template('student_dashboard.html', student=student, attendance_records=attendance_records)

# ------------------ Run App ------------------
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        # Default admin
        if not User.query.filter_by(reg_no='admin01').first():
            admin_user = User(reg_no='admin01', name='Admin User', role='admin', password='admin123')
            db.session.add(admin_user)
            db.session.commit()
            print("✅ Default admin created: reg_no='admin01', password='admin123'")
    app.run(debug=True)

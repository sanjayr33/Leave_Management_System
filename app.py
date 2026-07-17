from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, date
from config import Config
from models import db, Student, Faculty, LeaveRequest

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'warning'


@login_manager.user_loader
def load_user(user_id):
    if user_id.startswith('student_'):
        return Student.query.get(int(user_id.split('_')[1]))
    elif user_id.startswith('faculty_'):
        return Faculty.query.get(int(user_id.split('_')[1]))
    return None


# ==================== AUTH ROUTES ====================

@app.route('/')
def home():
    if current_user.is_authenticated:
        if session.get('role') == 'student':
            return redirect(url_for('student_dashboard'))
        else:
            return redirect(url_for('faculty_dashboard'))
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        role = request.form.get('role')
        
        if role == 'student':
            user = Student.query.filter_by(email=email).first()
        else:
            user = Faculty.query.filter_by(email=email).first()
        
        if user and check_password_hash(user.password, password):
            login_user(user)
            session['role'] = role
            flash('Login successful!', 'success')
            if role == 'student':
                return redirect(url_for('student_dashboard'))
            else:
                return redirect(url_for('faculty_dashboard'))
        else:
            flash('Invalid email or password.', 'danger')
    
    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        role = request.form.get('role')
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        department = request.form.get('department')
        
        if role == 'student':
            roll_number = request.form.get('roll_number')
            year = request.form.get('year')
            
            if Student.query.filter_by(email=email).first():
                flash('Email already registered.', 'danger')
                return redirect(url_for('register'))
            
            if Student.query.filter_by(roll_number=roll_number).first():
                flash('Roll number already exists.', 'danger')
                return redirect(url_for('register'))
            
            student = Student(
                name=name,
                email=email,
                password=generate_password_hash(password),
                roll_number=roll_number,
                department=department,
                year=int(year)
            )
            db.session.add(student)
        else:
            designation = request.form.get('designation')
            
            if Faculty.query.filter_by(email=email).first():
                flash('Email already registered.', 'danger')
                return redirect(url_for('register'))
            
            faculty = Faculty(
                name=name,
                email=email,
                password=generate_password_hash(password),
                department=department,
                designation=designation
            )
            db.session.add(faculty)
        
        db.session.commit()
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')


@app.route('/logout')
@login_required
def logout():
    session.pop('role', None)
    logout_user()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('login'))


# ==================== STUDENT ROUTES ====================

@app.route('/student/dashboard')
@login_required
def student_dashboard():
    if session.get('role') != 'student':
        return redirect(url_for('home'))
    
    total_leaves = LeaveRequest.query.filter_by(student_id=current_user.id).count()
    approved = LeaveRequest.query.filter_by(student_id=current_user.id, status='Approved').count()
    pending = LeaveRequest.query.filter_by(student_id=current_user.id, status='Pending').count()
    rejected = LeaveRequest.query.filter_by(student_id=current_user.id, status='Rejected').count()
    
    recent_leaves = LeaveRequest.query.filter_by(student_id=current_user.id)\
        .order_by(LeaveRequest.applied_on.desc()).limit(5).all()
    
    return render_template('student/dashboard.html',
                           total=total_leaves, approved=approved,
                           pending=pending, rejected=rejected,
                           recent_leaves=recent_leaves)


@app.route('/student/apply', methods=['GET', 'POST'])
@login_required
def apply_leave():
    if session.get('role') != 'student':
        return redirect(url_for('home'))
    
    if request.method == 'POST':
        leave_type = request.form.get('leave_type')
        from_date = datetime.strptime(request.form.get('from_date'), '%Y-%m-%d').date()
        to_date = datetime.strptime(request.form.get('to_date'), '%Y-%m-%d').date()
        reason = request.form.get('reason')
        
        if from_date > to_date:
            flash('From date cannot be after To date.', 'danger')
            return redirect(url_for('apply_leave'))
        
        if from_date < date.today():
            flash('Cannot apply leave for past dates.', 'danger')
            return redirect(url_for('apply_leave'))
        
        leave_request = LeaveRequest(
            student_id=current_user.id,
            leave_type=leave_type,
            from_date=from_date,
            to_date=to_date,
            reason=reason
        )
        db.session.add(leave_request)
        db.session.commit()
        
        flash('Leave application submitted successfully!', 'success')
        return redirect(url_for('student_dashboard'))
    
    return render_template('student/apply_leave.html')


@app.route('/student/history')
@login_required
def leave_history():
    if session.get('role') != 'student':
        return redirect(url_for('home'))
    
    leaves = LeaveRequest.query.filter_by(student_id=current_user.id)\
        .order_by(LeaveRequest.applied_on.desc()).all()
    
    return render_template('student/leave_history.html', leaves=leaves)


# ==================== FACULTY ROUTES ====================

@app.route('/faculty/dashboard')
@login_required
def faculty_dashboard():
    if session.get('role') != 'faculty':
        return redirect(url_for('home'))
    
    pending_count = LeaveRequest.query.filter_by(status='Pending').count()
    approved_count = LeaveRequest.query.filter_by(reviewed_by=current_user.id, status='Approved').count()
    rejected_count = LeaveRequest.query.filter_by(reviewed_by=current_user.id, status='Rejected').count()
    
    recent_requests = LeaveRequest.query.filter_by(status='Pending')\
        .order_by(LeaveRequest.applied_on.desc()).limit(5).all()
    
    return render_template('faculty/dashboard.html',
                           pending=pending_count, approved=approved_count,
                           rejected=rejected_count,
                           recent_requests=recent_requests)


@app.route('/faculty/requests')
@login_required
def pending_requests():
    if session.get('role') != 'faculty':
        return redirect(url_for('home'))
    
    status_filter = request.args.get('status', 'Pending')
    
    if status_filter == 'All':
        requests_list = LeaveRequest.query.order_by(LeaveRequest.applied_on.desc()).all()
    else:
        requests_list = LeaveRequest.query.filter_by(status=status_filter)\
            .order_by(LeaveRequest.applied_on.desc()).all()
    
    return render_template('faculty/pending_requests.html',
                           requests=requests_list, current_filter=status_filter)


@app.route('/faculty/approve/<int:leave_id>', methods=['POST'])
@login_required
def approve_leave(leave_id):
    if session.get('role') != 'faculty':
        return redirect(url_for('home'))
    
    leave = LeaveRequest.query.get_or_404(leave_id)
    remarks = request.form.get('remarks', '')
    
    leave.status = 'Approved'
    leave.reviewed_by = current_user.id
    leave.reviewed_on = datetime.utcnow()
    leave.faculty_remarks = remarks
    
    db.session.commit()
    flash(f'Leave request by {leave.student.name} has been approved.', 'success')
    return redirect(url_for('pending_requests'))


@app.route('/faculty/reject/<int:leave_id>', methods=['POST'])
@login_required
def reject_leave(leave_id):
    if session.get('role') != 'faculty':
        return redirect(url_for('home'))
    
    leave = LeaveRequest.query.get_or_404(leave_id)
    remarks = request.form.get('remarks', '')
    
    leave.status = 'Rejected'
    leave.reviewed_by = current_user.id
    leave.reviewed_on = datetime.utcnow()
    leave.faculty_remarks = remarks
    
    db.session.commit()
    flash(f'Leave request by {leave.student.name} has been rejected.', 'warning')
    return redirect(url_for('pending_requests'))


# ==================== DATABASE INIT ====================

with app.app_context():
    db.create_all()


if __name__ == '__main__':
    app.run(debug=True)

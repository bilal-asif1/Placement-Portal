from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///placement_portal.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Database Models
class User(UserMixin, db.Model):
    __abstract__ = True
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Admin(User):
    __tablename__ = 'admin'
    name = db.Column(db.String(100), nullable=False)

class Company(User):
    __tablename__ = 'company'
    company_name = db.Column(db.String(200), nullable=False)
    hr_contact = db.Column(db.String(100))
    website = db.Column(db.String(200))
    approval_status = db.Column(db.String(20), default='Pending')
    is_blacklisted = db.Column(db.Boolean, default=False)
    description = db.Column(db.Text)

class Student(User):
    __tablename__ = 'student'
    name = db.Column(db.String(100), nullable=False)
    roll_number = db.Column(db.String(50), unique=True, nullable=False)
    branch = db.Column(db.String(100))
    year = db.Column(db.Integer)
    cgpa = db.Column(db.Float)
    resume_path = db.Column(db.String(200))
    phone = db.Column(db.String(20))
    is_blacklisted = db.Column(db.Boolean, default=False)

class PlacementDrive(db.Model):
    __tablename__ = 'placement_drive'
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey('company.id'), nullable=False)
    job_title = db.Column(db.String(200), nullable=False)
    job_description = db.Column(db.Text, nullable=False)
    eligibility_criteria = db.Column(db.Text)
    application_deadline = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), default='Pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    salary_package = db.Column(db.String(100))
    location = db.Column(db.String(200))
    
    company = db.relationship('Company', backref='placement_drives')

class Application(db.Model):
    __tablename__ = 'application'
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    drive_id = db.Column(db.Integer, db.ForeignKey('placement_drive.id'), nullable=False)
    application_date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='Applied')
    
    student = db.relationship('Student', backref='applications')
    drive = db.relationship('PlacementDrive', backref='applications')

@login_manager.user_loader
def load_user(user_id):
    admin = Admin.query.get(int(user_id))
    if admin:
        return admin
    company = Company.query.get(int(user_id))
    if company:
        return company
    student = Student.query.get(int(user_id))
    if student:
        return student
    return None

# Routes
@app.route('/')
def index():
    if current_user.is_authenticated:
        if isinstance(current_user, Admin):
            return redirect(url_for('admin_dashboard'))
        elif isinstance(current_user, Company):
            return redirect(url_for('company_dashboard'))
        elif isinstance(current_user, Student):
            return redirect(url_for('student_dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user_type = request.form['user_type']
        
        user = None
        if user_type == 'admin':
            user = Admin.query.filter_by(email=email).first()
        elif user_type == 'company':
            user = Company.query.filter_by(email=email).first()
        elif user_type == 'student':
            user = Student.query.filter_by(email=email).first()
        
        if user and user.check_password(password):
            if user_type == 'company' and user.approval_status != 'Approved':
                flash('Your company registration is not yet approved.', 'error')
                return render_template('login.html')
            if user_type == 'student' and user.is_blacklisted:
                flash('Your account has been blacklisted.', 'error')
                return render_template('login.html')
            if user_type == 'company' and user.is_blacklisted:
                flash('Your company has been blacklisted.', 'error')
                return render_template('login.html')
                
            login_user(user)
            return redirect(url_for('index'))
        else:
            flash('Invalid email or password.', 'error')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/register/company', methods=['GET', 'POST'])
def register_company():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        company_name = request.form['company_name']
        hr_contact = request.form['hr_contact']
        website = request.form['website']
        description = request.form['description']
        
        if Company.query.filter_by(email=email).first():
            flash('Email already registered.', 'error')
            return render_template('register_company.html')
        
        company = Company(
            email=email,
            company_name=company_name,
            hr_contact=hr_contact,
            website=website,
            description=description
        )
        company.set_password(password)
        db.session.add(company)
        db.session.commit()
        
        flash('Company registration submitted. Please wait for admin approval.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register_company.html')

@app.route('/register/student', methods=['GET', 'POST'])
def register_student():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        name = request.form['name']
        roll_number = request.form['roll_number']
        branch = request.form['branch']
        year = request.form['year']
        cgpa = request.form['cgpa']
        phone = request.form['phone']
        
        if Student.query.filter_by(email=email).first():
            flash('Email already registered.', 'error')
            return render_template('register_student.html')
        
        if Student.query.filter_by(roll_number=roll_number).first():
            flash('Roll number already registered.', 'error')
            return render_template('register_student.html')
        
        student = Student(
            email=email,
            name=name,
            roll_number=roll_number,
            branch=branch,
            year=int(year),
            cgpa=float(cgpa),
            phone=phone
        )
        student.set_password(password)
        db.session.add(student)
        db.session.commit()
        
        flash('Student registration successful. Please login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register_student.html')

@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    if not isinstance(current_user, Admin):
        return redirect(url_for('index'))
    
    total_students = Student.query.count()
    total_companies = Company.query.count()
    total_applications = Application.query.count()
    total_drives = PlacementDrive.query.count()
    pending_companies = Company.query.filter_by(approval_status='Pending').count()
    pending_drives = PlacementDrive.query.filter_by(status='Pending').count()
    
    return render_template('admin/dashboard.html',
                         total_students=total_students,
                         total_companies=total_companies,
                         total_applications=total_applications,
                         total_drives=total_drives,
                         pending_companies=pending_companies,
                         pending_drives=pending_drives)

@app.route('/admin/companies')
@login_required
def admin_companies():
    if not isinstance(current_user, Admin):
        return redirect(url_for('index'))
    
    companies = Company.query.all()
    return render_template('admin/companies.html', companies=companies)

@app.route('/admin/approve_company/<int:company_id>')
@login_required
def approve_company(company_id):
    if not isinstance(current_user, Admin):
        return redirect(url_for('index'))
    
    company = Company.query.get_or_404(company_id)
    company.approval_status = 'Approved'
    db.session.commit()
    flash('Company approved successfully.', 'success')
    return redirect(url_for('admin_companies'))

@app.route('/admin/reject_company/<int:company_id>')
@login_required
def reject_company(company_id):
    if not isinstance(current_user, Admin):
        return redirect(url_for('index'))
    
    company = Company.query.get_or_404(company_id)
    company.approval_status = 'Rejected'
    db.session.commit()
    flash('Company rejected.', 'success')
    return redirect(url_for('admin_companies'))

@app.route('/admin/blacklist_company/<int:company_id>')
@login_required
def blacklist_company(company_id):
    if not isinstance(current_user, Admin):
        return redirect(url_for('index'))
    
    company = Company.query.get_or_404(company_id)
    company.is_blacklisted = not company.is_blacklisted
    status = 'blacklisted' if company.is_blacklisted else 'unblacklisted'
    db.session.commit()
    flash(f'Company {status} successfully.', 'success')
    return redirect(url_for('admin_companies'))

@app.route('/admin/students')
@login_required
def admin_students():
    if not isinstance(current_user, Admin):
        return redirect(url_for('index'))
    
    search = request.args.get('search', '')
    if search:
        students = Student.query.filter(
            (Student.name.contains(search)) |
            (Student.roll_number.contains(search)) |
            (Student.email.contains(search))
        ).all()
    else:
        students = Student.query.all()
    
    return render_template('admin/students.html', students=students, search=search)

@app.route('/admin/blacklist_student/<int:student_id>')
@login_required
def blacklist_student(student_id):
    if not isinstance(current_user, Admin):
        return redirect(url_for('index'))
    
    student = Student.query.get_or_404(student_id)
    student.is_blacklisted = not student.is_blacklisted
    status = 'blacklisted' if student.is_blacklisted else 'unblacklisted'
    db.session.commit()
    flash(f'Student {status} successfully.', 'success')
    return redirect(url_for('admin_students'))

@app.route('/admin/drives')
@login_required
def admin_drives():
    if not isinstance(current_user, Admin):
        return redirect(url_for('index'))
    
    drives = PlacementDrive.query.all()
    return render_template('admin/drives.html', drives=drives)

@app.route('/admin/approve_drive/<int:drive_id>')
@login_required
def approve_drive(drive_id):
    if not isinstance(current_user, Admin):
        return redirect(url_for('index'))
    
    drive = PlacementDrive.query.get_or_404(drive_id)
    drive.status = 'Approved'
    db.session.commit()
    flash('Placement drive approved successfully.', 'success')
    return redirect(url_for('admin_drives'))

@app.route('/admin/reject_drive/<int:drive_id>')
@login_required
def reject_drive(drive_id):
    if not isinstance(current_user, Admin):
        return redirect(url_for('index'))
    
    drive = PlacementDrive.query.get_or_404(drive_id)
    drive.status = 'Rejected'
    db.session.commit()
    flash('Placement drive rejected.', 'success')
    return redirect(url_for('admin_drives'))

@app.route('/company/dashboard')
@login_required
def company_dashboard():
    if not isinstance(current_user, Company):
        return redirect(url_for('index'))
    
    drives = PlacementDrive.query.filter_by(company_id=current_user.id).all()
    applications_per_drive = []
    for drive in drives:
        app_count = Application.query.filter_by(drive_id=drive.id).count()
        applications_per_drive.append(app_count)
    
    return render_template('company/dashboard.html',
                         drives=drives,
                         applications_per_drive=applications_per_drive)

@app.route('/company/create_drive', methods=['GET', 'POST'])
@login_required
def create_drive():
    if not isinstance(current_user, Company):
        return redirect(url_for('index'))
    
    if current_user.approval_status != 'Approved':
        flash('Your company is not approved yet.', 'error')
        return redirect(url_for('company_dashboard'))
    
    if request.method == 'POST':
        job_title = request.form['job_title']
        job_description = request.form['job_description']
        eligibility_criteria = request.form['eligibility_criteria']
        application_deadline = datetime.strptime(request.form['application_deadline'], '%Y-%m-%d')
        salary_package = request.form['salary_package']
        location = request.form['location']
        
        drive = PlacementDrive(
            company_id=current_user.id,
            job_title=job_title,
            job_description=job_description,
            eligibility_criteria=eligibility_criteria,
            application_deadline=application_deadline,
            salary_package=salary_package,
            location=location
        )
        db.session.add(drive)
        db.session.commit()
        
        flash('Placement drive created successfully. Waiting for admin approval.', 'success')
        return redirect(url_for('company_dashboard'))
    
    return render_template('company/create_drive.html')

@app.route('/company/applications/<int:drive_id>')
@login_required
def company_applications(drive_id):
    if not isinstance(current_user, Company):
        return redirect(url_for('index'))
    
    drive = PlacementDrive.query.get_or_404(drive_id)
    if drive.company_id != current_user.id:
        flash('Access denied.', 'error')
        return redirect(url_for('company_dashboard'))
    
    applications = Application.query.filter_by(drive_id=drive_id).all()
    return render_template('company/applications.html', drive=drive, applications=applications)

@app.route('/company/update_application/<int:application_id>/<string:status>')
@login_required
def update_application(application_id, status):
    if not isinstance(current_user, Company):
        return redirect(url_for('index'))
    
    application = Application.query.get_or_404(application_id)
    drive = PlacementDrive.query.get(application.drive_id)
    
    if drive.company_id != current_user.id:
        flash('Access denied.', 'error')
        return redirect(url_for('company_dashboard'))
    
    if status in ['Shortlisted', 'Selected', 'Rejected']:
        application.status = status
        db.session.commit()
        flash(f'Application status updated to {status}.', 'success')
    
    return redirect(url_for('company_applications', drive_id=application.drive_id))

@app.route('/student/dashboard')
@login_required
def student_dashboard():
    if not isinstance(current_user, Student):
        return redirect(url_for('index'))
    
    approved_drives = PlacementDrive.query.filter_by(status='Approved').filter(
        PlacementDrive.application_deadline > datetime.utcnow()
    ).all()
    
    my_applications = Application.query.filter_by(student_id=current_user.id).all()
    applied_drive_ids = [app.drive_id for app in my_applications]
    
    return render_template('student/dashboard.html',
                         approved_drives=approved_drives,
                         my_applications=my_applications,
                         applied_drive_ids=applied_drive_ids)

@app.route('/student/apply/<int:drive_id>')
@login_required
def apply_drive(drive_id):
    if not isinstance(current_user, Student):
        return redirect(url_for('index'))
    
    drive = PlacementDrive.query.get_or_404(drive_id)
    
    if drive.status != 'Approved':
        flash('This placement drive is not approved.', 'error')
        return redirect(url_for('student_dashboard'))
    
    if drive.application_deadline < datetime.utcnow():
        flash('Application deadline has passed.', 'error')
        return redirect(url_for('student_dashboard'))
    
    existing_application = Application.query.filter_by(
        student_id=current_user.id,
        drive_id=drive_id
    ).first()
    
    if existing_application:
        flash('You have already applied for this placement drive.', 'error')
        return redirect(url_for('student_dashboard'))
    
    application = Application(
        student_id=current_user.id,
        drive_id=drive_id
    )
    db.session.add(application)
    db.session.commit()
    
    flash('Application submitted successfully.', 'success')
    return redirect(url_for('student_dashboard'))

@app.route('/student/profile', methods=['GET', 'POST'])
@login_required
def student_profile():
    if not isinstance(current_user, Student):
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        current_user.name = request.form['name']
        current_user.branch = request.form['branch']
        current_user.year = int(request.form['year'])
        current_user.cgpa = float(request.form['cgpa'])
        current_user.phone = request.form['phone']
        
        db.session.commit()
        flash('Profile updated successfully.', 'success')
        return redirect(url_for('student_profile'))
    
    return render_template('student/profile.html')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        
        # Create default admin if not exists
        if not Admin.query.filter_by(email='admin@placement.com').first():
            admin = Admin(
                email='admin@placement.com',
                name='Placement Admin'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print("Default admin created: admin@placement.com / admin123")
    
    app.run(debug=True)

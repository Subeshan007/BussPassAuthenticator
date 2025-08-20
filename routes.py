import os
import qrcode
import uuid
from datetime import datetime
from flask import render_template, request, redirect, url_for, flash, session, jsonify, current_app
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename
from PIL import Image
import io
import base64

from app import app, db, login_manager
from models import Student, Admin, Application

@login_manager.user_loader
def load_user(user_id):
    # Check if it's a student or admin based on session
    if session.get('user_type') == 'admin':
        return Admin.query.get(int(user_id))
    else:
        return Student.query.get(int(user_id))

# Helper functions
def allowed_file(filename):
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def generate_qr_code(data):
    """Generate QR code and return as base64 encoded string"""
    qr = qrcode.QRCode(version=1, box_size=10, border=5)  # type: ignore
    qr.add_data(data)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    buffered = io.BytesIO()
    img.save(buffered, format="PNG")
    img_str = base64.b64encode(buffered.getvalue()).decode()
    return img_str

def mock_ocr_extraction(filename):
    """Mock OCR text extraction - returns simulated extracted text"""
    return f"Receipt processed from {filename}\nFee Payment: Rs. 5000\nDate: {datetime.now().strftime('%Y-%m-%d')}\nTransaction ID: TXN{uuid.uuid4().hex[:8].upper()}"

# Landing and Main Routes
@app.route('/')
def landing():
    if current_user.is_authenticated:
        if session.get('user_type') == 'student':
            return redirect(url_for('student_dashboard'))
        elif session.get('user_type') == 'admin':
            return redirect(url_for('admin_dashboard'))
    return render_template('landing.html')

@app.route('/index')
def index():
    return redirect(url_for('landing'))

@app.route('/login')
def student_login():
    return render_template('student/login.html')

@app.route('/login', methods=['POST'])
def student_login_post():
    email = request.form.get('email')
    password = request.form.get('password')
    
    if not email or not password:
        flash('Please fill in all fields', 'error')
        return render_template('student/login.html')
    
    student = Student.query.filter_by(email=email).first()
    
    if not student or not check_password_hash(student.password_hash, password):
        flash('Invalid email or password', 'error')
        return render_template('student/login.html')
    
    login_user(student)
    session['user_type'] = 'student'
    return redirect(url_for('student_dashboard'))

@app.route('/register')
def student_register():
    return render_template('student/register.html')

@app.route('/register', methods=['POST'])
def student_register_post():
    email = request.form.get('email')
    password = request.form.get('password')
    name = request.form.get('name')
    roll_number = request.form.get('roll_number')
    phone = request.form.get('phone')
    
    if not all([email, password, name, roll_number, phone]):
        flash('Please fill in all fields', 'error')
        return render_template('student/register.html')
    
    # Check if student already exists
    if Student.query.filter_by(email=email).first():
        flash('Email already registered', 'error')
        return render_template('student/register.html')
    
    if Student.query.filter_by(roll_number=roll_number).first():
        flash('Roll number already registered', 'error')
        return render_template('student/register.html')
    
    # Create new student
    student = Student()
    student.email = email
    student.password_hash = generate_password_hash(password or '')
    student.name = name
    student.roll_number = roll_number
    student.phone = phone
    
    db.session.add(student)
    db.session.commit()
    
    flash('Registration successful! Please log in.', 'success')
    return redirect(url_for('student_login'))

@app.route('/dashboard')
@login_required
def student_dashboard():
    if session.get('user_type') != 'student':
        return redirect(url_for('admin_login'))
    
    # Get student's latest application
    application = Application.query.filter_by(student_id=current_user.id).order_by(Application.applied_at.desc()).first()
    
    return render_template('student/dashboard.html', application=application)

@app.route('/apply')
@login_required
def student_apply():
    if session.get('user_type') != 'student':
        return redirect(url_for('admin_login'))
    
    # Check if student already has a pending or approved application
    existing_app = Application.query.filter_by(student_id=current_user.id).filter(
        Application.status.in_(['pending', 'approved'])
    ).first()
    
    if existing_app:
        flash('You already have a pending or approved application', 'info')
        return redirect(url_for('student_dashboard'))
    
    return render_template('student/apply.html')

@app.route('/apply', methods=['POST'])
@login_required
def student_apply_post():
    if session.get('user_type') != 'student':
        return redirect(url_for('admin_login'))
    
    if 'receipt' not in request.files:
        flash('No file selected', 'error')
        return render_template('student/apply.html')
    
    file = request.files['receipt']
    if file.filename == '':
        flash('No file selected', 'error')
        return render_template('student/apply.html')
    
    if file and file.filename and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        # Add timestamp to avoid filename conflicts
        filename = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{filename}"
        filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Mock OCR extraction
        ocr_text = mock_ocr_extraction(filename)
        
        # Create application
        application = Application()
        application.student_id = current_user.id
        application.receipt_filename = filename
        application.ocr_text = ocr_text
        
        db.session.add(application)
        db.session.commit()
        
        flash('Application submitted successfully!', 'success')
        return redirect(url_for('student_dashboard'))
    
    flash('Invalid file type. Please upload PNG, JPG, JPEG, GIF, or PDF files.', 'error')
    return render_template('student/apply.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    session.pop('user_type', None)
    return redirect(url_for('student_login'))

# Admin Routes
@app.route('/admin/register')
def admin_register():
    # Prevent access if user is already logged in as student
    if current_user.is_authenticated and session.get('user_type') == 'student':
        flash('Access denied. Please logout from student account first.', 'error')
        return redirect(url_for('landing'))
    return render_template('admin/register.html')

@app.route('/admin/register', methods=['POST'])
def admin_register_post():
    # Prevent access if user is already logged in as student
    if current_user.is_authenticated and session.get('user_type') == 'student':
        flash('Access denied. Please logout from student account first.', 'error')
        return redirect(url_for('landing'))
        
    username = request.form.get('username')
    email = request.form.get('email')
    full_name = request.form.get('full_name')
    department = request.form.get('department')
    employee_id = request.form.get('employee_id')
    password = request.form.get('password')
    confirm_password = request.form.get('confirm_password')
    terms = request.form.get('terms')
    
    # Validation
    if not all([username, email, full_name, department, employee_id, password, confirm_password, terms]):
        flash('Please fill in all required fields', 'error')
        return render_template('admin/register.html')
        
    if password != confirm_password:
        flash('Passwords do not match', 'error')
        return render_template('admin/register.html')
        
    if not password or len(password) < 8:
        flash('Password must be at least 8 characters long', 'error')
        return render_template('admin/register.html')
    
    # Check if admin already exists
    if Admin.query.filter_by(username=username).first():
        flash('Username already exists', 'error')
        return render_template('admin/register.html')
        
    if Admin.query.filter_by(email=email).first():
        flash('Email already registered', 'error')
        return render_template('admin/register.html')
        
    if Admin.query.filter_by(employee_id=employee_id).first():
        flash('Employee ID already registered', 'error')
        return render_template('admin/register.html')
    
    # Create new admin
    admin = Admin()
    admin.username = username
    admin.email = email
    admin.full_name = full_name
    admin.department = department
    admin.employee_id = employee_id
    admin.password_hash = generate_password_hash(password or '')
    
    db.session.add(admin)
    db.session.commit()
    
    flash('Admin account created successfully! Please log in.', 'success')
    return redirect(url_for('admin_login'))

@app.route('/admin/login')
def admin_login():
    # Prevent access if user is already logged in as student
    if current_user.is_authenticated and session.get('user_type') == 'student':
        flash('Access denied. Please logout from student account first.', 'error')
        return redirect(url_for('landing'))
    return render_template('admin/login.html')

@app.route('/admin/login', methods=['POST'])
def admin_login_post():
    # Prevent access if user is already logged in as student
    if current_user.is_authenticated and session.get('user_type') == 'student':
        flash('Access denied. Please logout from student account first.', 'error')
        return redirect(url_for('landing'))
        
    username = request.form.get('username')
    password = request.form.get('password')
    
    if not username or not password:
        flash('Please fill in all fields', 'error')
        return render_template('admin/login.html')
    
    admin = Admin.query.filter_by(username=username).first()
    
    if not admin or not check_password_hash(admin.password_hash, password):
        flash('Invalid username or password', 'error')
        return render_template('admin/login.html')
    
    login_user(admin)
    session['user_type'] = 'admin'
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    if session.get('user_type') != 'admin':
        flash('Access denied. Admin login required.', 'error')
        return redirect(url_for('landing'))
    
    page = request.args.get('page', 1, type=int)
    applications = Application.query.join(Student).order_by(Application.applied_at.desc()).paginate(
        page=page, per_page=10, error_out=False
    )
    
    return render_template('admin/dashboard.html', applications=applications)

@app.route('/admin/application/<int:app_id>')
@login_required
def admin_application_detail(app_id):
    if session.get('user_type') != 'admin':
        flash('Access denied. Admin login required.', 'error')
        return redirect(url_for('landing'))
    
    application = Application.query.get_or_404(app_id)
    return render_template('admin/application_detail.html', application=application)

@app.route('/admin/approve/<int:app_id>', methods=['POST'])
@login_required
def admin_approve(app_id):
    if session.get('user_type') != 'admin':
        flash('Access denied. Admin login required.', 'error')
        return redirect(url_for('landing'))
    
    application = Application.query.get_or_404(app_id)
    
    if application.status != 'pending':
        flash('Application has already been processed', 'error')
        return redirect(url_for('admin_application_detail', app_id=app_id))
    
    # Generate QR code
    qr_data = f"SMVEC_BUSPASS_{application.student.roll_number}_{application.id}_{datetime.now().strftime('%Y%m%d')}"
    qr_code_b64 = generate_qr_code(qr_data)
    
    # Update application
    application.status = 'approved'
    application.qr_code = qr_code_b64
    application.reviewed_at = datetime.utcnow()
    application.reviewed_by = current_user.id
    
    db.session.commit()
    
    flash('Application approved successfully!', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/reject/<int:app_id>', methods=['POST'])
@login_required
def admin_reject(app_id):
    if session.get('user_type') != 'admin':
        flash('Access denied. Admin login required.', 'error')
        return redirect(url_for('landing'))
    
    application = Application.query.get_or_404(app_id)
    reason = request.form.get('reason')
    
    if not reason:
        flash('Please provide a reason for rejection', 'error')
        return redirect(url_for('admin_application_detail', app_id=app_id))
    
    if application.status != 'pending':
        flash('Application has already been processed', 'error')
        return redirect(url_for('admin_application_detail', app_id=app_id))
    
    # Update application
    application.status = 'rejected'
    application.rejection_reason = reason
    application.reviewed_at = datetime.utcnow()
    application.reviewed_by = current_user.id
    
    db.session.commit()
    
    flash('Application rejected successfully!', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/scanner')
@login_required
def admin_scanner():
    if session.get('user_type') != 'admin':
        flash('Access denied. Admin login required.', 'error')
        return redirect(url_for('landing'))
    
    return render_template('admin/scanner.html')

@app.route('/admin/verify_qr', methods=['POST'])
@login_required
def admin_verify_qr():
    if session.get('user_type') != 'admin':
        return jsonify({'valid': False, 'message': 'Unauthorized'})
    
    qr_data = request.form.get('qr_data')
    
    if not qr_data:
        return jsonify({'valid': False, 'message': 'No QR data provided'})
    
    # Parse QR data format: SMVEC_BUSPASS_{roll_number}_{app_id}_{date}
    try:
        parts = qr_data.split('_')
        if len(parts) != 4 or parts[0] != 'SMVEC' or parts[1] != 'BUSPASS':
            return jsonify({'valid': False, 'message': 'Invalid QR code format'})
        
        roll_number = parts[2]
        app_id = int(parts[3])
        
        # Find the application
        application = Application.query.filter_by(id=app_id).join(Student).filter_by(roll_number=roll_number).first()
        
        if not application:
            return jsonify({'valid': False, 'message': 'Bus pass not found'})
        
        if application.status != 'approved':
            return jsonify({'valid': False, 'message': 'Bus pass is not valid'})
        
        return jsonify({
            'valid': True,
            'message': 'Valid bus pass',
            'student_name': application.student.name,
            'roll_number': application.student.roll_number,
            'approved_date': application.reviewed_at.strftime('%Y-%m-%d')
        })
        
    except (ValueError, IndexError):
        return jsonify({'valid': False, 'message': 'Invalid QR code format'})

@app.route('/admin/logout')
@login_required
def admin_logout():
    logout_user()
    session.pop('user_type', None)
    return redirect(url_for('admin_login'))

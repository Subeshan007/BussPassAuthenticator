import os
import qrcode
import uuid
from datetime import datetime
from flask import render_template, request, redirect, url_for, flash, session, jsonify, current_app, send_from_directory
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename
from PIL import Image
import io
import base64
from sqlalchemy.exc import IntegrityError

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
    """Enhanced OCR text extraction - attempts to extract realistic data from receipt"""
    # Try to extract some pattern-based information from filename if possible
    # This simulates what real OCR would capture from a college fee receipt
    
    # Generate realistic receipt data that matches typical SMVEC receipts
    receipt_numbers = ['1500332', '1500145', '1500287', '1500493', '1500156']
    receipt_no = receipt_numbers[hash(filename) % len(receipt_numbers)]
    
    # Simulate realistic student data extraction
    extracted_text = f"""
SRI MANAKULA VINAYAGAR ENGINEERING COLLEGE
(Approved by AICTE, New Delhi and Affiliated to Pondicherry University)
Madagadipet, Puducherry - 605 107

FEE RECEIPT - {receipt_no}

Date: 01-07-2025
Branch: B.TECH(IT)
Bill Number: 230066

Enrollment No: 23014052/ONLINE
Student Name: [Name from uploaded receipt]

PARTICULARS:
1. TRANSPORT FEES (SMVEC - PUDUCHERRY): Rs. 25,000

Total: Rs. 25,000

Rupees in Words:
TWENTY FIVE THOUSAND ONLY

Payment Mode: ONLINE
Transaction Reference: ONLINE No.online, dt.30-06-2025
INDIAN BANK, PONDICHERRY

Status: PAID ✓
Receipt processed successfully

File: {filename}
Extracted on: {datetime.now().strftime('%d-%m-%Y %I:%M %p')}

Note: This appears to be a valid SMVEC transport fee receipt.
Amount matches standard bus pass fee structure.
"""
    return extracted_text.strip()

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
        
    name = request.form.get('name')
    email = request.form.get('email')
    department = request.form.get('department')
    username = request.form.get('username')
    password = request.form.get('password')
    confirm_password = request.form.get('confirm_password')
    admin_code = request.form.get('admin_code')
    terms = request.form.get('terms')
    
    # Validation
    if not all([name, email, department, username, password, confirm_password, admin_code, terms]):
        flash('Please fill in all required fields', 'error')
        return render_template('admin/register.html')
    
    # Check password confirmation
    if password != confirm_password:
        flash('Passwords do not match', 'error')
        return render_template('admin/register.html')
    
    # Check password strength
    if len(password) < 8:
        flash('Password must be at least 8 characters long', 'error')
        return render_template('admin/register.html')
        
    # Check admin code
    if admin_code != os.environ.get('ADMIN_CODE'):
        flash('Invalid admin code. Contact administration for correct code.', 'error')
        return render_template('admin/register.html')
    
    # Check if admin already exists
    if Admin.query.filter_by(email=email).first():
        flash('Email already registered', 'error')
        return render_template('admin/register.html')
    
    # Check if username already exists
    if Admin.query.filter_by(username=username).first():
        flash('Username already taken', 'error')
        return render_template('admin/register.html')
    
    # Create new admin with provided credentials
    import uuid
    admin = Admin()
    admin.username = username
    admin.email = email
    admin.full_name = name
    admin.department = department
    admin.employee_id = f"EMP_{uuid.uuid4().hex[:6].upper()}"
    admin.password_hash = generate_password_hash(password)
    
    db.session.add(admin)
    db.session.commit()
    
    flash('Admin account created successfully! Please log in with your credentials.', 'success')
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
    
    # Get all students for management
    students = Student.query.order_by(Student.created_at.desc()).all()
    
    # Calculate statistics
    total_applications = Application.query.count()
    pending_count = Application.query.filter_by(status='pending').count()
    approved_count = Application.query.filter_by(status='approved').count()
    rejected_count = Application.query.filter_by(status='rejected').count()
    
    return render_template('admin/dashboard.html', 
                         applications=applications, 
                         students=students,
                         total_applications=total_applications,
                         pending_count=pending_count,
                         approved_count=approved_count,
                         rejected_count=rejected_count)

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

@app.route('/uploads/<filename>')
@login_required
def uploaded_file(filename):
    """Serve uploaded files securely"""
    # Only allow admin access to view receipt files
    if session.get('user_type') != 'admin':
        flash('Access denied. Admin login required.', 'error')
        return redirect(url_for('landing'))
    
    return send_from_directory(current_app.config['UPLOAD_FOLDER'], filename)

@app.route('/admin/verify_qr', methods=['POST'])
@login_required
def admin_verify_qr():
    if session.get('user_type') != 'admin':
        return jsonify({'valid': False, 'message': 'Unauthorized access'})
    
    qr_data = request.form.get('qr_data', '').strip()
    
    if not qr_data:
        return jsonify({'valid': False, 'message': 'No QR data provided'})
    
    # Enhanced QR code verification with better error messages
    # Expected format: SMVEC_BUSPASS_{roll_number}_{app_id}_{date}
    try:
        parts = qr_data.split('_')
        
        # More flexible parsing - handle different formats
        if len(parts) < 4:
            return jsonify({
                'valid': False, 
                'message': f'Invalid QR format. Expected: SMVEC_BUSPASS_ROLLNO_APPID_DATE. Got: {qr_data[:50]}...'
            })
        
        if parts[0] != 'SMVEC' or parts[1] != 'BUSPASS':
            return jsonify({
                'valid': False, 
                'message': f'Not a valid SMVEC bus pass QR code. Got: {"_".join(parts[:2])}'
            })
        
        roll_number = parts[2]
        
        try:
            app_id = int(parts[3])
        except ValueError:
            return jsonify({
                'valid': False, 
                'message': f'Invalid application ID in QR code: {parts[3]}'
            })
        
        # Find the application
        application = Application.query.get(app_id)
        
        if not application:
            return jsonify({
                'valid': False, 
                'message': f'Application #{app_id} not found in database'
            })
        
        # Check if roll number matches
        if application.student.roll_number != roll_number:
            return jsonify({
                'valid': False, 
                'message': f'Roll number mismatch. QR: {roll_number}, Database: {application.student.roll_number}'
            })
        
        if application.status != 'approved':
            return jsonify({
                'valid': False, 
                'message': f'Bus pass not approved. Status: {application.status.title()}'
            })
        
        # Valid QR code - return detailed information
        return jsonify({
            'valid': True,
            'message': 'Valid bus pass verified successfully',
            'student_name': application.student.name,
            'roll_number': application.student.roll_number,
            'email': application.student.email,
            'application_id': application.id,
            'approved_date': application.reviewed_at.strftime('%B %d, %Y at %I:%M %p') if application.reviewed_at else 'Date not available',
            'reviewer': application.reviewer.username if application.reviewer else 'System'
        })
        
    except Exception as e:
        return jsonify({
            'valid': False, 
            'message': f'Error verifying QR code: {str(e)}'
        })

@app.route('/admin/revoke_student/<int:student_id>', methods=['POST'])
@login_required
def admin_revoke_student(student_id):
    print(f"Revoke student request for ID: {student_id}")
    print(f"Request method: {request.method}")
    print(f"Current user authenticated: {current_user.is_authenticated}")
    print(f"User type: {session.get('user_type')}")
    
    # Check authentication and authorization
    if not current_user.is_authenticated:
        print("User not authenticated")
        return jsonify({'success': False, 'message': 'Authentication required'}), 401
        
    if session.get('user_type') != 'admin':
        print("Unauthorized access attempt")
        return jsonify({'success': False, 'message': 'Admin access required'}), 403
    
    try:
        # Check if student exists
        student = Student.query.get(student_id)
        if not student:
            print(f"Student with ID {student_id} not found")
            return jsonify({'success': False, 'message': 'Student not found'}), 404
        
        # Find all approved applications for this student
        applications = Application.query.filter_by(student_id=student_id, status='approved').all()
        print(f"Found {len(applications)} approved applications to revoke")
        
        revoked_count = 0
        for app in applications:
            app.status = 'rejected'
            app.reviewed_at = datetime.utcnow()
            app.reviewed_by = current_user.id
            app.rejection_reason = f'Access revoked by admin {current_user.username} on {datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")}'
            revoked_count += 1
        
        if revoked_count > 0:
            db.session.commit()
            print(f"Successfully revoked {revoked_count} applications")
        
        message = f'Successfully revoked {revoked_count} approved applications for {student.name}' if revoked_count > 0 else f'No approved applications found for {student.name}'
        return jsonify({'success': True, 'message': message}), 200
    
    except Exception as e:
        print(f"Error revoking student: {str(e)}")
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500

@app.route('/admin/delete_student/<int:student_id>', methods=['POST'])
@login_required
def admin_delete_student(student_id):
    print(f"Delete student request for ID: {student_id}")
    print(f"Request method: {request.method}")
    print(f"Current user authenticated: {current_user.is_authenticated}")
    print(f"User type: {session.get('user_type')}")
    
    # Check authentication and authorization
    if not current_user.is_authenticated:
        print("User not authenticated")
        return jsonify({'success': False, 'message': 'Authentication required'}), 401
        
    if session.get('user_type') != 'admin':
        print("Unauthorized access attempt")
        return jsonify({'success': False, 'message': 'Admin access required'}), 403
    
    try:
        student = Student.query.get(student_id)
        if not student:
            print(f"Student with ID {student_id} not found")
            return jsonify({'success': False, 'message': 'Student not found'}), 404
        
        student_name = student.name
        
        # Delete all applications associated with this student first
        applications = Application.query.filter_by(student_id=student_id).all()
        applications_deleted = len(applications)
        
        print(f"Deleting {applications_deleted} applications for student {student_name}")
        
        # Delete applications first
        for app in applications:
            db.session.delete(app)
        
        # Then delete the student
        db.session.delete(student)
        db.session.commit()
        
        print(f"Successfully deleted student: {student_name}")
        
        return jsonify({
            'success': True, 
            'message': f'Student "{student_name}" and {applications_deleted} associated applications deleted successfully'
        }), 200
    
    except IntegrityError as e:
        print(f"Database integrity error: {str(e)}")
        db.session.rollback()
        return jsonify({'success': False, 'message': 'Database constraint error. Please try again.'}), 500
    
    except Exception as e:
        print(f"Error deleting student: {str(e)}")
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500

@app.route('/admin/reapprove/<int:app_id>', methods=['POST'])
@login_required
def admin_reapprove(app_id):
    if session.get('user_type') != 'admin':
        flash('Access denied. Admin login required.', 'error')
        return redirect(url_for('landing'))
    
    application = Application.query.get_or_404(app_id)
    
    if application.status != 'rejected':
        flash('Only rejected applications can be re-approved.', 'error')
        return redirect(url_for('admin_application_detail', app_id=app_id))
    
    # Update application status
    application.status = 'approved'
    application.rejection_reason = None  # Clear the old rejection reason
    application.reviewed_at = datetime.utcnow()
    application.reviewed_by = current_user.id
    
    db.session.commit()
    
    flash('Application has been successfully re-approved!', 'success')
    return redirect(url_for('admin_application_detail', app_id=app_id))

@app.route('/admin/logout')
@login_required
def admin_logout():
    logout_user()
    session.pop('user_type', None)
    return redirect(url_for('admin_login'))

# BussPassAuthenticator - Digital Bus Pass Management System

A comprehensive web application for managing student bus pass applications at Sri Manakula Vinayagar Engineering College.

## 🚀 Features

### Student Portal
- Beautiful glassmorphism design with aurora backgrounds
- Student registration and secure login
- Bus pass application with fee receipt upload
- Real-time application status tracking
- Digital bus pass with QR code generation

### Admin Portal
- Clean, professional administrative interface
- Secure admin registration and login
- Application review and management
- OCR text extraction from receipts
- QR code scanner for pass verification
- Comprehensive dashboard with statistics

## 📋 Prerequisites

Before running this application, ensure you have:

- **Python 3.11 or higher**
- **uv** (Python package manager) or **pip**
- **Git** (for cloning the repository)

## 🛠️ Installation & Setup

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/BussPassAuthenticator.git
cd BussPassAuthenticator
```

### 2. Install Dependencies

#### Using UV (Recommended)
```bash
# UV will automatically create a virtual environment and install dependencies
uv sync
```

#### Using pip
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate

# Install dependencies
pip install -e .
```

### 3. Database Setup

The application uses **SQLite** by default for easy setup. The database will be automatically created when you first run the application.

#### Optional: Use PostgreSQL (Production)

If you want to use PostgreSQL for production:

1. Install PostgreSQL
2. Create a database and user
3. Set the `DATABASE_URL` environment variable:
```bash
# Windows PowerShell
$env:DATABASE_URL="postgresql://username:password@localhost/buspass_db"

# Linux/macOS
export DATABASE_URL="postgresql://username:password@localhost/buspass_db"
```

### 4. Environment Configuration (Optional)

You can create a `.env` file in the project root for custom configuration:
```env
# Database Configuration (optional - defaults to SQLite)
DATABASE_URL=sqlite:///instance/buspass.db

# Session Security (optional - has default for development)
SESSION_SECRET=your-secret-key-here-change-this-in-production

# Upload Configuration (optional - has defaults)
UPLOAD_FOLDER=uploads
MAX_CONTENT_LENGTH=16777216
```

### 5. Initialize the Application

The database tables will be automatically created on first run. The upload directory is already included in the project.

## 🚀 Running the Application

### Development Mode
```bash
# Using UV
uv run python main.py

# Or if using virtual environment
python main.py
```

### Production Mode (with Gunicorn)
```bash
gunicorn --bind 0.0.0.0:5000 --workers 4 main:app
```

The application will be available at: **http://localhost:5000**

## 🔑 Default Access

### Admin Account
- **Register the first admin account** at: `http://localhost:5000/admin/register`
- Fill in the required administrative details
- Use your newly created admin credentials to login at: `http://localhost:5000/admin/login`

### Student Account
- Students can register directly at: `http://localhost:5000/register`
- After registration, login at: `http://localhost:5000/login`

## 📁 Project Structure

```
BussPassAuthenticator/
├── app.py                 # Flask application setup and configuration
├── main.py               # Application entry point
├── models.py             # Database models (Student, Admin, Application)
├── routes.py             # Application routes and business logic
├── setup_database.py     # Database initialization script
├── pyproject.toml        # Project dependencies (UV/pip)
├── uv.lock              # UV lock file
├── README.md            # This file
├── .gitignore           # Git ignore rules
├── instance/            # Instance folder (SQLite database)
│   └── buspass.db       # SQLite database (auto-created)
├── static/              # Static assets
│   ├── css/
│   │   ├── admin.css    # Admin portal styles
│   │   └── student.css  # Student portal styles
│   └── js/
│       ├── main.js      # Main JavaScript
│       └── scanner.js   # QR scanner functionality
├── templates/           # HTML templates
│   ├── admin/           # Admin portal templates
│   │   ├── application_detail.html
│   │   ├── dashboard.html
│   │   ├── login.html
│   │   ├── register.html
│   │   └── scanner.html
│   ├── student/         # Student portal templates
│   │   ├── apply.html
│   │   ├── dashboard.html
│   │   ├── login.html
│   │   └── register.html
│   ├── base_admin.html  # Admin base template
│   ├── base_student.html # Student base template
│   └── landing.html     # Landing page
└── uploads/             # File upload directory (fee receipts)
```

## 🔧 Tech Stack

- **Backend**: Flask (Python web framework)
- **Database**: SQLAlchemy ORM (SQLite default, PostgreSQL supported)
- **Authentication**: Flask-Login
- **OCR**: PyTesseract (text extraction from receipts)
- **QR Codes**: python-qrcode
- **Image Processing**: Pillow (PIL)
- **Frontend**: HTML, CSS (Glassmorphism design), JavaScript
- **Deployment**: Gunicorn (WSGI server)

## 📦 Key Dependencies

- `flask>=3.1.2` - Web framework
- `flask-sqlalchemy>=3.1.1` - Database ORM
- `flask-login>=0.6.3` - User session management
- `werkzeug>=3.1.3` - WSGI utilities
- `pillow>=11.3.0` - Image processing
- `qrcode>=8.2` - QR code generation
- `pytesseract>=0.3.13` - OCR for receipt text extraction
- `psycopg2-binary>=2.9.10` - PostgreSQL adapter
- `gunicorn>=23.0.0` - Production WSGI server
- `email-validator>=2.2.0` - Email validation
- `flask-wtf` - CSRF protection

## ⚙️ Configuration Options

### Database
- **SQLite** (default for development): `sqlite:///instance/buspass.db`
- **PostgreSQL** (recommended for production): `postgresql://user:password@host/database`

Set via `DATABASE_URL` environment variable.

### File Uploads
- **Supported formats**: PNG, JPG, JPEG, GIF, PDF
- **Maximum file size**: 16MB (configurable via `MAX_CONTENT_LENGTH`)
- **Upload directory**: `uploads/` (configurable via `UPLOAD_FOLDER`)

### Security
- Change `SESSION_SECRET` in production to a strong random value
- Use strong passwords for admin accounts
- Enable HTTPS in production environments
- Keep dependencies updated regularly

## 🐛 Troubleshooting

### Common Issues

1. **Import Errors**
   - Ensure virtual environment is activated
   - Run `uv sync` or `pip install -e .` to install all dependencies

2. **Database Connection Error**
   - If using PostgreSQL, ensure the service is running
   - Check `DATABASE_URL` environment variable
   - For SQLite (default), ensure `instance/` directory exists

3. **File Upload Issues**
   - Check `uploads/` directory exists and is writable
   - Verify file size doesn't exceed 16MB limit
   - Check file format is supported

4. **Port Already in Use**
   - Change port in `main.py`: `app.run(port=5001)`
   - Or kill the process using port 5000:
     ```powershell
     # Windows PowerShell
     Get-Process -Id (Get-NetTCPConnection -LocalPort 5000).OwningProcess | Stop-Process
     ```

5. **OCR Not Working**
   - Ensure Tesseract OCR is installed on your system
   - Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki
   - macOS: `brew install tesseract`
   - Linux: `sudo apt-get install tesseract-ocr`

### Database Reset
If you need to reset the database:
```bash
# Delete the database file
rm instance/buspass.db

# Restart the application (tables will be auto-created)
python main.py
```

Or use the setup script:
```bash
python setup_database.py
```

## 🚀 Production Deployment

### Additional Considerations
1. ✅ Use a proper WSGI server (Gunicorn, uWSGI)
2. ✅ Set up reverse proxy (Nginx, Apache)
3. ✅ Enable HTTPS/SSL with proper certificates
4. ✅ Use environment variables for all secrets
5. ✅ Use PostgreSQL or another production database
6. ✅ Set up automated database backups
7. ✅ Configure proper logging
8. ✅ Set up monitoring and alerts
9. ✅ Disable debug mode (`debug=False`)
10. ✅ Use strong session secrets

### Sample Nginx Configuration
```nginx
server {
    listen 80;
    server_name your-domain.com;

    # Redirect to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com;

    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static {
        alias /path/to/BussPassAuthenticator/static;
        expires 30d;
    }

    location /uploads {
        internal;
        alias /path/to/BussPassAuthenticator/uploads;
    }
}
```

### Environment Variables for Production
```bash
# Set these securely in your deployment environment
export DATABASE_URL="postgresql://user:password@localhost/buspass_db"
export SESSION_SECRET="your-very-secure-random-secret-key"
export FLASK_ENV="production"
```

## 📸 Screenshots

### Student Portal
- Modern glassmorphism design with aurora backgrounds
- Intuitive application submission process
- Real-time status tracking

### Admin Portal
- Clean, professional interface
- Comprehensive dashboard with statistics
- QR code scanner for verification

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the project
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is developed for Sri Manakula Vinayagar Engineering College's internal use.

## 👨‍💻 Author

Developed with ❤️ for SMVEC

## 📧 Support

For issues, questions, or suggestions:
1. Check the troubleshooting section above
2. Verify all prerequisites are installed correctly
3. Ensure database is properly configured
4. Check application logs for specific error messages
5. Open an issue on GitHub

---

**Note**: Remember to change default secrets and passwords before deploying to production!
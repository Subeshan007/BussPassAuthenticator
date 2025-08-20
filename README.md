# SMVEC Digital Bus Pass System

A comprehensive web application for managing student bus pass applications at Sri Manakula Vinayagar Engineering College.

## Features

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

## Prerequisites

Before running this application on your laptop, ensure you have:

- **Python 3.11 or higher**
- **PostgreSQL 12 or higher**
- **Git** (for cloning the repository)

## Installation & Setup

### 1. Clone the Repository
```bash
git clone <repository-url>
cd smvec-bus-pass-system
```

### 2. Create Virtual Environment
```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

If `requirements.txt` doesn't exist, install manually:
```bash
pip install flask flask-sqlalchemy flask-login werkzeug psycopg2-binary pillow qrcode gunicorn
```

### 4. Database Setup

#### Install PostgreSQL
- **Windows**: Download from [postgresql.org](https://www.postgresql.org/download/windows/)
- **macOS**: `brew install postgresql` or download from postgresql.org
- **Linux**: `sudo apt-get install postgresql postgresql-contrib`

#### Create Database
```bash
# Start PostgreSQL service
# Windows: Use Services app or pg_ctl
# macOS: brew services start postgresql
# Linux: sudo systemctl start postgresql

# Connect to PostgreSQL
sudo -u postgres psql

# Create database and user
CREATE DATABASE smvec_buspass;
CREATE USER buspass_user WITH PASSWORD 'your_password_here';
GRANT ALL PRIVILEGES ON DATABASE smvec_buspass TO buspass_user;
\q
```

### 5. Environment Configuration

Create a `.env` file in the project root:
```env
# Database Configuration
DATABASE_URL=postgresql://buspass_user:your_password_here@localhost/smvec_buspass

# Session Security
SESSION_SECRET=your-secret-key-here-change-this-in-production

# Optional: Upload Configuration
UPLOAD_FOLDER=uploads
MAX_CONTENT_LENGTH=16777216
```

### 6. Initialize Database Tables
```bash
python -c "from app import app, db; app.app_context().push(); db.create_all(); print('Database tables created!')"
```

### 7. Create Upload Directory
```bash
mkdir uploads
```

## Running the Application

### Development Mode
```bash
python main.py
```

### Production Mode (with Gunicorn)
```bash
gunicorn --bind 0.0.0.0:5000 --workers 4 main:app
```

The application will be available at: `http://localhost:5000`

## Default Access

### Admin Account
- **No default admin account** - You must register the first admin account
- Go to: `http://localhost:5000/admin/register`
- Fill in the required administrative details
- Use your newly created admin credentials to login

### Student Account
- Students can register directly through the web interface
- Go to: `http://localhost:5000/register`

## Project Structure

```
smvec-bus-pass-system/
├── app.py                 # Flask application setup
├── main.py               # Application entry point
├── models.py             # Database models
├── routes.py             # Application routes
├── requirements.txt      # Python dependencies
├── static/               # Static assets
│   ├── css/
│   │   ├── admin.css     # Admin portal styles
│   │   └── student.css   # Student portal styles
│   └── js/
│       ├── main.js       # Main JavaScript
│       └── scanner.js    # QR scanner functionality
├── templates/            # HTML templates
│   ├── admin/            # Admin portal templates
│   ├── student/          # Student portal templates
│   ├── base_admin.html   # Admin base template
│   ├── base_student.html # Student base template
│   └── landing.html      # Landing page
└── uploads/              # File upload directory
```

## Configuration Options

### Database
- **SQLite** (for development): `sqlite:///buspass.db`
- **PostgreSQL** (recommended): `postgresql://user:password@host/database`

### File Uploads
- Supported formats: PNG, JPG, JPEG, GIF, PDF
- Maximum file size: 16MB (configurable)
- Upload directory: `uploads/` (configurable)

### Security
- Change `SESSION_SECRET` in production
- Use strong admin passwords
- Consider HTTPS in production

## Troubleshooting

### Common Issues

1. **Database Connection Error**
   - Ensure PostgreSQL is running
   - Check database credentials in `.env`
   - Verify database exists and user has permissions

2. **Import Errors**
   - Ensure virtual environment is activated
   - Install all required dependencies

3. **File Upload Issues**
   - Check `uploads/` directory exists and is writable
   - Verify file size limits in configuration

4. **Port Already in Use**
   - Change port in `main.py`: `app.run(port=5001)`
   - Or kill process using port 5000

### Database Reset
If you need to reset the database:
```bash
python -c "from app import app, db; app.app_context().push(); db.drop_all(); db.create_all(); print('Database reset complete!')"
```

## Production Deployment

### Additional Considerations
1. Use a proper WSGI server (Gunicorn, uWSGI)
2. Set up reverse proxy (Nginx, Apache)
3. Enable HTTPS/SSL
4. Use environment variables for secrets
5. Set up database backups
6. Configure logging
7. Use a production database with connection pooling

### Sample Nginx Configuration
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }

    location /static {
        alias /path/to/your/app/static;
    }
}
```

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Verify all prerequisites are installed correctly
3. Ensure database is properly configured and running
4. Check application logs for specific error messages

## License

This project is developed for Sri Manakula Vinayagar Engineering College's internal use.
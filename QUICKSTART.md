# 🚀 Quick Start Guide

Get BussPassAuthenticator running in 5 minutes!

## Prerequisites
- Python 3.11+
- Git

## Installation

```powershell
# 1. Clone the repository
git clone https://github.com/YOUR-USERNAME/BussPassAuthenticator.git
cd BussPassAuthenticator

# 2. Install dependencies (using UV - recommended)
uv sync

# OR using pip
python -m venv venv
.\venv\Scripts\activate
pip install -e .

# 3. Run the application
uv run python main.py
# OR if using venv
python main.py
```

## First Time Setup

1. **Open your browser**: http://localhost:5000

2. **Register as Admin**:
   - Go to: http://localhost:5000/admin/register
   - Fill in your details
   - Login at: http://localhost:5000/admin/login

3. **Test as Student**:
   - Go to: http://localhost:5000/register
   - Create a student account
   - Submit a test application

## Key URLs

- **Landing Page**: http://localhost:5000
- **Student Login**: http://localhost:5000/login
- **Student Register**: http://localhost:5000/register
- **Admin Login**: http://localhost:5000/admin/login
- **Admin Register**: http://localhost:5000/admin/register

## Default Configuration

- **Database**: SQLite (auto-created in `instance/buspass.db`)
- **Upload Directory**: `uploads/`
- **Port**: 5000
- **Debug Mode**: Enabled (development)

## Troubleshooting

### Port already in use?
```powershell
# Kill process on port 5000
Get-Process -Id (Get-NetTCPConnection -LocalPort 5000).OwningProcess | Stop-Process

# Or change port in main.py
```

### Import errors?
```powershell
# Reinstall dependencies
uv sync --force
# OR
pip install -e . --force-reinstall
```

### Database issues?
```powershell
# Reset database
Remove-Item instance\buspass.db
python main.py  # Will recreate tables
```

## Production Deployment

For production, see the full [README.md](README.md) for:
- PostgreSQL setup
- Gunicorn configuration
- Nginx reverse proxy
- SSL/HTTPS setup
- Environment variables

## Need Help?

Check the [README.md](README.md) for detailed documentation!

---

Made with ❤️ for SMVEC

# SMVEC Digital Bus Pass System

## Overview

The SMVEC Digital Bus Pass System is a web-based application designed for Sri Manakula Vinayagar Engineering College to manage student bus pass applications and approvals. The system provides separate interfaces for students and administrators, enabling students to apply for digital bus passes by uploading fee receipts and allowing administrators to review, approve, or reject applications with built-in QR code verification capabilities.

## User Preferences

Preferred communication style: Simple, everyday language.

## Recent Changes

### August 20, 2025
- **Landing Page**: Created professional landing page with dual portal access
- **Admin System Overhaul**: Removed default credentials, implemented secure admin registration
- **Enhanced Security**: Added proper access controls preventing students from accessing admin functions
- **Database Schema**: Updated admin model with comprehensive fields (email, department, employee_id, full_name)
- **Setup Documentation**: Added complete setup instructions for local deployment (README.md)
- **Deployment Ready**: Created setup scripts and environment configuration templates

## System Architecture

### Backend Framework
- **Flask-based Python application** serving as the core web framework
- **SQLAlchemy ORM** for database operations with SQLite as the default database (configurable to other databases via DATABASE_URL environment variable)
- **Flask-Login** for session management and user authentication
- **Werkzeug** for password hashing and security utilities

### Database Design
The system uses a relational database with three main entities:
- **Student model**: Stores student credentials, personal information, and registration data
- **Admin model**: Enhanced with comprehensive fields including email, department, employee_id, and full_name for secure authentication
- **Application model**: Tracks bus pass applications with status workflow (pending → approved/rejected)

### Authentication System
- **Dual authentication paths**: Separate login flows for students and administrators
- **Session-based authentication** using Flask-Login with user type differentiation stored in sessions
- **Role-based access control** ensuring students and admins access only their respective interfaces

### File Upload and Processing
- **Secure file upload** with file type validation and size limits (16MB maximum)
- **Mock OCR processing** for receipt text extraction (currently simulated, ready for Tesseract integration)
- **Organized file storage** in dedicated uploads directory with secure filename handling

### QR Code Generation and Verification
- **Dynamic QR code generation** using the qrcode library for approved applications
- **Base64 encoding** for efficient QR code storage and display
- **Real-time verification system** with camera-based scanning capabilities

### Frontend Architecture
- **Template-based rendering** using Jinja2 templates with separate base templates for student and admin interfaces
- **Bootstrap 5** for responsive design and UI components
- **Custom CSS** with glassmorphism effects for the student interface and clean admin styling
- **Progressive enhancement** with JavaScript for file upload interactions and QR scanning

### Application Workflow
The system implements a clear state management workflow:
1. **Student registration and login**
2. **Application submission** with fee receipt upload
3. **Admin review process** with OCR text analysis
4. **Approval/rejection** with optional feedback
5. **Digital pass generation** with unique QR codes for approved applications

## External Dependencies

### Frontend Libraries
- **Bootstrap 5**: UI framework for responsive design and components
- **Font Awesome**: Icon library for consistent iconography
- **HTML5-QRCode**: Client-side QR code scanning functionality

### Python Packages
- **Flask**: Core web framework
- **Flask-SQLAlchemy**: Database ORM and migrations
- **Flask-Login**: User session management
- **Werkzeug**: Security utilities and password hashing
- **qrcode**: QR code generation library
- **Pillow (PIL)**: Image processing for QR code generation

### Infrastructure Requirements
- **Database**: PostgreSQL (recommended) or SQLite for development, configurable via DATABASE_URL environment variable
- **File storage**: Local filesystem for receipt uploads with organized directory structure
- **Session management**: Server-side sessions with configurable secret key
- **Environment Configuration**: .env file support for secure configuration management

### Setup and Deployment
- **Complete Documentation**: README.md with step-by-step setup instructions for local deployment
- **Database Setup Script**: Automated database initialization (setup_database.py)
- **Environment Template**: .env.example for easy configuration
- **Local Development**: Full instructions for running on personal laptops (Windows, macOS, Linux)
- **Production Ready**: Guidelines for production deployment with Nginx/Apache and Gunicorn
- **Package Management**: Comprehensive dependency list for easy installation

The system is designed to be deployment-ready with comprehensive documentation and setup scripts, making it suitable for both development and production environments across different platforms.
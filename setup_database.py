#!/usr/bin/env python3
"""
Database Setup Script for SMVEC Digital Bus Pass System
Run this script to initialize the database tables.
"""

import os
import sys
from app import app, db

def setup_database():
    """Initialize database tables and create upload directory."""
    try:
        # Create application context
        with app.app_context():
            print("Creating database tables...")
            db.create_all()
            print("✓ Database tables created successfully!")
            
        # Create upload directory if it doesn't exist
        upload_dir = app.config.get('UPLOAD_FOLDER', 'uploads')
        if not os.path.exists(upload_dir):
            os.makedirs(upload_dir)
            print(f"✓ Upload directory '{upload_dir}' created!")
        else:
            print(f"✓ Upload directory '{upload_dir}' already exists!")
            
        print("\n🎉 Database setup completed successfully!")
        print("\nNext steps:")
        print("1. Start the application: python main.py")
        print("2. Open browser to: http://localhost:5000")
        print("3. Register an admin account at: http://localhost:5000/admin/register")
        print("4. Students can register at: http://localhost:5000/register")
        
    except Exception as e:
        print(f"❌ Error setting up database: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure PostgreSQL is running")
        print("2. Check your DATABASE_URL in environment variables")
        print("3. Verify database user has proper permissions")
        sys.exit(1)

if __name__ == "__main__":
    print("SMVEC Digital Bus Pass System - Database Setup")
    print("=" * 50)
    setup_database()
"""
Database Setup and Migration Script
Run this script to initialize the PostgreSQL database
"""

import sys
import os
from getpass import getpass
import subprocess

# Add backend directory to path
sys.path.insert(0, os.path.dirname(__file__))

from database import init_database, SessionLocal, User
from auth import AuthService

def check_postgresql():
    """Check if PostgreSQL is installed and running"""
    print("🔍 Checking PostgreSQL...")
    try:
        result = subprocess.run(
            ["pg_isready"],
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            print("✅ PostgreSQL is running")
            return True
        else:
            print("❌ PostgreSQL is not running")
            return False
    except FileNotFoundError:
        print("❌ PostgreSQL is not installed")
        return False

def create_database():
    """Create database if it doesn't exist"""
    print("\n📦 Creating database...")
    
    db_name = "quantum_trading_db"
    db_user = "trading_user"
    db_password = "trading_pass"
    
    # Instructions for creating database
    print(f"""
    Please run the following commands in PostgreSQL:
    
    1. Login as postgres user:
       sudo -u postgres psql
    
    2. Create user and database:
       CREATE USER {db_user} WITH PASSWORD '{db_password}';
       CREATE DATABASE {db_name} OWNER {db_user};
       GRANT ALL PRIVILEGES ON DATABASE {db_name} TO {db_user};
       \\q
    
    3. Set environment variable (add to ~/.bashrc or ~/.zshrc):
       export DATABASE_URL="postgresql://{db_user}:{db_password}@localhost:5432/{db_name}"
    """)
    
    input("Press Enter after you've created the database...")

def initialize_tables():
    """Initialize database tables"""
    print("\n📊 Creating database tables...")
    try:
        init_database()
        print("✅ All tables created successfully")
        return True
    except Exception as e:
        print(f"❌ Error creating tables: {e}")
        return False

def create_admin_user():
    """Create initial admin user"""
    print("\n👤 Creating admin user...")
    
    db = SessionLocal()
    
    try:
        # Check if admin exists
        existing_admin = db.query(User).filter(User.is_admin == True).first()
        
        if existing_admin:
            print(f"✅ Admin user already exists: {existing_admin.username}")
            return
        
        # Get admin details
        print("\nEnter admin user details:")
        username = input("Username: ").strip()
        email = input("Email: ").strip()
        password = getpass("Password: ")
        password_confirm = getpass("Confirm Password: ")
        
        if password != password_confirm:
            print("❌ Passwords don't match")
            return
        
        full_name = input("Full Name (optional): ").strip() or None
        
        # Create admin user
        admin = AuthService.create_user(
            db=db,
            username=username,
            email=email,
            password=password,
            full_name=full_name,
            is_admin=True
        )
        
        print(f"✅ Admin user created: {admin.username}")
        
    except Exception as e:
        print(f"❌ Error creating admin user: {e}")
    finally:
        db.close()

def run_migration():
    """Run complete database migration"""
    print("=" * 60)
    print("🗄️  QUANTUM TRADING BOT - DATABASE SETUP")
    print("=" * 60)
    
    # Step 1: Check PostgreSQL
    if not check_postgresql():
        print("\n⚠️  Please install and start PostgreSQL first")
        print("   Ubuntu/Debian: sudo apt-get install postgresql")
        print("   macOS: brew install postgresql")
        return
    
    # Step 2: Create database
    create_db = input("\nDo you need to create the database? (y/n): ").lower()
    if create_db == 'y':
        create_database()
    
    # Step 3: Initialize tables
    if not initialize_tables():
        return
    
    # Step 4: Create admin user
    create_admin = input("\nCreate admin user? (y/n): ").lower()
    if create_admin == 'y':
        create_admin_user()
    
    print("\n" + "=" * 60)
    print("✅ DATABASE SETUP COMPLETE!")
    print("=" * 60)
    print("\n📝 Next steps:")
    print("   1. Set DATABASE_URL environment variable")
    print("   2. Start the backend: python main_phase1.py")
    print("   3. Access API docs: http://localhost:8000/docs")

if __name__ == "__main__":
    run_migration()

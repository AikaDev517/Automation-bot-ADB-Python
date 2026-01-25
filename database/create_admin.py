"""
Create Admin User
Utility script to create admin users for the web panel
"""

import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from werkzeug.security import generate_password_hash
from database.session import get_db, init_database
from database.models import Admin
from core.app import app as core_app

def create_admin(username, password, email=None, full_name=None, is_super_admin=False):
    """Create an admin user"""
    try:
        # Initialize database if needed
        if not core_app.initialized:
            core_app.initialize()
        else:
            init_database()  # Ensure tables exist
        
        with get_db() as db:
            # Check if admin already exists
            existing = db.query(Admin).filter(Admin.username == username).first()
            if existing:
                print(f"[ERROR] Admin '{username}' already exists!")
                return False
            
            # Create new admin
            password_hash = generate_password_hash(password)
            admin = Admin(
                username=username,
                password_hash=password_hash,
                email=email,
                full_name=full_name,
                is_super_admin=is_super_admin,
                is_active=True
            )
            
            db.add(admin)
            db.commit()
            
            print(f"[OK] Admin '{username}' created successfully!")
            print(f"   - Super Admin: {is_super_admin}")
            if email:
                print(f"   - Email: {email}")
            return True
            
    except Exception as e:
        print(f"[ERROR] Error creating admin: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Create an admin user for the web panel')
    parser.add_argument('username', help='Admin username')
    parser.add_argument('password', help='Admin password')
    parser.add_argument('--email', help='Admin email (optional)')
    parser.add_argument('--name', help='Full name (optional)')
    parser.add_argument('--super', action='store_true', help='Make this a super admin')
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("Creating Admin User")
    print("=" * 60)
    
    success = create_admin(
        username=args.username,
        password=args.password,
        email=args.email,
        full_name=args.name,
        is_super_admin=args.super
    )
    
    if success:
        print("\n[OK] Admin user created! You can now login to the web panel.")
        print(f"   URL: http://localhost:5000")
        print(f"   Username: {args.username}")
    else:
        print("\n[ERROR] Failed to create admin user.")
        sys.exit(1)

"""
Check and List Admin Users
Utility script to check existing admin users in the database
"""

import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from database.session import get_db, init_database
from database.models import Admin
from core.app import app as core_app

def check_admins():
    """Check existing admin users"""
    try:
        # Initialize database if needed
        if not core_app.initialized:
            core_app.initialize()
        else:
            init_database()  # Ensure tables exist
        
        with get_db() as db:
            admins = db.query(Admin).all()
            
            if not admins:
                print("\n[WARNING] No admin users found in the database!")
                print("\nTo create an admin user, run:")
                print("   python database/create_admin.py <username> <password> --super")
                print("\nOr initialize the database with default users:")
                print("   python database/init_db.py")
                return False
            
            print("\n" + "=" * 60)
            print("Existing Admin Users")
            print("=" * 60)
            print(f"\nFound {len(admins)} admin user(s):\n")
            
            for admin in admins:
                status = "ACTIVE" if admin.is_active else "INACTIVE"
                super_status = "Super Admin" if admin.is_super_admin else "Regular Admin"
                print(f"  Username: {admin.username}")
                print(f"  Status: {status}")
                print(f"  Type: {super_status}")
                if admin.email:
                    print(f"  Email: {admin.email}")
                if admin.full_name:
                    print(f"  Full Name: {admin.full_name}")
                if admin.last_login:
                    print(f"  Last Login: {admin.last_login}")
                print("-" * 60)
            
            return True
            
    except Exception as e:
        print(f"[ERROR] Error checking admin users: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == '__main__':
    print("=" * 60)
    print("Checking Admin Users")
    print("=" * 60)
    check_admins()
    print("\n" + "=" * 60)

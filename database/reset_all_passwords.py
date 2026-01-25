"""
Reset All Admin Passwords
Utility script to reset all admin passwords to their default values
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

def reset_passwords():
    """Reset all admin passwords to defaults"""
    try:
        # Initialize database if needed
        if not core_app.initialized:
            core_app.initialize()
        else:
            init_database()  # Ensure tables exist
        
        with get_db() as db:
            # Default passwords
            default_passwords = {
                'admin': 'admin123',
                'manager': 'manager123',
                'operator': 'operator123'
            }
            
            print("=" * 60)
            print("Resetting Admin Passwords")
            print("=" * 60)
            
            for username, password in default_passwords.items():
                admin = db.query(Admin).filter(Admin.username == username).first()
                
                if admin:
                    admin.password_hash = generate_password_hash(password)
                    print(f"[OK] Reset password for '{username}'")
                else:
                    print(f"[WARNING] Admin '{username}' not found, skipping")
            
            db.commit()
            print("\n[OK] All passwords have been reset!")
            print("\nDefault Credentials:")
            print("  admin / admin123 (Super Admin)")
            print("  manager / manager123 (Regular Admin)")
            print("  operator / operator123 (Regular Admin)")
            
            return True
            
    except Exception as e:
        print(f"[ERROR] Error resetting passwords: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == '__main__':
    reset_passwords()
    print("\n" + "=" * 60)

"""
Test Password Verification
Utility script to test if password hashing/verification works correctly
"""

import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from werkzeug.security import check_password_hash, generate_password_hash
from database.session import get_db, init_database
from database.models import Admin
from core.app import app as core_app

def test_password():
    """Test password verification for admin user"""
    try:
        # Initialize database if needed
        if not core_app.initialized:
            core_app.initialize()
        else:
            init_database()  # Ensure tables exist
        
        with get_db() as db:
            admin = db.query(Admin).filter(Admin.username == 'admin').first()
            
            if not admin:
                print("[ERROR] Admin user 'admin' not found!")
                return False
            
            print("=" * 60)
            print("Testing Password Verification")
            print("=" * 60)
            print(f"\nAdmin Username: {admin.username}")
            print(f"Password Hash: {admin.password_hash[:50]}...")
            print(f"Is Active: {admin.is_active}")
            print("\n" + "-" * 60)
            
            # Test with default password
            test_password = 'admin123'
            print(f"\nTesting password: '{test_password}'")
            
            # Check password
            is_valid = check_password_hash(admin.password_hash, test_password)
            
            print(f"Result: {'VALID' if is_valid else 'INVALID'}")
            
            if not is_valid:
                print("\n[WARNING] Password verification failed!")
                print("This might indicate a password hashing issue.")
                print("\nLet's try to reset the admin password...")
                
                # Reset password
                new_hash = generate_password_hash(test_password)
                admin.password_hash = new_hash
                db.commit()
                
                # Test again
                is_valid_after = check_password_hash(admin.password_hash, test_password)
                print(f"\nAfter reset - Result: {'VALID' if is_valid_after else 'INVALID'}")
                
                if is_valid_after:
                    print("\n[OK] Password has been reset! Try logging in again with:")
                    print(f"   Username: admin")
                    print(f"   Password: admin123")
            
            return is_valid
            
    except Exception as e:
        print(f"[ERROR] Error testing password: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == '__main__':
    test_password()
    print("\n" + "=" * 60)

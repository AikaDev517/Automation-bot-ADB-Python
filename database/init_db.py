import sys
import os
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from database.session import init_database
from database.models import Admin
from werkzeug.security import generate_password_hash

def create_default_admin():
    """Create default admin users if they don't exist"""
    try:
        from database.session import get_db
        
        with get_db() as db:
            # Sample admin users to create
            sample_admins = [
                {
                    'username': 'admin',
                    'password': 'admin123',
                    'email': 'admin@example.com',
                    'full_name': 'System Administrator',
                    'is_super_admin': True
                },
                {
                    'username': 'manager',
                    'password': 'manager123',
                    'email': 'manager@example.com',
                    'full_name': 'Team Manager',
                    'is_super_admin': False
                },
                {
                    'username': 'operator',
                    'password': 'operator123',
                    'email': 'operator@example.com',
                    'full_name': 'System Operator',
                    'is_super_admin': False
                }
            ]
            
            created_count = 0
            skipped_count = 0
            
            for admin_data in sample_admins:
                # Check if admin already exists
                existing = db.query(Admin).filter(Admin.username == admin_data['username']).first()
                if existing:
                    print(f"   [WARNING] Admin '{admin_data['username']}' already exists. Skipping.")
                    skipped_count += 1
                    continue
                
                # Get credentials from environment if available, otherwise use defaults
                if admin_data['username'] == 'admin':
                    username = os.getenv('ADMIN_USERNAME', admin_data['username'])
                    password = os.getenv('ADMIN_PASSWORD', admin_data['password'])
                else:
                    username = admin_data['username']
                    password = admin_data['password']
                
                # Create admin user
                admin = Admin(
                    username=username,
                    password_hash=generate_password_hash(password),
                    email=admin_data['email'],
                    full_name=admin_data['full_name'],
                    is_super_admin=admin_data['is_super_admin'],
                    is_active=True
                )
                
                db.add(admin)
                created_count += 1
                
                print(f"   [OK] Created admin: {username} ({admin_data['full_name']})")
                print(f"      Password: {password}")
                print(f"      Super Admin: {admin_data['is_super_admin']}")
            
            if created_count > 0:
                db.commit()
                print(f"\n[OK] Successfully created {created_count} admin user(s)!")
                if skipped_count > 0:
                    print(f"   (Skipped {skipped_count} existing user(s))")
                print(f"\n[WARNING] IMPORTANT: Please change the default passwords after first login!")
            elif skipped_count > 0:
                print(f"\n   All admin users already exist. No new users created.")
            else:
                print(f"\n   No admin users were created.")
                
    except Exception as e:
        print(f"[WARNING] Could not create admin users: {e}")
        import traceback
        traceback.print_exc()
        print("   You can create admin users manually using: python database/create_admin.py")

if __name__ == '__main__':
    print("=" * 60)
    print("Initializing Database")
    print("=" * 60)
    print("\nStep 1: Creating database tables...")
    try:
        init_database()
        print("[OK] Database tables created successfully!")
        
        # Try to create sample admin users
        print("\nStep 2: Creating sample admin users...")
        print("-" * 60)
        create_default_admin()
        print("-" * 60)
        
        print("\n" + "=" * 60)
        print("[OK] Database initialization complete!")
        print("=" * 60)
        print("\nSample Admin Accounts Created:")
        print("  1. admin / admin123 (Super Admin)")
        print("  2. manager / manager123 (Regular Admin)")
        print("  3. operator / operator123 (Regular Admin)")
        print("\n[WARNING] Remember to change default passwords after first login!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n[ERROR] Error initializing database: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

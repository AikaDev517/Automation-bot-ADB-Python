"""
Test Database Connection

Quick script to test MySQL database connection.
"""

import sys
from database.session import engine, DATABASE_URL
from sqlalchemy import text

def test_connection():
    """Test database connection"""
    print("=" * 60)
    print("Testing MySQL Database Connection")
    print("=" * 60)
    print(f"Database URL: {DATABASE_URL.replace('password', '***')}")
    print()
    
    try:
        # Test connection
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            result.fetchone()
            print("✅ Database connection successful!")
            print()
            
            # Check if database exists
            result = conn.execute(text("SELECT DATABASE()"))
            db_name = result.fetchone()[0]
            print(f"✅ Connected to database: {db_name}")
            print()
            
            # Check MySQL version
            result = conn.execute(text("SELECT VERSION()"))
            version = result.fetchone()[0]
            print(f"✅ MySQL version: {version}")
            print()
            
            # List existing tables
            result = conn.execute(text("SHOW TABLES"))
            tables = [row[0] for row in result.fetchall()]
            
            if tables:
                print(f"✅ Found {len(tables)} table(s):")
                for table in tables:
                    print(f"   - {table}")
            else:
                print("ℹ️  No tables found. Run 'python database/init_db.py' to create tables.")
            print()
            
            return True
            
    except Exception as e:
        print("❌ Database connection failed!")
        print(f"Error: {e}")
        print()
        print("Troubleshooting:")
        print("1. Check if MySQL server is running")
        print("2. Verify DATABASE_URL in .env file:")
        print("   DATABASE_URL=mysql+pymysql://username:password@localhost/automation_bot?charset=utf8mb4")
        print("3. Ensure database 'automation_bot' exists")
        print("4. Check username and password are correct")
        print("5. Verify user has permissions on the database")
        return False

if __name__ == '__main__':
    success = test_connection()
    sys.exit(0 if success else 1)

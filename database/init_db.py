from database.session import init_database

if __name__ == '__main__':
    print("Initializing database...")
    init_database()
    print("Database initialized successfully!")

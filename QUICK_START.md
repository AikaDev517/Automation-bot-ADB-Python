# ⚡ Quick Start Guide

Get the Automation Bot System running in 5 minutes!

## 🚀 Fast Setup

### 1. Install Dependencies

```bash
# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Install packages
pip install -r requirment.txt
playwright install chromium
```

### 2. Setup Database

```bash
# Create database in MySQL
mysql -u root -p
CREATE DATABASE automation_bot CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
exit;

# Test database connection
python test_database.py
```

### 3. Configure Environment

```bash
# Copy example .env file
copy .env.example .env  # Windows
# cp .env.example .env  # Linux/Mac

# Edit .env file and update:
# - DATABASE_URL with your MySQL credentials
# - ADMIN_PASSWORD
# - API_SECRET_KEY
```

### 4. Initialize Database

```bash
# Initialize tables
python database/init_db.py

# Verify setup
python test_database.py
```

### 5. Run the System

```bash
# Development mode (with debugging)
python run_dev.py

# OR Production mode
python run_prod.py
```

## ✅ That's it!

The system should now be running. Check `logs/system.log` for status.

---

**For detailed setup instructions, see [STARTUP_GUIDE.md](STARTUP_GUIDE.md)**

# 🚀 Startup Guide - Automation Bot System

This guide will help you get the Automation Bot System up and running.

## 📋 Prerequisites

Before starting, ensure you have:

1. **Python 3.8+** installed
2. **MySQL/MariaDB** database server running
3. **ADB (Android Debug Bridge)** installed (for mobile wallet automation)
4. **Android device(s)** connected via USB with USB debugging enabled (for mobile automation)

---

## 🔧 Step 1: Environment Setup

### 1.1 Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate
```

### 1.2 Install Dependencies

```bash
# Install Python packages
pip install -r requirment.txt

# Install Playwright browsers
playwright install chromium
```

---

## 🗄️ Step 2: Database Setup

### 2.1 Create Database

Create a MySQL database:

```sql
CREATE DATABASE automation_bot CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 2.2 Configure Database Connection

Create a `.env` file in the project root:

```env
# Database Configuration
DATABASE_URL=mysql+pymysql://username:password@localhost/automation_bot?charset=utf8mb4

# Admin Configuration (for web panel)
ADMIN_USERNAME=admin
ADMIN_PASSWORD=your_secure_password

# API Configuration
API_SECRET_KEY=your_secret_key_here
```

**⚠️ Important:** Replace `username`, `password`, and other values with your actual credentials.

### 2.3 Initialize Database

```bash
python database/init_db.py
```

This will create all necessary tables.

---

## ⚙️ Step 3: Configuration Files

### 3.1 Configure `config/app.yaml`

```yaml
# System limits & behavior
max_running_teams: 10
environment: development  # or 'production'
log_level: INFO
```

### 3.2 Configure `config/browser.yaml`

```yaml
# Browser automation config
headless: true  # Set to false for debugging
timeout: 30000  # milliseconds
slow_motion: 0  # milliseconds delay between actions (0 = no delay)
viewport:
  width: 1920
  height: 1080
```

### 3.3 Configure `config/adb.yaml`

```yaml
# ADB system configuration
enabled: true
retry_limit: 3
timeout: 10  # seconds
device_check_interval: 60  # seconds
```

### 3.4 Configure `config/defaults.yaml`

```yaml
# Default business rules (used if DB rule missing)
default_mode: safe  # or 'unsafe'
min_amount: 10.0
max_amount: 100000.0
daily_limit: 100000.0
monthly_limit: 2000000.0
min_time_gap_seconds: 30
```

---

## 📱 Step 4: ADB Setup (For Mobile Wallets)

### 4.1 Install ADB

**Windows:**
- Download Android Platform Tools from: https://developer.android.com/studio/releases/platform-tools
- Add to PATH

**Linux/Mac:**
```bash
# Ubuntu/Debian
sudo apt-get install adb

# Mac
brew install android-platform-tools
```

### 4.2 Connect Android Device

1. Enable **Developer Options** on your Android device
2. Enable **USB Debugging**
3. Connect device via USB
4. Verify connection:

```bash
adb devices
```

You should see your device listed.

---

## 🏃 Step 5: Run the Project

### Development Mode

```bash
python run_dev.py
```

Or directly:

```bash
python main.py
```

### Production Mode

```bash
python run_prod.py
```

---

## 🧪 Step 6: Verify Installation

### 6.1 Check Logs

Check `logs/system.log` to verify the system started correctly.

### 6.2 Test Database Connection

The system will automatically test the database connection on startup.

### 6.3 Test ADB Connection

If ADB is enabled, the system will detect connected devices on startup.

---

## 🌐 Step 7: Access Web Panel (Optional)

If you want to use the web panel:

1. Start the API server (integrated in `main.py` or run separately):

```bash
# Run API server
cd api
python main.py
```

2. Start the web panel:

```bash
# Run web panel
cd web_panel
python app.py
```

3. Access at: `http://localhost:5000` (or configured port)

---

## 🔍 Troubleshooting

### Database Connection Error

- Verify MySQL is running
- Check `.env` file has correct credentials
- Ensure database exists

### ADB Not Found

- Verify ADB is in PATH
- Run `adb version` to test
- Check `config/adb.yaml` has `enabled: true`

### Import Errors

- Ensure virtual environment is activated
- Run `pip install -r requirment.txt` again
- Check Python version (3.8+)

### Permission Errors

- On Linux/Mac, ensure log directories are writable:
  ```bash
  chmod -R 755 logs/
  chmod -R 755 devices/
  chmod -R 755 sessions/
  ```

---

## 📝 Next Steps

1. **Add Teams**: Use the web panel or API to add teams
2. **Configure Wallets**: Add wallet credentials for each team
3. **Assign Devices**: Assign Android devices to teams
4. **Start Bots**: Start automation bots for active teams

---

## 🆘 Need Help?

- Check `logs/system.log` for detailed error messages
- Check `logs/error.log` for error-specific logs
- Review configuration files for misconfigurations

---

## ✅ Quick Start Checklist

- [ ] Python 3.8+ installed
- [ ] Virtual environment created and activated
- [ ] Dependencies installed (`pip install -r requirment.txt`)
- [ ] MySQL database created
- [ ] `.env` file created with database credentials
- [ ] Configuration files (`config/*.yaml`) configured
- [ ] Database initialized (`python database/init_db.py`)
- [ ] ADB installed and device connected (for mobile automation)
- [ ] Run `python main.py` to start the system

---

**You're all set! 🎉**

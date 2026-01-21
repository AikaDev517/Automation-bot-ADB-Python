# 🗄️ MySQL Database Setup Guide

This guide will help you set up the MySQL database for the Automation Bot System.

## ✅ Database Name Confirmed

Your database name: **`automation_bot`** ✓

---

## 📋 Step 1: Create Database

### Option A: Using MySQL Command Line

```bash
mysql -u root -p
```

Then run:
```sql
CREATE DATABASE automation_bot CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
EXIT;
```

### Option B: Using MySQL Workbench

1. Open MySQL Workbench
2. Connect to your MySQL server
3. Right-click in Schemas panel → Create Schema
4. Name: `automation_bot`
5. Collation: `utf8mb4_unicode_ci`
6. Click Apply

---

## ⚙️ Step 2: Configure Database Connection

### 2.1 Create `.env` File

Create a `.env` file in the project root:

```env
# Database Configuration
# Format: mysql+pymysql://username:password@host:port/database_name?charset=utf8mb4
DATABASE_URL=mysql+pymysql://root:your_password@localhost/automation_bot?charset=utf8mb4
```

**Replace:**
- `root` → Your MySQL username
- `your_password` → Your MySQL password
- `localhost` → Your MySQL host (if different)
- `automation_bot` → Database name (already correct!)

### 2.2 Example Configurations

**Local MySQL (default port 3306):**
```env
DATABASE_URL=mysql+pymysql://root:mypassword@localhost/automation_bot?charset=utf8mb4
```

**Remote MySQL:**
```env
DATABASE_URL=mysql+pymysql://user:pass@192.168.1.100:3306/automation_bot?charset=utf8mb4
```

**With specific port:**
```env
DATABASE_URL=mysql+pymysql://user:pass@localhost:3307/automation_bot?charset=utf8mb4
```

---

## 🧪 Step 3: Test Connection

Run the test script:

```bash
python test_database.py
```

You should see:
```
✅ Database connection successful!
✅ Connected to database: automation_bot
✅ MySQL version: 8.0.x
```

---

## 🏗️ Step 4: Initialize Database Tables

Create all required tables:

```bash
python database/init_db.py
```

This will create:
- `sessions` - Browser session storage
- `credentials` - Login credentials
- `login_attempts` - Login attempt tracking
- (And other tables as you add them)

---

## ✅ Step 5: Verify Setup

Check that tables were created:

```bash
python test_database.py
```

You should see your tables listed.

Or manually check in MySQL:

```sql
USE automation_bot;
SHOW TABLES;
```

---

## 🔧 Troubleshooting

### Error: "Access denied for user"

**Solution:**
- Check username and password in `.env` file
- Verify user has permissions:
  ```sql
  GRANT ALL PRIVILEGES ON automation_bot.* TO 'your_username'@'localhost';
  FLUSH PRIVILEGES;
  ```

### Error: "Unknown database 'automation_bot'"

**Solution:**
- Create the database (see Step 1)
- Verify database name in `.env` matches exactly

### Error: "Can't connect to MySQL server"

**Solution:**
- Check if MySQL service is running
- Verify host and port in `.env`
- Check firewall settings

### Error: "pymysql module not found"

**Solution:**
```bash
pip install pymysql
```

---

## 📝 Quick Checklist

- [ ] MySQL server is running
- [ ] Database `automation_bot` exists
- [ ] `.env` file created with correct `DATABASE_URL`
- [ ] Test connection: `python test_database.py` ✅
- [ ] Initialize tables: `python database/init_db.py` ✅
- [ ] Verify tables created

---

## 🚀 Next Steps

Once database is set up:

1. **Start the system:**
   ```bash
   python run_dev.py
   ```

2. **Check logs:**
   - View `logs/system.log` for startup status

3. **Add teams and wallets:**
   - Use the web panel or API to add your first team

---

**Your MySQL database is ready! 🎉**

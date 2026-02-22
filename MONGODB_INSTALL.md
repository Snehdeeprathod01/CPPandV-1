# MongoDB Installation Guide for Windows

## Quick Install (Recommended)

### Method 1: Direct Download (5 minutes)

1. **Download MongoDB Community Server**
   - Go to: https://www.mongodb.com/try/download/community
   - Version: Latest (7.0+)
   - Platform: Windows
   - Package: MSI
   - Click "Download"

2. **Run the Installer**
   - Double-click the `.msi` file
   - Choose "Complete" installation
   - ✅ Check "Install MongoDB as a Service"
   - ✅ Check "Run service as Network Service user"
   - Data Directory: `C:\Program Files\MongoDB\Server\7.0\data`
   - Log Directory: `C:\Program Files\MongoDB\Server\7.0\log`

3. **Verify Installation**
   ```powershell
   # Check if MongoDB service is running
   Get-Service MongoDB
   
   # Or connect using mongosh
   mongosh
   ```

4. **If Service Isn't Running**
   ```powershell
   # Start MongoDB service
   net start MongoDB
   
   # Or using Services
   # Press Win + R, type: services.msc
   # Find "MongoDB", right-click, Start
   ```

---

## Alternative: Portable ZIP Install (No Admin Rights)

If you don't have admin rights:

1. Download ZIP from MongoDB website
2. Extract to a folder (e.g., `C:\mongodb`)
3. Create data directory: `mkdir C:\mongodb\data`
4. Start manually:
   ```powershell
   cd C:\mongodb\bin
   .\mongod.exe --dbpath C:\mongodb\data
   ```

---

## After Installation

### Test Connection
```powershell
# Option 1: Using mongosh
mongosh --eval "db.version()"

# Option 2: Using mongo (older versions)
mongo --eval "db.version()"
```

### Expected Output
```
MongoDB shell version v7.0.x
connecting to: mongodb://127.0.0.1:27017
Current Mongosh Log ID: ...
Connecting to: mongodb://127.0.0.1:27017/
7.0.x
```

---

## Troubleshooting

### Service Won't Start
```powershell
# Check if port 27017 is in use
netstat -ano | findstr :27017

# Stop any process using the port
taskkill /PID <process_id> /F

# Restart MongoDB
net start MongoDB
```

### Connection Refused
- Ensure Windows Firewall allows MongoDB (port 27017)
- Check `C:\Program Files\MongoDB\Server\7.0\log\mongod.log` for errors

### Missing mongosh Command
- Add to PATH: `C:\Program Files\MongoDB\Server\7.0\bin`
- Or download separately: https://www.mongodb.com/try/download/shell

---

## Once Installed...

Run the application:
```powershell
cd "e:\Nits\Projects\Crime pattern prediction and visualisation"
.\start.bat
```

The script will automatically:
1. ✅ Detect MongoDB is running
2. Create Python virtual environment (if needed)
3. Install Node.js dependencies (if needed)
4. Seed the database with 2000 crime records
5. Start both backend and frontend servers

Then open: **http://localhost:5173** 🚀

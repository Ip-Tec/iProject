# Manual Deployment (Without Docker)

## Prerequisites

1. **PostgreSQL 14+**
   - Download: https://www.postgresql.org/download/windows/
   - Install with default settings

2. **Python 3.11+**
   - Download: https://www.python.org/downloads/
   - ✅ Check "Add Python to PATH" during installation

3. **Node.js 18+**
   - Download: https://nodejs.org/
   - Install LTS version

## Step 1: PostgreSQL Setup

1. **Start PostgreSQL Service**
   ```powershell
   # Check if PostgreSQL is running
   Get-Service postgresql*
   
   # If not running, start it
   Start-Service postgresql-x64-14
   ```

2. **Create Database**
   ```powershell
   # Open psql (use password set during installation)
   psql -U postgres
   ```
   
   In psql:
   ```sql
   CREATE DATABASE iproject;
   CREATE USER iproject WITH PASSWORD 'your-password-here';
   GRANT ALL PRIVILEGES ON DATABASE iproject TO iproject;
   \q
   ```

3. **Initialize Schema**
   ```powershell
   cd C:\Users\innoc\Documents\Apps\iproject\iproject-server
   psql -U iproject -d iproject -f database\init.sql
   ```

## Step 2: Backend Server

1. **Install Dependencies**
   ```powershell
   cd C:\Users\innoc\Documents\Apps\iproject\iproject-server
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

2. **Configure Environment**
   ```powershell
   cp .env.example .env
   notepad .env
   ```
   
   Update `.env`:
   ```
   DATABASE_URL=postgresql+asyncpg://iproject:your-password-here@localhost:5432/iproject
   JWT_SECRET=your-secret-key-change-this
   ```

3. **Generate SSL Certificates** (for production)
   ```powershell
   mkdir certs
   cd certs
   
   # Generate key
   openssl genrsa -out key.pem 4096
   
   # Generate certificate
   openssl req -new -x509 -sha256 -key key.pem -out cert.pem -days 365
   
   cd ..
   ```

4. **Run Server**
   ```powershell
   # Development (without SSL)
   python -m uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
   
   # Production (with SSL)
   python -m uvicorn src.main:app --host 0.0.0.0 --port 8000 --ssl-keyfile=./certs/key.pem --ssl-certfile=./certs/cert.pem
   ```

## Step 3: Dashboard

1. **Install Dependencies**
   ```powershell
   cd C:\Users\innoc\Documents\Apps\iproject\iproject-dashboard
   npm install
   ```

2. **Configure Environment**
   ```powershell
   cp .env.example .env
   notepad .env
   ```
   
   Update `.env`:
   ```
   NEXT_PUBLIC_API_URL=http://localhost:8000
   NEXT_PUBLIC_WS_URL=ws://localhost:8000
   NEXTAUTH_URL=http://localhost:3000
   NEXTAUTH_SECRET=your-secret-here
   ```

3. **Run Dashboard**
   ```powershell
   # Development
   npm run dev
   
   # Production
   npm run build
   npm start
   ```

## Step 4: Access the System

1. **Server**: http://localhost:8000/docs (API documentation)
2. **Dashboard**: http://localhost:3000
3. **Login**: 
   - Username: `admin`
   - Password: `admin123`

## Running as Production Services

### Server as Windows Service

Create `run-server.bat`:
```batch
@echo off
cd C:\Users\innoc\Documents\Apps\iproject\iproject-server
call venv\Scripts\activate.bat
python -m uvicorn src.main:app --host 0.0.0.0 --port 8000
```

Use NSSM (Non-Sucking Service Manager) to create a service:
```powershell
# Download NSSM from https://nssm.cc/download
nssm install iProjectServer "C:\Users\innoc\Documents\Apps\iproject\iproject-server\run-server.bat"
nssm start iProjectServer
```

### Dashboard as Windows Service

Create `run-dashboard.bat`:
```batch
@echo off
cd C:\Users\innoc\Documents\Apps\iproject\iproject-dashboard
npm start
```

```powershell
nssm install iProjectDashboard "C:\Users\innoc\Documents\Apps\iproject\iproject-dashboard\run-dashboard.bat"
nssm start iProjectDashboard
```

## Troubleshooting

### PostgreSQL Connection Issues
```powershell
# Test connection
psql -U iproject -d iproject -h localhost

# Check PostgreSQL is listening
netstat -an | findstr :5432
```

### Port Already in Use
```powershell
# Find process using port 8000
netstat -ano | findstr :8000

# Kill process (use PID from above)
taskkill /PID <pid> /F
```

### Python Module Not Found
```powershell
# Ensure virtual environment is activated
.\venv\Scripts\Activate.ps1

# Reinstall dependencies
pip install -r requirements.txt
```

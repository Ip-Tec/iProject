# iProject Deployment Guide

Complete guide for deploying iProject in a school computer lab environment.

## Overview

iProject consists of three components:
1. **Server** (Backend + Database)
2. **Agent** (Installed on each student computer)
3. **Dashboard** (Web interface for teachers)

## Prerequisites

### Server Requirements
- **OS**: Linux (Ubuntu 20.04+) or Windows Server
- **RAM**: 8GB minimum, 16GB recommended for 50+ computers
- **Storage**: 100GB+ for screenshot storage
- **Network**: Static IP address within school LAN
- **Software**:
  - Docker & Docker Compose (recommended)
  - OR PostgreSQL 14+ and Python 3.11+

### Student Computer Requirements
- **OS**: Windows 10/11
- **RAM**: 4GB minimum
- **Network**: Access to server on LAN
- **Permissions**: Administrator rights for initial installation

### Teacher Computer Requirements
- **Modern web browser** (Chrome, Firefox, Edge)
- **Network**: Access to server on LAN

## Step 1: Server Deployment

### Option A: Docker Deployment (Recommended)

1. **Install Docker and Docker Compose**
   ```bash
   # Ubuntu
   sudo apt update
   sudo apt install docker.io docker-compose -y
   sudo systemctl start docker
   sudo systemctl enable docker
   ```

2. **Clone/Extract iProject**
   ```bash
   cd /opt
   # Extract your iproject folder here
   cd iproject
   ```

3. **Generate SSL Certificates**
   ```bash
   mkdir -p iproject-server/certs
   cd iproject-server/certs
   
   openssl genrsa -out key.pem 4096
   openssl req -new -x509 -sha256 -key key.pem -out cert.pem -days 365 \
     -subj "/C=US/ST=State/L=City/O=School/CN=192.168.1.100"
   
   cd ../..
   ```

4. **Configure Environment**
   ```bash
   cp .env.example .env
   nano .env
   ```
   
   Update these values:
   ```
   DB_PASSWORD=<strong-password>
   JWT_SECRET=<random-32-char-string>
   NEXTAUTH_SECRET=<random-32-char-string>
   ```

5. **Start Services**
   ```bash
   docker-compose up -d
   ```

6. **Verify Deployment**
   ```bash
   docker-compose ps
   docker-compose logs server
   ```

### Option B: Manual Deployment

1. **Install PostgreSQL**
   ```bash
   sudo apt install postgresql-14 -y
   sudo -u postgres createdb iproject
   sudo -u postgres createuser iproject
   sudo -u postgres psql -c "ALTER USER iproject WITH PASSWORD 'your-password';"
   ```

2. **Install Python Dependencies**
   ```bash
   cd iproject-server
   python3.11 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Run Database Migrations**
   ```bash
   alembic upgrade head
   ```

4. **Start Server**
   ```bash
   uvicorn src.main:app --host 0.0.0.0 --port 8000 \
     --ssl-keyfile=./certs/key.pem \
     --ssl-certfile=./certs/cert.pem
   ```

## Step 2: Agent Deployment

### Mass Deployment Strategy

For deploying to multiple computers, use one of these methods:

**Method 1: Group Policy (Windows Domain)**
1. Create a Group Policy Object
2. Add agent installer as a startup script
3. Configure automatic installation

**Method 2: Remote Installation Script**
```powershell
# Install on remote computers
$computers = Get-Content "computers.txt"
foreach ($computer in $computers) {
    Copy-Item -Path "\\server\share\iproject-agent" -Destination "\\$computer\c$\Program Files\" -Recurse
    Invoke-Command -ComputerName $computer -ScriptBlock {
        cd "C:\Program Files\iproject-agent"
        python installer.py --silent --server-url "wss://192.168.1.100:8001"
    }
}
```

**Method 3: Manual Installation (Per Computer)**

1. **Copy Agent Folder**
   - Copy `iproject-agent` folder to `C:\Program Files\`

2. **Install Dependencies**
   ```cmd
   cd "C:\Program Files\iproject-agent"
   python -m pip install -r requirements.txt
   ```

3. **Run Installer as Administrator**
   ```cmd
   Right-click installer.py -> Run as Administrator
   ```

4. **Configure**
   - Enter server URL: `wss://192.168.1.100:8001`
   - Enter machine name: `LAB-PC-01` (or use computer name)

5. **Verify Installation**
   - Open `services.msc`
   - Find "iProject Agent"
   - Status should be "Running"

## Step 3: Dashboard Setup

### For Teachers

1. **Access Dashboard**
   - Open browser
   - Navigate to `https://192.168.1.100:8000/dashboard`
   - Accept SSL certificate warning (first time only)

2. **Login**
   - Username: `admin`
   - Password: `admin123`
   - **IMPORTANT**: Change password immediately!

3. **Verify Computers**
   - Dashboard should show connected computers
   - Screenshots should update automatically

## Step 4: Network Configuration

### Firewall Rules

**Server Firewall:**
```bash
# Ubuntu
sudo ufw allow 8000/tcp  # HTTPS API
sudo ufw allow 8001/tcp  # WebSocket
sudo ufw allow 5432/tcp  # PostgreSQL (if external access needed)
sudo ufw enable
```

**Windows Firewall (Student Computers):**
```cmd
netsh advfirewall firewall add rule name="iProject Agent" dir=out action=allow protocol=TCP remoteport=8001
```

### DNS Configuration (Optional)

Add to school DNS:
```
iproject.school.local -> 192.168.1.100
```

Then use `wss://iproject.school.local:8001` instead of IP.

## Step 5: Testing

### Test Agent Connection

1. **Check Service Status**
   ```cmd
   sc query iProjectAgent
   ```

2. **View Agent Logs**
   ```
   C:\Program Files\iproject-agent\logs\agent_service.log
   ```

3. **Test Screenshot Capture**
   - Screenshot should appear in dashboard within 5-10 seconds

### Test Control Commands

1. **Lock Screen**
   - In dashboard, click lock button on a computer
   - Verify screen locks on student computer

2. **Unlock Screen**
   - Click unlock button
   - Verify screen unlocks

### Load Testing

Test with 30+ computers:
- Monitor server CPU/RAM usage
- Check screenshot update latency
- Verify all computers show in dashboard

## Step 6: Production Configuration

### Security Hardening

1. **Change Default Passwords**
   ```sql
   -- Connect to PostgreSQL
   psql -U iproject -d iproject
   
   -- Update admin password
   UPDATE users SET password_hash = '<new-hash>' WHERE username = 'admin';
   ```

2. **Configure Firewall Rules**
   - Only allow LAN access
   - Block external access to ports 8000, 8001, 5432

3. **Enable HTTPS Only**
   - Force HTTPS redirects
   - Use HSTS headers

### Backup Configuration

1. **Database Backup Script**
   ```bash
   #!/bin/bash
   # /opt/iproject/backup.sh
   pg_dump -U iproject iproject > /backup/iproject_$(date +%Y%m%d).sql
   find /backup -name "iproject_*.sql" -mtime +7 -delete
   ```

2. **Screenshot Cleanup**
   ```bash
   # Add to crontab
   0 2 * * * find /app/storage/screenshots -mtime +30 -delete
   ```

3. **Automated Backups**
   ```bash
   crontab -e
   
   # Daily database backup at 2 AM
   0 2 * * * /opt/iproject/backup.sh
   ```

## Step 7: Monitoring

### Server Health Checks

```bash
# Check API health
curl -k https://localhost:8000/api/health

# Check database
docker-compose exec postgres pg_isready

# Check logs
docker-compose logs -f server
```

### Agent Monitoring

Create a monitoring dashboard showing:
- Total computers
- Online computers
- Offline computers
- Connection errors

## Troubleshooting

See individual component READMEs:
- Server: `iproject-server/README.md`
- Agent: `iproject-agent/README.md`
- Dashboard: `iproject-dashboard/README.md`

## Maintenance

### Weekly Tasks
- Review alert logs
- Check disk space for screenshots
- Verify all agents are connected

### Monthly Tasks
- Update agent on new computers
- Review and clean old screenshots
- Backup database

### Quarterly Tasks
- Update dependencies
- Review security settings
- Renew SSL certificates (if needed)

## Support Contacts

- System Administrator: [contact]
- IT Department: [email]

## License

Proprietary - For educational use only

# iProject - School Computer Monitoring & Control System

A complete production-ready system for monitoring and controlling student computers within a school LAN environment.

## System Overview

iProject consists of three major components:

1. **Student Agent** - Windows Service running on student computers
2. **Backend Server** - FastAPI-based server with WebSocket support
3. **Teacher Dashboard** - Next.js web application for monitoring and control

## Architecture

```
Student Computers (Agent)  →  WebSocket  →  Server (FastAPI)  →  REST/WebSocket  →  Dashboard (Next.js)
```

## Features

### Monitoring
- Real-time screenshot capture (configurable interval)
- Active window tracking
- Browser URL monitoring (Chrome, Edge, Firefox)
- Activity logging and session recording
- Configurable alert rules for blacklisted URLs/apps

### Control
- Remote screen lock/unlock
- Send messages to students
- Network adapter control (enable/disable)
- Remote desktop via RustDesk integration
- Bulk operations (lock all, unlock all)

### Security
- WSS/HTTPS encrypted communication
- JWT authentication with role-based access
- 8-hour session expiration
- Admin-only sensitive operations
- LAN-only deployment (no internet dependency)

## System Requirements

### Server
- Operating System: Linux (recommended) or Windows
- RAM: 4GB minimum, 8GB recommended
- Storage: 50GB+ for screenshot storage
- Docker & Docker Compose (recommended)
- PostgreSQL 14+

### Student Agent
- Windows 10/11
- Admin privileges for installation
- 2GB RAM minimum
- Network access to server

### Teacher Dashboard
- Modern web browser (Chrome, Firefox, Edge)
- Network access to server

## Quick Start

### 1. Server Deployment

```bash
cd iproject-server
cp .env.example .env
# Edit .env with your configuration
docker-compose up -d
```

### 2. Agent Installation

```bash
cd iproject-agent
# Run as Administrator
python installer.py
```

### 3. Dashboard Access

Navigate to `https://<server-ip>:8000/dashboard`

Default credentials:
- Username: `admin`
- Password: `admin123` (change immediately)

## Documentation

- [Server Setup Guide](./iproject-server/README.md)
- [Agent Installation Guide](./iproject-agent/README.md)
- [Dashboard User Guide](./iproject-dashboard/README.md)
- [Security Configuration](./docs/SECURITY.md)
- [Troubleshooting](./docs/TROUBLESHOOTING.md)

## Support

Minimum supported configuration: 30 concurrent student machines
Recommended server specs for 50+ machines: 8GB RAM, 4 CPU cores

## License

Proprietary - For educational use only

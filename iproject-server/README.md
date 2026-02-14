# iProject Server

Backend server for the iProject School Computer Monitoring & Control System.

## Features

- **WebSocket Support**: Real-time bidirectional communication with agents and dashboards
- **PostgreSQL Database**: Robust data storage with SQLAlchemy ORM
- **JWT Authentication**: Secure token-based authentication
- **Role-Based Access Control**: Teacher and admin roles
- **Alert Engine**: Real-time monitoring with configurable rules
- **Screenshot Management**: Automatic compression and storage
- **RESTful API**: Comprehensive API for all operations

## Installation

### Using Docker (Recommended)

```bash
cd iproject-server
docker build -t iproject-server .
```

Then use the docker-compose.yml in the root directory:

```bash
cd ..
docker-compose up -d
```

### Manual Installation

1. Install Python 3.11+
2. Install PostgreSQL 14+
3. Create a virtual environment:
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   ```
4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
5. Configure environment variables (copy `.env.example` to `.env`)
6. Run database migrations:
   ```bash
   alembic upgrade head
   ```
7. Start the server:
   ```bash
   uvicorn src.main:app --host 0.0.0.0 --port 8000
   ```

## Configuration

Edit the `.env` file with your settings:

- `DATABASE_URL`: PostgreSQL connection string
- `JWT_SECRET`: Secret key for JWT tokens (change this!)
- `CORS_ORIGINS`: Allowed origins for CORS
- `SCREENSHOT_STORAGE_PATH`: Path to store screenshots

## API Endpoints

### Authentication
- `POST /api/auth/login` - Login and get JWT token
- `GET /api/auth/me` - Get current user information

### Computers
- `GET /api/computers` - List all computers
- `GET /api/computers/{machine_name}` - Get specific computer

### Screenshots
- `GET /api/screenshots/{machine_name}?limit=1` - Get latest screenshot(s)
- `GET /api/screenshots/image/{image_path}` - Serve screenshot image

### Activity
- `GET /api/activity/{machine_name}` - Get activity logs

### Commands
- `POST /api/command` - Send command to agent

### Alert Rules
- `POST /api/alert-rules` - Create alert rule (admin only)
- `GET /api/alert-rules` - List alert rules

### Alerts
- `GET /api/alerts` - List triggered alerts

### Health
- `GET /api/health` - Health check

## WebSocket Endpoints

### Agent Connection
- `WS /ws/agent/{machine_name}` - Agent WebSocket connection

Message format from agent to server:
```json
{
  "type": "screenshot",
  "timestamp": "2024-01-01T12:00:00",
  "window_title": "Chrome - Google",
  "active_url": "https://google.com",
  "screenshot_b64": "base64_encoded_image"
}
```

Message format from server to agent:
```json
{
  "type": "command",
  "command": "lock",
  "parameters": {
    "message": "Class is in session"
  }
}
```

### Dashboard Connection
- `WS /ws/dashboard` - Dashboard WebSocket connection

Server pushes updates to dashboards:
```json
{
  "type": "screenshot_update",
  "data": {
    "machine_name": "LAB-PC-01",
    "timestamp": "2024-01-01T12:00:00",
    "image_path": "2024/01/01/LAB-PC-01_120000_123456.jpg"
  }
}
```

## SSL/TLS Configuration

For production, place your SSL certificates in the `certs/` directory:
- `certs/cert.pem` - SSL certificate
- `certs/key.pem` - Private key

To generate self-signed certificates for testing:
```bash
openssl req -x509 -newkey rsa:4096 -nodes -out certs/cert.pem -keyout certs/key.pem -days 365
```

## Database Schema

See `database/init.sql` for the complete schema.

Main tables:
- `users` - Teacher and admin accounts
- `computers` - Student machines
- `screenshots` - Captured screenshots
- `activity_logs` - Activity tracking
- `alert_rules` - Alert configuration
- `alerts` - Triggered alerts

## Security

- All passwords are hashed using bcrypt
- JWT tokens expire after 8 hours (configurable)
- Database uses parameterized queries (SQL injection protection)
- CORS is configured for specific origins
- Admin-only endpoints are protected

## Troubleshooting

### Database connection failed
- Check PostgreSQL is running
- Verify `DATABASE_URL` in `.env`
- Check firewall settings

### WebSocket disconnects
- Verify network connectivity
- Check logs for errors
- Ensure SSL certificates are valid

### High memory usage
- Check screenshot retention settings
- Run cleanup: `python -m src.storage cleanup`

## Logs

Logs are written to `logs/iproject.log` and console. Configure log level in `.env`:
- `DEBUG` - Detailed information
- `INFO` - General information (default)
- `WARNING` - Warning messages only
- `ERROR` - Error messages only

## License

Proprietary - For educational use only

# iProject Agent

Windows Service agent for the iProject School Computer Monitoring & Control System.

## Overview

The iProject Agent is a lightweight Windows Service that runs on student computers. It captures screenshots, monitors activity, and responds to control commands from teachers.

## Features

- **Background Service**: Runs automatically at system startup with no visible UI
- **Screenshot Capture**: Automatic periodic screenshots (configurable interval)
- **Activity Monitoring**:
  - Active window title tracking
  - Browser URL detection (Chrome, Edge, Firefox)
  - Application usage logging
- **Remote Control**:
  - Screen lock/unlock
  - Display messages
  - Network adapter control (requires admin)
- **WebSocket Communication**: Real-time bidirectional communication with server
- **Auto-Reconnect**: Automatic reconnection on network interruptions
- **Low Resource Usage**: <3% CPU usage when idle

## System Requirements

- Windows 10 or Windows 11
- Python 3.8 or higher
- Administrator privileges (for installation only)
- Network access to iProject server

## Installation

### Prerequisites

1. Install Python 3.8+ from [python.org](https://www.python.org/downloads/)
2. Ensure Python is added to PATH during installation

### Installation Steps

1. **Extract Files**
   ```
   Extract the iproject-agent folder to a permanent location
   Example: C:\Program Files\iProject\iproject-agent
   ```

2. **Run Installer as Administrator**
   ```
   Right-click on `installer.py` and select "Run as administrator"
   ```

3. **Follow Installation Prompts**
   - Choose option "1. Install agent"
   - Enter your server URL (e.g., `wss://192.168.1.100:8001`)
   - Enter a unique machine name (defaults to computer name)

4. **Verify Installation**
   - Open `services.msc` (Windows Services)
   - Look for "iProject Agent" in the list
   - Status should be "Running"
   - Startup Type should be "Automatic"

## Configuration

The agent is configured via `agent_config.json`:

```json
{
  "server_url": "wss://192.168.1.100:8001",
  "machine_name": "LAB-PC-01",
  "screenshot_interval": 5,
  "reconnect_attempts": 10,
  "reconnect_delay": 5,
  "compression_quality": 60,
  "enable_student_login": false
}
```

### Configuration Options

- `server_url`: WebSocket URL of the iProject server
- `machine_name`: Unique identifier for this computer
- `screenshot_interval`: Seconds between screenshots (default: 5)
- `reconnect_attempts`: Max reconnection attempts (default: 10)
- `reconnect_delay`: Seconds between reconnection attempts (default: 5)
- `compression_quality`: JPEG quality 1-100 (default: 60)
- `enable_student_login`: Enable student login feature (default: false)

To change configuration:
1. Stop the service: `sc stop iProjectAgent`
2. Edit `agent_config.json`
3. Start the service: `sc start iProjectAgent`

## Service Management

### Using Services GUI
1. Open `services.msc`
2. Find "iProject Agent"
3. Right-click for options (Start, Stop, Restart)

### Using Command Line
```cmd
# Start service
sc start iProjectAgent

# Stop service
sc stop iProjectAgent

# Restart service
sc stop iProjectAgent && sc start iProjectAgent

# Check service status
sc query iProjectAgent
```

## Uninstallation

1. **Run Installer as Administrator**
   ```
   Right-click on `installer.py` and select "Run as administrator"
   ```

2. **Choose Uninstall Option**
   - Select option "2. Uninstall agent"

3. **Confirm Uninstallation**
   - Service will be stopped and removed
   - Configuration files remain (can be deleted manually)

## Troubleshooting

### Service Won't Start

**Check logs:**
```
C:\Program Files\iProject\iproject-agent\logs\agent_service.log
```

**Common issues:**
- Incorrect server URL in config
- Server not reachable
- Missing dependencies

**Solution:**
```cmd
# Reinstall dependencies
cd C:\Program Files\iProject\iproject-agent
pip install -r requirements.txt

# Restart service
sc stop iProjectAgent && sc start iProjectAgent
```

### Cannot Connect to Server

**Check:**
1. Server URL is correct in `agent_config.json`
2. Server is running and accessible
3. Firewall allows outgoing connections on port 8001
4. SSL certificates are valid (or using proper config for self-signed)

**Test connection manually:**
```python
python src/websocket_client.py
```

### High CPU Usage

**Check screenshot interval:**
- Default is 5 seconds
- Increase interval to reduce CPU usage
- Edit `screenshot_interval` in `agent_config.json`

### Screen Lock Not Working

**Requirements:**
- Service must be running with appropriate privileges
- Check logs for errors

**Manual test:**
```python
python src/screen_lock.py
```

### Network Control Fails

**Requirements:**
- Service must run with administrator privileges
- Windows Firewall may block netsh commands

**Verify admin rights:**
```python
python src/network_control.py
```

## Logs

Logs are stored in:
```
C:\Program Files\iProject\iproject-agent\logs\agent_service.log
```

Log levels:
- INFO: Normal operation
- WARNING: Recoverable issues
- ERROR: Critical errors

## Security

- Service runs with SYSTEM privileges
- Configuration file should be protected
- Network communication is encrypted (WSS)
- Screen lock prevents user interaction
- Network control requires admin rights

## Performance

- CPU Usage: <3% idle, ~5-10% during screenshot capture
- Memory Usage: ~50-100 MB
- Network Usage: ~20-50 KB per screenshot (depends on compression)

## Supported Browsers

- Google Chrome
- Microsoft Edge
- Mozilla Firefox

## Development & Testing

### Running Without Service (for testing)

```cmd
cd C:\Program Files\iProject\iproject-agent
python src/websocket_client.py
```

### Test Individual Components

```cmd
# Test screenshot capture
python src/screenshot_capture.py

# Test window tracking
python src/window_tracker.py

# Test browser URL detection
python src/browser_url_detector.py

# Test screen lock
python src/screen_lock.py
```

## License

Proprietary - For educational use only

## Support

For issues or questions:
1. Check logs first
2. Verify configuration
3. Test network connectivity
4. Contact system administrator

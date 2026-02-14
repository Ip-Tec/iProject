iProject - Implementation Plan
Overview
Building a complete production-ready School Computer Monitoring & Control System with three major components operating within a school LAN. The system will support monitoring and controlling 30+ student computers simultaneously through a client-server architecture.

User Review Required
IMPORTANT

Database Location: PostgreSQL will be configured for the backend server. Do you have a preference for local installation vs Docker deployment?

IMPORTANT

SSL Certificates: The system requires WSS/HTTPS. Should I include scripts for self-signed certificate generation for LAN deployment, or will you provide certificates?

IMPORTANT

RustDesk Integration: RustDesk requires separate installation and configuration. Should I provide integration hooks and documentation, or full automated setup?

WARNING

Student Login Feature: The optional student login feature (section 8 in requirements) adds complexity. Should this be included in the initial build or marked as a future enhancement?

Proposed Changes
Component 1: Project Structure & Configuration
[NEW] Project Root Structure
c:/Users/innoc/Documents/Apps/iproject/
├── iproject-agent/          # Windows Service (Python)
├── iproject-server/         # Backend API (FastAPI)
├── iproject-dashboard/      # Frontend (Next.js)
├── docker-compose.yml       # Server deployment
└── README.md               # Root documentation
Each component will have:

Dedicated README with setup instructions
Environment configuration templates
Dependency management files
Build/deployment scripts
Component 2: Database Schema (PostgreSQL)
[NEW] 
schema.sql
Tables to create:

users - Teacher/admin accounts

id (UUID, primary key)
username (unique)
email (unique)
password_hash
role (enum: 'teacher', 'admin')
created_at, updated_at
computers - Student machines

id (UUID, primary key)
machine_name (unique)
ip_address
mac_address
status (enum: 'online', 'offline', 'locked')
last_seen_at
rustdesk_id
created_at, updated_at
students - Student records (for optional login feature)

id (UUID, primary key)
student_id (unique)
full_name
email
pin_hash (for login)
created_at, updated_at
sessions - Student login sessions

id (UUID, primary key)
computer_id (FK → computers)
student_id (FK → students, nullable)
started_at
ended_at
duration_seconds
screenshots - Captured screenshots

id (UUID, primary key)
computer_id (FK → computers)
session_id (FK → sessions, nullable)
timestamp
window_title
active_url
image_path (file storage path)
image_size_bytes
activity_logs - Activity tracking

id (UUID, primary key)
computer_id (FK → computers)
session_id (FK → sessions, nullable)
timestamp
activity_type (enum: 'url_visit', 'app_launch', 'window_focus')
details (JSONB)
alert_rules - Configurable alert rules

id (UUID, primary key)
rule_type (enum: 'url_blacklist', 'app_blacklist', 'keyword')
pattern (regex or string)
severity (enum: 'low', 'medium', 'high')
enabled (boolean)
created_by (FK → users)
alerts - Triggered alerts

id (UUID, primary key)
computer_id (FK → computers)
rule_id (FK → alert_rules)
triggered_at
details (JSONB)
resolved (boolean)
resolved_at
resolved_by (FK → users, nullable)
Component 3: Backend Server (FastAPI)
[NEW] 
main.py
FastAPI application entry point with CORS, middleware, and route registration.

[NEW] 
models.py
SQLAlchemy ORM models matching the schema above.

[NEW] 
database.py
Database connection and session management using SQLAlchemy async engine.

[NEW] 
auth.py
JWT token generation and validation (8-hour expiration)
Password hashing using passlib with bcrypt
Role-based access decorators (@require_role("admin"))
[NEW] 
websocket_agent.py
WebSocket endpoint: /ws/agent/{machine_name}
Connection management with auto-reconnect handling
Screenshot reception and storage
Command relay to agents (lock, unlock, message, network control)
Computer status updates (online/offline/locked)
[NEW] 
websocket_dashboard.py
WebSocket endpoint: /ws/dashboard
Broadcast screenshot updates to connected dashboards
Real-time status updates
Alert notifications
[NEW] 
api_routes.py
REST endpoints:

POST /api/auth/login - Teacher login (returns JWT)
GET /api/computers - List all computers with current status
GET /api/screenshots/{machine_name}?limit=1 - Latest screenshot(s)
GET /api/activity/{machine_name} - Activity logs with pagination
POST /api/command - Send control command to agent
GET /api/reports/session/{id} - Session report with screenshots and activity
POST /api/alert-rules - Create/update alert rules (admin only)
GET /api/alerts - Get triggered alerts
[NEW] 
storage.py
Screenshot storage handler (save base64 to disk, return path)
Compression and cleanup utilities
File serving for dashboard
[NEW] 
alert_engine.py
Background task to check activity against alert rules
Trigger alerts when patterns match
Notify connected dashboards via WebSocket
Component 4: Student Agent (Windows Service)
[NEW] 
agent_service.py
Windows Service implementation using pywin32
Service name: "iProjectAgent"
Auto-start on boot
Crash recovery configuration
[NEW] 
screenshot_capture.py
Screenshot capture using pyautogui
JPEG compression (quality ~60) using Pillow
Base64 encoding for WebSocket transmission
[NEW] 
window_tracker.py
Active window title detection using win32gui
Process name extraction
[NEW] 
browser_url_detector.py
Chrome URL detection (using automation/accessibility APIs)
Edge URL detection
Firefox URL detection
Fallback to last known URL if unavailable
[NEW] 
websocket_client.py
WebSocket client with auto-reconnect using websockets
Exponential backoff for reconnection
Send screenshot payloads every 5 seconds (configurable)
Listen for commands: lock, unlock, message, network_disable, network_enable
[NEW] 
screen_lock.py
Full-screen overlay window using tkinter or pygame
Block keyboard/mouse input using Windows hooks
Display teacher message
Unlock mechanism
[NEW] 
network_control.py
Disable/enable network adapters using netsh commands
Requires admin privileges
[NEW] 
config_handler.py
Read agent_config.json for:
Server URL
Machine name
Screenshot interval
Auto-reconnect settings
[NEW] 
installer.py
Script to install the service
Requires admin elevation
Creates config file template
Sets up auto-start
[NEW] 
agent_config.json
Example configuration template.

Component 5: Teacher Dashboard (Next.js)
[NEW] Next.js App Router Structure
iproject-dashboard/
├── app/
│   ├── (auth)/
│   │   └── login/
│   │       └── page.tsx          # Login page
│   ├── dashboard/
│   │   ├── page.tsx              # Main grid view
│   │   ├── layout.tsx            # Dashboard layout with auth
│   │   └── settings/
│   │       └── page.tsx          # Admin settings
│   ├── api/
│   │   └── auth/
│   │       └── [...nextauth]/
│   │           └── route.ts      # NextAuth configuration
│   └── layout.tsx                # Root layout
├── components/
│   ├── dashboard/
│   │   ├── ComputerGrid.tsx      # Grid of student computers
│   │   ├── ComputerCard.tsx      # Individual computer card
│   │   ├── StudentModal.tsx      # Detail modal
│   │   ├── ControlPanel.tsx      # Control buttons
│   │   └── AlertsPanel.tsx       # Alert notifications
│   ├── ui/                        # shadcn/ui components
│   └── auth/
│       └── LoginForm.tsx          # Login form component
├── lib/
│   ├── websocket.ts              # WebSocket client manager
│   ├── api.ts                    # API client (axios)
│   └── auth.ts                   # Auth utilities
└── types/
    └── index.ts                  # TypeScript types
Key Features Implementation:
Dashboard Grid View (ComputerGrid.tsx)

Responsive grid using Tailwind CSS
Auto-refresh every 5 seconds or WebSocket push
Status badges (Online/Offline/Locked)
Live screenshot thumbnails
Student Detail Modal (StudentModal.tsx)

Full-size screenshot display
Window title history (scrollable list)
URL history (scrollable list)
Alerts triggered (list with timestamps)
Control buttons: Lock, Unlock, Send Message, Remote Control
Control Panel (ControlPanel.tsx)

Lock All / Unlock All buttons (top bar)
Confirmation dialogs
Progress indicators
WebSocket Integration (websocket.ts)

Connect to /ws/dashboard on mount
Handle incoming screenshot updates
Handle status changes
Handle alert notifications
Auto-reconnect on disconnect
Authentication (NextAuth.js)

JWT storage in httpOnly cookies
Auto-redirect on unauthorized
Role-based UI rendering (admin vs teacher)
Component 6: RustDesk Integration
[NEW] 
rustdesk.py
API endpoint to retrieve RustDesk ID for a computer
Configuration for self-hosted RustDesk server
[MODIFY] Dashboard Components
Add "Remote Control" button
Launch RustDesk client via custom URL scheme or desktop launcher
Pass RustDesk ID and credentials
Documentation:

Setup guide for self-hosted RustDesk server
Agent configuration to register RustDesk ID
Teacher client setup
Component 7: Security Implementation
SSL/TLS Certificates
Generate self-signed certificates for LAN deployment
Configure FastAPI for HTTPS
Configure WebSocket for WSS
Agent Security
Config file encryption (optional)
Admin-only uninstall (registry/installer control)
Database Security
No public exposure (bind to localhost or LAN IP only)
Strong password requirements
Parameterized queries (SQLAlchemy ORM)
Firewall Rules
Documentation for Windows Firewall configuration
Server ports: 8000 (HTTPS), 8001 (WSS)
Verification Plan
Automated Tests
Backend:

bash
cd iproject-server
pytest tests/
Unit tests for auth, API endpoints
WebSocket connection tests
Database migration tests
Agent:

bash
cd iproject-agent
pytest tests/
Screenshot capture tests
WebSocket client tests
Screen lock functionality tests
Dashboard:

bash
cd iproject-dashboard
npm run build
npm run test
Component rendering tests
API integration tests
Manual Verification
Agent Installation

Install on test Windows machine
Verify service is running (services.msc)
Check logs for connection to server
Server Deployment

Deploy using Docker Compose
Verify database migrations
Test login endpoint with Postman
Dashboard Testing

Build production bundle
Log in as teacher
Verify grid displays connected computers
Test lock/unlock commands
Verify screenshot updates
End-to-End Workflow

Connect 2-3 test machines
Verify real-time monitoring
Trigger a blacklist alert
Test remote control launch
Verify session recording
Load Testing

Connect 30 simulated agents
Monitor CPU/memory usage
Verify all screenshots received
Check database performance
Security Testing

Verify HTTPS/WSS encryption
Test JWT expiration
Attempt unauthorized access
Verify admin-only features restricted
Performance Benchmarks
Agent CPU usage < 3% idle ✓
Screenshot compression < 100KB per image ✓
WebSocket latency < 500ms ✓
6+ hour stability test ✓
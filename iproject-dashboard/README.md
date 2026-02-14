# iProject Dashboard

Teacher dashboard for the iProject School Computer Monitoring & Control System.

## Overview

A modern, real-time web application built with Next.js for monitoring and controlling student computers in a school environment.

## Features

- **Real-time Monitoring**: Live screenshot updates via WebSocket
- **Computer Grid View**: Visual grid of all student computers
- **Status Indicators**: Online, Offline, Locked status for each computer
- **Remote Control**:
  - Lock/unlock individual computers
  - Lock/unlock all computers
  - Send messages to students
- **Activity Monitoring**: View browsing history and active applications
- **Alert System**: Real-time alerts for policy violations
- **Responsive Design**: Works on desktop and tablets

## Installation

### Prerequisites

- Node.js 18+ and npm
- Access to iProject server

### Setup

1. **Install Dependencies**
   ```bash
   cd iproject-dashboard
   npm install
   ```

2. **Configure Environment**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env`:
   ```
   NEXT_PUBLIC_API_URL=https://192.168.1.100:8000
   NEXT_PUBLIC_WS_URL=wss://192.168.1.100:8001
   NEXTAUTH_URL=http://localhost:3000
   NEXTAUTH_SECRET=your-secret-key
   ```

3. **Run Development Server**
   ```bash
   npm run dev
   ```
   
   Open [http://localhost:3000](http://localhost:3000)

4. **Build for Production**
   ```bash
   npm run build
   npm start
   ```

## Usage

### Login

1. Navigate to the dashboard URL
2. Enter credentials:
   - Default admin username: `admin`
   - Default admin password: `admin123`

### Dashboard

- **Computer Grid**: View all connected student computers
- **Screenshot Updates**: Automatically refresh every 5-10 seconds
- **Status Colors**:
  - 🟢 Green: Online
  - 🔴 Red: Locked
  - ⚪ Gray: Offline

### Controls

**Individual Computer:**
- Click on any computer card to view details
- Use 🔒 button to lock screen
- Use 🔓 button to unlock screen

**Bulk Controls:**
- **Lock All**: Lock all online computers
- **Unlock All**: Unlock all locked computers
- **Refresh**: Manually refresh computer list

### Alerts

The right panel shows recent alerts triggered by:
- Blacklisted URLs
- Blacklisted applications
- Keyword matches

## Configuration

### API Connection

Update the API and WebSocket URLs in `.env`:
```
NEXT_PUBLIC_API_URL=https://your-server-ip:8000
NEXT_PUBLIC_WS_URL=wss://your-server-ip:8001
```

### SSL Certificates

For self-signed certificates in development:
- You may need to accept the certificate in your browser
- Visit the API URL directly first to accept the certificate

## Development

### Project Structure

```
iproject-dashboard/
├── app/
│   ├── dashboard/          # Main dashboard page
│   ├── login/              # Login page
│   ├── layout.tsx          # Root layout
│   └── globals.css         # Global styles
├── components/
│   └── dashboard/          # Dashboard components
├── lib/
│   ├── api.ts              # API client
│   └── websocket.ts        # WebSocket manager
├── types/
│   └── index.ts            # TypeScript definitions
└── public/                 # Static assets
```

### Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm start` - Start production server
- `npm run lint` - Run ESLint

## Deployment

### Docker Deployment

```bash
cd iproject-dashboard
docker build -t iproject-dashboard .
docker run -p 3000:3000 --env-file .env iproject-dashboard
```

### Using Docker Compose (from root)  

Already configured in root `docker-compose.yml`:
```bash
cd ..
docker-compose up -d dashboard
```

## Troubleshooting

### Cannot Connect to Server

**Check:**
1. Server is running and accessible
2. API URL and WebSocket URL are correct in `.env`
3. Firewall allows access to ports 8000 and 8001
4. SSL certificates are valid

**Test API manually:**
```bash
curl -k https://your-server-ip:8000/api/health
```

### WebSocket Not Connecting

**Common issues:**
- Browser blocking mixed content (HTTP page with WSS)
- Self-signed certificate not accepted
- WebSocket port (8001) blocked by firewall

**Check browser console:**
- Look for WebSocket connection errors
- Accept SSL certificate if needed

### Screenshots Not Loading

**Check:**
1. Agent is running on student computer
2. Agent can connect to server
3. Screenshots are being received by server
4. Image URLs are correct

### Login Not Working

**Verify:**
1. Credentials are correct (default: admin/admin123)
2. Server `/api/auth/login` endpoint is accessible
3. Browser can reach the API URL
4. No CORS errors in browser console

## Browser Compatibility

- Chrome 90+
- Firefox 88+
- Edge 90+
- Safari 14+

## Performance

- Optimized for monitoring up to 50 computers simultaneously
- WebSocket for real-time updates reduces server load
- Screenshot images compressed to ~20-50 KB each
- Auto-refresh intervals configurable

## Security

- JWT token authentication
- HttpOnly cookies for session storage
- HTTPS required for production
- WebSocket Secure (WSS) for real-time communication
- Role-based access (admin vs teacher)

## License

Proprietary - For educational use only

## Support

For issues or questions:
1. Check server connectivity
2. Verify configuration in `.env`
3. Check browser console for errors
4. Contact system administrator

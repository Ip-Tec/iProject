# Generating SSL Certificates for iProject

This guide explains how to generate self-signed SSL certificates for local LAN deployment of iProject.

## Quick Setup

Run this command in the server directory:

```bash
mkdir -p certs
cd certs

# Generate private key
openssl genrsa -out key.pem 4096

# Generate certificate
openssl req -new -x509 -sha256 -key key.pem -out cert.pem -days 365 \
  -subj "/C=US/ST=State/L=City/O=School/CN=iproject.local"

cd ..
```

## Detailed Steps

### 1. Create Certificate Directory

```bash
mkdir -p iproject-server/certs
cd iproject-server/certs
```

### 2. Generate Private Key

```bash
openssl genrsa -out key.pem 4096
```

This creates a 4096-bit RSA private key.

### 3. Generate Certificate Signing Request (CSR)

```bash
openssl req -new -key key.pem -out cert.csr
```

You'll be prompted for information:
- Country Name (2 letter code): `US`
- State or Province Name: Your state
- Locality Name (city): Your city  
- Organization Name: Your school name
- Organizational Unit Name: IT Department
- Common Name: `192.168.1.100` (your server IP)
- Email Address: Leave blank
- Challenge password: Leave blank

### 4. Generate Self-Signed Certificate

```bash
openssl x509 -req -in cert.csr -signkey key.pem -out cert.pem -days 365
```

This certificate is valid for 365 days.

### 5. Verify Certificate

```bash
openssl x509 -in cert.pem -text -noout
```

## Using Certificates

### FastAPI Server (Python)

Update your `main.py`:

```python
import uvicorn

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        ssl_keyfile="./certs/key.pem",
        ssl_certfile="./certs/cert.pem"
    )
```

### Docker Deployment

Certificates are mounted in `docker-compose.yml`:

```yaml
volumes:
  - ./iproject-server/certs:/app/certs:ro
```

## Client Configuration

### Agent (Python)

For self-signed certificates, disable SSL verification (development only):

```python
import ssl
import websockets

ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
ssl_context.check_hostname = False
ssl_context.verify_mode = ssl.CERT_NONE

websocket = await websockets.connect(
    "wss://192.168.1.100:8001/ws/agent/PC01",
    ssl=ssl_context
)
```

### Dashboard (Browser)

1. Open `https://192.168.1.100:8000` in browser
2. Click "Advanced" or "Proceed anyway"
3. Accept the self-signed certificate

## Production Deployment

For production, use a proper CA-signed certificate:

1. **Let's Encrypt** (free, but requires public domain)
2. **Commercial CA** (DigiCert, Sectigo, etc.)
3. **Internal CA** (if your school has one)

## Troubleshooting

### Certificate Not Trusted

**Symptoms**: Browser shows "Not Secure" warning

**Solution**: Add certificate to trusted root certificates:

**Windows:**
```cmd
certutil -addstore "Root" certs\cert.pem
```

**macOS:**
```bash
sudo security add-trusted-cert -d -r trustRoot -k /Library/Keychains/System.keychain certs/cert.pem
```

### Wrong Common Name

**Symptoms**: Browser shows hostname mismatch

**Solution**: Regenerate certificate with correct IP/hostname in Common Name

### Certificate Expired

**Symptoms**: SSL handshake fails

**Solution**: Regenerate certificate with new expiration date

## Security Notes

⚠️ Self-signed certificates are suitable for:
- Local LAN deployment
- Development and testing
- Closed school networks

❌ Do NOT use self-signed certificates for:
- Public-facing servers
- Internet-accessible systems
- Production deployments outside LAN

## File Permissions

Ensure proper permissions:

```bash
chmod 600 certs/key.pem
chmod 644 certs/cert.pem
```

## Renewal

Certificates expire after 365 days. Set a reminder to renew:

```bash
# Check expiration date
openssl x509 -in cert.pem -noout -enddate

# Regenerate when needed
openssl x509 -req -in cert.csr -signkey key.pem -out cert.pem -days 365
```

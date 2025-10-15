# Docker Compose Setup - App + n8n Integration

This project uses two Docker Compose files to manage your application and n8n automation separately while allowing them to communicate.

## Architecture Overview

```
docker-compose.yml         → Your app (Frontend + Backend + Database)
docker-compose.n8n.yml     → n8n automation (n8n + Postgres + Nginx)

         ↓                           ↓
    app-network               n8n-network
         ↓                           ↓
         └───── shared-network ──────┘
              (app-n8n-network)
```

**Key Features:**
- Frontend and Backend share `app-network` for internal communication
- n8n services share `n8n-network` for internal communication
- Backend and n8n both connect to `shared-network` for cross-stack communication
- n8n can call backend APIs via `http://backend:3000`

## Setup Instructions

### 1. Configure Environment Variables

Copy the example file and set your secrets:

```bash
cp .env.example .env
```

Edit `.env` and configure:

**n8n Configuration:**
- `POSTGRES_PASSWORD` - PostgreSQL password for n8n
- `N8N_BASIC_AUTH_USER` - n8n login username
- `N8N_BASIC_AUTH_PASSWORD` - n8n login password
- `N8N_DOMAIN` - Your domain (e.g., n8n.example.com)

**App Configuration:**
- `APP_DB_PASSWORD` - PostgreSQL password for your app
- `JWT_SECRET` - Secret for JWT tokens
- `BACKEND_PORT` - Backend API port (default: 3000)
- `FRONTEND_PORT` - Frontend port (default: 3001)

**IMPORTANT:** Never commit `.env` to git!

### 2. SSL Certificates (for n8n)

Create SSL certificates directory:

```bash
mkdir ssl
```

**Option A: Let's Encrypt (Production)**
```bash
certbot certonly --standalone -d your_domain.com
cp /etc/letsencrypt/live/your_domain.com/fullchain.pem ssl/cert.pem
cp /etc/letsencrypt/live/your_domain.com/privkey.pem ssl/key.pem
```

**Option B: Self-Signed (Development)**
```bash
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout ssl/key.pem -out ssl/cert.pem
```

### 3. Update Nginx Configuration

Edit `nginx.conf` and replace `your_domain.com` with your actual domain (lines 13 and 28).

### 4. Prepare Application Code

Create Dockerfiles for your frontend and backend if you haven't already:

**backend/Dockerfile example:**
```dockerfile
FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci --production
COPY . .
EXPOSE 3000
CMD ["node", "server.js"]
```

**frontend/Dockerfile example:**
```dockerfile
FROM node:18-alpine AS builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=builder /app/build /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

### 5. Start Your Stack

**Start both services:**
```bash
# Start your application
docker-compose up -d

# Start n8n
docker-compose -f docker-compose.n8n.yml up -d
```

**Or start everything at once:**
```bash
docker-compose up -d && docker-compose -f docker-compose.n8n.yml up -d
```

### 6. Verify Communication

Check that services can communicate:

```bash
# Exec into n8n container
docker exec -it n8n sh

# Test connection to backend
wget -O- http://backend:3000/health
# or
curl http://backend:3000/health
```

## Accessing Your Services

- **Frontend:** http://localhost:3001
- **Backend API:** http://localhost:3000
- **n8n:** https://your_domain.com (or http://localhost if testing without nginx)

## How n8n Calls Your Backend

In n8n workflows, use the HTTP Request node with:

**URL:** `http://backend:3000/your-endpoint`

Example workflow:
1. Add "HTTP Request" node
2. Set URL: `http://backend:3000/api/users`
3. Set Method: GET/POST/etc.
4. Add headers if needed (e.g., Authorization)

The `backend` hostname resolves automatically via the shared Docker network.

## Managing the Stacks

### View Logs
```bash
# App logs
docker-compose logs -f

# n8n logs
docker-compose -f docker-compose.n8n.yml logs -f

# Specific service
docker-compose logs -f backend
```

### Restart Services
```bash
# Restart app
docker-compose restart

# Restart n8n
docker-compose -f docker-compose.n8n.yml restart

# Restart specific service
docker-compose restart backend
```

### Stop Services
```bash
# Stop app
docker-compose down

# Stop n8n
docker-compose -f docker-compose.n8n.yml down

# Stop everything (preserves data)
docker-compose down && docker-compose -f docker-compose.n8n.yml down

# Stop and remove volumes (DESTRUCTIVE)
docker-compose down -v && docker-compose -f docker-compose.n8n.yml down -v
```

### Rebuild Services
```bash
# Rebuild app after code changes
docker-compose up -d --build

# Rebuild specific service
docker-compose up -d --build backend
```

## Security Best Practices

1. **Never commit secrets to git**
   - `.env` is in `.gitignore`
   - Only commit `.env.example`

2. **Generate strong passwords**
   ```bash
   openssl rand -base64 32
   ```

3. **Secure file permissions**
   ```bash
   chmod 600 .env
   chmod 600 ssl/key.pem
   ```

4. **Production checklist:**
   - Use real SSL certificates (Let's Encrypt)
   - Set `NODE_ENV=production`
   - Enable firewall rules
   - Use secrets management (Vault, Docker secrets, etc.)
   - Regular security updates
   - Monitor logs

## Customization

### Add More Backend Environment Variables

Edit `docker-compose.yml` and add to the backend service:
```yaml
environment:
  YOUR_CUSTOM_VAR: ${YOUR_CUSTOM_VAR}
```

Then add to `.env`:
```bash
YOUR_CUSTOM_VAR=value
```

### Expose Backend to Internet

If you want the backend accessible publicly (not just via n8n), you can:

1. Add backend to nginx proxy
2. Add backend routes to `nginx.conf`
3. Configure CORS in your backend

### Use Different Databases

Replace `app-db` service with MySQL, MongoDB, etc. Just update the `DATABASE_URL` in backend environment.

## Troubleshooting

### Backend Not Reachable from n8n

Check that both services are on the shared network:
```bash
docker network inspect app-n8n-network
```

Should show both `n8n` and `backend` containers.

### Port Conflicts

If ports 80/443/3000/3001 are in use, change them in `.env`:
```bash
BACKEND_PORT=4000
FRONTEND_PORT=4001
HTTP_PORT=8080
HTTPS_PORT=8443
```

### Database Connection Issues

Check database health:
```bash
docker-compose ps
```

View database logs:
```bash
docker-compose logs app-db
```

### Frontend Can't Reach Backend

Make sure `REACT_APP_API_URL` in `.env` matches your setup:
- Development: `http://localhost:3000`
- Production: `https://api.your_domain.com`

## File Structure

```
.
├── docker-compose.yml           # Main app stack
├── docker-compose.n8n.yml       # n8n stack
├── .env                         # Your secrets (gitignored)
├── .env.example                 # Template (safe to commit)
├── .gitignore                   # Prevents committing secrets
├── nginx.conf                   # Nginx reverse proxy config
├── README.md                    # This file
├── ssl/                         # SSL certificates (gitignored)
│   ├── cert.pem
│   └── key.pem
├── backend/                     # Your backend code
│   ├── Dockerfile
│   └── ...
└── frontend/                    # Your frontend code
    ├── Dockerfile
    └── ...
```

## Next Steps

1. Customize the backend/frontend Dockerfiles for your tech stack
2. Add health check endpoints to your backend
3. Configure CORS if needed
4. Set up CI/CD pipelines
5. Create n8n workflows to automate tasks
6. Monitor logs and set up alerting

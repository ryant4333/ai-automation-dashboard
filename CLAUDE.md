# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository Overview

This repository contains a dual-stack Docker infrastructure combining:
1. **Application Stack** (docker-compose.yml): Frontend + Backend + PostgreSQL database + **Nginx reverse proxy**
2. **n8n Automation Stack** (docker-compose.n8n.yml): n8n workflow automation + PostgreSQL (infrastructure - rarely changes)
3. **Browser Use Project** (browser_use/): AI-powered content curation system for RSS feeds

**Architecture Pattern:**
- Nginx in the app stack serves as the single entry point for ALL services (frontend, backend, n8n)
- Routes: `yourdomain.com/` → frontend, `/api/` → backend, `/n8n/` → n8n
- Stacks communicate via shared Docker network (`app-n8n-network`)
- n8n workflows can call backend APIs via `http://backend:3000` (internal network)

## Common Commands

### Docker Operations

**Start both stacks:**
```bash
docker-compose up -d
docker-compose -f docker-compose.n8n.yml up -d
```

**View logs:**
```bash
# App stack logs
docker-compose logs -f

# n8n stack logs
docker-compose -f docker-compose.n8n.yml logs -f

# Specific service
docker-compose logs -f backend
```

**Rebuild after code changes:**
```bash
# Rebuild entire app stack
docker-compose up -d --build

# Rebuild specific service
docker-compose up -d --build backend
```

**Stop services:**
```bash
# Stop both stacks
docker-compose down
docker-compose -f docker-compose.n8n.yml down

# Stop and remove volumes (DESTRUCTIVE - loses all data)
docker-compose down -v && docker-compose -f docker-compose.n8n.yml down -v
```

**Test network connectivity:**
```bash
# Exec into n8n container and test backend connection
docker exec -it n8n sh
wget -O- http://backend:3000/health
```

### Browser Use Development (AI Content Curation)

**Location:** `browser_use/` directory

**Setup:**
```bash
cd browser_use
uv pip install -e .              # Install with uv (recommended)
# OR
pip install -e .                  # Install with pip

uv pip install -e ".[dev]"       # Install with dev tools
```

**Run RSS feed parser:**
```bash
python Services/rss_feed_service.py
```

**Run browser automation:**
```bash
python main.py
```

**Development tools:**
```bash
# Format code
black .

# Lint and auto-fix
ruff check --fix .

# Type checking
mypy .

# Run tests
pytest
pytest -v                         # Verbose output
pytest -k "test_fetch"           # Run specific tests

# Pre-commit workflow
black . && ruff check --fix . && pytest
```

## Architecture

### Docker Network Topology

```
                          Internet
                             ↓
                    Nginx (Port 80/443)
                    /       |        \
                   /        |         \
              Frontend   Backend     n8n
                   \        |         /
                    \       |        /
                     app-network  n8n-network
                          \      /
                      shared-network
                     (app-n8n-network)
```

**Key Points:**
- Nginx is in the app stack (docker-compose.yml), acts as gateway for all traffic
- Backend, n8n, and Nginx connect to `shared-network` for inter-stack communication
- Network name `app-n8n-network` must match in both compose files
- n8n workflows can call backend via `http://backend:3000` (internal network)
- External access: All services accessed via Nginx on ports 80/443
- Frontend and backend have NO direct port exposure (accessed only via Nginx)

### Application Stack (docker-compose.yml)

**Services:**
- `app-db`: PostgreSQL 16 database for application data
  - Connected to: `app-network`
- `backend`: Node.js backend API (internal port 3000)
  - Connected to: `app-network`, `shared-network`
  - Environment: NODE_ENV, DATABASE_URL, JWT_SECRET
  - Health check: `curl http://localhost:3000/health`
  - **No external port exposure** (accessed via Nginx)
- `frontend`: React frontend (internal port 80)
  - Connected to: `app-network`
  - Environment: REACT_APP_API_URL (should point to Nginx: `https://your_domain.com/api`)
  - **No external port exposure** (accessed via Nginx)
- `nginx`: Nginx reverse proxy (ports 80, 443)
  - Connected to: `app-network`, `shared-network`
  - Routes traffic to frontend, backend, and n8n
  - SSL termination with certificates from `./ssl/`
  - Config: `./nginx.conf` (mounted read-only)

**Volume mounts:**
- Backend: `./backend:/app` with `/app/node_modules` exclusion
- Frontend: `./frontend:/app` with `/app/node_modules` exclusion
- Nginx: `./nginx.conf:/etc/nginx/nginx.conf:ro`, `./ssl:/etc/nginx/ssl:ro`

### n8n Stack (docker-compose.n8n.yml)

**Services:**
- `postgres`: PostgreSQL 16 for n8n workflows/executions
  - Connected to: `n8n-network`
- `n8n`: Workflow automation engine (internal port 5678)
  - Connected to: `n8n-network`, `shared-network`
  - Basic auth enabled (credentials in .env)
  - Webhook URL: `${N8N_PROTOCOL}://${N8N_DOMAIN}/n8n/`
  - **No external port exposure** (accessed via Nginx in app stack)

**Important:**
- n8n is accessed externally via Nginx at `https://your_domain.com/n8n/`
- n8n can call backend via Docker network hostname `backend:3000` (not localhost)
- This stack is infrastructure - deploy once and rarely change

**Planned Features:**
- FastAPI REST API for n8n integration
- SQLite database for article storage and trend tracking
- Topic extraction and frequency analysis
- Innovation velocity metrics
- Weekly/monthly trend reports
- Feedback loop using manual review scores

## Environment Configuration

## n8n Integration Patterns

**Calling backend from n8n workflows:**
1. Add HTTP Request node
2. Set URL: `http://backend:3000/your-endpoint`
3. Set method (GET/POST/etc.)
4. Add headers (Authorization, Content-Type, etc.)

**Important:** Use Docker network hostname `backend`, not `localhost` or IP addresses.

**Planned API endpoints (browser_use FastAPI):**
- `GET /feeds` - List available RSS feeds
- `GET /feeds/{feed_name}` - Fetch articles from specific feed
- `GET /feeds/all` - Fetch from all configured feeds
- `POST /articles/process` - Score, tag, and summarize articles
- `GET /articles` - Query stored articles with filters
- `POST /articles/{id}/review` - Submit manual review score

## Codebase Conventions

### Docker Best Practices
- Always use health checks for databases before starting dependent services
- Use `unless-stopped` restart policy for production services
- Mount volumes with `:ro` flag for read-only configs (nginx.conf, SSL certs)
- Exclude `node_modules` in volume mounts to prevent conflicts
- Use environment variable defaults: `${VAR:-default_value}`

### Python (Browser Use)
- Use Python 3.12+ features and type hints
- Dataclasses for data structures
- Explicit error handling with informative messages
- User-Agent headers when fetching RSS feeds (avoid 403 errors)
- Parse dates with fallback logic (published_parsed → updated_parsed → now())

### Security
- Never commit `.env` files (already in .gitignore)
- Generate strong passwords: `openssl rand -base64 32`
- Secure file permissions: `chmod 600 .env` and `chmod 600 ssl/key.pem`
- Use secrets management for production (Vault, Docker secrets)

## Troubleshooting

**Backend not reachable from n8n:**
```bash
# Verify both services are on shared network
docker network inspect app-n8n-network
# Should show both 'n8n' and 'backend' containers
```

**Port conflicts:**
- Edit `.env` and change `BACKEND_PORT`, `FRONTEND_PORT`, `HTTP_PORT`, `HTTPS_PORT`
- Default ports: backend=3000, frontend=3001, http=80, https=443

**Database connection issues:**
```bash
# Check service health
docker-compose ps

# View database logs
docker-compose logs app-db
docker-compose -f docker-compose.n8n.yml logs postgres
```

**Browser Use environment issues:**
```bash
# Verify Azure OpenAI credentials in .env
cd browser_use
cat .env | grep AZURE

# Test RSS feed service directly
python Services/rss_feed_service.py
```

## Development Workflow

When adding backend/frontend code:
1. Ensure Dockerfiles exist in `backend/` and `frontend/` directories
2. Update environment variables in `.env` if needed
3. Rebuild affected services: `docker-compose up -d --build [service]`
4. Check logs for errors: `docker-compose logs -f [service]`
5. Test health endpoints before integration

When modifying browser_use:
1. Work in `browser_use/` directory
2. Install dependencies: `uv pip install -e ".[dev]"`
3. Format and lint: `black . && ruff check --fix .`
4. Run tests: `pytest -v`
5. Update RSS feeds in `Services/rss_feed_service.py` FEEDS dict
6. Document new features in README.md

When creating n8n workflows:
1. Use HTTP Request nodes with `http://backend:3000` for app backend
2. Test connectivity: `docker exec -it n8n sh` → `wget http://backend:3000/health`
3. Store credentials in n8n credential manager (not in workflow JSON)
4. Export workflows as JSON for version control

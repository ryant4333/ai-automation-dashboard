# Backend API

FastAPI backend application using `uv` for dependency management.

## Quick Start

### Local Development (without Docker)

1. **Install dependencies:**
   ```bash
   # Using uv (recommended)
   uv pip install -e .

   # Or with dev dependencies
   uv pip install -e ".[dev]"
   ```

2. **Set up environment:**
   ```bash
   cp .env.example .env
   # Edit .env with your settings
   ```

3. **Run the server:**
   ```bash
   # Using uvicorn directly
   uvicorn main:app --reload --host 0.0.0.0 --port 3000

   # Or using Python
   python main.py
   ```

4. **Access the API:**
   - API: http://localhost:3000
   - Health check: http://localhost:3000/health
   - Interactive docs: http://localhost:3000/api/docs
   - ReDoc: http://localhost:3000/api/redoc

### Docker Development

The backend runs automatically when you start the Docker Compose stack:

```bash
# From project root
docker-compose up -d
```

Access via Nginx:
- Production: https://your_domain.com/api/
- Health: https://your_domain.com/api/../health

## Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── api/
│   │   └── v1/
│   │       ├── router.py          # Main API router
│   │       └── endpoints/
│   │           ├── items.py       # Items CRUD endpoints
│   │           └── users.py       # User endpoints
│   ├── core/
│   │   ├── config.py              # Application settings
│   │   ├── database.py            # Database setup
│   │   └── security.py            # JWT & password utils
│   └── models/                    # SQLAlchemy models (add as needed)
├── tests/                         # Pytest tests
├── main.py                        # Application entry point
├── pyproject.toml                 # Dependencies & config
├── Dockerfile                     # Docker image definition
└── README.md                      # This file
```

## API Endpoints

### Core
- `GET /` - Root endpoint
- `GET /health` - Health check

### Items (Example CRUD)
- `GET /api/items/` - List all items
- `GET /api/items/{id}` - Get item by ID
- `POST /api/items/` - Create new item
- `PUT /api/items/{id}` - Update item
- `DELETE /api/items/{id}` - Delete item

### Users (Example)
- `GET /api/users/me` - Get current user
- `GET /api/users/{id}` - Get user by ID

## Development

### Running Tests
```bash
pytest
pytest -v                    # Verbose
pytest tests/test_items.py   # Specific test file
```

### Code Formatting
```bash
black .
```

### Linting
```bash
ruff check .
ruff check --fix .
```

### Type Checking
```bash
mypy .
```

### Pre-commit Workflow
```bash
black . && ruff check --fix . && pytest
```

## Database

The application uses SQLAlchemy with PostgreSQL.

### Configuration
Database URL is set via environment variable:
```
DATABASE_URL=postgresql://user:password@host:5432/dbname
```

In Docker, this is automatically configured to use the `app-db` service.

### Migrations (using Alembic)

Initialize Alembic (first time only):
```bash
alembic init alembic
```

Create a migration:
```bash
alembic revision --autogenerate -m "Description of changes"
```

Apply migrations:
```bash
alembic upgrade head
```

## Environment Variables

See `.env.example` for all available configuration options.

Key variables:
- `DATABASE_URL` - PostgreSQL connection string
- `JWT_SECRET` - Secret key for JWT tokens
- `ENVIRONMENT` - development/production
- `PORT` - Server port (default: 3000)

## Security

### JWT Authentication
The app includes JWT token utilities in `app/core/security.py`:

```python
from app.core.security import create_access_token, decode_access_token

# Create token
token = create_access_token(data={"sub": user_id})

# Decode token
payload = decode_access_token(token)
```

### Password Hashing
```python
from app.core.security import get_password_hash, verify_password

# Hash password
hashed = get_password_hash("my_password")

# Verify password
is_valid = verify_password("my_password", hashed)
```

## Adding New Endpoints

1. Create a new file in `app/api/v1/endpoints/`
2. Define your router and endpoints
3. Include in `app/api/v1/router.py`:

```python
from app.api.v1.endpoints import my_endpoint

api_router.include_router(
    my_endpoint.router,
    prefix="/my-endpoint",
    tags=["my-endpoint"]
)
```

## Integration with n8n

This backend is designed to work with n8n workflows via the shared Docker network.

**In n8n HTTP Request nodes:**
- Internal URL: `http://backend:3000/api/items`
- External URL (via Nginx): `https://your_domain.com/api/items`

## Troubleshooting

**Import errors:**
Make sure you installed the package in editable mode:
```bash
uv pip install -e .
```

**Database connection errors:**
Check that `DATABASE_URL` is correct and PostgreSQL is running:
```bash
docker-compose logs app-db
```

**Port already in use:**
Change the port in `.env`:
```
PORT=3001
```

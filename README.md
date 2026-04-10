# Engineering Colleges India

FastAPI + PyMongo backend with JWT auth, RBAC, favorites, and college data with notable alumni.

## Setup

```bash
pip install -r requirements.txt
python seed_admin.py   # creates admin user from .env credentials
python app.py
```

## .env variables

```
MONGO_URI=...
DB_NAME=college-info
SECRET_KEY=...
ADMIN_USERNAME=admin
ADMIN_PASSWORD=...
COUNT_PER_PAGE=20
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

## Project Structure

```
app.py              # main entry point (HTML + API)
auth_utils.py       # JWT helpers, RBAC dependencies
models.py           # Pydantic request/response models
seed_admin.py       # seeds admin user into DB
routers/
  auth.py           # /api/auth/register, /api/auth/login
  colleges.py       # /api/colleges (CRUD)
  favorites.py      # /api/favorites (max 5 per user)
```

## API Reference

Interactive docs available at `/docs` after starting the server.

### Auth

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/register` | Register a new user |
| POST | `/api/auth/login` | Login, returns JWT |

All protected endpoints require: `Authorization: Bearer <token>`

### Colleges (user + admin)

| Method | Endpoint | Role | Description |
|--------|----------|------|-------------|
| GET | `/api/colleges` | user | List colleges (paginated, filterable by `state`, `search`) |
| GET | `/api/colleges/{ranking}` | user | Get college detail |
| POST | `/api/colleges` | admin | Create college |
| PUT | `/api/colleges/{id}` | admin | Update college |
| DELETE | `/api/colleges/{id}` | admin | Delete college |

### Favorites

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/favorites` | Get user's favorite colleges |
| POST | `/api/favorites` | Add to favorites (max 5) — body: `{"college_ranking": 1}` |
| DELETE | `/api/favorites/{college_ranking}` | Remove from favorites |

### College schema (notable_alumni)

```json
{
  "college_name": "...",
  "location": "...",
  "state": "...",
  "notable_alumni": {
    "entrepreneurs": [{"name": "...", "linkedin": "..."}],
    "engineers":     [{"name": "...", "linkedin": "..."}],
    "academics":     [{"name": "...", "linkedin": "..."}],
    "others":        [{"name": "...", "linkedin": "..."}]
  }
}
```

## Roles

- `user` — register/login, view colleges, manage own favorites
- `admin` — all user permissions + create/update/delete colleges
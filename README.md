# TaskFlow API

TaskFlow API is a REST API for managing projects and tasks. Users can register, log in to receive a JWT, organize tasks inside projects, and filter tasks by status, assigned user or project. It is a portfolio project built to practice backend development with FastAPI and PostgreSQL.

## Live demo

https://taskflow-api-twxd.onrender.com/docs

Register a user with `POST /usuarios`, then click **Authorize** to log in. The demo runs on free tiers (Render and Neon), so the first request after a period of inactivity can take up to a minute while the service wakes up.

## Features

- **JWT authentication:** endpoints are protected with JSON Web Tokens issued at login.
- **Argon2 password hashing:** passwords are never stored in plain text.
- **Projects and tasks:** create, read, update and delete (CRUD).
- **Task filtering:** by status, assigned user and project.
- **Clear error responses:** `401`, `404` and `409` with explicit messages.
- **Interactive API docs:** Swagger UI available at `/docs`.
- **Automated tests:** pytest integration tests covering registration, login, protected routes and a basic project and task workflow.
- **Docker Compose setup:** runs the API and PostgreSQL together.

## Tech stack

- **Python 3.12**
- **FastAPI:** routing, dependency injection and automatic API docs.
- **PostgreSQL 16:** relational database.
- **SQLAlchemy:** ORM for models and queries.
- **Pydantic:** request and response validation.
- **PyJWT:** creates and verifies the tokens.
- **pwdlib (Argon2):** password hashing.
- **Docker and Docker Compose:** packaging and local environment.
- **pytest:** automated tests.

## Quick start

Requirements: Docker and Docker Compose.

```bash
git clone https://github.com/Franklin-Toro/taskflow-api.git
cd taskflow-api
cp .env.example .env
```

Generate a secret key and paste it as `SECRET_KEY` in `.env` (you can also change `POSTGRES_PASSWORD`):

```bash
openssl rand -hex 32
```

Start the API and the database:

```bash
docker compose up --build
```

Open http://localhost:8000/docs, register a user with `POST /usuarios`, then use **Authorize** to log in with the email and password.

### Run the tests

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements-dev.txt
pytest
```

The tests use an in-memory SQLite database, so they do not need PostgreSQL or a `.env` file.

## API overview

Interactive documentation is available at `http://localhost:8000/docs` (Swagger UI) when the API is running. Protected endpoints expect an `Authorization: Bearer <token>` header. Get the token from `POST /login`, which takes form data where the `username` field holds the email. Resource names and error messages are in Spanish: `usuarios` = users, `proyectos` = projects, `tareas` = tasks.

| Method | Path | Token | Description |
| --- | --- | --- | --- |
| POST | `/login` | No | Log in with email and password (form data) and receive a JWT |
| GET | `/health` | No | Health check |
| POST | `/usuarios` | No | Register a user |
| GET | `/usuarios` | Yes | List users |
| GET | `/usuarios/me` | Yes | Get the authenticated user |
| GET | `/usuarios/{usuario_id}` | Yes | Get a user by id |
| GET | `/proyectos` | Yes | List projects |
| POST | `/proyectos` | Yes | Create a project |
| GET | `/proyectos/{proyecto_id}` | Yes | Get a project by id |
| PUT | `/proyectos/{proyecto_id}` | Yes | Update a project |
| DELETE | `/proyectos/{proyecto_id}` | Yes | Delete a project (`409` if it still has tasks) |
| GET | `/tareas` | Yes | List tasks; optional filters: `estado`, `usuario_asignado_id`, `proyecto_id` |
| POST | `/tareas` | Yes | Create a task |
| GET | `/tareas/{tarea_id}` | Yes | Get a task by id |
| PUT | `/tareas/{tarea_id}` | Yes | Update a task |
| DELETE | `/tareas/{tarea_id}` | Yes | Delete a task |

## Known limitations

- Every new user gets the same role (`Administrador`); there are no role-based permissions yet.
- Any authenticated user can read and modify any project or task: there are no ownership checks.
- List endpoints have no pagination.
- There are no endpoints to update or delete users, and no token refresh or logout.
- The email format is not validated.
- Task status (`estado`) is free text; there is no list of allowed values.
- CORS is not configured, so browser clients served from another origin cannot call the API yet.
- The database schema is created with `create_all`; there are no migrations yet.
- The tests cover authentication and a basic project and task workflow, not every endpoint.
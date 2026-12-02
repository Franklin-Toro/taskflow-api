# TaskFlow API

TaskFlow API is a REST API for managing projects and tasks. Users can register, log in with JWT tokens, organize tasks inside projects, and filter tasks by status, assigned user or project. It is a portfolio project built to practice backend development with FastAPI and PostgreSQL.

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

## API overview

## Known limitations
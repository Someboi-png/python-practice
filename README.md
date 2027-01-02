
# Fleet Management System API

A RESTful API for managing a shared fleet of ships, built with Python and FastAPI.

## Features

- JWT authentication and password hashing.
- Ship management: create, read, update and delete.
- Ship filtering by type and flag.
- Sorting and pagination.
- Search ships by country.
- PostgreSQL database with SQLAlchemy ORM.
- Database migrations with Alembic.
- Request and application logging.
- Automated tests with Pytest.
- Code quality checks with Ruff.
- Docker Compose deployment.
- GitHub Actions CI pipeline.

## Tech Stack

- Python 3.11
- FastAPI
- SQLAlchemy (async)
- PostgreSQL 16
- Alembic
- Pydantic
- JWT
- Pytest
- Ruff
- Docker & Docker Compose
- GitHub Actions

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/Someboi-png/python-practice.git
cd python-practice
```

### 2. Configure environment variables

Create a `.env` file in the project root:

```env
SECRET_KEY=your-secret-key-at-least-32-characters
POSTGRES_PASSWORD=your-database-password
```

### 3. Start the application

```bash
docker compose up -d --build
```

### 4. Apply database migrations

```bash
docker compose exec web alembic upgrade head
```

### 5. Open API documentation

Visit:

`http://localhost:8000/docs`

## API Endpoints

### Authentication

| Method | Endpoint | Description |
|---|---|---|
| POST | `/register` | Register a new user |
| POST | `/login` | Authenticate and receive JWT token |

### Ships

| Method | Endpoint | Description |
|---|---|---|
| GET | `/ships` | Get ships with filtering, sorting and pagination |
| GET | `/ships/{ship_name}` | Get a ship by name |
| POST | `/ships` | Create a ship |
| PATCH | `/ships/{ship_name}` | Update a ship |
| DELETE | `/ships/{ship_name}` | Delete a ship |
| GET | `/ships/by-country/{country}` | Get ships by country |

Ship endpoints require JWT authentication.

## Testing

Run tests inside the Docker container:

```bash
docker compose exec web pytest -q
```

Run Ruff:

```bash
docker compose exec web ruff check .
```

## Database Migrations

Apply migrations:

```bash
docker compose exec web alembic upgrade head
```

Check migration status:

```bash
docker compose exec web alembic current
```

## CI/CD

GitHub Actions automatically runs Ruff and Pytest on pushes and pull requests to the `main` branch.

## License

This project is intended for educational and portfolio purposes.

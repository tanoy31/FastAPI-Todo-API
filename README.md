# FastAPI-Todo-API
# FastAPI Todo API with JWT Authentication and Role-Based Access

A RESTful todo app built with FastAPI, SQLAlchemy and SQLite, featuring JWT login, per-user todos and admin access.

## Features

- User registration and login with hashed passwords (bcrypt)
- JWT authentication (token includes username, user id and role)
- Each user can only view, create, edit and delete **their own** todos
- Role-based access: **admin** users can view all todos and delete any todo
- Input validation with Pydantic (priority 1-5, description max 100 characters)
- Interactive API docs with Swagger UI

## Tech Stack

- [FastAPI](https://fastapi.tiangolo.com/)
- SQLAlchemy (ORM)
- SQLite(on the beginning)
- MySql (currently updated)
- python-jose (JWT)
- passlib + bcrypt (password hashing)
- Uvicorn (server)

## Project Structure

```
.
├── main.py          # App entry point and todo endpoints
├── database.py      # Database engine and session setup
├── models.py        # SQLAlchemy models (User, Todos)
├── router/
│   ├── auth.py      # Registration, login, JWT helpers
│   └── admin.py     # Admin-only endpoints
├── requirements.txt
└── README.md
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/fastapi-todo-api.git
cd fastapi-todo-api
```

### 2. Create a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set the secret key

Generate a random key:

```bash
openssl rand -hex 32
```

Then set it as an environment variable:

```bash
# Windows (PowerShell)
$env:SECRET_KEY="your_generated_key"

# macOS / Linux
export SECRET_KEY="your_generated_key"
```

### 5. Run the server

```bash
uvicorn main:app --reload
```

The SQLite database (`todoapp.db`) is created automatically on first run.

Open the interactive docs at **http://127.0.0.1:8000/docs**

## API Endpoints

### Authentication

| Method | Endpoint      | Description                     | Auth |
|--------|---------------|---------------------------------|------|
| POST   | `/createuser` | Register a new user             | No   |
| POST   | `/login`      | Log in and receive a JWT token  | No   |

### Todos (logged-in user's own todos)

| Method | Endpoint            | Description            | Auth |
|--------|---------------------|------------------------|------|
| GET    | `/view`             | List your todos        | Yes  |
| GET    | `/view/{todo_id}`   | Get one of your todos  | Yes  |
| POST   | `/create`           | Create a todo          | Yes  |
| PUT    | `/edit/{todo_id}`   | Update your todo       | Yes  |
| DELETE | `/delete/{todo_id}` | Delete your todo       | Yes  |

### Admin

| Method | Endpoint                  | Description          | Auth        |
|--------|---------------------------|----------------------|-------------|
| GET    | `/admin/view`             | List all todos       | Admin only  |
| DELETE | `/admin/delete/{todo_id}` | Delete any todo      | Admin only  |

## Usage Example

### 1. Register a user

```bash
curl -X POST http://127.0.0.1:8000/createuser \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "user1",
    "firstname": "John",
    "lastname": "Doe",
    "password": "yourpassword",
    "role": "user"
  }'
```

### 2. Log in

```bash
curl -X POST http://127.0.0.1:8000/login \
  -d "username=user1&password=yourpassword"
```

Response:

```json
{
  "access_token": "<jwt-token>",
  "token_type": "bearer",
  "user_role": "user"
}
```

### 3. Create a todo

```bash
curl -X POST http://127.0.0.1:8000/create \
  -H "Authorization: Bearer <jwt-token>" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Learn FastAPI",
    "description": "Finish the tutorial",
    "priority": 3,
    "completed": false
  }'
```

In Swagger UI, click **Authorize** at the top right and log in with your username and password instead.

## Roles

| Role    | Permissions                                              |
|---------|----------------------------------------------------------|
| `user`  | Manage only their own todos                              |
| `admin` | Everything a user can do, plus view and delete all todos |

> Note: this project is for learning. In a production app, user roles should be assigned server-side and not chosen by the user at registration.

## Security Notes

- Never commit your `SECRET_KEY`, `.env` file or `todoapp.db`
- Tokens expire after 60 minutes
- Passwords are stored as bcrypt hashes

## License

This project is open source and available under the [MIT License](LICENSE).

# 📚 Mini Library Management API

A production-structured REST API built with **Django**, **Django REST Framework**, and **JWT Authentication** for managing a small library system.

---

## 🏗️ Project Structure

```
library_project/
├── library_project/        # Django project config
│   ├── settings.py         # All settings (DB, auth, DRF config)
│   ├── urls.py             # Root URL router
│   └── wsgi.py
│
├── accounts/               # User registration & authentication
│   ├── models.py           # Uses Django's built-in User model
│   ├── serializers.py      # RegisterSerializer, UserProfileSerializer
│   ├── views.py            # RegisterView, LoginView, LogoutView, ProfileView
│   ├── urls.py
│   └── admin.py
│
├── books/                  # Book CRUD module
│   ├── models.py           # Book model (title, author, isbn, copies)
│   ├── serializers.py      # BookListSerializer, BookDetailSerializer
│   ├── views.py            # BookViewSet (full CRUD)
│   ├── permissions.py      # IsAdminOrReadOnly custom permission
│   ├── urls.py
│   └── admin.py
│
├── borrowings/             # Borrow & return system
│   ├── models.py           # BorrowRecord model
│   ├── serializers.py      # BorrowRecordSerializer
│   ├── views.py            # BorrowBookView, ReturnBookView, MyBorrowsView
│   ├── urls.py
│   └── admin.py
│
├── manage.py
├── requirements.txt
└── README.md
```

---

## ⚙️ Setup & Installation

### 1. Clone or unzip the project

```bash
git clone <your-repo-url>
cd library_project
```

### 2. Create and activate a virtual environment

```bash
# Create virtual environment
python -m venv venv

# Activate on Mac/Linux
source venv/bin/activate

# Activate on Windows
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run database migrations

```bash
python manage.py migrate
```

> **What this does**: Django reads all `models.py` files and creates the corresponding SQLite tables automatically.

### 5. Create a superuser (admin account)

```bash
python manage.py createsuperuser
```

> Enter a username, email, and password when prompted.
> This user will have `is_staff=True` which grants admin access.

### 6. Start the development server

```bash
python manage.py runserver
```

> API is now live at: `http://127.0.0.1:8000/`
> Admin portal: `http://127.0.0.1:8000/admin/`

---

## 🔐 Authentication Flow

This API uses **JWT (JSON Web Tokens)**. Here's how it works:

```
1. Register  →  POST /api/register/       → Get access + refresh tokens
2. Login     →  POST /api/login/          → Get access + refresh tokens  
3. Use API   →  Add header: Authorization: Bearer <access_token>
4. Refresh   →  POST /api/token/refresh/  → Get new access token (when expired)
5. Logout    →  POST /api/logout/         → Blacklist refresh token
```

**Token lifetimes:**
- Access token: 60 minutes
- Refresh token: 7 days

---

## 📡 API Endpoints

### 🔑 Authentication

| Method | Endpoint | Auth Required | Description |
|--------|----------|---------------|-------------|
| POST | `/api/register/` | ❌ No | Register new user |
| POST | `/api/login/` | ❌ No | Login (returns JWT tokens) |
| POST | `/api/token/refresh/` | ❌ No | Refresh access token |
| POST | `/api/logout/` | ✅ Yes | Logout (blacklist token) |
| GET | `/api/profile/` | ✅ Yes | View own profile |

### 📖 Books

| Method | Endpoint | Auth Required | Admin Only | Description |
|--------|----------|---------------|------------|-------------|
| GET | `/api/books/` | ✅ Yes | ❌ No | List all books |
| POST | `/api/books/` | ✅ Yes | ✅ Yes | Add a new book |
| GET | `/api/books/<id>/` | ✅ Yes | ❌ No | Get book detail |
| PUT | `/api/books/<id>/` | ✅ Yes | ✅ Yes | Update book fully |
| PATCH | `/api/books/<id>/` | ✅ Yes | ✅ Yes | Update book partially |
| DELETE | `/api/books/<id>/` | ✅ Yes | ✅ Yes | Delete book |

**Search & Filter:**
```
GET /api/books/?search=tolkien          # Search title, author, ISBN
GET /api/books/?author=tolkien          # Filter by exact author
GET /api/books/?ordering=title          # Sort A-Z
GET /api/books/?ordering=-created_at    # Sort newest first
GET /api/books/?page=2                  # Pagination (10 per page)
```

### 📚 Borrowing System

| Method | Endpoint | Auth Required | Description |
|--------|----------|---------------|-------------|
| POST | `/api/borrow/<book_id>/` | ✅ Yes | Borrow a book |
| POST | `/api/return/<book_id>/` | ✅ Yes | Return a book |
| GET | `/api/my-borrows/` | ✅ Yes | View borrow history |

**Filters for my-borrows:**
```
GET /api/my-borrows/?active=true    # Currently borrowed books only
GET /api/my-borrows/?active=false   # Returned books only (history)
```

---

## 🧪 Testing with Postman / Thunder Client

### Step 1 — Register a user

```
POST http://127.0.0.1:8000/api/register/
Content-Type: application/json

{
  "username": "john",
  "email": "john@example.com",
  "password": "SecurePass123!",
  "password2": "SecurePass123!",
  "first_name": "John",
  "last_name": "Doe"
}
```

**Response:**
```json
{
  "message": "Registration successful.",
  "user": { "id": 1, "username": "john", "email": "john@example.com" },
  "tokens": {
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
    "access": "eyJ0eXAiOiJKV1QiLCJhbGc..."
  }
}
```

### Step 2 — Login

```
POST http://127.0.0.1:8000/api/login/
Content-Type: application/json

{
  "username": "john",
  "password": "SecurePass123!"
}
```

### Step 3 — Add the token to all future requests

In Postman: Go to **Authorization** tab → Type: **Bearer Token** → paste `access` token.

In Thunder Client: Go to **Auth** tab → Bearer → paste token.

### Step 4 — Add a book (admin only)

First login as superuser. Then:
```
POST http://127.0.0.1:8000/api/books/
Authorization: Bearer <admin_access_token>
Content-Type: application/json

{
  "title": "The Lord of the Rings",
  "author": "J.R.R. Tolkien",
  "isbn": "9780261102385",
  "description": "An epic fantasy novel.",
  "total_copies": 5
}
```

### Step 5 — Borrow a book

```
POST http://127.0.0.1:8000/api/borrow/1/
Authorization: Bearer <user_access_token>
```

### Step 6 — View borrow history

```
GET http://127.0.0.1:8000/api/my-borrows/
Authorization: Bearer <user_access_token>
```

### Step 7 — Return a book

```
POST http://127.0.0.1:8000/api/return/1/
Authorization: Bearer <user_access_token>
```

---

## 🛡️ Business Rules Enforced

| Rule | Where Enforced |
|------|----------------|
| Only admins can create/edit/delete books | `IsAdminOrReadOnly` permission class |
| Cannot borrow if no copies available | `BorrowBookView` — checks `available_copies > 0` |
| Cannot borrow same book twice | `BorrowBookView` — checks for active borrow |
| Cannot return a book you didn't borrow | `ReturnBookView` — filters by `request.user` |
| `available_copies` never goes negative | `Book.borrow_copy()` model method |
| Cannot delete a book with active borrows | `BookViewSet.perform_destroy()` |
| Atomic borrow/return (no race conditions) | `@transaction.atomic` + `select_for_update()` |

---

## 🚀 Production Improvements (To-Do)

- [ ] Move `SECRET_KEY` to `.env` file using `python-decouple`
- [ ] Set `DEBUG=False` in production
- [ ] Use PostgreSQL instead of SQLite
- [ ] Add token blacklisting (install `djangorestframework-simplejwt[crypto]`)
- [ ] Add email verification on registration
- [ ] Add overdue book notifications (Celery + Redis)
- [ ] Switch to UUID primary keys for security
- [ ] Add rate limiting (`django-ratelimit`)
- [ ] Write unit tests (`pytest-django`)
- [ ] Add API documentation (`drf-spectacular` for OpenAPI/Swagger)
- [ ] Dockerize the project

---

## 👨‍💻 Author

Built as a portfolio project demonstrating Django REST Framework best practices.

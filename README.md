# SmartSpend – Django Expense Tracker

SmartSpend is a production-ready personal finance / expense tracker built with **Django 5**, **Django REST Framework**, **JWT auth**, **Tailwind CSS**, **Chart.js**, and **SQLite** (PostgreSQL ready).

It supports full web UI plus a clean JSON API so you can use the same backend from **web, mobile, or any other frontend**.

---

## Features

- **User Authentication**
  - Email + password registration & login
  - Custom user model (`AUTH_USER_MODEL = "users.User"`)
  - Password reset flow (email backend = console in development)
  - Profile page (full name + monthly budget)
  - Dark mode toggle (session-based)

- **Expenses & Income**
  - Add / edit / delete **transactions** (single table for expenses + income)
  - Fields: amount, description, category, date, notes, optional image receipt
  - Custom **categories** per user (separate flags for income/expense)
  - Search & filter: type, date range, category, text search
  - CSV export of all transactions

- **Dashboard & Analytics**
  - Monthly income / expense / net savings cards
  - Category-wise pie chart (Chart.js)
  - 6-month income vs expense trend line
  - Monthly budget + progress bar

- **Tech & Structure**
  - Django 5, Python 3.11+
  - Apps: `core`, `users`, `expenses`, `dashboard`, `api`
  - Split settings: `config/settings/{base,development,production}.py`
  - Env vars via `python-dotenv`
  - Static & media handling, Tailwind via CDN
  - REST API with JWT (drf + simplejwt)

---

## Project Structure (high level)

- `manage.py` – Django management entrypoint
- `config/` – project configuration
  - `settings/base.py` – shared settings
  - `settings/development.py` – dev overrides (DEBUG, console email)
  - `settings/production.py` – secure settings (HSTS, SSL, SMTP)
  - `urls.py` – project URL router
  - `wsgi.py` – WSGI entrypoint
- `core/` – small helpers (context processors etc.)
- `users/` – custom user model, auth views, profiles
- `expenses/` – categories & transactions (expenses + income)
- `dashboard/` – web dashboard view
- `api/` – DRF serializers + API views (JWT-based)
- `templates/` – Tailwind-based HTML templates
- `static/` – static assets for Django
- `media/` – uploaded receipts (created at runtime)

---

## Getting Started (Local Development)

### 1. Clone and create virtualenv

```bash
cd /path/to/your/projects
git clone <your-repo-url> smartspend
cd smartspend
python -m venv venv
source venv/bin/activate        # Linux/Mac
# or
venv\Scripts\activate           # Windows (PowerShell / cmd)
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Environment variables

Create a `.env` file in the project root (same folder as `manage.py`):

```env
DJANGO_SECRET_KEY=change-me
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
DJANGO_DEFAULT_FROM_EMAIL=no-reply@example.com

DB_ENGINE=django.db.backends.sqlite3
DB_NAME=db.sqlite3

# For production (PostgreSQL example)
# DB_ENGINE=django.db.backends.postgresql
# DB_NAME=smartspend
# DB_USER=postgres
# DB_PASSWORD=yourpassword
# DB_HOST=localhost
# DB_PORT=5432
```

### 4. Database & superuser

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

### 5. Run the development server

```bash
python manage.py runserver
```

Now open:

- Web app: `http://127.0.0.1:8000/`
- Admin: `http://127.0.0.1:8000/admin/`

---

## Web URLs (HTML UI)

- **Dashboard**
  - `GET /` – overview, charts, budget progress

- **Auth & Profile**
  - `GET /accounts/login/` – login
  - `GET /accounts/register/` – register new user
  - `POST /accounts/logout/` – logout
  - `GET /accounts/profile/` – update profile + monthly budget
  - `POST /accounts/toggle-dark-mode/` – dark/light mode toggle
  - Password reset:
    - `GET /accounts/password-reset/`
    - `GET /accounts/password-reset/done/`
    - `GET /accounts/reset/<uidb64>/<token>/`
    - `GET /accounts/reset/done/`

- **Transactions & Categories**
  - `GET /expenses/` – list + search/filter
  - `GET /expenses/expenses/add/` – add expense
  - `GET /expenses/expenses/<id>/edit/` – edit expense
  - `GET /expenses/income/add/` – add income
  - `GET /expenses/income/<id>/edit/` – edit income
  - `GET /expenses/transactions/<id>/delete/` – delete transaction
  - `GET /expenses/categories/` – list categories
  - `GET /expenses/categories/add/` – create category
  - `GET /expenses/categories/<id>/edit/` – edit category
  - `GET /expenses/categories/<id>/delete/` – delete category
  - `GET /expenses/export/csv/` – export all transactions to CSV

---

## REST API (Django REST Framework + JWT)

Base path: **`/api/`**

All endpoints (except register & token) require:

```http
Authorization: Bearer <ACCESS_TOKEN>
Content-Type: application/json
```

### Auth Endpoints

#### 1. Register

`POST /api/auth/register/`

```json
{
  "email": "user@example.com",
  "username": "user1",
  "full_name": "Test User",
  "password": "StrongPass123"
}
```

Response: created user (without password field).

#### 2. Obtain JWT token (login)

`POST /api/auth/token/`

```json
{
  "email": "user@example.com",
  "password": "StrongPass123"
}
```

Response:

```json
{
  "refresh": "<REFRESH_TOKEN>",
  "access": "<ACCESS_TOKEN>"
}
```

Use `access` token in Authorization header.

#### 3. Refresh token

`POST /api/auth/token/refresh/`

```json
{ "refresh": "<REFRESH_TOKEN>" }
```

#### 4. Current user

`GET /api/auth/me/`

Returns `{ id, email, username, full_name }` for the logged-in user.

---

### Categories API

Base: `/api/categories/`

- **List** – `GET /api/categories/`
- **Create** – `POST /api/categories/`

  ```json
  {
    "name": "Food",
    "is_income": false
  }
  ```

- **Retrieve** – `GET /api/categories/<id>/`
- **Update** – `PUT /api/categories/<id>/`
- **Partial update** – `PATCH /api/categories/<id>/`
- **Delete** – `DELETE /api/categories/<id>/`

All categories are scoped to the authenticated user.

---

### Transactions API (Expenses + Income)

Base: `/api/transactions/`

- **List** – `GET /api/transactions/`
  - Optional query param: `type=income` or `type=expense`
- **Create** – `POST /api/transactions/`

  ```json
  {
    "amount": 1200.0,
    "description": "Lunch",
    "category_id": 1,
    "date": "2025-12-04",
    "notes": "KFC with friends",
    "is_income": false
  }
  ```

- **Retrieve** – `GET /api/transactions/<id>/`
- **Update** – `PUT /api/transactions/<id>/`
- **Partial update** – `PATCH /api/transactions/<id>/`
- **Delete** – `DELETE /api/transactions/<id>/`

---

### Dashboard Summary API

`GET /api/dashboard/summary/`

Returns a compact JSON summary for the **current month** (ideal for mobile dashboards):

```json
{
  "total_income": 50000.0,
  "total_expenses": 20000.0,
  "net_savings": 30000.0,
  "monthly_budget": 40000.0
}
```

---

## Using the API from Any Frontend

Below are simple examples to integrate this backend into different frontends.

### Example: JavaScript (React / Next.js / plain JS)

#### 1. Login and store token

```js
async function login(email, password) {
  const res = await fetch("http://127.0.0.1:8000/api/auth/token/", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });

  if (!res.ok) throw new Error("Invalid credentials");
  const data = await res.json();

  // Save tokens (localStorage, cookies, etc.)
  localStorage.setItem("access", data.access);
  localStorage.setItem("refresh", data.refresh);
}
```

#### 2. Helper to call authenticated endpoints

```js
async function apiGet(path) {
  const access = localStorage.getItem("access");
  const res = await fetch(`http://127.0.0.1:8000/api/${path}`, {
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${access}`,
    },
  });
  if (!res.ok) throw new Error("Request failed");
  return res.json();
}

// Example: fetch dashboard summary
apiGet("dashboard/summary/").then(console.log);
```

#### 3. Create a new expense from frontend

```js
async function createExpense(expense) {
  const access = localStorage.getItem("access");
  const res = await fetch("http://127.0.0.1:8000/api/transactions/", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${access}`,
    },
    body: JSON.stringify({
      ...expense,
      is_income: false,
    }),
  });
  if (!res.ok) throw new Error("Failed to create expense");
  return res.json();
}
```

You can follow the same pattern for React, Next.js, Vue, etc.

---

### Example: Flutter (Dart http)

```dart
import 'dart:convert';
import 'package:http/http.dart' as http;

Future<String> login(String email, String password) async {
  final res = await http.post(
    Uri.parse('http://10.0.2.2:8000/api/auth/token/'), // Android emulator
    headers: {'Content-Type': 'application/json'},
    body: jsonEncode({'email': email, 'password': password}),
  );
  if (res.statusCode != 200) throw Exception('Login failed');
  final data = jsonDecode(res.body);
  return data['access']; // store access token securely
}

Future<Map<String, dynamic>> fetchDashboard(String accessToken) async {
  final res = await http.get(
    Uri.parse('http://10.0.2.2:8000/api/dashboard/summary/'),
    headers: {'Authorization': 'Bearer $accessToken'},
  );
  if (res.statusCode != 200) throw Exception('Failed to load summary');
  return jsonDecode(res.body);
}
```

---

## Deployment Notes (Render / Railway / etc.)

- Set `DJANGO_SETTINGS_MODULE=config.settings.production`
- Use **PostgreSQL** for `DATABASE_URL` / env vars
- Collect static files:

  ```bash
  python manage.py collectstatic --noinput
  ```

- Run app with a WSGI server (e.g. `gunicorn config.wsgi:application`)

---

## License

This project is provided as a starter / reference implementation. You are free to modify and use it in your own projects. 



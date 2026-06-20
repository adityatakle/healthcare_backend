# Django Healthcare Backend

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-4.x-green?logo=django&logoColor=white)
![DRF](https://img.shields.io/badge/Django%20REST%20Framework-3.x-red)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15%2B-blue?logo=postgresql&logoColor=white)
![JWT](https://img.shields.io/badge/Auth-JWT-orange)

A RESTful backend system for a healthcare application built with Django and Django REST Framework. It enables secure user authentication and full CRUD management of patient and doctor records, along with patient-doctor assignment mappings — all backed by PostgreSQL.

---

## Features

- **User Authentication** — Register and log in using email and password; sessions secured with JWT access and refresh tokens.
- **Patient Management** — Authenticated users can create, view, update, and delete their own patient records (user-scoped).
- **Doctor Management** — Any authenticated user can add and manage doctor records, accessible globally.
- **Patient-Doctor Mappings** — Assign one or more doctors to a patient, view all assignments, and remove them as needed.
- **Duplicate Prevention** — Enforces uniqueness on user emails, doctor emails, and patient-doctor mapping pairs.
- **Partial Updates** — `PUT` endpoints gracefully fall back to existing field values for any omitted fields.
- **Input Validation** — Field-level validation on all endpoints (email format, age as integer, gender enum, blood group length).
- **Environment-Based Config** — Sensitive settings (DB credentials, secret key) managed via `.env`.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.10+ |
| Web Framework | Django 4.x |
| API Layer | Django REST Framework (DRF) 3.x |
| Authentication | `djangorestframework-simplejwt` |
| Database | PostgreSQL 15+ |
| ORM | Django ORM |
| Configuration | `django-environ` |

---

## Prerequisites

Ensure the following are installed on your machine before proceeding:

- **Python** 3.10 or higher
- **pip** (bundled with Python)
- **PostgreSQL** 15 or higher, running locally or via a cloud provider
- **Git**

---

## Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/adityatakle/healthcare_backend.git
cd healthcare_backend
```

### 2. Create and Activate a Virtual Environment

```bash
python -m venv venv

# On macOS/Linux
source venv/bin/activate

# On Windows
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root by copying the example:

```bash
cp .env.example .env
```

Then open `.env` and fill in your values:

```env
SECRET_KEY=your-django-secret-key

DB_NAME=healthcare_db
DB_USER=your_postgres_user
DB_PASSWORD=your_postgres_password
DB_HOST=localhost
DB_PORT=5432

DEBUG=True
```

> **Tip:** Generate a strong secret key with:
> `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"`

### 5. Create the PostgreSQL Database

```bash
psql -U your_postgres_user -c "CREATE DATABASE healthcare_db;"
```

### 6. Apply Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 7. (Optional) Create a Superuser

```bash
python manage.py createsuperuser
```

---

## Running the Application

```bash
python manage.py runserver
```

The API will be available at `http://127.0.0.1:8000/`.

---

## API Documentation

All protected endpoints require the `Authorization: Bearer <access_token>` header.

### Authentication

| Method | Endpoint | Auth Required | Description |
|--------|----------|:---:|-------------|
| `POST` | `/api/auth/register/` | No | Register a new user |
| `POST` | `/api/auth/login/` | No | Log in and receive JWT tokens |

**Register payload:**
```json
{
  "first_name": "John",
  "last_name": "Doe",
  "email": "john@example.com",
  "password": "securepassword"
}
```

**Login payload:**
```json
{
  "email": "john@example.com",
  "password": "securepassword"
}
```

---

### Patients

> Records are scoped to the authenticated user — users only see and manage their own patients.

| Method | Endpoint | Auth Required | Description |
|--------|----------|:---:|-------------|
| `POST` | `/api/patients/` | Yes | Create a new patient |
| `GET` | `/api/patients/` | Yes | List all patients (created by user) |
| `GET` | `/api/patients/<id>/` | Yes | Retrieve a specific patient |
| `PUT` | `/api/patients/<id>/` | Yes | Update patient details (partial updates supported) |
| `DELETE` | `/api/patients/<id>/` | Yes | Delete a patient record |

**Patient payload:**
```json
{
  "name": "Jane Smith",
  "age": 32,
  "gender": "F",
  "blood_group": "O+"
}
```

> `gender` accepts `M`, `F`, or `O` only.

---

### Doctors

> Doctor records are globally readable and writable by any authenticated user.

| Method | Endpoint | Auth Required | Description |
|--------|----------|:---:|-------------|
| `POST` | `/api/doctors/` | Yes | Add a new doctor |
| `GET` | `/api/doctors/` | Yes | List all doctors |
| `GET` | `/api/doctors/<id>/` | Yes | Retrieve a specific doctor |
| `PUT` | `/api/doctors/<id>/` | Yes | Update doctor details |
| `DELETE` | `/api/doctors/<id>/` | Yes | Delete a doctor record |

**Doctor payload:**
```json
{
  "name": "Dr. Alan Grant",
  "email": "alan.grant@hospital.com",
  "specialization": "Paleontology"
}
```

---

### Patient-Doctor Mappings

| Method | Endpoint | Auth Required | Description |
|--------|----------|:---:|-------------|
| `POST` | `/api/mappings/` | Yes | Assign a doctor to a patient |
| `GET` | `/api/mappings/` | Yes | List all mappings |
| `GET` | `/api/mappings/<patient_id>/` | Yes | Get all doctors assigned to a patient |
| `DELETE` | `/api/mappings/<id>/` | Yes | Remove a mapping by mapping ID |

**Mapping payload:**
```json
{
  "patient_id": 1,
  "doctor_id": 3
}
```

---

## Project Structure

```
healthcare-backend/
│
├── healthcare/                  # Main Django project config
│   ├── settings.py              # Project settings (reads from .env)
│   ├── urls.py                  # Root URL configuration
│   └── wsgi.py
│
├── api/                         # Core application
│   ├── models.py                # Patient, Doctor, Mapping models
│   ├── views.py                 # All API view functions
│   ├── urls.py                  # API endpoint routing
│   └── migrations/              # Auto-generated DB migrations
│
├── .env                         # Local environment variables (git-ignored)
├── .env.example                 # Template for environment variables
├── requirements.txt             # Python dependencies
└── manage.py                    # Django management entry point
```

---

## Key Design Decisions

- **User-scoped patients:** `Patient` records carry a `created_by` FK, ensuring users can only retrieve their own patients via `GET /api/patients/`.
- **Global doctors:** `Doctor` records are not scoped, reflecting real-world scenarios where a doctor belongs to the institution, not an individual user.
- **Duplicate mapping guard:** The `POST /api/mappings/` endpoint checks for an existing `(patient, doctor)` pair before creating a new one.
- **Soft partial updates:** `PUT` endpoints default omitted fields to current model values, avoiding unintentional data loss.

---

## Testing

Use [Postman](https://www.postman.com/) to test the API.

**Recommended flow:**
1. `POST /api/auth/register/` → create a user
2. `POST /api/auth/login/` → copy the `access` token
3. Set `Authorization: Bearer <access_token>` header in all subsequent requests
4. Create doctors, patients, then assign them via mappings

---

## License

This project is intended for educational/assignment purposes.

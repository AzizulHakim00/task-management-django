# TaskFlow

TaskFlow is a complete Django task-management application with private user accounts, a responsive dashboard, search and filters, status and priority tracking, due dates, profile management, and a production-ready deployment configuration.

## Features

- Account registration, login, logout, profile editing, and password changes
- Private tasks: every user can only view and change their own data
- Create, update, complete, reopen, and delete tasks
- To-do, in-progress, and completed status workflow
- Low, medium, and high priorities with optional due dates
- Search plus status and priority filters
- Dashboard statistics, overdue indicators, pagination, and responsive UI
- Django Admin support
- PostgreSQL, Gunicorn, WhiteNoise, health check, and Render Blueprint support
- Automated tests for authentication, ownership security, CRUD, filters, and accounts

## Run locally

Python 3.11 or newer is recommended.

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

macOS or Linux:

```bash
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open <http://127.0.0.1:8000/>. Create an account from the home page; no default username or password is included.

## Test

```bash
python manage.py test
python manage.py check
```

## Admin account

To use Django Admin locally:

```bash
python manage.py createsuperuser
```

Then open <http://127.0.0.1:8000/admin/>.

## Deploy

The included `render.yaml`, `build.sh`, `Procfile`, and production environment settings are ready for Render. The Blueprint creates the web service and PostgreSQL database and generates the secret key automatically. Render's free PostgreSQL service is intended for demos and expires after 30 days; select a paid database plan for permanent hosted data.

[Deploy to Render](https://render.com/deploy?repo=https://github.com/AzizulHakim00/task-management-django)

For another provider, configure these environment variables:

```text
DEBUG=False
SECRET_KEY=<a long random secret>
ALLOWED_HOSTS=<your domain>
CSRF_TRUSTED_ORIGINS=https://<your domain>
DATABASE_URL=<your PostgreSQL URL>
```

Build command: `./build.sh`

Start command: `gunicorn task_management.wsgi:application`

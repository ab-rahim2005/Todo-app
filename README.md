# Django Todo App

## Setup Karne Ka Tarika

### 1. PostgreSQL Database Banayein
```sql
CREATE DATABASE todo_db;
CREATE USER todo_user WITH PASSWORD 'your_password_here';
GRANT ALL PRIVILEGES ON DATABASE todo_db TO todo_user;
```

### 2. settings.py mein password update karein
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'todo_db',
        'USER': 'todo_user',
        'PASSWORD': 'your_password_here',  # <-- yahan apna password daalein
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

### 3. Dependencies install karein
```bash
pip install -r requirements.txt
```

### 4. Migrations run karein
```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Superuser banayein
```bash
python manage.py createsuperuser
```

### 6. Server chalaayein
```bash
python manage.py runserver
```

## URLs
- `/` — Task list (login required)
- `/create/` — Nayi task banayein
- `/update/<id>/` — Task update karein
- `/delete/<id>/` — Task delete karein
- `/accounts/login/` — Login page
- `/admin/` — Django admin panel

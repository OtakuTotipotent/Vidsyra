# Vidsyra

Unlock the intelligence behind every video — explore, analyze, learn, create, and share.

Vidsyra is a Django application for turning YouTube videos into accessible, structured articles. The project is currently establishing its core models, URL handling, page rendering, and AI generation foundation.

## Technology

- Django
- PostgreSQL
- HTMl
- Tailwind CSS
- Javascript

## Local Setup

Run the following commands from the directory containing `manage.py`:

```powershell
# Create and activate the virtual environment
py -m venv .venv
.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Create local environment configuration
Copy-Item .env.example .env

# Validate the Django project
python manage.py check

# Create and apply database migrations
python manage.py makemigrations
python manage.py migrate

# Create an administrator account
python manage.py createsuperuser

# Start the development server
python manage.py runserver
```

## Project Structure

- `config`: Django project settings and root URL routing.
- `vidsyra`: Django app that containing URLS & Views.
- `templates`: Server-rendered Django page templates and reusable partials.
- `static`: Tailwind source and compiled CSS assets.

## Current Status

## Credits

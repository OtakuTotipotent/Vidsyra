# Vidsyra

Unlock the intelligence behind every video — explore, analyze, learn, create, and share.

Vidsyra is a Django application for turning YouTube videos into accessible, structured articles. The project is currently establishing its core models, URL handling, page rendering, and AI generation foundation.

## Technology

- Django and Django Templates
- SQLite for local development
- Tailwind CSS with the compiled stylesheet at `static/css/output.css`
- Python virtual environment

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
- `accounts`: Custom user model and account/authentication concerns.
- `videos`: YouTube video records, transcript records, and YouTube URL parsing.
- `articles`: Generated article storage, blog listing, and article detail pages.
- `generation`: AI generation jobs, prompt orchestration, and provider integrations.
- `templates`: Server-rendered Django page templates and reusable partials.
- `static`: Tailwind source and compiled CSS assets.

## Database

SQLite is the configured database for initial development. The custom `accounts.User` model is enabled through `AUTH_USER_MODEL`; keep this setting in place until migrations are created and applied.

## Frontend

The application uses Django Templates for server-rendered pages. `templates/partials/head.html` references `static/css/output.css`, so rebuild or update the Tailwind stylesheet when changing styles.

## Current Status

The YouTube URL parser validates supported URL formats. Video metadata retrieval, transcript retrieval, provider-backed AI generation, and end-to-end publishing are separate implementation steps. The foundation does not include fabricated videos or generated articles.

# Vidsyra

Unlock the intelligence behind every video — explore, analyze, learn, create, and share.

Vidsyra is a Django-based education platform being built around YouTube video inputs. Its planned workflow is to validate a video link, retrieve permitted video information and transcript content, generate structured learning articles, and help users discover related learning resources.

> **Development status:** Phase 01 (codebase stabilization), Phase 02 (UI refinement), and Phase 03 (MongoDB integration and database architecture) are implemented. Persistent models now cover videos, articles, article sections, video analysis, processing jobs, bookmarks, and video recommendations. API integrations, transcript processing, AI generation, and authentication workflows are upcoming.

## Technology

- Python and Django
- Django HTML Templates
- Tailwind CSS 4 and JavaScript
- Inter font and Font Awesome icons
- MongoDB Atlas with the official Django MongoDB Backend
- Google/YouTube APIs, and OpenRouter are planned integrations

## Local setup (Windows PowerShell)

Run the following commands from the project directory containing `manage.py`.

### 1. Create and activate a virtual environment

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
npm install
```

### 3. Configure the environment

```powershell
Copy-Item .env.example .env
```

Set a unique `SECRET_KEY` in `.env` before deploying. Do not commit `.env` or real API credentials.

### 4. Build the frontend assets

Compile Tailwind CSS once:

```powershell
npm run build
```

Or keep Tailwind compiling while you edit templates and CSS:

```powershell
npm run tailwind
```

### 5. Prepare the database and verify the application

Run these commands with the virtual environment activated:

```powershell
# Check Django configuration
python manage.py check

# Generate migrations for the Vidsyra models
python manage.py makemigrations vidsyra

# Apply migrations to MongoDB
python manage.py migrate

# Inspect migration status
python manage.py showmigrations

# Run the complete test suite
python manage.py test -v 2
```

Django will generate:

```text
vidsyra/
└── migrations/
    ├── __init__.py
    └── 0001_initial.py
```

### 6. Start the development server

```powershell
python manage.py runserver
```

Open <http://127.0.0.1:8000/> in your browser.

Set a unique `SECRET_KEY` in `.env` before deploying. Do not commit `.env` or real API credentials. The development settings have a local-only fallback secret so a fresh checkout can render pages before credentials are configured; production mode refuses to start without a real secret key.

Then, in a separate terminal:

```powershell
python manage.py check
python manage.py migrate
python manage.py test
python manage.py runserver
```

Open `http://127.0.0.1:8000/` in your browser.

## Project structure

```text
config/                 Django project settings and root URL routing
vidsyra/                The single Vidsyra feature app
  migrations/           Django migration package
  utils/                Small reusable validation/helpers
  admin.py
  apps.py
  models.py
  tests.py
templates/               Shared base, partials, auth and page templates
static/                  Tailwind input/output, project CSS, JavaScript and other assets
.env.example             Environment-variable template
manage.py
requirements.txt
package.json
```

The project intentionally uses only two Django apps: `config` and `vidsyra`. Feature areas will be organized into Python modules and directories inside `vidsyra`, rather than creating additional Django apps.

## Database architecture

Vidsyra uses MongoDB Atlas through the official Django MongoDB Backend.

The `vidsyra` application currently defines these models:

| Model | Purpose |
| --- | --- |
| Video | YouTube video metadata and ownership |
| Article | Generated educational articles |
| ArticleSection | Ordered article content |
| VideoAnalysis | Transcript and AI analysis data |
| ProcessingJob | Tracks processing and generation tasks |
| Bookmark | User-saved articles |
| VideoRecommendation | Related video recommendations |

Django's built-in authentication models are used for user accounts.

Major records are stored in separate MongoDB collections. Relationships use Django relational fields, while flexible metadata and AI results use JSON fields.

Run migrations after changing models:

```powershell
python manage.py makemigrations vidsyra
python manage.py migrate
```

## Important notes

- A valid URL shape does not prove that a video exists, is public, or can be processed. Those checks require the later YouTube integration.
- The homepage exposes `link_validated` as an explicit boolean on both GET and POST responses; a valid submitted link changes it to `True`.
- Login and signup pages are design placeholders; they do not create accounts or authenticate users yet.
- The article collection and article details currently display editorial prototype content, not database-backed generated articles.
- Video downloading must be designed for content the user owns or is authorized to download, subject to the source platform's terms and applicable law.

## License

See [LICENSE](LICENSE).

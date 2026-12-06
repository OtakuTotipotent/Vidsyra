# Vidsyra

Unlock the intelligence behind every video — explore, analyze, learn, create, and share.

Vidsyra is a Django-based education platform being built around YouTube video inputs. Its planned workflow is to validate a video link, retrieve permitted video information and transcript content, generate structured learning articles, and help users discover related learning resources.

> **Development status:** Phase 01 (codebase stabilization) is complete pending a final local regression-test rerun. Phase 02 (responsive UI and shared-component refinement) is now in progress. Video metadata retrieval, transcript processing, AI generation, persistent articles, authentication, and downloads are not yet implemented in this consolidated two-app codebase.

## Technology

- Python and Django
- Django HTML Templates
- Tailwind CSS 4 and JavaScript
- Inter font and Font Awesome icons
- SQLite for the current local development baseline
- MongoDB, Google/YouTube APIs, and OpenRouter are planned integrations

## Local setup (Windows PowerShell)

Run these commands from the directory containing `manage.py`.

```powershell
# Create and activate a virtual environment
py -m venv .venv
.venv\Scripts\Activate.ps1

# Install Python dependencies
python -m pip install --upgrade pip
pip install -r requirements.txt

# Create local environment configuration
Copy-Item .env.example .env

# Install frontend build dependencies
npm install

# Compile Tailwind CSS once
npm run build

# Optional: keep Tailwind compiling while you edit templates/CSS
npm run tailwind
```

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

## Current UI baseline (Phase 02)

- Responsive desktop/mobile navigation with an accessible native mobile menu.
- Consistent dark visual system, gradient accents, surface components, focus states, and reduced-motion support.
- Refined homepage video-input and preview workspace.
- Article library and article-details pages explicitly identify their static content as samples.
- Updated login, signup, About, and footer layouts.
- Custom SVG favicon and article typography/table-of-contents styling.

## Phase 01 baseline

The current baseline includes:

- Django settings driven by environment variables.
- Consistent routes and page views for home, articles, article details, about, login, and signup.
- Server-side validation of supported YouTube URL formats (no API request is made).
- A YouTube embed preview after URL validation.
- Corrected Tailwind CSS source/build paths and the Inter font configuration.
- Initial page-rendering and YouTube URL-validation tests.

## Important notes

- A valid URL shape does not prove that a video exists, is public, or can be processed. Those checks require the later YouTube integration.
- The homepage exposes `link_validated` as an explicit boolean on both GET and POST responses; a valid submitted link changes it to `True`.
- Login and signup pages are design placeholders; they do not create accounts or authenticate users yet.
- The article collection and article details currently display editorial prototype content, not database-backed generated articles.
- Video downloading must be designed for content the user owns or is authorized to download, subject to the source platform's terms and applicable law.

## License

See [LICENSE](LICENSE).

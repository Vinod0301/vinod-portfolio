# Vinod Portfolio — with Portfolio Studio Admin

This is your original React + Django portfolio, upgraded with a private content management dashboard. Existing profile information, education, project links, skills, public resume, responsive layout, and dark/light themes are preserved.

## Quick start (run on your computer)

Extract this ZIP, open the extracted `vinod-portfolio` folder in VS Code or a terminal, then run the commands below. You only need **Python 3.12+** for the ready-to-run included frontend build.

### Windows PowerShell

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_portfolio
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py runserver
```

### macOS / Linux

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_portfolio
python manage.py createsuperuser
python manage.py runserver
```

When creating the superuser, enter a username, your email, and a strong password. There is **no preset username or password**. The password will not be displayed while you type.

Open:

- **Public portfolio:** http://127.0.0.1:8000/
- **Admin dashboard:** http://127.0.0.1:8000/admin/

Log in with the superuser credentials you created. The admin dashboard is called **Portfolio Studio**.

## How to manage your website

| Dashboard area | What you can change |
|---|---|
| Profile & resume | Name, job title, intro, about paragraphs, career goals, desired roles, hero highlights, availability, public contact information and social links |
| Profile photo | Upload a new image or remove it to restore the initials avatar |
| Resume | Upload a replacement PDF, open the current PDF, or restore the supplied PDF |
| Projects | Add, edit, delete, reorder, publish/hide; edit title, description, features, tech stack, problem, solution, learning outcomes, case study, GitHub/live links, and upload a screenshot |
| Skills | Create/edit/delete/hide a category; add/remove/reorder the skills within it |
| Education | Add/edit/delete/hide entries, degree, institution, years, grade/detail and order |
| Website settings | Edit brand, greeting, meta description, section titles and descriptions, footer copy, and toggle About, Skills, Projects, Education, Career, and Contact |
| Access & security | Change your password; administrators can manage users and permissions |

Editing list fields uses normal Add, Remove, Move Up, and Move Down buttons: **no JSON or source-code editing is required**.

**Click Save** at the bottom of the edit screen. Refresh or reopen the public portfolio to see your changes. No frontend rebuild is needed for content changes. The order field uses lower numbers first; unpublished entries are removed from the public API and page. Delete is permanent; use Publish/Hide if you intend to restore an entry later.

Uploaded PDFs (up to 10 MB) and images (up to 5 MB, converted to resized JPEG) are stored in the database; these are public portfolio assets. Review the information and any personal details inside the PDF before uploading. Only admins can replace them. Do not upload confidential documents. The supplied resume is retained as a fallback.

The contact form retains its original behavior: it opens the visitor's email app with a draft. It does not send mail on the server or store messages in an inbox. The website's component layout and application behavior are managed in code; its main content is editable through the dashboard.

## Deploy the portfolio online

A static-only frontend cannot persist a shared admin's edits by itself. The public site needs to communicate with your Django app and a persistent database.

### Recommended: one Django web service

Deploy the entire extracted project to a Python-capable host. The included `dist/` is a working production build; you can also rebuild it on a host with Node.js 22.12+.

Set environment variables in your host's environment settings **before running production commands** (do not commit real secrets):

```dotenv
DJANGO_DEBUG=false
DJANGO_SECRET_KEY=<your long random secret>
DJANGO_ALLOWED_HOSTS=<your actual domain without https://>
DATABASE_URL=<persistent PostgreSQL database connection string>
CSRF_TRUSTED_ORIGINS=https://<your actual domain>
```

If your host terminates TLS at a trusted reverse proxy and sets the correct `X-Forwarded-Proto` header, also set `TRUST_PROXY_HTTPS=true`. Serve the service over HTTPS; configure the actual public domain and persistent database, and back up that database regularly. Do not commit a local SQLite database, credentials, or uploaded backup files.

Install dependencies and collect the admin static assets:
```bash
# From the project root (only rebuild when frontend code changes):
# npm ci
# npm run build
cd backend
pip install -r requirements.txt
python manage.py collectstatic --noinput
```

Run these once on the deployed environment / database (or as pre-deploy commands, except superuser creation):
```bash
python manage.py migrate
python manage.py seed_portfolio
python manage.py createsuperuser
```

Run the application from the `backend/` directory:
```bash
gunicorn config.wsgi:application --bind 0.0.0.0:$PORT
```

Use the host's actual assigned port; if it does not supply `PORT`, configure a supported port explicitly.

Visit `https://your-domain/` for the site and `https://your-domain/admin/` for the admin. Because both are served by Django, no CORS configuration or frontend API environment variable is needed.

### Alternative: separate React frontend and Django backend

If you already host React on a static site service, keep that frontend and deploy the Django backend on a Python-capable host with a persistent database. On the backend set:
```dotenv
CORS_ALLOWED_ORIGINS=https://your-frontend-domain
PORTFOLIO_PUBLIC_URL=https://your-frontend-domain
```
Use the backend's own HTTPS hostname in `DJANGO_ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS`.

On the frontend host set this **build-time** environment variable:
```dotenv
VITE_API_BASE_URL=https://your-backend-domain
```
Then build and deploy `dist/` with `npm ci` and `npm run build`. Admin is at the backend domain's `/admin/` URL; the dashboard's View website button goes to your frontend. In API-connected mode a backend failure displays a retry message rather than silently showing outdated content.

If you intentionally deploy only the static build, the original bundled data will still display, but the admin will not work unless the Django API is connected.

## Developing or upgrading later

- React source: `src/main.jsx`, `src/base.css`, `src/theme.css`
- Frontend API client: `src/api.js`
- Initial seed data / offline fallback: `src/data/portfolio.json`
- Django models, admin editors and API: `backend/portfolio_api/`
- Database migrations: `backend/portfolio_api/migrations/`
- Ready-to-run React build: `dist/`

For frontend development, install Node.js 22.12+ and run `npm ci`, then `npm run dev`. To use the Django API from Vite, start Django and create `.env.local` at the project root with `VITE_API_BASE_URL=http://127.0.0.1:8000`. Rebuild only when changing frontend code.

If upgrading an existing database, make a backup before migrating. Run `python manage.py migrate`, then `python manage.py seed_portfolio`. Normal seeding never overwrites an initialized portfolio or recreates deleted content. The new website settings and uploaded media fields are added by migration. Use `seed_portfolio --overwrite` only if you deliberately want to restore matching seeded profile/project/skill/education content (it does not remove other added entries or replace the current uploaded files). Website settings remain separate.

## Tests

From the root, with Node installed:

```bash
npm ci
npm test
npm run build
```

From the backend, with the virtual environment activated:
```bash
python manage.py check
python -m pytest -q
```

The tests cover initial data, public API, authenticated admin dashboard, profile/resume/photo uploads, creating projects and screenshots, skill/education management, website settings and visibility, invalid list and PDF validation, same-origin serving and preservation of admin edits. Production hosting and your database are not configured by this ZIP.

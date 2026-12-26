# Vinod Prajapati — Portfolio

My personal portfolio website, built with **React** and **Django**. It has a private admin dashboard (**Portfolio Studio**) to update content without touching the code.

**Live site:** https://vinod-prajapati.onrender.com/

## Features

- Responsive design with dark and light themes
- About, Skills, Projects, Education, Career and Contact sections
- Admin dashboard to manage profile, projects, skills and education
- Upload a new resume or profile photo from the admin panel
- Show, hide and reorder content

## Tech Stack

| Part | Technology |
|---|---|
| Frontend | React 19, Vite, CSS |
| Backend | Django 5.2, Django REST Framework |
| Database | SQLite (local), PostgreSQL (production) |
| Server | Gunicorn, WhiteNoise |

## Featured Projects

| Project | About | Stack | Links |
|---|---|---|---|
| **TiffinConnect** | Online Tiffin & Homemade Food Delivery Platform | Python, Django REST Framework, React.js, MySQL, JWT, Docker | [Code](https://github.com/Vinod0301/tiffin-food-delivery) · [Demo](https://tiffin-portfolio.onrender.com/) |
| **ExpenseFlow** | Personal Expense Tracker & Finance Dashboard | Python, Django REST Framework, React.js, PostgreSQL, JWT, Recharts | [Code](https://github.com/Vinod0301/pennywise-expense-tracker) · [Demo](https://pennywise-expense-tracker-sable.vercel.app/) |

## Run Locally

You need Python 3.12 or newer.

```bash
git clone https://github.com/YOUR-USERNAME/YOUR-REPO.git
cd YOUR-REPO/backend
python -m venv .venv

# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
python manage.py migrate
python manage.py seed_portfolio
python manage.py createsuperuser
python manage.py runserver
```

- Website: http://127.0.0.1:8000/
- Admin: http://127.0.0.1:8000/admin/

### Frontend development

Only needed if you change the React code (Node.js 22.12+).

```bash
npm ci
npm run dev      # development server
npm run build    # production build in dist/
```

To connect the dev server to Django, add `VITE_API_BASE_URL=http://127.0.0.1:8000` to `.env.local`. Commit the updated `dist/` folder after a build, because Django serves the site from it.

## Deployment (Render + Neon)

**Build command**
```bash
pip install -r backend/requirements.txt && cd backend && python manage.py collectstatic --noinput && python manage.py migrate && python manage.py seed_portfolio
```

**Start command**
```bash
cd backend && gunicorn config.wsgi:application --bind 0.0.0.0:$PORT
```

| Variable | Value |
|---|---|
| `DJANGO_DEBUG` | `false` |
| `DJANGO_SECRET_KEY` | a long random string |
| `DATABASE_URL` | PostgreSQL connection string |
| `DJANGO_ALLOWED_HOSTS` | `your-app.onrender.com` |
| `CSRF_TRUSTED_ORIGINS` | `https://your-app.onrender.com` |
| `TRUST_PROXY_HTTPS` | `true` |
| `PYTHON_VERSION` | `3.13.5` |

## Tests

```bash
npm test
cd backend && python -m pytest -q
```

## Project Structure

```
├── backend/     Django project, API and admin
├── src/         React source code
├── public/      Static files and resume
└── dist/        Production build
```

## Contact

- Email: vinodvin7725@gmail.com
- [GitHub](https://github.com/vinod0301)
- [LinkedIn](https://www.linkedin.com/in/vinod-prajapati846/)
- [LeetCode](https://leetcode.com/u/Vinod846/)

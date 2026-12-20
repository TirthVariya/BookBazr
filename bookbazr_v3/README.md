# BookBazr

A peer-to-peer textbook marketplace for students of **Government Engineering College, Bhavnagar**. Students list books they no longer need, browse what others are selling, and post "wanted" requests, all with no fees and no middlemen.

Built with **Python · Django · SQLite** by 3rd-year IT students.

## Features

- **Browse**: search by title, author or description. Filter by subject and condition, sort by newest or price, and page through results.
- **Sell**: list a book with a photo, price, condition and contact details. Edit it, mark it sold, relist it or delete it later.
- **Wanted board**: anyone can read it. Signed-in users can post requests, then mark them found or delete them.
- **Contact**: email contacts get a `mailto:` link and phone numbers get a `tel:` link. A blank contact falls back to your account email.
- **Accounts**: register and sign in with email. Passwords go through Django's validators.
- **UI**: responsive, keyboard-accessible, reduced-motion aware, with a hero slider, featured books and animated stats.
- **Admin**: manage books and requests at `/admin/`.

## Tech stack

| Layer | Choice |
|---|---|
| Backend | Django 5.2+ (works on 6.x) |
| Database | SQLite |
| Images | Pillow |
| Frontend | Django templates, plain CSS and JS, no build step |

## Quick start

Requires Python 3.10+ (3.12+ for Django 6).

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Create the database
python manage.py migrate

# 4. (Optional) create an admin user for /admin/
python manage.py createsuperuser

# 5. Run
python manage.py runserver
```

Open <http://127.0.0.1:8000/>. No configuration is needed for local development.

## Running tests

```bash
python manage.py test
```

The tests cover auth, listings, requests, filters, pagination, POST-only actions and redirect safety.

## Project structure

```
bookbazr_v2/
├── manage.py
├── requirements.txt
├── .env.example            # production settings template
├── bookbazr/               # project config (settings, root urls, wsgi/asgi)
├── marketplace/            # the app
│   ├── models.py           # Book, BookRequest
│   ├── forms.py            # validated sell/request forms
│   ├── views.py            # home, sell, edit, request, my listings, auth
│   ├── urls.py
│   ├── admin.py
│   ├── tests.py
│   └── migrations/
├── templates/              # base, index, sell, request, my_listings, login, about, 404, 500
├── static/                 # css/base.css, css/home.css, js/, images/
└── media/                  # user uploads (created at runtime)
```

## URL map

| URL | Page | Login needed |
|---|---|---|
| `/` | Browse, search, filter | No |
| `/about/` | About | No |
| `/request/` | Wanted board (view) | No (posting needs login) |
| `/sell/` | List a book | Yes |
| `/edit-book/<id>/` | Edit your listing | Yes (owner only) |
| `/my-listings/` | Manage your books and requests | Yes |
| `/login/` | Sign in or register | No |
| `/admin/` | Django admin | Staff |

Mark sold, relist, delete, mark found and logout are **POST-only** actions.

## Configuration

Local development needs no settings. For production, set these environment variables (see `.env.example`):

| Variable | Purpose | Default |
|---|---|---|
| `DJANGO_DEBUG` | `1` or `0` | `1` |
| `DJANGO_SECRET_KEY` | Required when `DEBUG=0` | dev-only key |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated hostnames | `localhost,127.0.0.1` |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | e.g. `https://example.com` | empty |
| `DJANGO_SSL_REDIRECT` | Set `0` if TLS is not terminated in front of the app | `1` |

Generate a secret key with:

```bash
python -c "from django.core.management.utils import get_random_secret_key as k; print(k())"
```

## Deploying

1. Set the environment variables above, with `DJANGO_DEBUG=0`.
2. Run `python manage.py migrate` and `python manage.py collectstatic`.
3. Serve with gunicorn or uwsgi behind nginx or similar.
4. Serve `/static/` (from `staticfiles/`) and `/media/` from the web server or a CDN. Django does not serve media when `DEBUG=0`. [WhiteNoise](https://whitenoise.readthedocs.io/) is an easy option for static files.

## Notes and limitations

- Uploaded images must be real images of 5 MB or less.
- There is no login rate limiting yet. Add `django-axes` or similar before a public launch.
- Buyers and sellers arrange payment and meeting themselves. The site only connects them.
- The "Popular on Campus" slider and the ticker on the home page are static sample content.

## Team

3rd Year Information Technology students, Government Engineering College Bhavnagar.

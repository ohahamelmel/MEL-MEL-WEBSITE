# HikeBook Cebu (Flask + MySQL)

A simple hiking booking website built with Flask, HTML/CSS, and MySQL.

## Features
- List curated hikes with difficulty, duration, price, and images
- Book a hike and view your bookings in your profile
- Minimal auth (login with any email, password `123`)

## Setup

1) Install dependencies (recommend venv):

```bash
python -m venv .venv
. .venv/Scripts/activate  # Windows PowerShell
pip install -r requirements.txt
```

2) Create MySQL database and seed data:

```bash
# Import using MySQL client or a GUI like phpMyAdmin
# Update credentials as needed
mysql -u root -p < database.sql
```

3) Configure environment variables (create a `.env` file in project root):

```bash
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=yourpassword
DB_NAME=hiking_app
FLASK_ENV=development
```

4) Run the app:

```bash
# Option A
python run.py

# Option B
# flask --app app run --debug
```

5) Open `http://127.0.0.1:5000` in your browser.

## Notes
- Images paths under `app/static/images/` are referenced in the DB. Add your images with matching filenames or adjust `image_url` in the database.
- For production, use a proper auth system and stronger session secrets.

# Movie Trendhub

Movie Trendhub is a Flask-based movie discovery platform that uses The Movie Database (TMDB) API for seamless browsing, watchlist management, and user-created ratings.

Built for both regular users and admins, Movie Trendhub includes guest login, user authentication, a modern dark UI, and a powerful admin console with user management and database controls.

---

## 🚀 Key Features

- Browse **movies**, **TV shows**, and **cartoons** with TMDB metadata
- Register, log in, or continue as a **guest user**
- Create an **admin account** using access code `5550012`
- Build a personal **watchlist** for favorites
- Save and display **user ratings** across titles
- Responsive **dark-themed UI** with clean layout
- Admin dashboard for **user, rating, and watchlist management**
- Export data and perform database cleanup from the admin panel

---

## 🧰 Technology Stack

- Python 3.10+
- Flask
- Flask-Login
- Flask-SQLAlchemy
- SQLite
- requests
- python-dotenv
- Jinja2 templates

---

## 📁 Repository Structure

```
Movie Trendhub/
├── app.py
├── config.py
├── extensions.py
├── create_admin.py
├── requirements.txt
├── README.md
├── LICENSE
├── CONTRIBUTING.md
├── .github/
│   └── workflows/
│       └── python-app.yml
├── controllers/
│   ├── __init__.py
│   ├── auth.py
│   └── main.py
├── models/
│   ├── base.py
│   ├── registry.py
│   ├── user.py
│   ├── watchlist.py
│   └── rating.py
├── repository/
│   ├── user_repository.py
│   ├── watchlist_repository.py
│   └── rating_repository.py
├── db/
│   └── singleton.py
├── instance/
│   └── database.db  # generated on first run
├── static/
│   └── style.css
└── templates/
    ├── base.html
    ├── index.html
    ├── movies.html
    ├── details.html
    ├── login.html
    ├── register.html
    ├── profile.html
    ├── watchlist.html
    ├── ratings.html
    ├── admin.html
    ├── 404.html
    └── 500.html
```

---

## ⚡ Quick Start

### 1. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 2. Run the app

```bash
python app.py
```

Open your browser at `http://127.0.0.1:5000`.

### 3. Create an admin account

Option 1:

```bash
python create_admin.py
```

Option 2:

Register a new user and enter the admin access code `5550012` on the registration form.

---

## 🔎 App Overview

### `app.py`
- Creates the Flask application
- Loads configuration from `config.py`
- Initializes database and login manager
- Registers blueprints from `controllers/auth.py` and `controllers/main.py`

### `config.py`
- Loads environment variables using `dotenv`
- Defines Flask configuration values
- Requires `TMDB_API_KEY` for API requests

### `extensions.py`
- Configures `Flask-Login`
- Provides the user loader callback

### `models/`
- Defines SQLAlchemy models for `User`, `Watchlist`, and `Rating`
- Shares a singleton DB instance for the app

### `controllers/`
- `auth.py` handles registration, login, logout, and guest access
- `main.py` handles browsing, watchlist, ratings, profile, and admin routes

---

## 🛠️ Admin Features

Admin users can:

- View all registered users
- Create new users from the admin console
- Delete users
- Manage or reset user privileges
- Clear all ratings and watchlist data
- Export user or database data

Admin access is granted with the registration code `5550012` or with the `create_admin.py` script.

---

## 🎬 How Ratings Work

- User ratings are stored locally in SQLite
- Ratings are tied to authenticated users
- The UI displays user-submitted ratings rather than raw TMDB vote averages
- TMDB ratings are hidden from the main interface to emphasize local community feedback

---


## 📌 Notes

- The app uses SQLite by default via `DATABASE_URL`
- `TMDB_API_KEY` is required and must be valid
- The app auto-creates database tables on startup if they do not exist

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Commit and push your changes
4. Open a pull request

See `CONTRIBUTING.md` for more details.

---

## 📜 License

This project is licensed under the MIT License. See `LICENSE`.

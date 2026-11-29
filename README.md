# Connectly — Social Media Web Application

A modern, full-featured social media web application built with Python and Django as a university mini project.

---

## Project Objective

Connectly is a campus-oriented social networking platform that allows users to register, create profiles, publish posts with optional images, like and unlike content, browse a social feed, and discover posts through an explore page — all within a clean, responsive interface inspired by modern social media design.

---

## Features

- **User Authentication** — Secure registration, login and logout using Django's built-in auth system with password hashing, unique username enforcement, email validation, password confirmation and proper error messages.
- **User Profiles** — Personal profile pages with custom avatar, bio, post count, total likes received and a personal post gallery. Users can edit their own profile but cannot modify others.
- **Automatic Profile Creation** — Django signals automatically create a Profile whenever a new User registers.
- **Post Publishing** — Create posts with multi-line captions and optional image uploads. Client-side image preview before publishing.
- **Social Feed** — Chronological feed displaying posts from all users with profile pictures, usernames, timestamps, captions, images, like buttons and like counts.
- **Like / Unlike System** — Toggle likes on posts via AJAX with CSRF protection. Duplicate likes are prevented. Like counts update instantly.
- **Explore Page** — Responsive masonry-style discovery grid showcasing recent posts across the platform.
- **Responsive Design** — Mobile-friendly navigation, rounded card surfaces, subtle borders and accessible typography.
- **Django Admin** — Full admin panel for managing profiles and posts with search, ordering and date filters.

---

## Technologies Used

| Component | Technology |
|-----------|-----------|
| Backend | Python 3, Django 6.1 |
| Database | SQLite |
| Image Processing | Pillow |
| Frontend | HTML5, CSS3, JavaScript (ES6+) |
| Version Control | Git, GitHub |

---

## Application Pages

| URL | Page | Description |
|-----|------|-------------|
| `/` | Home | Landing page with hero section and feature highlights |
| `/feed/` | Feed | Social media feed with posts from all users (login required) |
| `/explore/` | Explore | Discovery grid of recent public posts |
| `/profile/<username>/` | Profile | User profile with stats and post gallery |
| `/profile/edit/` | Edit Profile | Update bio and profile picture (owner only) |
| `/create/` | Create Post | Publish a new post with optional image |
| `/like/<post_id>/` | Like/Unlike | Toggle like on a post (POST request) |
| `/signup/` | Sign Up | New user registration |
| `/login/` | Login | User authentication |
| `/logout/` | Logout | Log out and redirect to home |
| `/admin/` | Admin | Django administration dashboard |

---

## Database Models

### Profile
| Field | Type | Description |
|-------|------|-------------|
| user | OneToOneField → User | Links to Django's built-in User model |
| bio | TextField | Optional user biography |
| profile_image | ImageField | Optional avatar, uploaded to `profiles/` |
| created_at | DateTimeField | Auto-set on creation |

### Post
| Field | Type | Description |
|-------|------|-------------|
| user | ForeignKey → User | Author of the post |
| caption | TextField | Post text content |
| image | ImageField | Optional image, uploaded to `posts/` |
| created_at | DateTimeField | Auto-set on creation |
| likes | ManyToManyField → User | Users who liked the post |

---

## Project Structure

```
connectly/
├── manage.py
├── requirements.txt
├── README.md
├── .gitignore
├── connectly/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── social/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── signals.py
│   ├── tests.py
│   ├── urls.py
│   ├── views.py
│   ├── migrations/
│   │   ├── 0001_initial.py
│   │   └── 0002_alter_profile_options_profile_created_at.py
│   ├── templates/social/
│   │   ├── base.html
│   │   ├── home.html
│   │   ├── feed.html
│   │   ├── explore.html
│   │   ├── profile.html
│   │   ├── edit_profile.html
│   │   ├── create_post.html
│   │   ├── login.html
│   │   └── signup.html
│   └── static/social/
│       ├── css/style.css
│       ├── js/main.js
│       └── images/
├── media/
│   ├── posts/
│   └── profiles/
└── screenshots/
```

---

## Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/aaryansngh/webdev-project.git
cd webdev-project
```

### 2. Create and Activate Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run Database Migrations

```bash
python manage.py migrate
```

### 5. Create a Superuser (Optional)

```bash
python manage.py createsuperuser
```

### 6. Start the Development Server

```bash
python manage.py runserver
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in your browser.

---

## Screenshots

> Screenshots of the running application can be added to the `screenshots/` directory.

| Page | Screenshot |
|------|-----------|
| Home | ![Home](screenshots/home.png) |
| Feed | ![Feed](screenshots/feed.png) |
| Explore | ![Explore](screenshots/explore.png) |
| Profile | ![Profile](screenshots/profile.png) |
| Login | ![Login](screenshots/login.png) |
| Sign Up | ![Sign Up](screenshots/signup.png) |

---

## Future Improvements

- Follow / unfollow system
- Comment on posts
- Direct messaging
- Post search and hashtags
- Notifications
- Password reset via email
- Deployment to production server

---

## License

This project was developed as a university mini project for academic purposes.

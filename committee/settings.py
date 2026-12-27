from pathlib import Path
import os
from django.core.management.utils import get_random_secret_key

ROOT = Path(__file__).resolve().parent
SITE = ROOT.parent / "site"
DATA = Path(os.environ.get("CLUB_DATA", ROOT.parent / "work/committee"))
DATA.mkdir(parents=True, exist_ok=True)
key = DATA / "secret"
if not key.exists():
    with key.open("x") as f:
        f.write(get_random_secret_key())
SECRET_KEY = key.read_text()
DEBUG = False
ALLOWED_HOSTS = ["localhost", "127.0.0.1"]
ROOT_URLCONF = "desk.urls"
INSTALLED_APPS = [
    "django.contrib.auth", "django.contrib.contenttypes", "django.contrib.sessions",
    "django.contrib.messages", "desk",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
TEMPLATES = [{"BACKEND": "django.template.backends.django.DjangoTemplates",
              "DIRS": [ROOT / "templates"], "OPTIONS": {"context_processors": [
                  "django.template.context_processors.request",
                  "django.contrib.auth.context_processors.auth",
                  "django.contrib.messages.context_processors.messages"]}}]
DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": DATA / "club.sqlite3",
                         "OPTIONS": {"transaction_mode": "IMMEDIATE", "timeout": 10}}}
DATA_UPLOAD_MAX_NUMBER_FIELDS = 2500
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
TIME_ZONE = "Australia/Brisbane"
LOGIN_URL = "/committee/login/"
LOGIN_REDIRECT_URL = "/committee/"
LOGOUT_REDIRECT_URL = LOGIN_URL
SESSION_EXPIRE_AT_BROWSER_CLOSE = True
SESSION_COOKIE_AGE = 28800
SESSION_COOKIE_NAME = "gcctc_session"
CSRF_COOKIE_NAME = "gcctc_csrf"
AUTH_PASSWORD_VALIDATORS = [{"NAME": "django.contrib.auth.password_validation." + name}
                            for name in ["MinimumLengthValidator", "CommonPasswordValidator",
                                         "NumericPasswordValidator", "UserAttributeSimilarityValidator"]]
MIDDLEWARE.insert(1, "desk.views.separate_hosts")
START_KEY = get_random_secret_key()

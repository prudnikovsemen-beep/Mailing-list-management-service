# config/settings.py
import os
from pathlib import Path
from dotenv import load_dotenv  # для загрузки паролей из файла .env (pip install python-dotenv)

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / '.env')

# Секретный ключ лучше брать из .env, но для разработки оставлен запасной вариант
SECRET_KEY = os.getenv('SECRET_KEY', 'django-insecure-vbo=9e-#54cj1!-y8ru52-2k(nrk+)@hl*(&#30c(msaxj94ux')

DEBUG = True

ALLOWED_HOSTS = []

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    # Ваши приложения:
    'mailing',
    # 'users',  # раскомментируете, когда добавите приложение для пользователей
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# Internationalization (у вас уже настроено верно)
LANGUAGE_CODE = 'ru-ru'
TIME_ZONE = 'Europe/Moscow'
USE_I18N = True
USE_TZ = True

# Static files
STATIC_URL = 'static/'
STATICFILES_DIRS = [
    BASE_DIR / 'static',
]

# Почта для Django 6.1+ (сейчас вывод в консоль, позже можно переключить на SMTP)
MAILERS = {
    'default': {
        'BACKEND': 'django.core.mail.backends.console.EmailBackend',
        # Когда подключите реальную почту (например, Яндекс или Mail.ru), замените на:
        # 'BACKEND': 'django.core.mail.backends.smtp.EmailBackend',
        # 'OPTIONS': {
        #     'host': 'smtp.yandex.ru',
        #     'port': 465,
        #     'use_ssl': True,
        #     'username': os.getenv('EMAIL_HOST_USER'),
        #     'password': os.getenv('EMAIL_HOST_PASSWORD'),
        # },
    },
}

DEFAULT_FROM_EMAIL = os.getenv('EMAIL_HOST_USER', 'webmaster@localhost')

# Настройки авторизации (понадобятся при добавлении входа/регистрации)
# AUTH_USER_MODEL = 'users.User'
# LOGIN_URL = 'users:login'
# LOGIN_REDIRECT_URL = 'mailing:home'
# LOGOUT_REDIRECT_URL = 'mailing:home'

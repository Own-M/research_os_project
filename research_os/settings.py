import os

from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")



# মিডিয়া ফাইল স্টোরেজ (লোকাল)
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent


# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/6.0/howto/deployment/checklist/

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = 'django-insecure-ldiss$(0)zg@!t4+d%#z^z92t%&9ex1&s)-_v(xl1)iu(er#=@'

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

ALLOWED_HOSTS = []


# Application definition

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # Third-party apps
    'rest_framework',
    
    # Custom Research OS Apps
    'users',
    'academics',
    'workflow',
    'core',
    'papers',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',

    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    
    'research_os.middleware.RoleBasedAccessMiddleware',
]

ROOT_URLCONF = 'research_os.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [os.path.join(BASE_DIR, 'templates')],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]
WSGI_APPLICATION = 'research_os.wsgi.application'


# Database
# https://docs.djangoproject.com/en/6.0/ref/settings/#databases

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}


# Password validation
# https://docs.djangoproject.com/en/6.0/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# Internationalization
# https://docs.djangoproject.com/en/6.0/topics/i18n/

LANGUAGE_CODE = 'en-us'

TIME_ZONE = 'UTC'

USE_I18N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/6.0/howto/static-files/

STATIC_URL = 'static/'


CELERY_BROKER_URL = 'redis://127.0.0.1:6379/0'
CELERY_RESULT_BACKEND = 'redis://127.0.0.1:6379/0'
AUTH_USER_MODEL = 'users.User'
'research_os.middleware.RoleBasedAccessMiddleware',


# ==========================================
# AUTHENTICATION CONFIGURATION
# ==========================================

# ১. লগইন পেজের মেইন ইউআরএল
# কোনো পেজ অ্যাক্সেস করার জন্য লগইন প্রয়োজন হলে ডিজ্যাঙ্গো ইউজারকে এখানে পাঠাবে।
LOGIN_URL = '/accounts/login/'

# ২. লগইন করার পর ইউজারকে এই পাথে পাঠানো হবে (Dispatcher Logic)
# এটি workflow.urls এর 'auth_dispatch' ভিউতে হিট করবে যা রোল চেক করে সঠিক ড্যাশবোর্ডে পাঠাবে।
LOGIN_REDIRECT_URL = '/auth-check/'

# ৩. লগআউট করার পর ইউজারকে পুনরায় লগইন পেজে পাঠানো হবে
LOGOUT_REDIRECT_URL = '/accounts/login/'

# ৪. কাস্টম ইউজার মডেল ডিফাইন করা
# প্রজেক্টের শুরুতে এটি করা বাধ্যতামূলক যাতে আমাদের Custom User মডেলটি কাজ করে।
AUTH_USER_MODEL = 'users.User'

# ৫. সেশন এবং কুকি সিকিউরিটি (Optional for Local Development)
SESSION_COOKIE_AGE = 1209600  # ২ সপ্তাহ (ডিফল্ট)
# research_os/settings.py এ যোগ করুন
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


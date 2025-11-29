from dotenv import load_dotenv
import os

# Load variables from .env file if it exists
load_dotenv()

# WhatsApp Business API
ACCESS_TOKEN = os.getenv('WHATSAPP_ACCESS_TOKEN')
PHONE_NUMBER_ID = os.getenv('WHATSAPP_PHONE_NUMBER_ID')
VERIFY_TOKEN = os.getenv('WHATSAPP_VERIFY_TOKEN')

# Facebook Pixel for event tracking
FB_PIXEL_ID = os.getenv('FB_PIXEL_ID')
FB_PIXEL_TOKEN = os.getenv('FB_PIXEL_TOKEN')

# Stripe for payment
STRIPE_SECRET_KEY = os.getenv('STRIPE_SECRET_KEY')
STRIPE_PUBLISHABLE_KEY = os.getenv('STRIPE_PUBLISHABLE_KEY')
STRIPE_WEBHOOK_SECRET = os.getenv('STRIPE_WEBHOOK_SECRET')

# Flask
SECRET_KEY = os.getenv('SECRET_KEY')

# Course prices
COURSE_PRICE_BACK = int(os.getenv('COURSE_PRICE_BACK'))  # MXN
COURSE_PRICE_NECK = int(os.getenv('COURSE_PRICE_NECK'))  # MXN

# Database
DB_NAME = os.getenv('DB_NAME')

# Admin panel
ADMIN_USERNAME = os.getenv('ADMIN_USERNAME')
ADMIN_PASSWORD = os.getenv('ADMIN_PASSWORD')  # In production, you must change!

# Daily lesson sending time (Kyiv time)
DAILY_LESSON_HOUR = int(os.getenv('DAILY_LESSON_HOUR'))
DAILY_LESSON_MINUTE = int(os.getenv('DAILY_LESSON_MINUTE'))

# Logging
LOG_LEVEL = os.getenv('LOG_LEVEL')
LOG_FILE = os.getenv('LOG_FILE')

# Sentry for error monitoring (optional)
SENTRY_DSN = os.getenv('SENTRY_DSN')

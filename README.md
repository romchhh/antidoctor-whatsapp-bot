# 🤖 AntiDoctor WhatsApp Bot

A comprehensive WhatsApp Business API bot for managing health courses (Back and Neck programs) with payment integration, admin panel, and automated lesson delivery.

## ✨ Features

- **WhatsApp Business Integration**: Automated messaging via WhatsApp Business API
- **Course Management**: Two courses (Back - 21 days, Neck - 14 days) with daily lesson delivery
- **Payment Integration**: Stripe payment processing for course purchases
- **Admin Panel**: Beautiful and minimalist admin interface for:
  - User management
  - Payment tracking
  - Course content editing
  - Access management
  - Statistics and analytics
  - Bot message editing
  - Logs and audit trail
  - Data export (CSV/Excel)
- **Automated Scheduling**: Daily lesson delivery at configured time (default 20:00)
- **Long & Short Funnels**: Two funnel types with different user journeys
- **Facebook Pixel Integration**: Event tracking for analytics
- **UTM Parameter Tracking**: Store marketing source data
- **Health Check**: System health monitoring endpoint

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- WhatsApp Business API access
- Stripe account (for payments)
- Facebook Pixel ID (optional)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/romchhh/antidoctor-whatsapp-bot.git
   cd antidoctor-whatsapp-bot
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   
   Create a `.env` file in the root directory:
   ```env
   # WhatsApp API
   WHATSAPP_ACCESS_TOKEN=your_access_token
   WHATSAPP_PHONE_NUMBER_ID=your_phone_number_id
   WHATSAPP_VERIFY_TOKEN=your_verify_token

   # Flask
   FLASK_SECRET_KEY=your_secret_key_change_in_production
   FLASK_PORT=3000

   # Database
   DB_NAME=database/database.db

   # Admin Panel
   ADMIN_USERNAME=admin
   ADMIN_PASSWORD=your_secure_password

   # Stripe
   STRIPE_SECRET_KEY=sk_test_...
   STRIPE_PUBLISHABLE_KEY=pk_test_...
   STRIPE_WEBHOOK_SECRET=whsec_...

   # Course Prices (in MXN)
   COURSE_PRICE_BACK=399
   COURSE_PRICE_NECK=399

   # Scheduler (24-hour format)
   DAILY_LESSON_HOUR=20
   DAILY_LESSON_MINUTE=0

   # Facebook Pixel (optional)
   FB_PIXEL_ID=your_pixel_id
   FB_PIXEL_TOKEN=your_pixel_token

   # Logging
   LOG_LEVEL=INFO
   LOG_FILE=logs/bot.log
   ```

5. **Initialize database**
   
   The database will be automatically created on first run. The application will:
   - Create all necessary tables
   - Seed default lessons (Back: 21 days, Neck: 14 days)
   - Create default bot messages
   - Set up indexes

6. **Run the application**
   ```bash
   python app.py
   ```

   Or use the provided script:
   ```bash
   chmod +x start_bot.sh
   ./start_bot.sh
   ```

## 📁 Project Structure

```
.
├── app.py                  # Main Flask application
├── routes.py               # Flask routes and API endpoints
├── bot_handlers.py         # Bot conversation logic
├── config.py               # Configuration management
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables (not in git)
├── .gitignore             # Git ignore rules
├── README.md              # This file
│
├── admin/
│   ├── templates.py       # Admin panel HTML templates
│   └── admin.py          # Admin routes (legacy)
│
├── utils/
│   ├── database.py        # Database operations
│   ├── whatsapp.py        # WhatsApp API wrapper
│   ├── scheduler.py       # Daily lesson scheduler
│   ├── stripe_integration.py  # Stripe payment handling
│   ├── logger.py          # Logging configuration
│   ├── health.py          # Health check utilities
│   └── models.py          # Data models
│
├── database/
│   └── database.db        # SQLite database (created automatically)
│
└── logs/
    └── bot.log            # Application logs
```

## 🔧 Configuration

### WhatsApp Webhook Setup

1. Set your webhook URL in WhatsApp Business API settings:
   ```
   https://yourdomain.com/webhook
   ```

2. Use the verify token from your `.env` file

3. Subscribe to `messages` events

### Stripe Webhook Setup

1. Create a webhook endpoint in Stripe Dashboard:
   ```
   https://yourdomain.com/stripe-webhook
   ```

2. Select events: `checkout.session.completed`, `payment_intent.succeeded`

3. Copy the webhook signing secret to `.env` as `STRIPE_WEBHOOK_SECRET`

### Admin Panel Access

- URL: `http://localhost:3000/admin/login`
- Default credentials: Set in `.env` file

## 📚 API Endpoints

### Public Endpoints

- `GET /` - Home page
- `GET /health` - Health check
- `POST /webhook` - WhatsApp webhook
- `POST /stripe-webhook` - Stripe webhook
- `POST /api/create-payment-link` - Create payment link

### Admin Endpoints (require authentication)

- `GET /admin` - Admin panel
- `GET /admin/api/users` - Get all users
- `PUT /admin/api/users/<phone>` - Update user
- `GET /admin/api/payments` - Get all payments
- `GET /admin/api/lessons?course=back|neck` - Get lessons
- `PUT /admin/api/lessons/<id>` - Update lesson
- `POST /admin/api/grant-access` - Grant course access
- `GET /admin/api/users-with-access` - Get users with access
- `POST /admin/api/revoke-access` - Revoke access
- `GET /admin/api/bot-messages` - Get bot messages
- `PUT /admin/api/bot-messages/<key>` - Update bot message
- `GET /admin/api/logs` - Get system logs
- `GET /admin/api/audit-log` - Get audit log
- `GET /admin/api/export/users?format=csv|excel` - Export users
- `GET /admin/api/export/payments?format=csv|excel` - Export payments

## 🎯 Bot Flow

### Long Funnel

1. User receives START token
2. Bot asks for name
3. Bot asks for email
4. Bot asks to choose problem area (Back/Neck)
5. Bot sends free lesson (Day 0)
6. After 10 seconds, payment offer
7. User pays → receives Day 1 lesson
8. Daily lessons sent at scheduled time
9. Upsell after Day 4/5 if user has only one course

### Short Funnel

1. User receives START token
2. Bot asks for name
3. Bot asks for email
4. Immediate access to course (Day 1)
5. Daily lessons sent at scheduled time

## 📊 Admin Panel Features

- **Users**: View and manage all users, update tags, access, progress
- **Payments**: Track all payments and their status
- **Course: Back**: Edit 21 lessons (title, video URL, content)
- **Course: Neck**: Edit 14 lessons (title, video URL, content)
- **Grant Access**: Manually grant course access to users
- **Statistics**: View conversion rates, user activity
- **Messages**: Edit bot messages in Ukrainian and Spanish
- **Logs**: View system logs
- **Audit Log**: Track all admin actions
- **Export**: Export users and payments to CSV/Excel

## 🔒 Security

- Admin authentication with session management
- Rate limiting on webhook endpoint
- Environment variables for sensitive data
- SQL injection protection (parameterized queries)
- CORS protection
- Health check endpoint for monitoring

## 🚢 Deployment

### Using Gunicorn

```bash
gunicorn -w 4 -b 0.0.0.0:3000 app:app
```

### Using Docker (example)

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:3000", "app:app"]
```

### Production Checklist

- [ ] Change `FLASK_SECRET_KEY` to strong random value
- [ ] Set `LOG_LEVEL=WARNING` or `ERROR` in production
- [ ] Use environment variables for all secrets
- [ ] Enable HTTPS/SSL
- [ ] Configure proper webhook URLs
- [ ] Set up database backups
- [ ] Configure monitoring and alerts
- [ ] Use production-grade WSGI server (Gunicorn/uWSGI)

## 🧪 Testing

```bash
# Run health check
curl http://localhost:3000/health

# Test webhook verification
curl "http://localhost:3000/webhook?hub.mode=subscribe&hub.verify_token=YOUR_TOKEN&hub.challenge=test"
```

## 📝 License

This project is private and proprietary.

## 👥 Author

Created for AntiDoctor health courses.

## 🤝 Contributing

This is a private project. For issues or questions, please contact the repository owner.

---

**Note**: Make sure to keep your `.env` file secure and never commit it to version control!

from flask import Flask
from utils.database import init_db
from routes import register_routes
import os
from utils.scheduler import start_scheduler
from config import SECRET_KEY
from utils.logger import setup_logging

# Setup logging
setup_logging()

app = Flask(__name__)
app.secret_key = SECRET_KEY

init_db()

register_routes(app)

scheduler = None

if __name__ == '__main__':
    from utils.logger import get_logger
    logger = get_logger(__name__)
    
    logger.info("🚀 WhatsApp Bot started")
    logger.info("📊 Admin: http://localhost:3000/admin/login")
    logger.info("🌐 Home: http://localhost:3000")
    logger.info("❤️ Health check: http://localhost:3000/health")
    
    scheduler = start_scheduler()
    # Disable reloader to avoid double scheduler execution
    app.run(host='0.0.0.0', port=3000, debug=True, use_reloader=False)


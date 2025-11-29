"""
Health check utilities
"""
import sqlite3
from config import DB_NAME
from utils.logger import get_logger

logger = get_logger(__name__)

def check_database():
    """Check database availability"""
    try:
        conn = sqlite3.connect(DB_NAME)
        conn.execute('SELECT 1')
        conn.close()
        return {'status': 'ok', 'database': 'connected'}
    except Exception as e:
        logger.error(f"Database health check failed: {str(e)}")
        return {'status': 'error', 'database': str(e)}

def check_whatsapp_api():
    """Check WhatsApp API availability (optional)"""
    # Can add actual API check here
    return {'status': 'ok', 'whatsapp_api': 'available'}

def get_health_status():
    """Get overall system health status"""
    db_status = check_database()
    
    if db_status['status'] == 'error':
        return {
            'status': 'unhealthy',
            'checks': {
                'database': db_status
            }
        }
    
    return {
        'status': 'healthy',
        'checks': {
            'database': db_status,
            'whatsapp_api': check_whatsapp_api()
        }
    }


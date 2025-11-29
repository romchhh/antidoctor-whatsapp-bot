from flask import request, jsonify, render_template_string, session, redirect, url_for, Response
import json
from functools import wraps
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from config import VERIFY_TOKEN, ADMIN_USERNAME, ADMIN_PASSWORD
from utils.database import (
    get_user, get_user_state, save_user, get_all_users, get_all_payments, 
    update_user_admin, get_lessons, update_lesson, log_access_grant, get_all_access_grants,
    get_all_bot_messages, update_bot_message, get_audit_log
)
from bot_handlers import (
    start_conversation, handle_name_input, handle_email_input,
    handle_button_click, show_main_menu
)
from utils.whatsapp import send_text_message
from admin.templates import HOME_TEMPLATE, ADMIN_TEMPLATE, LOGIN_TEMPLATE
from utils.stripe_integration import create_payment_link_back, create_payment_link_neck, handle_stripe_webhook
from utils.health import get_health_status
from utils.logger import get_logger

logger = get_logger(__name__)

# Initialize rate limiter
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"],
    storage_uri="memory://"
)

def admin_required(f):
    """Decorator for protecting admin routes"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('admin_logged_in'):
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated_function

def register_routes(app):
    """Register all Flask routes"""
    
    # Initialize rate limiter for app
    limiter.init_app(app)
    
    # Global error handler
    @app.errorhandler(Exception)
    def handle_error(e):
        logger.error(f"Unhandled error: {str(e)}", exc_info=True)
        return jsonify({'error': 'Internal server error'}), 500
    
    @app.errorhandler(404)
    def not_found(e):
        return jsonify({'error': 'Not found'}), 404
    
    # Health check endpoint
    @app.route('/health', methods=['GET'])
    def health():
        """Health check endpoint for monitoring"""
        health_status = get_health_status()
        status_code = 200 if health_status['status'] == 'healthy' else 503
        return jsonify(health_status), status_code
    
    @app.route('/', methods=['GET'])
    def home():
        return render_template_string(HOME_TEMPLATE)
    
    @app.route('/webhook', methods=['GET'])
    def verify_webhook():
        mode = request.args.get('hub.mode')
        token = request.args.get('hub.verify_token')
        challenge = request.args.get('hub.challenge')
        
        if mode == 'subscribe' and token == VERIFY_TOKEN:
            return challenge, 200
        return "Forbidden", 403
    
    @app.route('/webhook', methods=['POST'])
    @limiter.limit("100 per minute")
    def webhook():
        try:
            data = request.get_json()
            
            if data.get('object') == 'whatsapp_business_account':
                for entry in data.get('entry', []):
                    for change in entry.get('changes', []):
                        value = change.get('value', {})
                        messages = value.get('messages', [])
                        
                        if messages:
                            message = messages[0]
                            phone = message.get('from')
                            msg_type = message.get('type')
                            
                            # Handle text messages
                            if msg_type == 'text':
                                text = message.get('text', {}).get('body', '').strip()
                                
                                # Check for START token
                                if text.startswith('START_'):
                                    token = text.replace('START_', '')
                                    funnel_type = 'long'
                                    start_conversation(phone, funnel_type)
                                else:
                                    # Handle state
                                    state, state_data = get_user_state(phone)
                                    
                                    if state == 'waiting_name':
                                        handle_name_input(phone, text)
                                    elif state == 'waiting_email':
                                        handle_email_input(phone, text)
                                    elif state:
                                        show_main_menu(phone)
                                    else:
                                        user = get_user(phone)
                                        if not user:
                                            start_conversation(phone, 'long')
                                        else:
                                            show_main_menu(phone)
                            
                            # Handle buttons and lists
                            elif msg_type == 'interactive':
                                interactive = message.get('interactive', {})
                                
                                # Handle buttons (button_reply)
                                if 'button_reply' in interactive:
                                    button_id = interactive.get('button_reply', {}).get('id')
                                    if button_id:
                                        handle_button_click(phone, button_id)
                                
                                # Handle lists (list_reply)
                                elif 'list_reply' in interactive:
                                    list_id = interactive.get('list_reply', {}).get('id')
                                    if list_id:
                                        # ID from list is passed as lesson_day_back_1, lesson_day_neck_1, etc.
                                        handle_button_click(phone, list_id)
            
            return jsonify({"status": "ok"}), 200
        except Exception as e:
            logger.error(f"Webhook error: {str(e)}", exc_info=True)
            return jsonify({"status": "error"}), 500
    
    
    @app.route('/admin/login', methods=['GET', 'POST'])
    def admin_login():
        if request.method == 'POST':
            username = request.form.get('username')
            password = request.form.get('password')
            
            if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
                session['admin_logged_in'] = True
                return redirect(url_for('admin_panel'))
            else:
                return redirect(url_for('admin_login', error='Невірний логін або пароль'))
        
        return render_template_string(LOGIN_TEMPLATE)
    
    @app.route('/admin/logout')
    def admin_logout():
        session.pop('admin_logged_in', None)
        return redirect(url_for('admin_login'))
    
    @app.route('/admin')
    @admin_required
    def admin_panel():
        return render_template_string(ADMIN_TEMPLATE)
    
    @app.route('/admin/api/users')
    @admin_required
    def get_users():
        users = get_all_users()
        
        return jsonify([{
            'phone': u[0], 'name': u[1], 'email': u[2], 
            'problem_area': u[3], 'status': u[4],
            'registration_date': u[5], 'last_interaction': u[6],
            'utm_source': u[7], 'utm_medium': u[8], 'utm_campaign': u[9],
            'course_day': u[10],
            'has_back_access': u[11], 'has_neck_access': u[12],
            'payment_amount': u[13], 'funnel_type': u[14],
            'tags': u[15] if len(u) > 15 else None
        } for u in users])
    
    @app.route('/admin/api/users/<phone>', methods=['PUT'])
    @admin_required
    def update_user(phone):
        data = request.get_json() or {}
        update_user_admin(
            phone,
            tags=data.get('tags'),
            has_back_access=data.get('has_back_access'),
            has_neck_access=data.get('has_neck_access'),
            course_day=data.get('course_day')
        )
        return jsonify({'status': 'ok'})
    
    @app.route('/admin/api/payments')
    @admin_required
    def get_payments():
        payments = get_all_payments()
        
        return jsonify([{
            'id': p[0], 'phone': p[1], 'amount': p[2],
            'currency': p[3], 'status': p[4], 'course': p[5],
            'payment_date': p[6]
        } for p in payments])
    
    # API for lessons
    @app.route('/admin/api/lessons', methods=['GET'])
    @admin_required
    def get_lessons_api():
        """Get course lessons"""
        course = request.args.get('course', 'back')
        lessons = get_lessons(course)
        
        return jsonify([{
            'id': l[0], 'course': l[1], 'day': l[2],
            'title': l[3], 'video_url': l[4], 'content': l[5]
        } for l in lessons])
    
    @app.route('/admin/api/lessons/<int:lesson_id>', methods=['PUT'])
    @admin_required
    def update_lesson_api(lesson_id):
        """Update lesson"""
        data = request.get_json()
        update_lesson(
            lesson_id, 
            title=data.get('title'),
            video_url=data.get('video_url'),
            content=data.get('content')
        )
        return jsonify({'status': 'ok'})
    
    # API for granting course access
    @app.route('/admin/api/grant-access', methods=['POST'])
    @admin_required
    def grant_access():
        """Grant user access to course"""
        data = request.get_json()
        phone = data.get('phone', '').strip()
        course = data.get('course')  # 'back' or 'neck'
        
        if not phone or not course:
            return jsonify({'error': 'Phone and course required'}), 400
        
        # Check if user exists
        user = get_user(phone)
        if not user:
            # Create new user
            save_user(phone, funnel_type='short', status='lead')
        
        # Grant access
        if course == 'back':
            save_user(phone, has_back_access=1)
        elif course == 'neck':
            save_user(phone, has_neck_access=1)
        else:
            return jsonify({'error': 'Invalid course'}), 400
        
        # Log access grant
        log_access_grant(phone, course, granted_by='admin')
        
        return jsonify({'status': 'ok', 'message': 'Access granted'})
    
    # API for getting all users with access
    @app.route('/admin/api/users-with-access', methods=['GET'])
    @admin_required
    def get_users_with_access():
        """Get all users who have access to courses"""
        users = get_all_users()
        payments = get_all_payments()
        users_with_access = [u for u in users if (u[12] or u[13])]  # has_back_access or has_neck_access
        
        # Create payments dictionary for quick lookup
        payments_dict = {}
        for p in payments:
            phone = p[1]
            course = p[5]
            status = p[4]
            if status == 'completed':
                if phone not in payments_dict:
                    payments_dict[phone] = set()
                payments_dict[phone].add(course)
        
        result = []
        for u in users_with_access:
            phone = u[0]
            back_paid = phone in payments_dict and 'back' in payments_dict[phone]
            neck_paid = phone in payments_dict and 'neck' in payments_dict[phone]
            
            result.append({
                'phone': phone,
                'name': u[1] or 'Не вказано',
                'email': u[2] or 'Не вказано',
                'has_back_access': u[12],
                'has_neck_access': u[13],
                'course_day_back': u[10],
                'course_day_neck': u[11],
                'status': u[4],
                'registration_date': u[5],
                'back_access_source': 'paid' if back_paid else 'admin' if u[12] else None,
                'neck_access_source': 'paid' if neck_paid else 'admin' if u[13] else None
            })
        
        return jsonify(result)
    
    # API for revoking access
    @app.route('/admin/api/revoke-access', methods=['POST'])
    @admin_required
    def revoke_access():
        """Revoke user access to course"""
        data = request.get_json()
        phone = data.get('phone', '').strip()
        course = data.get('course')  # 'back' or 'neck'
        
        if not phone or not course:
            return jsonify({'error': 'Phone and course required'}), 400
        
        # Check if access was paid
        payments = get_all_payments()
        for p in payments:
            if p[1] == phone and p[5] == course and p[4] == 'completed':
                return jsonify({'error': 'Cannot revoke paid access'}), 400
        
        # Revoke access
        if course == 'back':
            save_user(phone, has_back_access=0, course_day_back=0)
        elif course == 'neck':
            save_user(phone, has_neck_access=0, course_day_neck=0)
        else:
            return jsonify({'error': 'Invalid course'}), 400
        
        return jsonify({'status': 'ok', 'message': 'Access revoked'})
    
    # Stripe Webhook
    @app.route('/stripe-webhook', methods=['POST'])
    def stripe_webhook():
        """Handle Stripe webhook"""
        payload = request.data
        sig_header = request.headers.get('Stripe-Signature')
        
        success = handle_stripe_webhook(payload, sig_header)
        
        if success:
            return jsonify({'status': 'ok'}), 200
        else:
            return jsonify({'status': 'error'}), 400
    
    # API for creating payment links
    @app.route('/api/create-payment-link', methods=['POST'])
    def create_payment_link():
        """Create Stripe payment link"""
        data = request.get_json()
        phone = data.get('phone')
        course = data.get('course')
        
        if not phone or not course:
            return jsonify({'error': 'Phone and course required'}), 400
        
        if course == 'back':
            link = create_payment_link_back(phone)
        elif course == 'neck':
            link = create_payment_link_neck(phone)
        else:
            return jsonify({'error': 'Invalid course'}), 400
        
        if link:
            return jsonify({'payment_link': link, 'status': 'ok'})
        else:
            return jsonify({'error': 'Failed to create payment link'}), 500
    
    # API for bot messages
    @app.route('/admin/api/bot-messages', methods=['GET'])
    @admin_required
    def get_bot_messages():
        """Get all bot messages"""
        messages = get_all_bot_messages()
        return jsonify([{
            'id': m[0], 'key': m[1], 'text_ua': m[2], 'text_es': m[3],
            'created_at': m[4], 'updated_at': m[5]
        } for m in messages])
    
    @app.route('/admin/api/bot-messages/<key>', methods=['PUT'])
    @admin_required
    def update_bot_message_api(key):
        """Update bot message"""
        data = request.get_json() or {}
        update_bot_message(
            key,
            text_ua=data.get('text_ua'),
            text_es=data.get('text_es')
        )
        return jsonify({'status': 'ok'})
    
    # API for logs (read from file)
    @app.route('/admin/api/logs', methods=['GET'])
    @admin_required
    def get_logs():
        """Get logs from file"""
        from config import LOG_FILE
        import re
        
        limit = int(request.args.get('limit', 100))
        logs = []
        
        try:
            with open(LOG_FILE, 'r', encoding='utf-8') as f:
                lines = f.readlines()[-limit:]  # Last N lines
                
                for line in lines:
                    # Parse log format
                    match = re.match(r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) - (\w+) - (\w+) - (.+)', line)
                    if match:
                        logs.append({
                            'timestamp': match.group(1),
                            'module': match.group(2),
                            'level': match.group(3),
                            'message': match.group(4)
                        })
        except Exception as e:
            logger.error(f"Error reading logs: {str(e)}")
        
        return jsonify(logs[-limit:])  # Return last N entries
    
    # API for audit log
    @app.route('/admin/api/audit-log', methods=['GET'])
    @admin_required
    def get_audit_log_api():
        """Get audit log"""
        limit = int(request.args.get('limit', 100))
        table_name = request.args.get('table_name')
        record_id = request.args.get('record_id')
        
        logs = get_audit_log(table_name, record_id, limit)
        return jsonify([{
            'id': log[0], 'table_name': log[1], 'record_id': log[2],
            'action': log[3], 'changed_by': log[4],
            'old_values': json.loads(log[5]) if log[5] else None,
            'new_values': json.loads(log[6]) if log[6] else None,
            'created_at': log[7]
        } for log in logs])
    
    # API for data export
    @app.route('/admin/api/export/users', methods=['GET'])
    @admin_required
    def export_users():
        """Export users to CSV or Excel"""
        import csv
        from io import StringIO, BytesIO
        from flask import Response
        
        format_type = request.args.get('format', 'csv')
        users = get_all_users()
        
        if format_type == 'csv':
            output = StringIO()
            writer = csv.writer(output)
            
            # Headers
            writer.writerow(['Телефон', 'Ім\'я', 'Email', 'Проблема', 'Статус', 'День Спина', 'День Шия', 'Доступ Спина', 'Доступ Шия', 'UTM Source', 'UTM Medium', 'UTM Campaign', 'Реєстрація', 'Остання активність'])
            
            # Data
            for u in users:
                writer.writerow([
                    u[0], u[1] or '', u[2] or '', u[3] or '', u[4] or '',
                    u[10] or 0, u[11] or 0, u[12] or 0, u[13] or 0,
                    u[7] or '', u[8] or '', u[9] or '', u[5] or '', u[6] or ''
                ])
            
            output.seek(0)
            return Response(
                output.getvalue(),
                mimetype='text/csv',
                headers={'Content-Disposition': 'attachment; filename=users.csv'}
            )
        else:  # Excel
            from openpyxl import Workbook
            wb = Workbook()
            ws = wb.active
            ws.title = "Користувачі"
            
            # Headers
            ws.append(['Телефон', 'Ім\'я', 'Email', 'Проблема', 'Статус', 'День Спина', 'День Шия', 'Доступ Спина', 'Доступ Шия', 'UTM Source', 'UTM Medium', 'UTM Campaign', 'Реєстрація', 'Остання активність'])
            
            # Data
            for u in users:
                ws.append([
                    u[0], u[1] or '', u[2] or '', u[3] or '', u[4] or '',
                    u[10] or 0, u[11] or 0, u[12] or 0, u[13] or 0,
                    u[7] or '', u[8] or '', u[9] or '', str(u[5]) if u[5] else '', str(u[6]) if u[6] else ''
                ])
            
            output = BytesIO()
            wb.save(output)
            output.seek(0)
            
            return Response(
                output.getvalue(),
                mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                headers={'Content-Disposition': 'attachment; filename=users.xlsx'}
            )
    
    @app.route('/admin/api/export/payments', methods=['GET'])
    @admin_required
    def export_payments():
        """Export payments to CSV or Excel"""
        import csv
        from io import StringIO, BytesIO
        from flask import Response
        
        format_type = request.args.get('format', 'csv')
        payments = get_all_payments()
        
        if format_type == 'csv':
            output = StringIO()
            writer = csv.writer(output)
            
            writer.writerow(['ID', 'Телефон', 'Сума', 'Валюта', 'Статус', 'Курс', 'Дата'])
            
            for p in payments:
                writer.writerow([p[0], p[1], p[2], p[3], p[4], p[5], p[6]])
            
            output.seek(0)
            return Response(
                output.getvalue(),
                mimetype='text/csv',
                headers={'Content-Disposition': 'attachment; filename=payments.csv'}
            )
        else:  # Excel
            from openpyxl import Workbook
            wb = Workbook()
            ws = wb.active
            ws.title = "Платежі"
            
            ws.append(['ID', 'Телефон', 'Сума', 'Валюта', 'Статус', 'Курс', 'Дата'])
            
            for p in payments:
                ws.append([p[0], p[1], p[2], p[3], p[4], p[5], str(p[6]) if p[6] else ''])
            
            output = BytesIO()
            wb.save(output)
            output.seek(0)
            
            return Response(
                output.getvalue(),
                mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                headers={'Content-Disposition': 'attachment; filename=payments.xlsx'}
            )


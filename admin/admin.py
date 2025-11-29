from flask import request, jsonify, session, redirect, url_for
from functools import wraps
from utils.database import get_lessons, add_lesson, update_lesson, delete_lesson

def admin_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not session.get('admin_logged_in'):
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return wrapper

def register_admin(app):
    @app.route('/admin/api/lessons', methods=['GET'])
    @admin_required
    def list_lessons():
        course = request.args.get('course')
        if course not in ('back', 'neck'):
            return jsonify({'error': 'invalid course'}), 400
        rows = get_lessons(course)
        return jsonify([{
            'id': r[0], 'course': r[1], 'day': r[2], 'title': r[3],
            'video_url': r[4], 'content': r[5], 'created_at': r[6]
        } for r in rows])

    @app.route('/admin/api/lessons', methods=['POST'])
    @admin_required
    def create_lesson():
        data = request.get_json() or {}
        course = data.get('course')
        day = data.get('day')
        title = data.get('title') or ''
        video_url = data.get('video_url') or ''
        content = data.get('content') or ''
        if course not in ('back','neck') or not isinstance(day, int):
            return jsonify({'error':'invalid input'}), 400
        add_lesson(course, day, title, video_url, content)
        return jsonify({'status':'ok'})

    @app.route('/admin/api/lessons/<int:lesson_id>', methods=['PUT'])
    @admin_required
    def edit_lesson(lesson_id: int):
        data = request.get_json() or {}
        update_lesson(
            lesson_id,
            title=data.get('title'),
            video_url=data.get('video_url'),
            content=data.get('content'),
            day=data.get('day')
        )
        return jsonify({'status':'ok'})

    @app.route('/admin/api/lessons/<int:lesson_id>', methods=['DELETE'])
    @admin_required
    def remove_lesson(lesson_id: int):
        delete_lesson(lesson_id)
        return jsonify({'status':'ok'})


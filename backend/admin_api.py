from flask import Blueprint, jsonify, request, session
from core.config import BaseMySql
from utils.admin_decorators import admin_required
import datetime

app = Blueprint('admin_api', __name__, url_prefix='/admin/api')
db = BaseMySql()


@app.route('/stats', methods=['GET'])
@admin_required
def get_stats():
    """获取仪表盘统计数据"""
    try:
        tasks_query = '''
            SELECT 
                COUNT(*) as total,
                SUM(CASE WHEN completed = 1 THEN 1 ELSE 0 END) as completed,
                SUM(CASE WHEN completed = 0 THEN 1 ELSE 0 END) as pending
            FROM tasks
        '''
        tasks_result = db.query_one(tasks_query)
        
        moods_query = '''
            SELECT 
                COUNT(*) as total,
                COUNT(DISTINCT user_id) as unique_users
            FROM mood
        '''
        moods_result = db.query_one(moods_query)
        
        users_query = '''
            SELECT 
                COUNT(*) as total,
                SUM(CASE WHEN status = 'active' THEN 1 ELSE 0 END) as active,
                SUM(CASE WHEN status = 'inactive' THEN 1 ELSE 0 END) as inactive
            FROM users
        '''
        users_result = db.query_one(users_query)
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'tasks': {
                    'total': tasks_result['total'] if tasks_result else 0,
                    'completed': tasks_result['completed'] if tasks_result else 0,
                    'pending': tasks_result['pending'] if tasks_result else 0
                },
                'moods': {
                    'total': moods_result['total'] if moods_result else 0,
                    'unique_users': moods_result['unique_users'] if moods_result else 0
                },
                'users': {
                    'total': users_result['total'] if users_result else 0,
                    'active': users_result['active'] if users_result else 0,
                    'inactive': users_result['inactive'] if users_result else 0
                }
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取统计数据失败: {str(e)}'
        }), 500


@app.route('/activities', methods=['GET'])
@admin_required
def get_activities():
    """获取最近活动记录"""
    try:
        limit = request.args.get('limit', 10, type=int)
        
        activities = []
        
        recent_tasks = db.query('''
            SELECT id, title, created_at, updated_at, 'task' as type
            FROM tasks
            ORDER BY updated_at DESC
            LIMIT %s
        ''', (limit,))
        
        for task in recent_tasks:
            activities.append({
                'id': f'task_{task["id"]}',
                'type': 'update',
                'icon': 'fas fa-tasks',
                'title': '任务更新',
                'description': f'任务 "{task["title"]}" 已更新',
                'time': task['updated_at']
            })
        
        recent_moods = db.query('''
            SELECT id, content, created_at, 'mood' as type
            FROM mood
            ORDER BY created_at DESC
            LIMIT %s
        ''', (limit,))
        
        for mood in recent_moods:
            activities.append({
                'id': f'mood_{mood["id"]}',
                'type': 'create',
                'icon': 'fas fa-heart',
                'title': '新心情',
                'description': f'用户发布了新心情: {mood["content"][:50]}...' if len(mood["content"]) > 50 else f'用户发布了新心情: {mood["content"]}',
                'time': mood['created_at']
            })
        
        recent_users = db.query('''
            SELECT id, username, created_at, 'user' as type
            FROM users
            ORDER BY created_at DESC
            LIMIT %s
        ''', (limit,))
        
        for user in recent_users:
            activities.append({
                'id': f'user_{user["id"]}',
                'type': 'create',
                'icon': 'fas fa-user-plus',
                'title': '新用户注册',
                'description': f'用户 "{user["username"]}" 已注册',
                'time': user['created_at']
            })
        
        activities.sort(key=lambda x: x['time'], reverse=True)
        activities = activities[:limit]
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'activities': activities
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取活动记录失败: {str(e)}'
        }), 500

from flask import Blueprint, request, jsonify
from core.config import BaseMySql
from frontend.auth import token_required
import datetime

app = Blueprint('achievements', __name__, url_prefix='/achievements')
db = BaseMySql()

def ensure_users_achievement_points():
    """确保users表有achievement_points字段"""
    try:
        db.execute("ALTER TABLE users ADD COLUMN achievement_points INT DEFAULT 0 COMMENT '成就分'")
    except:
        pass

def get_user_achievement_points(user_id):
    """获取用户当前成就分"""
    user = db.query_one('SELECT achievement_points FROM users WHERE id = %s', (user_id,))
    if user:
        return user.get('achievement_points', 0) or 0
    return 0

def add_achievement_log(user_id, action_type, points):
    """添加成就日志记录"""
    log_data = {
        'user_id': user_id,
        'action_type': action_type,
        'points': points
    }
    db.insert('user_achievements', log_data)

def update_user_achievement_points(user_id, points):
    """更新用户的成就分"""
    ensure_users_achievement_points()
    
    current_points = get_user_achievement_points(user_id)
    new_points = current_points + points
    
    db.update('users', {'achievement_points': new_points}, 'id = %s', (user_id,))
    return new_points

def record_login_achievement(user_id):
    """记录用户登录成就，每天加1分"""
    today = datetime.date.today().strftime('%Y-%m-%d')
    
    # 检查今天是否已经登录过
    today_login = db.query_one(
        'SELECT * FROM user_achievements WHERE user_id = %s AND action_type = %s AND DATE(created_at) = %s',
        (user_id, 'login', today)
    )
    
    if today_login:
        return False, '今天已经登录过', 0
    
    # 添加日志记录
    add_achievement_log(user_id, 'login', 1)
    
    # 更新用户成就分
    new_points = update_user_achievement_points(user_id, 1)
    
    return True, '登录成功，获得1点成就分', new_points

def record_task_completion_achievement(user_id):
    """记录用户完成任务成就，每条任务加5分"""
    # 添加日志记录
    add_achievement_log(user_id, 'task_complete', 5)
    
    # 更新用户成就分
    new_points = update_user_achievement_points(user_id, 5)
    
    return True, '完成任务成功，获得5点成就分', new_points

def record_mood_post_achievement(user_id):
    """记录用户发布动态成就，每条动态加3分"""
    # 添加日志记录
    add_achievement_log(user_id, 'mood_post', 3)
    
    # 更新用户成就分
    new_points = update_user_achievement_points(user_id, 3)
    
    return True, '发布动态成功，获得3点成就分', new_points

@app.route('/login', methods=['POST'])
@token_required
def login_achievement(current_user):
    """登录时记录成就"""
    try:
        user_id = current_user['id']
        success, message, points = record_login_achievement(user_id)
        
        return jsonify({
            'code': 0,
            'message': message,
            'data': {
                'achievement_points': points
            }
        })
    except Exception as e:
        return jsonify({'code': 500, 'message': f'记录失败: {str(e)}'}), 500

@app.route('/task_complete', methods=['POST'])
@token_required
def task_complete_achievement(current_user):
    """完成任务时记录成就"""
    try:
        user_id = current_user['id']
        success, message, points = record_task_completion_achievement(user_id)
        
        return jsonify({
            'code': 0,
            'message': message,
            'data': {
                'achievement_points': points
            }
        })
    except Exception as e:
        return jsonify({'code': 500, 'message': f'记录失败: {str(e)}'}), 500

@app.route('/mood_post', methods=['POST'])
@token_required
def mood_post_achievement(current_user):
    """发布动态时记录成就"""
    try:
        user_id = current_user['id']
        success, message, points = record_mood_post_achievement(user_id)
        
        return jsonify({
            'code': 0,
            'message': message,
            'data': {
                'achievement_points': points
            }
        })
    except Exception as e:
        return jsonify({'code': 500, 'message': f'记录失败: {str(e)}'}), 500

@app.route('/info', methods=['GET'])
@token_required
def get_achievement_info(current_user):
    """获取用户成就信息"""
    try:
        user_id = current_user['id']
        
        # 从users表获取成就分
        achievement_points = get_user_achievement_points(user_id)
        
        # 获取最近的成就日志
        recent_logs = db.query(
            'SELECT * FROM user_achievements WHERE user_id = %s ORDER BY created_at DESC LIMIT 10',
            (user_id,)
        )
        
        return jsonify({
            'code': 0,
            'message': '获取成功',
            'data': {
                'achievement_points': achievement_points,
                'recent_logs': recent_logs
            }
        })
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500

@app.route('/logs', methods=['GET'])
@token_required
def get_achievement_logs(current_user):
    """获取用户成就日志"""
    try:
        user_id = current_user['id']
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('pageSize', 20, type=int)
        offset = (page - 1) * page_size
        
        # 获取成就日志
        logs = db.query(
            'SELECT * FROM user_achievements WHERE user_id = %s ORDER BY created_at DESC LIMIT %s OFFSET %s',
            (user_id, page_size + 1, offset)
        )
        
        # 判断是否有更多数据
        has_more = len(logs) > page_size
        if has_more:
            logs = logs[:page_size]
        
        return jsonify({
            'code': 0,
            'message': '获取成功',
            'data': {
                'logs': logs,
                'has_more': has_more
            }
        })
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500

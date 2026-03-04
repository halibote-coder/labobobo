"""
AI机器人API路由
"""

from flask import Blueprint, request, jsonify, render_template
from modules.shared.ai_robot.ai_robot_services import AIRobotService
from modules.shared.ai_robot.ai_robot_scheduler import AIRobotScheduler, create_ai_robot_user_if_not_exists

# 创建蓝图
ai_robot_bp = Blueprint('ai_robot', __name__)

# 全局调度器实例
_global_scheduler = None


@ai_robot_bp.route('/api/ai_robot/status', methods=['GET'])
def get_robot_status():
    """获取AI机器人状态"""
    service = AIRobotService()
    
    # 检查机器人用户是否存在
    robot_user = service.get_robot_user()
    
    if not robot_user:
        return jsonify({
            'code': 404,
            'message': 'AI机器人用户不存在',
            'data': {
                'robot_exists': False,
                'scheduler_running': False
            }
        })
    
    # 获取最后发布时间
    last_post_time = service.get_last_robot_post_time()
    
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': {
            'robot_exists': True,
            'robot_username': robot_user['username'],
            'last_post_time': last_post_time.isoformat() if last_post_time else None,
            'scheduler_running': _global_scheduler.is_running if _global_scheduler else False
        }
    })


@ai_robot_bp.route('/api/ai_robot/generate', methods=['POST'])
def generate_content():
    """生成人生感悟内容"""
    data = request.get_json()
    
    if not data or 'api_key' not in data:
        return jsonify({
            'code': 400,
            'message': '缺少API密钥参数',
            'data': {}
        })
    
    api_key = data['api_key']
    service = AIRobotService()
    
    # 检查机器人用户是否存在
    robot_user = service.get_robot_user()
    if not robot_user:
        return jsonify({
            'code': 404,
            'message': 'AI机器人用户不存在',
            'data': {}
        })
    
    # 生成内容
    result = service.generate_life_insight(api_key)
    
    if result['success']:
        return jsonify({
            'code': 0,
            'message': '生成成功',
            'data': {
                'content': result['content'],
                'api_response': result.get('api_response')
            }
        })
    else:
        return jsonify({
            'code': 500,
            'message': result['error'],
            'data': {}
        })


@ai_robot_bp.route('/api/ai_robot/post', methods=['POST'])
def post_mood():
    """发布动态"""
    data = request.get_json()
    
    if not data or 'api_key' not in data:
        return jsonify({
            'code': 400,
            'message': '缺少API密钥参数',
            'data': {}
        })
    
    api_key = data['api_key']
    service = AIRobotService()
    
    # 检查机器人用户是否存在
    robot_user = service.get_robot_user()
    if not robot_user:
        return jsonify({
            'code': 404,
            'message': 'AI机器人用户不存在',
            'data': {}
        })
    
    # 执行机器人任务
    result = service.run_robot_task(api_key)
    
    if result['success']:
        return jsonify({
            'code': 0,
            'message': result['message'],
            'data': {
                'content': result['content'],
                'mood_id': result['mood_id']
            }
        })
    else:
        return jsonify({
            'code': 500,
            'message': result['message'],
            'data': {}
        })


@ai_robot_bp.route('/api/ai_robot/scheduler/start', methods=['POST'])
def start_scheduler():
    """启动定时任务"""
    global _global_scheduler
    
    data = request.get_json()
    
    if not data or 'api_key' not in data:
        return jsonify({
            'code': 400,
            'message': '缺少API密钥参数',
            'data': {}
        })
    
    api_key = data['api_key']
    
    # 确保机器人用户存在
    create_ai_robot_user_if_not_exists()
    
    # 如果调度器已经在运行，先停止
    if _global_scheduler and _global_scheduler.is_running:
        _global_scheduler.stop_scheduler()
    
    # 启动新的调度器
    _global_scheduler = AIRobotScheduler(api_key)
    _global_scheduler.start_scheduler()
    
    return jsonify({
        'code': 0,
        'message': '定时任务已启动',
        'data': {
            'scheduler_running': True
        }
    })


@ai_robot_bp.route('/api/ai_robot/scheduler/stop', methods=['POST'])
def stop_scheduler():
    """停止定时任务"""
    global _global_scheduler
    
    if _global_scheduler:
        _global_scheduler.stop_scheduler()
        return jsonify({
            'code': 0,
            'message': '定时任务已停止',
            'data': {
                'scheduler_running': False
            }
        })
    else:
        return jsonify({
            'code': 404,
            'message': '定时任务未运行',
            'data': {}
        })


@ai_robot_bp.route('/api/ai_robot/scheduler/status', methods=['GET'])
def get_scheduler_status():
    """获取定时任务状态"""
    global _global_scheduler
    
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': {
            'scheduler_running': _global_scheduler.is_running if _global_scheduler else False
        }
    })


@ai_robot_bp.route('/api/ai_robot/create_user', methods=['POST'])
def create_robot_user():
    """创建AI机器人用户"""
    create_ai_robot_user_if_not_exists()
    
    service = AIRobotService()
    robot_user = service.get_robot_user()
    
    if robot_user:
        return jsonify({
            'code': 0,
            'message': 'AI机器人用户已创建',
            'data': {
                'username': robot_user['username'],
                'user_id': robot_user['id']
            }
        })
    else:
        return jsonify({
            'code': 500,
            'message': '创建AI机器人用户失败',
            'data': {}
        })


@ai_robot_bp.route('/ai_robot/control')
def ai_robot_control():
    """AI机器人控制面板"""
    return render_template('ai_robot_control.html')
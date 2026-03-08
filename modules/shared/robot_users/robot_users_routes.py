"""
机器人用户API路由
"""
import datetime
from flask import Blueprint, request, jsonify
from config.database import BaseMySql
from modules.shared.robot_users.robot_users_services import RobotUsersService
from modules.shared.robot_users.robot_users_scheduler import scheduler

robot_users_bp = Blueprint('robot_users', __name__, url_prefix='/api/robot_users')


@robot_users_bp.route('/create/specific', methods=['POST'])
def create_specific_robots():
    """创建五个特定机器人"""
    try:
        service = RobotUsersService()
        result = service.create_specific_robots()
        
        return jsonify(result)
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'创建特定机器人用户失败: {str(e)}',
            'data': {}
        }), 500


@robot_users_bp.route('/create', methods=['POST'])
def create_robots():
    """创建机器人用户"""
    try:
        data = request.get_json()
        count = data.get('count', 10)
        
        if count < 1 or count > 50:
            return jsonify({
                'code': 400,
                'message': '机器人数量必须在1-50之间',
                'data': {}
            }), 400
        
        service = RobotUsersService()
        result = service.create_robot_users(count)
        
        return jsonify(result)
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'创建机器人用户失败: {str(e)}',
            'data': {}
        }), 500


@robot_users_bp.route('/list', methods=['GET'])
def list_robots():
    """获取机器人用户列表"""
    try:
        service = RobotUsersService()
        robots = service.robot_users_model.get_all_active_robots()
        
        for robot in robots:
            today = datetime.datetime.now().date()
            stats = service.robot_users_model.get_daily_stats(robot['robot_id'], today)
            
            robot['today_posts'] = stats['posts_count'] if stats else 0
            robot['today_likes'] = stats['likes_count'] if stats else 0
            robot['today_comments'] = stats['comments_count'] if stats else 0
            robot['today_follows'] = stats.get('follows_count', 0) if stats else 0
            robot['today_friends_added'] = stats['friends_added'] if stats else 0
            robot['today_friends_accepted'] = stats['friends_accepted'] if stats else 0
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'robots': robots,
                'total': len(robots)
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取机器人列表失败: {str(e)}',
            'data': {}
        }), 500


@robot_users_bp.route('/scheduler/start', methods=['POST'])
def start_scheduler():
    """启动调度器"""
    try:
        data = request.get_json()
        api_key = data.get('api_key')
        
        if not api_key:
            return jsonify({
                'code': 400,
                'message': '缺少API密钥',
                'data': {}
            }), 400
        
        result = scheduler.start(api_key)
        
        return jsonify({
            'code': 0 if result['success'] else 400,
            'message': result['message'],
            'data': {}
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'启动调度器失败: {str(e)}',
            'data': {}
        }), 500


@robot_users_bp.route('/scheduler/stop', methods=['POST'])
def stop_scheduler():
    """停止调度器"""
    try:
        result = scheduler.stop()
        
        return jsonify({
            'code': 0 if result['success'] else 400,
            'message': result['message'],
            'data': {}
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'停止调度器失败: {str(e)}',
            'data': {}
        }), 500


@robot_users_bp.route('/scheduler/status', methods=['GET'])
def scheduler_status():
    """获取调度器状态"""
    try:
        is_running = scheduler.is_running()
        
        service = RobotUsersService()
        robots = service.robot_users_model.get_all_active_robots()
        
        total_stats = {
            'total_robots': len(robots),
            'running': is_running
        }
        
        if robots:
            today = datetime.datetime.now().date()
            total_posts = 0
            total_likes = 0
            total_comments = 0
            
            for robot in robots:
                stats = service.robot_users_model.get_daily_stats(robot['robot_id'], today)
                if stats:
                    total_posts += stats['posts_count']
                    total_likes += stats['likes_count']
                    total_comments += stats['comments_count']
            
            total_stats['today_posts'] = total_posts
            total_stats['today_likes'] = total_likes
            total_stats['today_comments'] = total_comments
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': total_stats
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取调度器状态失败: {str(e)}',
            'data': {}
        }), 500


@robot_users_bp.route('/activity/<int:robot_id>', methods=['GET'])
def get_robot_activity(robot_id):
    """获取机器人活动记录"""
    try:
        limit = request.args.get('limit', 10, type=int)
        service = RobotUsersService()
        
        activities = service.robot_users_model.get_recent_activities(robot_id, limit)
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'activities': activities,
                'total': len(activities)
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取活动记录失败: {str(e)}',
            'data': {}
        }), 500


@robot_users_bp.route('/activities', methods=['GET'])
def get_all_activities():
    """获取所有机器人活动记录"""
    try:
        limit = request.args.get('limit', 20, type=int)
        db = BaseMySql()
        
        query = '''
            SELECT ral.*, u.username
            FROM robot_activity_log ral
            JOIN robot_users_config ruc ON ral.robot_id = ruc.id
            JOIN users u ON ruc.robot_id = u.id
            ORDER BY ral.created_at DESC
            LIMIT %s
        '''
        
        activities = db.query(query, (limit,))
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'activities': activities,
                'total': len(activities)
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取活动记录失败: {str(e)}',
            'data': {}
        }), 500


@robot_users_bp.route('/stats', methods=['GET'])
def get_stats():
    """获取机器人统计信息"""
    try:
        service = RobotUsersService()
        robots = service.robot_users_model.get_all_active_robots()
        
        stats = {
            'total_robots': len(robots),
            'active_robots': len(robots),
            'robots_by_personality': {},
            'robots_by_activity_level': {}
        }
        
        for robot in robots:
            personality = robot.get('personality', 'unknown')
            activity_level = robot.get('activity_level', 'unknown')
            
            stats['robots_by_personality'][personality] = stats['robots_by_personality'].get(personality, 0) + 1
            stats['robots_by_activity_level'][activity_level] = stats['robots_by_activity_level'].get(activity_level, 0) + 1
        
        today = datetime.datetime.now().date()
        total_today_posts = 0
        total_today_likes = 0
        total_today_comments = 0
        total_today_follows = 0
        total_today_friends_added = 0
        
        for robot in robots:
            daily_stats = service.robot_users_model.get_daily_stats(robot['robot_id'], today)
            if daily_stats:
                total_today_posts += daily_stats['posts_count']
                total_today_likes += daily_stats['likes_count']
                total_today_comments += daily_stats['comments_count']
                total_today_follows += daily_stats.get('follows_count', 0)
                total_today_friends_added += daily_stats.get('friends_added', 0)
        
        stats['today_posts'] = total_today_posts
        stats['today_likes'] = total_today_likes
        stats['today_comments'] = total_today_comments
        stats['today_follows'] = total_today_follows
        stats['today_friends_added'] = total_today_friends_added
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': stats
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取统计信息失败: {str(e)}',
            'data': {}
        }), 500


@robot_users_bp.route('/control', methods=['POST'])
def control_robot():
    """控制机器人（暂停/恢复）"""
    try:
        data = request.get_json()
        robot_id = data.get('robot_id')
        action = data.get('action')
        
        if not robot_id:
            return jsonify({
                'code': 400,
                'message': '缺少robot_id参数',
                'data': {}
            }), 400
        
        if action not in ['pause', 'resume']:
            return jsonify({
                'code': 400,
                'message': '无效的操作，必须是pause或resume',
                'data': {}
            }), 400
        
        service = RobotUsersService()
        result = service.control_robot(robot_id, action)
        
        return jsonify(result)
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'控制机器人失败: {str(e)}',
            'data': {}
        }), 500

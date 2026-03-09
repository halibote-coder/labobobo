"""
机器人用户API路由
"""
import datetime
from flask import Blueprint, request, jsonify
from config.database import BaseMySql
from modules.shared.robot_users.robot_users_services import RobotUsersService
from modules.shared.robot_users.robot_users_scheduler import scheduler

robot_users_bp = Blueprint('robot_users', __name__, url_prefix='/api/robot_users')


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


@robot_users_bp.route('/experts/create', methods=['POST'])
def create_experts():
    """创建行业专家机器人"""
    try:
        data = request.get_json()
        expert_configs = data.get('experts', [])
        
        if not expert_configs:
            return jsonify({
                'code': 400,
                'message': '缺少专家配置数据',
                'data': {}
            }), 400
        
        service = RobotUsersService()
        result = service.create_industry_experts(expert_configs)
        
        return jsonify(result)
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'创建行业专家失败: {str(e)}',
            'data': {}
        }), 500


@robot_users_bp.route('/experts', methods=['GET'])
def get_experts():
    """获取所有行业专家"""
    try:
        service = RobotUsersService()
        result = service.get_industry_experts()
        
        return jsonify(result)
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取专家列表失败: {str(e)}',
            'data': {}
        }), 500


@robot_users_bp.route('/experts/<int:robot_id>/fetch_news', methods=['POST'])
def fetch_expert_news(robot_id):
    """为专家获取行业资讯"""
    try:
        data = request.get_json()
        api_key = data.get('api_key')
        
        if not api_key:
            return jsonify({
                'code': 400,
                'message': '缺少API密钥',
                'data': {}
            }), 400
        
        service = RobotUsersService()
        result = service.fetch_expert_news(robot_id, api_key)
        
        return jsonify(result)
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取资讯失败: {str(e)}',
            'data': {}
        }), 500


@robot_users_bp.route('/experts/<int:robot_id>/analyze_news/<int:news_id>', methods=['POST'])
def analyze_expert_news(robot_id, news_id):
    """分析资讯并生成专家见解"""
    try:
        data = request.get_json()
        api_key = data.get('api_key')
        
        if not api_key:
            return jsonify({
                'code': 400,
                'message': '缺少API密钥',
                'data': {}
            }), 400
        
        service = RobotUsersService()
        result = service.analyze_expert_news(robot_id, news_id, api_key)
        
        return jsonify(result)
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'分析资讯失败: {str(e)}',
            'data': {}
        }), 500


@robot_users_bp.route('/experts/<int:robot_id>/create_post/<int:analysis_id>', methods=['POST'])
def create_expert_post(robot_id, analysis_id):
    """基于分析创建专家动态"""
    try:
        data = request.get_json()
        api_key = data.get('api_key')
        
        if not api_key:
            return jsonify({
                'code': 400,
                'message': '缺少API密钥',
                'data': {}
            }), 400
        
        service = RobotUsersService()
        result = service.create_expert_post(robot_id, analysis_id, api_key)
        
        return jsonify(result)
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'创建动态失败: {str(e)}',
            'data': {}
        }), 500


@robot_users_bp.route('/experts/<int:robot_id>/statistics', methods=['GET'])
def get_expert_statistics(robot_id):
    """获取专家统计信息"""
    try:
        service = RobotUsersService()
        result = service.get_expert_statistics(robot_id)
        
        return jsonify(result)
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取统计信息失败: {str(e)}',
            'data': {}
        }), 500


@robot_users_bp.route('/industries', methods=['GET'])
def get_industries():
    """获取所有行业分类"""
    try:
        service = RobotUsersService()
        result = service.get_industries()
        
        return jsonify(result)
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取行业列表失败: {str(e)}',
            'data': {}
        }), 500


@robot_users_bp.route('/experts/<int:robot_id>/news', methods=['GET'])
def get_expert_news(robot_id):
    """获取专家的待分析资讯"""
    try:
        limit = request.args.get('limit', 10, type=int)
        service = RobotUsersService()
        
        news = service.robot_users_model.get_pending_news(robot_id, limit)
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'news': news,
                'total': len(news)
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取资讯列表失败: {str(e)}',
            'data': {}
        }), 500


@robot_users_bp.route('/experts/<int:robot_id>/analyses', methods=['GET'])
def get_expert_analyses(robot_id):
    """获取专家的分析记录"""
    try:
        limit = request.args.get('limit', 10, type=int)
        service = RobotUsersService()
        
        analyses = service.robot_users_model.get_recent_analyses(robot_id, limit)
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'analyses': analyses,
                'total': len(analyses)
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取分析记录失败: {str(e)}',
            'data': {}
        }), 500

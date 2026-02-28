"""


PC端成就模块路由


"""





from flask import Blueprint, request, jsonify


from config.database import BaseMySql


from common.auth.decorators import token_required


from modules.web.achievements.achievements_services import AchievementsService





bp = Blueprint('pc_achievements', __name__, url_prefix='/achievements')


achievements_service = AchievementsService()


db = BaseMySql()








@bp.route('/login', methods=['POST'])


@token_required


def login_achievement(current_user):


    """登录时记录成就"""


    try:


        user_id = current_user['id']


        result = achievements_service.record_login_achievement(user_id)


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'记录失败: {str(e)}'}), 500








@bp.route('/task_complete', methods=['POST'])


@token_required


def task_complete_achievement(current_user):


    """完成任务时记录成就"""


    try:


        user_id = current_user['id']


        result = achievements_service.record_task_completion_achievement(user_id)


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'记录失败: {str(e)}'}), 500








@bp.route('/mood_post', methods=['POST'])


@token_required


def mood_post_achievement(current_user):


    """发布动态时记录成就"""


    try:


        user_id = current_user['id']


        result = achievements_service.record_mood_post_achievement(user_id)


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'记录失败: {str(e)}'}), 500








@bp.route('/info', methods=['GET'])


@token_required


def get_achievement_info(current_user):


    """获取用户成就信息"""


    try:


        user_id = current_user['id']


        result = achievements_service.get_achievement_info(user_id)


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500








@bp.route('/logs', methods=['GET'])


@token_required


def get_achievement_logs(current_user):


    """获取用户成就日志"""


    try:


        user_id = current_user['id']


        page = request.args.get('page', 1, type=int)


        page_size = request.args.get('pageSize', 20, type=int)


        


        result = achievements_service.get_achievement_logs(user_id, page, page_size)


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500



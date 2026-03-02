"""
移动端全部服务模块路由
"""
from flask import Blueprint, request, jsonify, render_template
from config.database import BaseMySql
from modules.mobile.mobile_services.mobile_services_services import MobileServicesService
from common.auth.decorators import token_required

bp = Blueprint('mobile_services', __name__, url_prefix='/mobile/services', template_folder='templates')
db = BaseMySql()
mobile_services_service = MobileServicesService()


@bp.route('/', methods=['GET'])
@token_required
def services_page(current_user):
    """全部服务页面"""
    return render_template('mobile_services.html')


@bp.route('/stats', methods=['GET'])
@token_required
def get_stats(current_user):
    """获取服务统计信息"""
    try:
        user_id = current_user['id']
        result = mobile_services_service.get_services_stats(user_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取统计信息失败: {str(e)}'}), 500


@bp.route('/badges', methods=['GET'])
@token_required
def get_badges(current_user):
    """获取徽章列表"""
    try:
        user_id = current_user['id']
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 10, type=int)
        
        result = mobile_services_service.get_badges(user_id, page, page_size)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取徽章列表失败: {str(e)}'}), 500


@bp.route('/browsing-history', methods=['GET'])
@token_required
def get_browsing_history(current_user):
    """获取浏览历史"""
    try:
        user_id = current_user['id']
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 20, type=int)
        
        result = mobile_services_service.get_browsing_history(user_id, page, page_size)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取浏览历史失败: {str(e)}'}), 500


@bp.route('/favorites', methods=['GET'])
@token_required
def get_favorites(current_user):
    """获取收藏列表"""
    try:
        user_id = current_user['id']
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 20, type=int)
        
        result = mobile_services_service.get_favorites(user_id, page, page_size)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取收藏列表失败: {str(e)}'}), 500


@bp.route('/comments', methods=['GET'])
@token_required
def get_comments(current_user):
    """获取评论列表"""
    try:
        user_id = current_user['id']
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 20, type=int)
        
        result = mobile_services_service.get_comments(user_id, page, page_size)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取评论列表失败: {str(e)}'}), 500


@bp.route('/messages', methods=['GET'])
@token_required
def get_messages(current_user):
    """获取消息列表"""
    try:
        user_id = current_user['id']
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 20, type=int)
        
        result = mobile_services_service.get_messages(user_id, page, page_size)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取消息列表失败: {str(e)}'}), 500


@bp.route('/messages/<int:message_id>/read', methods=['POST'])
@token_required
def mark_message_read(current_user, message_id):
    """标记消息为已读"""
    try:
        user_id = current_user['id']
        result = mobile_services_service.mark_message_read(user_id, message_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'标记消息失败: {str(e)}'}), 500


@bp.route('/browsing-history/<int:history_id>', methods=['DELETE'])
@token_required
def delete_history(current_user, history_id):
    """删除浏览历史"""
    try:
        user_id = current_user['id']
        result = mobile_services_service.delete_history_item(user_id, history_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'删除浏览历史失败: {str(e)}'}), 500


@bp.route('/favorites/<int:favorite_id>', methods=['DELETE'])
@token_required
def delete_favorite(current_user, favorite_id):
    """删除收藏"""
    try:
        user_id = current_user['id']
        result = mobile_services_service.delete_favorite_item(user_id, favorite_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'删除收藏失败: {str(e)}'}), 500


@bp.route('/comments/<int:comment_id>', methods=['DELETE'])
@token_required
def delete_comment(current_user, comment_id):
    """删除评论"""
    try:
        user_id = current_user['id']
        result = mobile_services_service.delete_comment_item(user_id, comment_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'删除评论失败: {str(e)}'}), 500


@bp.route('/applications', methods=['GET'])
@token_required
def get_applications(current_user):
    """获取应用列表"""
    try:
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 20, type=int)
        
        result = mobile_services_service.get_applications(page, page_size)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取应用列表失败: {str(e)}'}), 500


@bp.route('/games', methods=['GET'])
@token_required
def get_games(current_user):
    """获取游戏列表"""
    try:
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 20, type=int)
        
        result = mobile_services_service.get_games(page, page_size)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取游戏列表失败: {str(e)}'}), 500


@bp.route('/certification', methods=['GET'])
@token_required
def get_certification(current_user):
    """获取认证信息"""
    try:
        user_id = current_user['id']
        result = mobile_services_service.get_certification(user_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取认证信息失败: {str(e)}'}), 500

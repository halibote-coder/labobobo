"""
移动端收藏模块路由
"""
from flask import Blueprint, request, jsonify, render_template
from config.database import BaseMySql
from modules.mobile.mobile_favorites.mobile_favorites_services import MobileFavoritesService
from common.auth.decorators import token_required

bp = Blueprint('mobile_favorites', __name__, url_prefix='/mobile/favorites', template_folder='templates')
db = BaseMySql()
mobile_favorites_service = MobileFavoritesService()


@bp.route('/', methods=['GET'])
@token_required
def favorites_page(current_user):
    """收藏页面"""
    return render_template('mobile_favorites.html')


@bp.route('/list', methods=['GET'])
@token_required
def get_favorites(current_user):
    """获取收藏列表"""
    try:
        user_id = current_user['id']
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 20, type=int)
        
        result = mobile_favorites_service.get_favorites(user_id, page, page_size)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取收藏列表失败: {str(e)}'}), 500


@bp.route('/add', methods=['POST'])
@token_required
def add_favorite(current_user):
    """添加收藏"""
    try:
        user_id = current_user['id']
        data = request.get_json()
        mood_id = data.get('mood_id')
        
        if not mood_id:
            return jsonify({'code': 400, 'message': '心情ID不能为空'}), 400
        
        result = mobile_favorites_service.add_favorite(user_id, mood_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'添加收藏失败: {str(e)}'}), 500


@bp.route('/<int:favorite_id>', methods=['DELETE'])
@token_required
def delete_favorite(current_user, favorite_id):
    """删除收藏"""
    try:
        user_id = current_user['id']
        result = mobile_favorites_service.delete_favorite(user_id, favorite_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'删除收藏失败: {str(e)}'}), 500

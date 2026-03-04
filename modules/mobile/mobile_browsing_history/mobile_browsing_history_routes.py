"""
移动端浏览历史模块路由
"""
from flask import Blueprint, request, jsonify, render_template
from config.database import BaseMySql
from modules.mobile.mobile_browsing_history.mobile_browsing_history_services import MobileBrowsingHistoryService
from common.auth.decorators import token_required

bp = Blueprint('mobile_browsing_history', __name__, url_prefix='/mobile/browsing-history', template_folder='templates')
db = BaseMySql()
mobile_browsing_history_service = MobileBrowsingHistoryService()


@bp.route('/', methods=['GET'])
@token_required
def browsing_history_page(current_user):
    """浏览历史页面"""
    return render_template('mobile_browsing_history.html')


@bp.route('/list', methods=['GET'])
@token_required
def get_browsing_history(current_user):
    """获取浏览历史列表"""
    try:
        user_id = current_user['id']
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 20, type=int)
        
        result = mobile_browsing_history_service.get_browsing_history(user_id, page, page_size)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取浏览历史失败: {str(e)}'}), 500


@bp.route('/add', methods=['POST'])
@token_required
def add_browsing_history(current_user):
    """添加浏览历史"""
    try:
        user_id = current_user['id']
        data = request.get_json()
        mood_id = data.get('mood_id')
        
        if not mood_id:
            return jsonify({'code': 400, 'message': '心情ID不能为空'}), 400
        
        result = mobile_browsing_history_service.add_browsing_history(user_id, mood_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'添加浏览历史失败: {str(e)}'}), 500


@bp.route('/<int:history_id>', methods=['DELETE'])
@token_required
def delete_browsing_history(current_user, history_id):
    """删除浏览历史"""
    try:
        user_id = current_user['id']
        result = mobile_browsing_history_service.delete_browsing_history(user_id, history_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'删除浏览历史失败: {str(e)}'}), 500


@bp.route('/clear', methods=['DELETE'])
@token_required
def clear_browsing_history(current_user):
    """清空浏览历史"""
    try:
        user_id = current_user['id']
        result = mobile_browsing_history_service.clear_browsing_history(user_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'清空浏览历史失败: {str(e)}'}), 500

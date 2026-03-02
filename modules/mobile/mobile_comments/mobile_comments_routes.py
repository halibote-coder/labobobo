"""
移动端评论模块路由
"""
from flask import Blueprint, request, jsonify, render_template
from config.database import BaseMySql
from modules.mobile.mobile_comments.mobile_comments_services import MobileCommentsService
from common.auth.decorators import token_required

bp = Blueprint('mobile_comments', __name__, url_prefix='/mobile/comments', template_folder='templates')
db = BaseMySql()
mobile_comments_service = MobileCommentsService()


@bp.route('/', methods=['GET'])
@token_required
def comments_page(current_user):
    """评论页面"""
    return render_template('mobile_comments.html')


@bp.route('/list', methods=['GET'])
@token_required
def get_comments(current_user):
    """获取评论列表"""
    try:
        user_id = current_user['id']
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 20, type=int)
        
        result = mobile_comments_service.get_comments(user_id, page, page_size)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取评论列表失败: {str(e)}'}), 500


@bp.route('/add', methods=['POST'])
@token_required
def add_comment(current_user):
    """添加评论"""
    try:
        user_id = current_user['id']
        data = request.get_json()
        mood_id = data.get('mood_id')
        content = data.get('content')
        
        if not mood_id:
            return jsonify({'code': 400, 'message': '心情ID不能为空'}), 400
        
        result = mobile_comments_service.add_comment(user_id, mood_id, content)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'添加评论失败: {str(e)}'}), 500


@bp.route('/<int:comment_id>', methods=['DELETE'])
@token_required
def delete_comment(current_user, comment_id):
    """删除评论"""
    try:
        user_id = current_user['id']
        result = mobile_comments_service.delete_comment(user_id, comment_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'删除评论失败: {str(e)}'}), 500

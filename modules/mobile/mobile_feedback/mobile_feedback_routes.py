"""
移动端问题反馈模块路由
"""
from flask import Blueprint, request, jsonify, render_template
from config.database import BaseMySql
from modules.mobile.mobile_feedback.mobile_feedback_services import MobileFeedbackService
from common.auth.decorators import token_required

bp = Blueprint('mobile_feedback', __name__, url_prefix='/mobile/feedback', template_folder='templates')
db = BaseMySql()
mobile_feedback_service = MobileFeedbackService()


@bp.route('/')
def feedback_page():
    """问题反馈页面"""
    return render_template('mobile_feedback.html')


@bp.route('/list', methods=['GET'])
@token_required
def get_feedbacks(current_user):
    """获取反馈列表"""
    try:
        user_id = current_user['id']
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 20, type=int)
        
        result = mobile_feedback_service.get_feedbacks(user_id, page, page_size)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取反馈列表失败: {str(e)}'}), 500


@bp.route('/<int:feedback_id>', methods=['GET'])
@token_required
def get_feedback(current_user, feedback_id):
    """获取反馈详情"""
    try:
        user_id = current_user['id']
        result = mobile_feedback_service.get_feedback(user_id, feedback_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取反馈详情失败: {str(e)}'}), 500


@bp.route('/add', methods=['POST'])
@token_required
def add_feedback(current_user):
    """添加反馈"""
    try:
        user_id = current_user['id']
        data = request.get_json()
        
        feedback_type = data.get('type')
        content = data.get('content')
        
        if not feedback_type:
            return jsonify({'code': 400, 'message': '反馈类型不能为空'}), 400
        
        if not content:
            return jsonify({'code': 400, 'message': '反馈内容不能为空'}), 400
        
        result = mobile_feedback_service.add_feedback(user_id, feedback_type, content)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'添加反馈失败: {str(e)}'}), 500


@bp.route('/<int:feedback_id>', methods=['DELETE'])
@token_required
def delete_feedback(current_user, feedback_id):
    """删除反馈"""
    try:
        user_id = current_user['id']
        result = mobile_feedback_service.delete_feedback(user_id, feedback_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'删除反馈失败: {str(e)}'}), 500

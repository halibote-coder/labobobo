"""


反馈模块路由


"""





from flask import Blueprint, request, jsonify, render_template


from config.database import BaseMySql


from common.auth.decorators import token_required


from modules.web.feedback.feedback_services import FeedbackService





bp = Blueprint('feedback', __name__, url_prefix='/feedback', template_folder='templates')


feedback_service = FeedbackService()


db = BaseMySql()








@bp.route('/index')


def index():


    """意见反馈首页"""


    return render_template('feedback.html')








@bp.route('/list', methods=['GET'])


@token_required


def get_feedback_list(current_user):


    """获取用户的反馈列表"""


    try:


        user_id = current_user['id']


        page = request.args.get('page', 1, type=int)


        per_page = request.args.get('per_page', 10, type=int)


        


        result = feedback_service.get_feedback_list(user_id, page, per_page)


        return jsonify(result)


    except Exception as e:


        print(f"获取反馈列表异常: {str(e)}")


        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500








@bp.route('/create', methods=['POST'])


@token_required


def create_feedback(current_user):


    """创建反馈"""


    try:


        data = request.get_json()


        content = data.get('content', '').strip()


        feedback_type = data.get('feedback_type', 'suggestion')


        


        if not content:


            return jsonify({'code': 400, 'message': '反馈内容不能为空'}), 400


        


        result = feedback_service.create_feedback(current_user['id'], content, feedback_type)


        return jsonify(result)


    except Exception as e:


        print(f"创建反馈异常: {str(e)}")


        return jsonify({'code': 500, 'message': f'创建失败: {str(e)}'}), 500



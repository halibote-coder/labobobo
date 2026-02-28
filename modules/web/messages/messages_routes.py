"""


PC端消息模块路由


"""





import datetime


from flask import Blueprint, request, jsonify, render_template


from config.database import BaseMySql


from common.auth.decorators import token_required


from modules.web.messages.messages_services import MessagesService





bp = Blueprint('pc_messages', __name__, url_prefix='/messages', template_folder='templates')


messages_service = MessagesService()


db = BaseMySql()








@bp.route('/index')


def index():


    """站内信页面"""


    return render_template('messages.html')








@bp.route('/listmessage', methods=['GET'])


@token_required


def get_inbox(current_user):


    """获取收件箱消息"""


    page = request.args.get('page', 1, type=int)


    per_page = request.args.get('per_page', 20, type=int)


    is_read = request.args.get('is_read', type=int)


    


    result = messages_service.get_inbox(current_user['id'], page, per_page, is_read)


    return jsonify(result)








@bp.route('/listmessage/sent', methods=['GET'])


@token_required


def get_sent(current_user):


    """获取发件箱消息"""


    page = request.args.get('page', 1, type=int)


    per_page = request.args.get('per_page', 20, type=int)


    


    result = messages_service.get_sent(current_user['id'], page, per_page)


    return jsonify(result)








@bp.route('/listmessage/unread', methods=['GET'])


@token_required


def get_unread_count(current_user):


    """获取未读消息数量"""


    result = messages_service.get_unread_count(current_user['id'])


    return jsonify(result)








@bp.route('/insertmessage', methods=['POST'])


@token_required


def send_message(current_user):


    """发送消息"""


    data = request.get_json()


    


    if not data or not data.get('receiver_id') or not data.get('subject') or not data.get('content'):


        return jsonify({


            'code': 1,


            'message': '缺少必要参数'


        }), 400


    


    receiver_id = data.get('receiver_id')


    subject = data.get('subject')


    content = data.get('content')


    


    result = messages_service.send_message(current_user['id'], receiver_id, subject, content)


    


    if result['code'] != 0:


        return jsonify(result), 400


    


    return jsonify(result)








@bp.route('/updatemessage/<int:message_id>', methods=['PUT'])


@token_required


def mark_as_read(current_user, message_id):


    """标记消息为已读"""


    result = messages_service.mark_as_read(current_user['id'], message_id)


    return jsonify(result)








@bp.route('/deletemessage/<int:message_id>', methods=['DELETE'])


@token_required


def delete_message(current_user, message_id):


    """删除消息"""


    result = messages_service.delete_message(current_user['id'], message_id)


    return jsonify(result)








@bp.route('/listmessage/<int:message_id>', methods=['GET'])


@token_required


def get_message_detail(current_user, message_id):


    """获取消息详情"""


    result = messages_service.get_message_detail(current_user['id'], message_id)


    return jsonify(result)








@bp.route('/updatemessage/read-all', methods=['PUT'])


@token_required


def mark_all_as_read(current_user):


    """标记所有未读消息为已读"""


    result = messages_service.mark_all_as_read(current_user['id'])


    return jsonify(result)








@bp.route('/deletemessage/read', methods=['DELETE'])


@token_required


def delete_all_read(current_user):


    """删除所有已读消息"""


    result = messages_service.delete_all_read(current_user['id'])


    return jsonify(result)



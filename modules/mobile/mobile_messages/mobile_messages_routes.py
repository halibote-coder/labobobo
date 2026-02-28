"""

移动端消息模块路由

"""



import datetime

from flask import Blueprint, request, jsonify, render_template

from config.database import BaseMySql

from modules.mobile.mobile_auth.mobile_auth_routes import token_required

from modules.mobile.mobile_messages.mobile_messages_services import MobileMessagesService



bp = Blueprint('mobile_messages', __name__, url_prefix='/mobile/messages', template_folder='templates')

mobile_messages_service = MobileMessagesService()

db = BaseMySql()





@bp.route('/index')

def index():

    return render_template('mobile_messages.html')





@bp.route('/insertmessage', methods=['POST'])
@token_required
def insert_message(current_user):
    try:
        data = request.get_json()

        if not data or not data.get('receiver_id') or not data.get('content'):
            return jsonify({
                'code': 400,
                'message': '缺少必要参数'
            }), 400

        receiver_id = data.get('receiver_id')
        content = data.get('content')

        result = mobile_messages_service.send_message(current_user['id'], receiver_id, content)
        
        if result['code'] != 0:
            return jsonify(result), 500
        
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'发送失败: {str(e)}'}), 500


@bp.route('/listmessage', methods=['GET'])
@token_required
def get_messages(current_user):
    try:
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('pageSize', 20, type=int)
        message_type = request.args.get('type', 'inbox')
        
        if message_type == 'inbox':
            result = mobile_messages_service.get_inbox(current_user['id'], page, page_size)
        elif message_type == 'sent':
            result = mobile_messages_service.get_sent(current_user['id'], page, page_size)
        else:
            return jsonify({'code': 400, 'message': '无效的消息类型'}), 400
        
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500


@bp.route('/listmessage/unread', methods=['GET'])
@token_required
def get_unread_count(current_user):
    try:
        result = mobile_messages_service.get_unread_count(current_user['id'])
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500


@bp.route('/listmessage/inbox', methods=['GET'])
@token_required
def get_inbox(current_user):
    try:
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('pageSize', 20, type=int)
        is_read = request.args.get('is_read', type=int)
        
        result = mobile_messages_service.get_inbox(current_user['id'], page, page_size, is_read)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500


@bp.route('/listmessage/sent', methods=['GET'])
@token_required
def get_sent(current_user):
    try:
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('pageSize', 20, type=int)
        
        result = mobile_messages_service.get_sent(current_user['id'], page, page_size)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500


@bp.route('/updatemessage/<int:message_id>', methods=['PUT'])
@token_required
def updatemessage(current_user, message_id):
    try:
        result = mobile_messages_service.mark_as_read(message_id, current_user['id'])
        
        if result['code'] != 0:
            return jsonify(result), 404
        
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'操作失败: {str(e)}'}), 500


@bp.route('/deletemessage/<int:message_id>', methods=['DELETE'])
@token_required
def deletemessage(current_user, message_id):
    try:
        result = mobile_messages_service.delete_message(message_id, current_user['id'])
        
        if result['code'] != 0:
            return jsonify(result), result['code']
        
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'删除失败: {str(e)}'}), 500


@bp.route('/deletemessage/clear-read', methods=['DELETE'])
@token_required
def clear_read_messages(current_user):
    try:
        result = mobile_messages_service.clear_read_messages(current_user['id'])
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'清空失败: {str(e)}'}), 500


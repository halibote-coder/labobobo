"""
移动端好友模块路由
"""
import datetime
from flask import Blueprint, request, jsonify, render_template
from config.database import BaseMySql
from common.auth.decorators import token_required
from modules.mobile.mobile_friends.mobile_friends_services import MobileFriendsService

bp = Blueprint('mobile_friends', __name__, url_prefix='/mobile/friends', template_folder='templates')
mobile_friends_service = MobileFriendsService()
db = BaseMySql()


@bp.route('/index')
def index():
    """手机端好友首页"""
    return render_template('mobile_friends.html')


@bp.route('/listfriend', methods=['GET'])
@token_required
def get_friend_list(current_user):
    try:
        user_id = current_user['id']
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('pageSize', 20, type=int)

        result = mobile_friends_service.get_friend_list(user_id, page, page_size)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500


@bp.route('/list', methods=['GET'])
@token_required
def get_friend_list_alias(current_user):
    """获取好友列表（别名路由）"""
    return get_friend_list(current_user)


@bp.route('/insertfriendrequest', methods=['POST'])
@token_required
def insertfriendrequest(current_user):
    try:
        user_id = current_user['id']
        data = request.get_json()

        if not data:
            return jsonify({'code': 400, 'message': '请求数据不能为空'}), 400

        friend_id = data.get('friend_id')
        message = data.get('message', '').strip()

        if not friend_id:
            return jsonify({'code': 400, 'message': '好友ID不能为空'}), 400

        result = mobile_friends_service.send_friend_request(user_id, friend_id, message)

        if result['code'] != 0:
            return jsonify(result), 400

        if result.get('data') is None or result['data'].get('request_id') is None:
            return jsonify({'code': 500, 'message': '请求ID获取失败'}), 500

        request_id = result['data']['request_id']

        sender = db.select_one('users', fields=['username', 'avatar'], where='id = %s', where_params=(user_id,))
        sender_name = sender.get('username', '用户')
        message_content = f'{sender_name} 请求添加您为好友'
        if message:
            message_content += f'，附言：{message}'

        notification = {
            'sender_id': user_id,
            'receiver_id': friend_id,
            'subject': '好友申请',
            'content': message_content,
            'is_read': 0,
            'is_deleted_by_sender': 0,
            'is_deleted_by_receiver': 0,
            'created_at': datetime.datetime.now()
        }
        db.insert('messages', notification)

        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'发送失败: {str(e)}'}), 500


@bp.route('/listfriendstatus/<int:friend_id>', methods=['GET'])
@token_required
def check_friend_status(current_user, friend_id):
    try:
        user_id = current_user['id']
        result = mobile_friends_service.check_friend_status(user_id, friend_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'检查失败: {str(e)}'}), 500


@bp.route('/deletefriend/<int:friend_id>', methods=['DELETE'])
@token_required
def delete_friend(current_user, friend_id):
    try:
        user_id = current_user['id']
        result = mobile_friends_service.delete_friend(user_id, friend_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'删除失败: {str(e)}'}), 500


@bp.route('/listfriendrequest', methods=['GET'])
@token_required
def get_friend_requests(current_user):
    try:
        user_id = current_user['id']
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('pageSize', 20, type=int)

        result = mobile_friends_service.get_friend_requests(user_id, page, page_size)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500


@bp.route('/updatefriendrequest/<int:request_id>', methods=['PUT'])
@token_required
def handle_friend_request(current_user, request_id):
    try:
        user_id = current_user['id']
        data = request.get_json()

        if not data:
            return jsonify({'code': 400, 'message': '请求数据不能为空'}), 400

        action = data.get('action', '').strip().lower()

        if action not in ['accept', 'reject']:
            return jsonify({'code': 400, 'message': '操作类型无效'}), 400

        result = mobile_friends_service.handle_friend_request(user_id, request_id, action)

        if result['code'] != 0:
            return jsonify(result), 400

        if action == 'accept':
            friend_request = db.select_one('user_friends', where='id = %s', where_params=(request_id,))
            sender = db.select_one('users', fields=['username'], where='id = %s', where_params=(friend_request['user_id'],))
            sender_name = sender.get('username', '用户') if sender else '用户'

            notification = {
                'sender_id': user_id,
                'receiver_id': friend_request['user_id'],
                'subject': '好友申请已通过',
                'content': f'{sender_name}，您的好友申请已通过',
                'is_read': 0,
                'is_deleted_by_sender': 0,
                'is_deleted_by_receiver': 0,
                'created_at': datetime.datetime.now()
            }
            db.insert('messages', notification)

        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'处理失败: {str(e)}'}), 500

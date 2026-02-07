# mobilemessages.py - 手机端私信API
import datetime
from flask import Blueprint, request, jsonify, render_template
from core.config import BaseMySql
from frontend.mobileauth import token_required

app = Blueprint('mobilemessages', __name__, url_prefix='/mobilemessages')
db = BaseMySql()


@app.route('/index')
def index():
    return render_template('mobile_messages.html')


@app.route('/send', methods=['POST'])
@token_required
def send_message(current_user):
    try:
        data = request.get_json()

        if not data or not data.get('receiver_id') or not data.get('content'):
            return jsonify({
                'code': 400,
                'message': '缺少必要参数'
            }), 400

        receiver_id = data.get('receiver_id')
        content = data.get('content')

        if receiver_id == current_user['id']:
            return jsonify({
                'code': 400,
                'message': '不能给自己发送消息'
            }), 400

        new_message = {
            'sender_id': current_user['id'],
            'receiver_id': receiver_id,
            'subject': '',
            'content': content,
            'is_read': 0,
            'is_deleted_by_sender': 0,
            'is_deleted_by_receiver': 0,
            'created_at': datetime.datetime.now()
        }

        message_id = db.insert('messages', new_message)

        if message_id:
            new_message['id'] = message_id
            return jsonify({
                'code': 0,
                'message': '发送成功',
                'data': new_message
            })
        else:
            return jsonify({
                'code': 500,
                'message': '发送失败'
            }), 500
    except Exception as e:
        print(f"发送消息异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'发送失败: {str(e)}'}), 500


@app.route('/unread', methods=['GET'])
@token_required
def get_unread_count(current_user):
    try:
        count = db.count('messages', 'receiver_id = %s AND is_read = 0 AND is_deleted_by_receiver = 0', (current_user['id'],))

        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'unread_count': count
            }
        })
    except Exception as e:
        print(f"获取未读消息数量异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500


@app.route('/inbox', methods=['GET'])
@token_required
def get_inbox(current_user):
    try:
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('pageSize', 20, type=int)
        is_read = request.args.get('is_read', type=int)
        offset = (page - 1) * page_size

        where_clause = 'receiver_id = %s AND is_deleted_by_receiver = 0'
        where_params = [current_user['id']]

        if is_read is not None:
            where_clause += ' AND is_read = %s'
            where_params.append(is_read)

        messages = db.select('messages', where=where_clause, where_params=tuple(where_params),
                          order_by='created_at DESC',
                          limit=page_size,
                          offset=offset)

        for message in messages:
            sender = db.select_one('users', where='id = %s', where_params=(message['sender_id'],))
            if sender:
                message['sender_name'] = sender.get('username', '')
                message['sender_avatar'] = sender.get('avatar', '')
            else:
                message['sender_name'] = '未知用户'
                message['sender_avatar'] = ''

            if message.get('created_at'):
                if hasattr(message['created_at'], 'strftime'):
                    message['created_at'] = message['created_at'].strftime('%Y-%m-%d %H:%M:%S')

        total = db.count('messages', where_clause, tuple(where_params))
        has_more = len(messages) == page_size and (page * page_size) < total

        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'messages': [message for message in messages],
                'has_more': has_more,
                'total': total
            }
        })
    except Exception as e:
        print(f"获取收件箱异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500


@app.route('/sent', methods=['GET'])
@token_required
def get_sent(current_user):
    try:
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('pageSize', 20, type=int)
        offset = (page - 1) * page_size

        messages = db.select('messages', where='sender_id = %s AND is_deleted_by_sender = 0', where_params=(current_user['id'],),
                          order_by='created_at DESC',
                          limit=page_size,
                          offset=offset)

        for message in messages:
            receiver = db.select_one('users', where='id = %s', where_params=(message['receiver_id'],))
            if receiver:
                message['receiver_name'] = receiver.get('username', '')
                message['receiver_avatar'] = receiver.get('avatar', '')
            else:
                message['receiver_name'] = '未知用户'
                message['receiver_avatar'] = ''

            if message.get('created_at'):
                if hasattr(message['created_at'], 'strftime'):
                    message['created_at'] = message['created_at'].strftime('%Y-%m-%d %H:%M:%S')

        total = db.count('messages', 'sender_id = %s AND is_deleted_by_sender = 0', (current_user['id'],))
        has_more = len(messages) == page_size and (page * page_size) < total

        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'messages': [message for message in messages],
                'has_more': has_more,
                'total': total
            }
        })
    except Exception as e:
        print(f"获取发件箱异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500


@app.route('/read/<int:message_id>', methods=['PUT'])
@token_required
def mark_as_read(current_user, message_id):
    try:
        message = db.select_one('messages', where='id = %s AND receiver_id = %s', where_params=(message_id, current_user['id']))
        
        if not message:
            return jsonify({
                'code': 404,
                'message': '消息不存在'
            }), 404

        db.update('messages', 
                 {'is_read': 1, 'read_at': datetime.datetime.now()},
                 'id = %s AND receiver_id = %s',
                 (message_id, current_user['id']))

        return jsonify({
            'code': 0,
            'message': '标记成功'
        })
    except Exception as e:
        print(f"标记已读异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'操作失败: {str(e)}'}), 500


@app.route('/delete/<int:message_id>', methods=['DELETE'])
@token_required
def delete_message(current_user, message_id):
    try:
        message = db.select_one('messages', where='id = %s', where_params=(message_id,))
        
        if not message:
            return jsonify({
                'code': 404,
                'message': '消息不存在'
            }), 404

        if message['sender_id'] == current_user['id']:
            db.update('messages', {'is_deleted_by_sender': 1}, 'id = %s', (message_id,))
        elif message['receiver_id'] == current_user['id']:
            db.update('messages', {'is_deleted_by_receiver': 1}, 'id = %s', (message_id,))
        else:
            return jsonify({
                'code': 403,
                'message': '无权删除此消息'
            }), 403

        return jsonify({
            'code': 0,
            'message': '删除成功'
        })
    except Exception as e:
        print(f"删除消息异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'删除失败: {str(e)}'}), 500


@app.route('/clear-read', methods=['DELETE'])
@token_required
def clear_read_messages(current_user):
    try:
        db.update('messages', 
                 {'is_deleted_by_receiver': 1},
                 'receiver_id = %s AND is_read = 1 AND is_deleted_by_receiver = 0',
                 (current_user['id'],))

        return jsonify({
            'code': 0,
            'message': '清空成功'
        })
    except Exception as e:
        print(f"清空已读消息异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'清空失败: {str(e)}'}), 500

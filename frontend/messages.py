import datetime

from flask import Blueprint, request, jsonify, render_template

from core.config import BaseMySql
from frontend.auth import token_required

app = Blueprint('messages', __name__, url_prefix='/messages')
db = BaseMySql()


@app.route('/index')
def index():
    """站内信页面"""
    return render_template('messages.html')


@app.route('/inbox', methods=['GET'])
@token_required
def get_inbox(current_user):
    """获取收件箱消息"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    is_read = request.args.get('is_read', type=int)
    
    if page < 1:
        page = 1
    if per_page < 1 or per_page > 100:
        per_page = 20
    
    offset = (page - 1) * per_page
    
    where_conditions = ['m.receiver_id = %s', 'm.is_deleted_by_receiver = 0']
    params = [current_user['id']]
    
    if is_read is not None:
        where_conditions.append('m.is_read = %s')
        params.append(is_read)
    
    where_clause = ' AND '.join(where_conditions)
    
    messages = db.query(
        f'''SELECT m.*, u.username as sender_name, u.avatar as sender_avatar 
           FROM messages m 
           LEFT JOIN users u ON m.sender_id = u.id 
           WHERE {where_clause}
           ORDER BY m.created_at DESC 
           LIMIT %s OFFSET %s''',
        params + [per_page, offset]
    )
    
    total_count = db.count('messages', where_clause, tuple(params))
    has_more = page * per_page < total_count
    
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': {
            'messages': messages,
            'total': total_count,
            'page': page,
            'per_page': per_page,
            'has_more': has_more
        }
    })


@app.route('/sent', methods=['GET'])
@token_required
def get_sent(current_user):
    """获取发件箱消息"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    if page < 1:
        page = 1
    if per_page < 1 or per_page > 100:
        per_page = 20
    
    offset = (page - 1) * per_page
    
    messages = db.query(
        '''SELECT m.*, u.username as receiver_name, u.avatar as receiver_avatar 
           FROM messages m 
           LEFT JOIN users u ON m.receiver_id = u.id 
           WHERE m.sender_id = %s AND m.is_deleted_by_sender = 0 
           ORDER BY m.created_at DESC 
           LIMIT %s OFFSET %s''',
        (current_user['id'], per_page, offset)
    )
    
    total_count = db.count('messages', 'sender_id = %s AND is_deleted_by_sender = 0', (current_user['id'],))
    has_more = page * per_page < total_count
    
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': {
            'messages': messages,
            'total': total_count,
            'page': page,
            'per_page': per_page,
            'has_more': has_more
        }
    })


@app.route('/unread', methods=['GET'])
@token_required
def get_unread_count(current_user):
    """获取未读消息数量"""
    count = db.count('messages', 'receiver_id = %s AND is_read = 0 AND is_deleted_by_receiver = 0', (current_user['id'],))
    
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': {
            'unread_count': count
        }
    })


@app.route('/send', methods=['POST'])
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
    
    if receiver_id == current_user['id']:
        return jsonify({
            'code': 1,
            'message': '不能给自己发送消息'
        }), 400
    
    new_message = {
        'sender_id': current_user['id'],
        'receiver_id': receiver_id,
        'subject': subject,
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
            'code': 1,
            'message': '发送失败'
        }), 500


@app.route('/read/<int:message_id>', methods=['PUT'])
@token_required
def mark_as_read(current_user, message_id):
    """标记消息为已读"""
    message = db.query_one('SELECT * FROM messages WHERE id = %s', (message_id,))
    
    if not message:
        return jsonify({
            'code': 1,
            'message': '消息不存在'
        }), 404
    
    if message['receiver_id'] != current_user['id']:
        return jsonify({
            'code': 1,
            'message': '无权操作此消息'
        }), 403
    
    db.update('messages', 
             {'is_read': 1, 'read_at': datetime.datetime.now()}, 
             where='id = %s', 
             where_params=(message_id,))
    
    return jsonify({
        'code': 0,
        'message': '标记成功'
    })


@app.route('/delete/<int:message_id>', methods=['DELETE'])
@token_required
def delete_message(current_user, message_id):
    """删除消息"""
    message = db.query_one('SELECT * FROM messages WHERE id = %s', (message_id,))
    
    if not message:
        return jsonify({
            'code': 1,
            'message': '消息不存在'
        }), 404
    
    if message['sender_id'] == current_user['id']:
        db.update('messages', 
                 {'is_deleted_by_sender': 1}, 
                 where='id = %s', 
                 where_params=(message_id,))
    elif message['receiver_id'] == current_user['id']:
        db.update('messages', 
                 {'is_deleted_by_receiver': 1}, 
                 where='id = %s', 
                 where_params=(message_id,))
    else:
        return jsonify({
            'code': 1,
            'message': '无权操作此消息'
        }), 403
    
    return jsonify({
        'code': 0,
        'message': '删除成功'
    })


@app.route('/detail/<int:message_id>', methods=['GET'])
@token_required
def get_message_detail(current_user, message_id):
    """获取消息详情"""
    message = db.query_one(
        '''SELECT m.*, 
           sender.username as sender_name, 
           sender.avatar as sender_avatar,
           receiver.username as receiver_name,
           receiver.avatar as receiver_avatar
           FROM messages m 
           LEFT JOIN users sender ON m.sender_id = sender.id 
           LEFT JOIN users receiver ON m.receiver_id = receiver.id 
           WHERE m.id = %s''',
        (message_id,)
    )
    
    if not message:
        return jsonify({
            'code': 1,
            'message': '消息不存在'
        }), 404
    
    if message['sender_id'] != current_user['id'] and message['receiver_id'] != current_user['id']:
        return jsonify({
            'code': 1,
            'message': '无权查看此消息'
        }), 403
    
    if message['receiver_id'] == current_user['id'] and message['is_read'] == 0:
        db.update('messages', 
                 {'is_read': 1, 'read_at': datetime.datetime.now()}, 
                 where='id = %s', 
                 where_params=(message_id,))
    
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': message
    })


@app.route('/read-all', methods=['PUT'])
@token_required
def mark_all_as_read(current_user):
    """标记所有未读消息为已读"""
    affected_rows = db.update('messages',
                             {'is_read': 1, 'read_at': datetime.datetime.now()},
                             where='receiver_id = %s AND is_read = 0 AND is_deleted_by_receiver = 0',
                             where_params=(current_user['id'],))
    
    return jsonify({
        'code': 0,
        'message': f'已标记 {affected_rows} 条消息为已读',
        'data': {
            'affected_count': affected_rows
        }
    })


@app.route('/delete-read', methods=['DELETE'])
@token_required
def delete_all_read(current_user):
    """删除所有已读消息"""
    affected_rows = db.update('messages',
                             {'is_deleted_by_receiver': 1},
                             where='receiver_id = %s AND is_read = 1 AND is_deleted_by_receiver = 0',
                             where_params=(current_user['id'],))
    
    return jsonify({
        'code': 0,
        'message': f'已删除 {affected_rows} 条已读消息',
        'data': {
            'affected_count': affected_rows
        }
    })
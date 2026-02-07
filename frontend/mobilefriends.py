# mobilefriends.py - 手机端好友API
import datetime
from flask import Blueprint, request, jsonify, render_template
from core.config import BaseMySql
from frontend.mobileauth import token_required

app = Blueprint('mobilefriends', __name__, url_prefix='/mobilefriends')
db = BaseMySql()

@app.route('/index')
def index():
    """手机端好友首页"""
    return render_template('mobile_friends.html')


@app.route('/list', methods=['GET'])
@token_required
def get_friend_list(current_user):
    try:
        user_id = current_user['id']
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('pageSize', 20, type=int)
        offset = (page - 1) * page_size

        query = '''
                SELECT u.id,
                       u.username,
                       u.avatar,
                       u.bio,
                       u.location,
                       uf.status,
                       uf.created_at as friend_since
                FROM user_friends uf
                         JOIN users u ON (uf.user_id = u.id OR uf.friend_id = u.id)
                WHERE (uf.user_id = %s OR uf.friend_id = %s)
                  AND u.id != %s
                  AND uf.status = 'accepted'
                ORDER BY uf.created_at DESC
                    LIMIT %s
                OFFSET %s
                '''

        friends = db.query(query, (user_id, user_id, user_id, page_size, offset))

        count_query = '''
                      SELECT COUNT(*) as total
                      FROM user_friends uf
                      JOIN users u ON (uf.user_id = u.id OR uf.friend_id = u.id)
                      WHERE (uf.user_id = %s OR uf.friend_id = %s)
                        AND u.id != %s
                        AND uf.status = 'accepted'
                      '''

        total_result = db.query_one(count_query, (user_id, user_id, user_id))
        total = total_result['total'] if total_result else 0

        has_more = len(friends) == page_size and (page * page_size) < total

        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'friends': friends,
                'has_more': has_more,
                'total': total
            }
        })
    except Exception as e:
        print(f"获取好友列表异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500


@app.route('/request', methods=['POST'])
@token_required
def send_friend_request(current_user):
    try:
        user_id = current_user['id']
        data = request.get_json()

        if not data:
            return jsonify({'code': 400, 'message': '请求数据不能为空'}), 400

        friend_id = data.get('friend_id')
        message = data.get('message', '').strip()

        if not friend_id:
            return jsonify({'code': 400, 'message': '好友ID不能为空'}), 400

        if user_id == friend_id:
            return jsonify({'code': 400, 'message': '不能添加自己为好友'}), 400

        friend = db.query_one('SELECT id FROM users WHERE id = %s', (friend_id,))
        if not friend:
            return jsonify({'code': 404, 'message': '用户不存在'}), 404

        existing_friend = db.query_one('''
                                       SELECT id, status
                                       FROM user_friends
                                       WHERE (user_id = %s AND friend_id = %s)
                                          OR (user_id = %s AND friend_id = %s)
                                       ''', (user_id, friend_id, friend_id, user_id))

        if existing_friend:
            if existing_friend['status'] == 'accepted':
                return jsonify({'code': 400, 'message': '你们已经是好友了'}), 400
            elif existing_friend['status'] == 'pending':
                return jsonify({'code': 400, 'message': '好友请求已发送，等待对方验证'}), 400

        request_data = {
            'user_id': user_id,
            'friend_id': friend_id,
            'status': 'pending',
            'message': message,
            'created_at': datetime.datetime.now(),
            'updated_at': datetime.datetime.now()
        }

        request_id = db.insert('user_friends', request_data)
        request_data['id'] = request_id

        sender = db.query_one('SELECT username, avatar FROM users WHERE id = %s', (user_id,))
        request_data['sender'] = sender

        return jsonify({
            'code': 0,
            'message': '好友请求已发送',
            'data': request_data
        })
    except Exception as e:
        print(f"发送好友请求异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'发送失败: {str(e)}'}), 500


@app.route('/status/<int:friend_id>', methods=['GET'])
@token_required
def check_friend_status(current_user, friend_id):
    try:
        user_id = current_user['id']

        if user_id == friend_id:
            return jsonify({
                'code': 0,
                'data': {
                    'status': 'self',
                    'is_friend': True
                }
            })

        query = '''
                SELECT status
                FROM user_friends
                WHERE (user_id = %s AND friend_id = %s)
                   OR (user_id = %s AND friend_id = %s)
                '''

        friend_status = db.query_one(query, (user_id, friend_id, friend_id, user_id))

        if friend_status:
            status = friend_status['status']
            is_friend = status == 'accepted'
        else:
            status = 'none'
            is_friend = False

        return jsonify({
            'code': 0,
            'data': {
                'status': status,
                'is_friend': is_friend
            }
        })
    except Exception as e:
        print(f"检查好友状态异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'检查失败: {str(e)}'}), 500


@app.route('/delete/<int:friend_id>', methods=['DELETE'])
@token_required
def delete_friend(current_user, friend_id):
    try:
        user_id = current_user['id']

        if user_id == friend_id:
            return jsonify({'code': 400, 'message': '不能删除自己'}), 400

        friend = db.query_one('''
                              SELECT id
                              FROM user_friends
                              WHERE ((user_id = %s AND friend_id = %s)
                                  OR (user_id = %s AND friend_id = %s))
                                AND status = 'accepted'
                              ''', (user_id, friend_id, friend_id, user_id))

        if not friend:
            return jsonify({'code': 404, 'message': '好友关系不存在'}), 404

        db.delete_one('user_friends', where='''
            ((user_id = %s AND friend_id = %s)
             OR (user_id = %s AND friend_id = %s))
        ''', where_params=(user_id, friend_id, friend_id, user_id))

        return jsonify({
            'code': 0,
            'message': '好友删除成功'
        })
    except Exception as e:
        print(f"删除好友异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'删除失败: {str(e)}'}), 500

import datetime
import os
import json
from flask import Blueprint, request, jsonify, render_template
from core.config import BaseMySql
from frontend.auth import token_required

app = Blueprint('friends', __name__, url_prefix='/friends')
db = BaseMySql()

@app.route('/index')
def index():
    """首页"""
    return render_template('friends.html')

# 获取好友列表
@app.route('/list', methods=['GET'])
@token_required
def get_friend_list(current_user):
    """获取好友列表"""
    try:
        user_id = current_user['id']
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('pageSize', 20, type=int)
        offset = (page - 1) * page_size

        # 查询好友列表
        query = '''
                SELECT u.id, \
                       u.username, \
                       u.avatar, \
                       u.bio, \
                       u.location,
                       uf.status, \
                       uf.created_at                             as friend_since,
                       (SELECT COUNT(*) \
                        FROM user_friends
                        WHERE (user_id = u.id OR friend_id = u.id)
                          AND status = 'accepted'
                          AND id IN (SELECT id \
                                     FROM user_friends
                                     WHERE (user_id = %s OR friend_id = %s) \
                                       AND status = 'accepted')) as mutual_friends
                FROM user_friends uf
                         JOIN users u ON (uf.user_id = u.id OR uf.friend_id = u.id)
                WHERE (uf.user_id = %s OR uf.friend_id = %s)
                  AND u.id != %s
                  AND uf.status = 'accepted'
                ORDER BY uf.created_at DESC
                    LIMIT %s
                OFFSET %s \
                '''

        friends = db.query(query, (user_id, user_id, user_id, user_id, user_id, page_size, offset))

        return jsonify({
            'code': 0,
            'message': '获取成功',
            'data': friends,
            'has_more': len(friends) == page_size
        })
    except Exception as e:
        print(f"获取好友列表异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500


# 发送好友请求
@app.route('/request', methods=['POST'])
@token_required
def send_friend_request(current_user):
    """发送好友请求"""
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

        # 检查目标用户是否存在
        friend = db.query_one('SELECT id FROM users WHERE id = %s', (friend_id,))
        if not friend:
            return jsonify({'code': 404, 'message': '用户不存在'}), 404

        # 检查是否已经是好友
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

        # 创建好友请求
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

        # 获取发送者信息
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


# 获取好友请求列表
@app.route('/requests', methods=['GET'])
@token_required
def get_friend_requests(current_user):
    """获取收到的好友请求列表"""
    try:
        user_id = current_user['id']
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('pageSize', 20, type=int)
        offset = (page - 1) * page_size

        # 查询收到的请求
        query = '''
                SELECT uf.*, u.username, u.avatar, u.email, u.bio
                FROM user_friends uf
                         JOIN users u ON uf.user_id = u.id
                WHERE uf.friend_id = %s
                  AND uf.status = 'pending'
                ORDER BY uf.created_at DESC
                    LIMIT %s
                OFFSET %s \
                '''

        requests = db.query(query, (user_id, page_size, offset))

        return jsonify({
            'code': 0,
            'message': '获取成功',
            'data': requests,
            'has_more': len(requests) == page_size
        })
    except Exception as e:
        print(f"获取好友请求列表异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500


# 处理好友请求
@app.route('/request/<int:request_id>', methods=['PUT'])
@token_required
def handle_friend_request(current_user, request_id):
    """处理好友请求（接受/拒绝）"""
    try:
        user_id = current_user['id']
        data = request.get_json()

        if not data:
            return jsonify({'code': 400, 'message': '请求数据不能为空'}), 400

        action = data.get('action', '').strip().lower()  # accept 或 reject

        if action not in ['accept', 'reject']:
            return jsonify({'code': 400, 'message': '操作类型无效'}), 400

        # 检查请求是否存在
        friend_request = db.query_one('''
                                      SELECT *
                                      FROM user_friends
                                      WHERE id = %s
                                        AND friend_id = %s
                                        AND status = 'pending'
                                      ''', (request_id, user_id))

        if not friend_request:
            return jsonify({'code': 404, 'message': '好友请求不存在'}), 404

        if action == 'accept':
            # 接受好友请求
            update_data = {
                'status': 'accepted',
                'updated_at': datetime.datetime.now()
            }
            db.update('user_friends', update_data, where='id = %s', where_params=(request_id,))

            message = '好友请求已接受'
        else:
            # 拒绝好友请求
            update_data = {
                'status': 'rejected',
                'updated_at': datetime.datetime.now()
            }
            db.update('user_friends', update_data, where='id = %s', where_params=(request_id,))

            message = '好友请求已拒绝'

        return jsonify({
            'code': 0,
            'message': message,
            'data': {
                'request_id': request_id,
                'status': action
            }
        })
    except Exception as e:
        print(f"处理好友请求异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'处理失败: {str(e)}'}), 500


# 检查好友状态
@app.route('/status/<int:friend_id>', methods=['GET'])
@token_required
def check_friend_status(current_user, friend_id):
    """检查好友状态"""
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

        # 检查好友关系
        query = '''
                SELECT status \
                FROM user_friends
                WHERE (user_id = %s AND friend_id = %s)
                   OR (user_id = %s AND friend_id = %s) \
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


# 删除好友
@app.route('/delete/<int:friend_id>', methods=['DELETE'])
@token_required
def delete_friend(current_user, friend_id):
    """删除好友"""
    try:
        user_id = current_user['id']

        if user_id == friend_id:
            return jsonify({'code': 400, 'message': '不能删除自己'}), 400

        # 检查是否是好友
        friend = db.query_one('''
                              SELECT id
                              FROM user_friends
                              WHERE ((user_id = %s AND friend_id = %s)
                                  OR (user_id = %s AND friend_id = %s))
                                AND status = 'accepted'
                              ''', (user_id, friend_id, friend_id, user_id))

        if not friend:
            return jsonify({'code': 404, 'message': '好友关系不存在'}), 404

        # 删除好友关系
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


# 获取推荐好友
@app.route('/recommendations', methods=['GET'])
@token_required
def get_friend_recommendations(current_user):
    """获取推荐好友列表"""
    try:
        user_id = current_user['id']
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('pageSize', 20, type=int)
        offset = (page - 1) * page_size

        # 推荐逻辑：推荐好友的好友，但不是当前用户的好友
        query = '''
                SELECT u.id, \
                       u.username, \
                       u.avatar, \
                       u.bio, \
                       u.location, \
                       COUNT(DISTINCT f2.user_id) as mutual_friends
                FROM users u
                         JOIN user_friends f1 ON (f1.user_id = u.id OR f1.friend_id = u.id)
                         JOIN user_friends f2 ON (f2.user_id = f1.user_id OR f2.friend_id = f1.user_id)
                WHERE u.id != %s
                  AND u.id NOT IN (
                    SELECT CASE
                    WHEN user_id = %s THEN friend_id
                    ELSE user_id
                    END
                    FROM user_friends
                    WHERE user_id = %s \
                   OR friend_id = %s
                    )
                  AND f2.user_id = %s
                  AND f1.status = 'accepted'
                  AND f2.status = 'accepted'
                GROUP BY u.id, u.username, u.avatar, u.bio, u.location
                ORDER BY mutual_friends DESC
                    LIMIT %s
                OFFSET %s \
                '''

        recommendations = db.query(query, (
            user_id, user_id, user_id, user_id, user_id,
            page_size, offset
        ))

        return jsonify({
            'code': 0,
            'message': '获取成功',
            'data': recommendations,
            'has_more': len(recommendations) == page_size
        })
    except Exception as e:
        print(f"获取推荐好友异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500


# 获取好友分组
@app.route('/groups', methods=['GET'])
@token_required
def get_friend_groups(current_user):
    """获取好友分组"""
    try:
        user_id = current_user['id']

        # 查询分组
        query = '''
                SELECT fg.*,
                       COUNT(ufg.user_id) as friend_count
                FROM friend_groups fg
                         LEFT JOIN user_friend_groups ufg ON fg.id = ufg.group_id
                WHERE fg.user_id = %s
                GROUP BY fg.id, fg.name, fg.description, fg.created_at, fg.updated_at
                ORDER BY fg.created_at DESC \
                '''

        groups = db.query(query, (user_id,))

        return jsonify({
            'code': 0,
            'message': '获取成功',
            'data': groups
        })
    except Exception as e:
        print(f"获取好友分组异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500


# 创建好友分组
@app.route('/group', methods=['POST'])
@token_required
def create_friend_group(current_user):
    """创建好友分组"""
    try:
        user_id = current_user['id']
        data = request.get_json()

        if not data:
            return jsonify({'code': 400, 'message': '请求数据不能为空'}), 400

        name = data.get('name', '').strip()
        description = data.get('description', '').strip()

        if not name:
            return jsonify({'code': 400, 'message': '分组名称不能为空'}), 400

        # 检查分组是否已存在
        existing_group = db.query_one(
            'SELECT id FROM friend_groups WHERE user_id = %s AND name = %s',
            (user_id, name)
        )
        if existing_group:
            return jsonify({'code': 400, 'message': '分组名称已存在'}), 400

        # 创建分组
        group_data = {
            'user_id': user_id,
            'name': name,
            'description': description,
            'created_at': datetime.datetime.now(),
            'updated_at': datetime.datetime.now()
        }

        group_id = db.insert('friend_groups', group_data)
        group_data['id'] = group_id
        group_data['friend_count'] = 0

        return jsonify({
            'code': 0,
            'message': '分组创建成功',
            'data': group_data
        })
    except Exception as e:
        print(f"创建好友分组异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'创建失败: {str(e)}'}), 500


# 更新好友分组
@app.route('/group/<int:group_id>', methods=['PUT'])
@token_required
def update_friend_group(current_user, group_id):
    """更新好友分组"""
    try:
        user_id = current_user['id']
        data = request.get_json()

        if not data:
            return jsonify({'code': 400, 'message': '请求数据不能为空'}), 400

        # 检查分组是否存在
        group = db.query_one(
            'SELECT * FROM friend_groups WHERE id = %s AND user_id = %s',
            (group_id, user_id)
        )
        if not group:
            return jsonify({'code': 404, 'message': '分组不存在'}), 404

        # 准备更新数据
        update_data = {
            'updated_at': datetime.datetime.now()
        }

        if 'name' in data and data['name'].strip():
            update_data['name'] = data['name'].strip()

            # 检查分组名是否重复
            existing_group = db.query_one(
                'SELECT id FROM friend_groups WHERE user_id = %s AND name = %s AND id != %s',
                (user_id, update_data['name'], group_id)
            )
            if existing_group:
                return jsonify({'code': 400, 'message': '分组名称已存在'}), 400

        if 'description' in data:
            update_data['description'] = data['description'].strip()

        # 更新分组
        db.update('friend_groups', update_data, where='id = %s AND user_id = %s',
                  where_params=(group_id, user_id))

        update_data['id'] = group_id

        return jsonify({
            'code': 0,
            'message': '分组更新成功',
            'data': update_data
        })
    except Exception as e:
        print(f"更新好友分组异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'更新失败: {str(e)}'}), 500


# 删除好友分组
@app.route('/group/<int:group_id>', methods=['DELETE'])
@token_required
def delete_friend_group(current_user, group_id):
    """删除好友分组"""
    try:
        user_id = current_user['id']

        # 检查分组是否存在
        group = db.query_one(
            'SELECT * FROM friend_groups WHERE id = %s AND user_id = %s',
            (group_id, user_id)
        )
        if not group:
            return jsonify({'code': 404, 'message': '分组不存在'}), 404

        # 删除分组关联
        db.delete_one('user_friend_groups', where='group_id = %s', where_params=(group_id,))

        # 删除分组
        db.delete_one('friend_groups', where='id = %s AND user_id = %s',
                      where_params=(group_id, user_id))

        return jsonify({
            'code': 0,
            'message': '分组删除成功'
        })
    except Exception as e:
        print(f"删除好友分组异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'删除失败: {str(e)}'}), 500


# 将好友添加到分组
@app.route('/group/<int:group_id>/add/<int:friend_id>', methods=['POST'])
@token_required
def add_friend_to_group(current_user, group_id, friend_id):
    """将好友添加到分组"""
    try:
        user_id = current_user['id']

        # 检查分组是否存在
        group = db.query_one(
            'SELECT * FROM friend_groups WHERE id = %s AND user_id = %s',
            (group_id, user_id)
        )
        if not group:
            return jsonify({'code': 404, 'message': '分组不存在'}), 404

        # 检查是否是好友
        friend = db.query_one('''
                              SELECT id
                              FROM user_friends
                              WHERE ((user_id = %s AND friend_id = %s)
                                  OR (user_id = %s AND friend_id = %s))
                                AND status = 'accepted'
                              ''', (user_id, friend_id, friend_id, user_id))

        if not friend:
            return jsonify({'code': 400, 'message': '只能将好友添加到分组'}), 400

        # 检查是否已在分组中
        existing = db.query_one(
            'SELECT id FROM user_friend_groups WHERE group_id = %s AND user_id = %s',
            (group_id, friend_id)
        )
        if existing:
            return jsonify({'code': 400, 'message': '好友已在分组中'}), 400

        # 添加到分组
        data = {
            'group_id': group_id,
            'user_id': friend_id,
            'created_at': datetime.datetime.now()
        }

        db.insert('user_friend_groups', data)

        return jsonify({
            'code': 0,
            'message': '好友已添加到分组'
        })
    except Exception as e:
        print(f"添加好友到分组异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'添加失败: {str(e)}'}), 500


# 从分组中移除好友
@app.route('/group/<int:group_id>/remove/<int:friend_id>', methods=['DELETE'])
@token_required
def remove_friend_from_group(current_user, group_id, friend_id):
    """从分组中移除好友"""
    try:
        user_id = current_user['id']

        # 检查分组是否存在
        group = db.query_one(
            'SELECT * FROM friend_groups WHERE id = %s AND user_id = %s',
            (group_id, user_id)
        )
        if not group:
            return jsonify({'code': 404, 'message': '分组不存在'}), 404

        # 从分组中移除
        db.delete_one('user_friend_groups', where='group_id = %s AND user_id = %s',
                      where_params=(group_id, friend_id))

        return jsonify({
            'code': 0,
            'message': '好友已从分组中移除'
        })
    except Exception as e:
        print(f"从分组中移除好友异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'移除失败: {str(e)}'}), 500


# 获取分组中的好友
@app.route('/group/<int:group_id>/friends', methods=['GET'])
@token_required
def get_group_friends(current_user, group_id):
    """获取分组中的好友"""
    try:
        user_id = current_user['id']

        # 检查分组是否存在
        group = db.query_one(
            'SELECT * FROM friend_groups WHERE id = %s AND user_id = %s',
            (group_id, user_id)
        )
        if not group:
            return jsonify({'code': 404, 'message': '分组不存在'}), 404

        # 查询分组中的好友
        query = '''
                SELECT u.id, u.username, u.avatar, u.bio, u.location
                FROM users u
                         JOIN user_friend_groups ufg ON u.id = ufg.user_id
                WHERE ufg.group_id = %s
                ORDER BY u.username \
                '''

        friends = db.query(query, (group_id,))

        return jsonify({
            'code': 0,
            'message': '获取成功',
            'data': {
                'group': group,
                'friends': friends
            }
        })
    except Exception as e:
        print(f"获取分组好友异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500


# 获取用户的好友数统计
@app.route('/stats', methods=['GET'])
@token_required
def get_friend_stats(current_user):
    """获取用户的好友数统计"""
    try:
        user_id = current_user['id']

        stats_query = '''
                      SELECT (SELECT COUNT(*) \
                              FROM user_friends \
                              WHERE (user_id = %s OR friend_id = %s) \
                                AND status = 'accepted')                             as total_friends, \
                             (SELECT COUNT(*) \
                              FROM user_friends \
                              WHERE friend_id = %s \
                                AND status = 'pending')                              as pending_requests, \
                             (SELECT COUNT(*) FROM friend_groups WHERE user_id = %s) as group_count \
                      '''

        stats = db.query_one(stats_query, (user_id, user_id, user_id, user_id))

        return jsonify({
            'code': 0,
            'message': '获取成功',
            'data': stats
        })
    except Exception as e:
        print(f"获取好友统计异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500
import datetime
import os
import uuid
import json
from flask import Blueprint, request, jsonify, current_app, render_template
from werkzeug.utils import secure_filename
from core.config import BaseMySql
from frontend.auth import token_required
import bcrypt

app = Blueprint('user', __name__, url_prefix='/user')
db = BaseMySql()

# 允许上传的文件类型
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def save_avatar(file):
    """保存头像到服务器"""
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        # 生成唯一文件名
        ext = filename.rsplit('.', 1)[1].lower()
        unique_filename = f"{uuid.uuid4().hex}.{ext}"

        # 保存到 uploads/avatars 目录
        upload_folder = os.path.join(current_app.root_path, 'static', 'uploads', 'avatars')
        os.makedirs(upload_folder, exist_ok=True)

        filepath = os.path.join(upload_folder, unique_filename)
        file.save(filepath)

        return f"/static/uploads/avatars/{unique_filename}"
    return None


def increment_view_count(mood_id, user_id):
    """增加动态浏览次数"""
    try:
        # 记录浏览记录（使用 ignore_duplicate 忽略重复键错误）
        last_id = db.insert('mood_views', {
            'mood_id': mood_id,
            'user_id': user_id,
            'created_at': datetime.datetime.now()
        }, ignore_duplicate=True)
        
        # 如果插入成功（last_id > 0），说明是新记录，增加浏览次数
        if last_id > 0:
            db.execute('UPDATE mood SET views = views + 1 WHERE id = %s', (mood_id,))
            return True
        return False
    except Exception as e:
        print(f"增加浏览次数失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


@app.route('/index')
def index():
    """首页"""
    return render_template('profile.html')

# 访问其他用户个人主页
@app.route('/visit', methods=['GET'])
def visit():
    """访问其他用户主页"""
    user_id = request.args.get('userid')
    if not user_id:
        return jsonify({'code': 400, 'message': '用户ID不能为空'}), 400
    return render_template('profile.html')

# 获取当前用户信息
@app.route('/profile', methods=['GET'])
@token_required
def get_current_user_profile(current_user):
    """获取当前用户的完整资料"""
    try:
        user_id = current_user['id']

        # 获取用户基本信息
        user_query = '''
                     SELECT id, \
                            username, \
                            email, \
                            avatar, \
                            bio, \
                            gender, \
                            location,
                            occupation, \
                            website, \
                            achievement_points, \
                            created_at, \
                            updated_at
                     FROM users
                     WHERE id = %s \
                     '''
        user = db.query_one(user_query, (user_id,))

        if not user:
            return jsonify({'code': 404, 'message': '用户不存在'}), 404

        # 获取统计数据
        stats_query = '''
                      SELECT (SELECT COUNT(*) FROM mood WHERE user_id = %s)                                   as moods_count, \
                             (SELECT COUNT(*) \
                              FROM user_follows \
                              WHERE user_id = %s)                                                         as following_count, \
                             (SELECT COUNT(*) \
                              FROM user_follows \
                              WHERE following_id = %s)                                                     as followers_count, \
                             (SELECT COUNT(*) \
                              FROM user_friends \
                              WHERE (user_id = %s OR friend_id = %s) \
                                AND status = 'accepted')                                                   as friends_count \
                      '''
        stats = db.query_one(stats_query, (user_id, user_id, user_id, user_id, user_id))

        # 合并数据
        profile_data = dict(user)
        profile_data.update(stats)

        return jsonify({
            'code': 0,
            'message': '获取成功',
            'data': profile_data
        })
    except Exception as e:
        print(f"获取用户资料异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500


@app.route('/follow/<int:user_id>', methods=['POST'])
@token_required
def follow_user(current_user, user_id):
    try:
        follower_id = current_user['id']

        if follower_id == user_id:
            return jsonify({'code': 400, 'message': '不能关注自己'}), 400

        target_user = db.query_one('SELECT id FROM users WHERE id = %s', (user_id,))
        if not target_user:
            return jsonify({'code': 404, 'message': '用户不存在'}), 404

        existing_follow = db.query_one(
            'SELECT id FROM user_follows WHERE user_id = %s AND following_id = %s',
            (follower_id, user_id)
        )
        if existing_follow:
            return jsonify({'code': 400, 'message': '已经关注过该用户'}), 400

        db.insert('user_follows', {
            'user_id': follower_id,
            'following_id': user_id,
            'created_at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        })

        follower = db.query_one('SELECT username FROM users WHERE id = %s', (follower_id,))
        follower_name = follower.get('username', '用户') if follower else '用户'

        message_data = {
            'sender_id': follower_id,
            'receiver_id': user_id,
            'subject': '关注通知',
            'content': f'{follower_name}关注了你',
            'is_read': 0,
            'is_deleted_by_sender': 0,
            'is_deleted_by_receiver': 0,
            'created_at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }

        print(f"准备插入关注通知消息: {message_data}")
        message_id = db.insert('messages', message_data)
        print(f"关注通知消息插入结果，ID: {message_id}")

        return jsonify({
            'code': 0,
            'message': '关注成功'
        })
    except Exception as e:
        print(f"关注用户异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'关注失败: {str(e)}'}), 500


@app.route('/unfollow/<int:user_id>', methods=['DELETE'])
@token_required
def unfollow_user(current_user, user_id):
    try:
        follower_id = current_user['id']

        if follower_id == user_id:
            return jsonify({'code': 400, 'message': '不能取消关注自己'}), 400

        existing_follow = db.query_one(
            'SELECT id FROM user_follows WHERE user_id = %s AND following_id = %s',
            (follower_id, user_id)
        )
        if not existing_follow:
            return jsonify({'code': 400, 'message': '未关注该用户'}), 400

        db.delete_one('user_follows', where='user_id = %s AND following_id = %s',
                      where_params=(follower_id, user_id))

        return jsonify({
            'code': 0,
            'message': '取消关注成功'
        })
    except Exception as e:
        print(f"取消关注异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'取消关注失败: {str(e)}'}), 500


# 获取指定用户信息
@app.route('/profile/<int:user_id>', methods=['GET'])

def get_user_profile(user_id):
    current_user = {'id': 5}

    """获取指定用户的资料"""
    try:
        # 获取用户基本信息
        user_query = '''
                     SELECT id, \
                            username, \
                            email, \
                            avatar, \
                            bio, \
                            gender, \
                            location,
                            occupation, \
                            website, \
                            achievement_points, \
                            created_at, \
                            updated_at
                     FROM users
                     WHERE id = %s \
                     '''
        user = db.query_one(user_query, (user_id,))

        if not user:
            return jsonify({'code': 404, 'message': '用户不存在'}), 404

        # 获取统计数据
        stats_query = '''
                      SELECT (SELECT COUNT(*) FROM mood WHERE user_id = %s)                                   as moods_count, \
                             (SELECT COUNT(*) \
                              FROM user_follows \
                              WHERE user_id = %s)                                                         as following_count, \
                             (SELECT COUNT(*) \
                              FROM user_follows \
                              WHERE following_id = %s)                                                     as followers_count, \
                             (SELECT COUNT(*) \
                              FROM user_friends \
                              WHERE (user_id = %s OR friend_id = %s) \
                                AND status = 'accepted')                                                   as friends_count \
                      '''
        stats = db.query_one(stats_query, (user_id, user_id, user_id, user_id, user_id))

        # 检查好友关系
        friend_status_query = '''
                              SELECT status \
                              FROM user_friends
                              WHERE (user_id = %s AND friend_id = %s)
                                 OR (user_id = %s AND friend_id = %s) \
                              '''
        friend_status = db.query_one(friend_status_query,
                                     (current_user['id'], user_id, user_id, current_user['id']))

        # 检查关注关系
        follow_status_query = '''
                              SELECT id \
                              FROM user_follows
                              WHERE user_id = %s AND following_id = %s \
                              '''
        follow_status = db.query_one(follow_status_query,
                                     (current_user['id'], user_id))

        # 检查是否是当前用户
        is_current_user = current_user['id'] == user_id

        # 合并数据
        profile_data = dict(user)
        profile_data.update(stats)
        profile_data['is_current_user'] = is_current_user
        profile_data['friend_status'] = friend_status['status'] if friend_status else 'none'
        profile_data['is_friend'] = friend_status and friend_status['status'] == 'accepted'
        profile_data['is_following'] = bool(follow_status)

        return jsonify({
            'code': 0,
            'message': '获取成功',
            'data': profile_data
        })
    except Exception as e:
        print(f"获取用户资料异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500


# 更新用户信息
@app.route('/profile', methods=['PUT'])
@token_required
def update_profile(current_user):
    """更新用户资料"""
    try:
        user_id = current_user['id']
        data = request.get_json()

        if not data:
            return jsonify({'code': 400, 'message': '请求数据不能为空'}), 400

        # 允许更新的字段
        allowed_fields = ['username', 'email', 'bio', 'gender', 'location', 'occupation', 'website']
        update_data = {}

        for field in allowed_fields:
            if field in data:
                update_data[field] = data.get(field)

        # 如果有用户名，检查是否重复
        if 'username' in update_data and update_data['username']:
            existing_user = db.query_one(
                'SELECT id FROM users WHERE username = %s AND id != %s',
                (update_data['username'], user_id)
            )
            if existing_user:
                return jsonify({'code': 400, 'message': '用户名已存在'}), 400

        # 如果有邮箱，检查是否重复
        if 'email' in update_data and update_data['email']:
            existing_email = db.query_one(
                'SELECT id FROM users WHERE email = %s AND id != %s',
                (update_data['email'], user_id)
            )
            if existing_email:
                return jsonify({'code': 400, 'message': '邮箱已存在'}), 400

        # 更新数据
        update_data['updated_at'] = datetime.datetime.now()

        if update_data:
            db.update('users', update_data, where='id = %s', where_params=(user_id,))

        # 返回更新后的用户信息
        user_query = '''
                     SELECT id, \
                            username, \
                            email, \
                            avatar, \
                            bio, \
                            gender, \
                            location,
                            occupation, \
                            website, \
                            achievement_points, \
                            created_at, \
                            updated_at
                     FROM users
                     WHERE id = %s \
                     '''
        user = db.query_one(user_query, (user_id,))

        return jsonify({
            'code': 0,
            'message': '资料更新成功',
            'data': user
        })
    except Exception as e:
        print(f"更新用户资料异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'更新失败: {str(e)}'}), 500


# 上传头像
@app.route('/avatar', methods=['POST'])
@token_required
def upload_avatar(current_user):
    """上传用户头像"""
    try:
        user_id = current_user['id']

        if 'avatar' not in request.files:
            return jsonify({'code': 400, 'message': '没有选择图片'}), 400

        file = request.files['avatar']

        if not file or file.filename == '':
            return jsonify({'code': 400, 'message': '没有选择图片'}), 400

        if not allowed_file(file.filename):
            return jsonify({'code': 400, 'message': '文件类型不支持'}), 400

        # 保存头像
        avatar_url = save_avatar(file)

        if not avatar_url:
            return jsonify({'code': 500, 'message': '头像上传失败'}), 500

        # 更新数据库
        update_data = {
            'avatar': avatar_url,
            'updated_at': datetime.datetime.now()
        }
        db.update('users', update_data, where='id = %s', where_params=(user_id,))

        return jsonify({
            'code': 0,
            'message': '头像上传成功',
            'data': {
                'url': avatar_url
            }
        })
    except Exception as e:
        print(f"上传头像异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'上传失败: {str(e)}'}), 500


# 修改密码
@app.route('/password', methods=['PUT'])
@token_required
def change_password(current_user):
    """修改用户密码"""
    try:
        user_id = current_user['id']
        data = request.get_json()

        if not data:
            return jsonify({'code': 400, 'message': '请求数据不能为空'}), 400

        old_password = data.get('old_password', '').strip()
        new_password = data.get('new_password', '').strip()
        confirm_password = data.get('confirm_password', '').strip()

        if not old_password or not new_password or not confirm_password:
            return jsonify({'code': 400, 'message': '所有字段都必须填写'}), 400

        if new_password != confirm_password:
            return jsonify({'code': 400, 'message': '两次输入的新密码不一致'}), 400

        if len(new_password) < 6:
            return jsonify({'code': 400, 'message': '密码长度不能少于6位'}), 400

        # 检查原密码和新密码是否一致
        if old_password == new_password:
            return jsonify({'code': 400, 'message': '原密码和新密码不能一致'}), 400

        # 获取当前用户密码
        user = db.query_one('SELECT password_hash FROM users WHERE id = %s', (user_id,))
        if not user:
            return jsonify({'code': 404, 'message': '用户不存在'}), 404

        # 验证旧密码
        if not bcrypt.checkpw(old_password.encode('utf-8'), user['password_hash'].encode('utf-8')):
            return jsonify({'code': 400, 'message': '原密码错误'}), 400

        # 生成新密码hash
        salt = bcrypt.gensalt()
        hashed_password = bcrypt.hashpw(new_password.encode('utf-8'), salt)

        # 更新密码
        update_data = {
            'password_hash': hashed_password.decode('utf-8'),
            'updated_at': datetime.datetime.now()
        }
        db.update('users', update_data, where='id = %s', where_params=(user_id,))

        return jsonify({
            'code': 0,
            'message': '密码修改成功'
        })
    except Exception as e:
        print(f"修改密码异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'修改失败: {str(e)}'}), 500


# 获取用户动态
@app.route('/moods/<int:user_id>', methods=['GET'])
@token_required
def get_user_moods(current_user, user_id):
    """获取指定用户的动态"""
    try:
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('pageSize', 10, type=int)
        offset = (page - 1) * page_size

        # 检查用户是否存在
        user = db.query_one('SELECT id, username FROM users WHERE id = %s', (user_id,))
        if not user:
            return jsonify({'code': 404, 'message': '用户不存在'}), 404

        # 查询用户动态
        query = '''
                SELECT m.*,
                       u.username,
                       u.avatar,
                       u.email,
                       EXISTS(SELECT 1 FROM mood_likes WHERE mood_id = m.id AND user_id = %s) as is_liked
                FROM mood m
                         LEFT JOIN users u ON m.user_id = u.id
                WHERE m.user_id = %s
                ORDER BY m.created_at DESC
                    LIMIT %s
                OFFSET %s \
                '''
        moods = db.query(query, (current_user['id'], user_id, page_size, offset))

        # 增加浏览次数
        for mood in moods:
            increment_view_count(mood['id'], current_user['id'])

        # 处理心情数据
        result = []
        for mood in moods:
            # 解析图片
            images = []
            if mood.get('images'):
                try:
                    images = json.loads(mood['images'])
                except json.JSONDecodeError:
                    try:
                        images = eval(mood['images']) if mood['images'] else []
                    except:
                        images = []
            elif isinstance(mood.get('images'), list):
                images = mood['images']
            else:
                images = []

            # 查询最新评论
            comments_query = '''
                             SELECT mc.*, u.username, u.avatar
                             FROM mood_comments mc
                                      LEFT JOIN users u ON mc.user_id = u.id
                             WHERE mc.mood_id = %s
                             ORDER BY mc.created_at DESC LIMIT 5 \
                             '''
            comments = db.query(comments_query, (mood['id'],))

            mood_data = {
                'id': mood['id'],
                'content': mood['content'],
                'images': images,
                'location': mood.get('location', ''),
                'created_at': mood['created_at'].isoformat() if mood.get('created_at') and hasattr(mood['created_at'], 'isoformat') else mood.get('created_at'),
                'updated_at': mood['updated_at'].isoformat() if mood.get('updated_at') and hasattr(mood['updated_at'], 'isoformat') else mood.get('updated_at'),
                'user_id': mood['user_id'],
                'username': mood['username'],
                'avatar': mood['avatar'],
                'email': mood['email'],
                'likes': mood.get('likes', 0) or 0,
                'is_liked': bool(mood.get('is_liked', 0)),
                'comments_count': mood.get('comments', 0) or 0,
                'views': mood.get('views', 0) or 0,
                'comments': comments[:3]  # 只返回前3条评论
            }
            result.append(mood_data)

        return jsonify({
            'code': 0,
            'message': '获取成功',
            'data': {
                'moods': result,
                'total': len(moods),
                'user': {
                    'id': user['id'],
                    'username': user['username']
                }
            },
            'has_more': len(moods) == page_size
        })
    except Exception as e:
        print(f"获取用户动态异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500


# 搜索用户
@app.route('/search', methods=['GET'])
@token_required
def search_users(current_user):
    """搜索用户"""
    try:
        keyword = request.args.get('keyword', '').strip()
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('pageSize', 20, type=int)
        offset = (page - 1) * page_size

        if not keyword:
            return jsonify({'code': 400, 'message': '搜索关键词不能为空'}), 400

        # 搜索用户
        search_query = '''
                       SELECT u.id, \
                              u.username, \
                              u.avatar, \
                              u.bio, \
                              u.location,
                              (SELECT COUNT(*) \
                               FROM user_friends
                               WHERE ((user_id = u.id AND friend_id = %s) OR (user_id = %s AND friend_id = u.id))
                                 AND status = 'accepted') as is_friend
                       FROM users u
                       WHERE u.username LIKE %s
                          OR u.email LIKE %s
                          OR u.bio LIKE %s
                       ORDER BY CASE
                                    WHEN u.username LIKE %s THEN 1
                                    WHEN u.email LIKE %s THEN 2
                                    ELSE 3
                                    END
                           LIMIT %s
                       OFFSET %s \
                       '''

        search_pattern = f'%{keyword}%'
        users = db.query(search_query, (
            current_user['id'], current_user['id'],
            search_pattern, search_pattern, search_pattern,
            search_pattern, search_pattern,
            page_size, offset
        ))

        return jsonify({
            'code': 0,
            'message': '搜索成功',
            'data': users,
            'has_more': len(users) == page_size
        })
    except Exception as e:
        print(f"搜索用户异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'搜索失败: {str(e)}'}), 500


# 获取用户统计数据
@app.route('/stats/<int:user_id>', methods=['GET'])
@token_required
def get_user_stats(current_user, user_id):
    """获取用户统计数据"""
    try:
        # 检查用户是否存在
        user = db.query_one('SELECT id, username FROM users WHERE id = %s', (user_id,))
        if not user:
            return jsonify({'code': 404, 'message': '用户不存在'}), 404

        # 获取统计数据
        stats_query = '''
                      SELECT (SELECT COUNT(*) FROM mood WHERE user_id = %s)                                   as moods_count, \
                             (SELECT COUNT(*) \
                              FROM mood_likes \
                              WHERE mood_id IN (SELECT id FROM mood WHERE user_id = %s))                      as total_likes, \
                             (SELECT COUNT(*) \
                              FROM mood_comments \
                              WHERE mood_id IN (SELECT id FROM mood WHERE user_id = %s))                      as total_comments, \
                             (SELECT COUNT(*) \
                              FROM user_follows \
                              WHERE user_id = %s)                                                         as following_count, \
                             (SELECT COUNT(*) \
                              FROM user_follows \
                              WHERE following_id = %s)                                                     as followers_count, \
                             (SELECT COUNT(*) \
                              FROM user_friends \
                              WHERE (user_id = %s OR friend_id = %s) \
                                AND status = 'accepted')                                                   as friends_count \
                      '''
        stats = db.query_one(stats_query, (user_id, user_id, user_id, user_id, user_id, user_id, user_id))

        return jsonify({
            'code': 0,
            'message': '获取成功',
            'data': stats
        })
    except Exception as e:
        print(f"获取用户统计数据异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500
# mobileuser.py - 手机端用户API
import datetime
import os
import uuid
from flask import Blueprint, request, jsonify, current_app, render_template
from werkzeug.utils import secure_filename
from core.config import BaseMySql
from frontend.mobileauth import token_required
import bcrypt

app = Blueprint('mobileuser', __name__, url_prefix='/mobileuser')
db = BaseMySql()

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def save_avatar(file):
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        ext = filename.rsplit('.', 1)[1].lower()
        unique_filename = f"{uuid.uuid4().hex}.{ext}"

        upload_folder = os.path.join(current_app.root_path, 'static', 'uploads', 'avatars')
        os.makedirs(upload_folder, exist_ok=True)

        filepath = os.path.join(upload_folder, unique_filename)
        file.save(filepath)

        return f"/static/uploads/avatars/{unique_filename}"
    return None

@app.route('/index')
def index():
    """手机端个人主页"""
    return render_template('mobile_user_profile.html')


@app.route('/visit')
def visit():
    """手机端访问用户主页"""
    return render_template('mobile_visit.html')


@app.route('/profile', methods=['GET'])
@token_required
def get_current_user_profile(current_user):
    try:
        user_id = current_user['id']

        user_query = '''
                     SELECT id,
                            username,
                            email,
                            avatar,
                            bio,
                            gender,
                            location,
                            occupation,
                            website,
                            achievement_points,
                            created_at,
                            updated_at
                     FROM users
                     WHERE id = %s
                     '''
        user = db.query_one(user_query, (user_id,))

        if not user:
            return jsonify({'code': 404, 'message': '用户不存在'}), 404

        stats_query = '''
                      SELECT (SELECT COUNT(*) FROM mood WHERE user_id = %s) as moods_count,
                             (SELECT COUNT(*)
                              FROM user_friends
                              WHERE user_id = %s
                                AND status = 'accepted') as following_count,
                             (SELECT COUNT(*)
                              FROM user_friends
                              WHERE friend_id = %s
                                AND status = 'accepted') as followers_count
                      '''
        stats = db.query_one(stats_query, (user_id, user_id, user_id))

        profile_data = dict(user)
        profile_data['moods_count'] = stats.get('moods_count', 0) if stats else 0
        profile_data['followers_count'] = stats.get('followers_count', 0) if stats else 0
        profile_data['following_count'] = stats.get('following_count', 0) if stats else 0

        return jsonify({
            'code': 0,
            'message': 'success',
            'data': profile_data
        })
    except Exception as e:
        current_app.logger.error(f"获取用户资料异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500


@app.route('/profile/<int:user_id>', methods=['GET'])
@token_required
def get_user_profile(current_user, user_id):
    try:
        user_query = '''
                     SELECT id,
                            username,
                            email,
                            avatar,
                            bio,
                            gender,
                            location,
                            occupation,
                            website,
                            achievement_points,
                            created_at,
                            updated_at
                     FROM users
                     WHERE id = %s
                     '''
        user = db.query_one(user_query, (user_id,))

        if not user:
            return jsonify({'code': 404, 'message': '用户不存在'}), 404

        stats_query = '''
                      SELECT (SELECT COUNT(*) FROM mood WHERE user_id = %s) as moods_count,
                             (SELECT COUNT(*)
                              FROM user_friends
                              WHERE user_id = %s
                                AND status = 'accepted') as following_count,
                             (SELECT COUNT(*)
                              FROM user_friends
                              WHERE friend_id = %s
                                AND status = 'accepted') as followers_count
                      '''
        stats = db.query_one(stats_query, (user_id, user_id, user_id))

        profile_data = dict(user)
        profile_data['moods_count'] = stats.get('moods_count', 0) if stats else 0
        profile_data['followers_count'] = stats.get('followers_count', 0) if stats else 0
        profile_data['following_count'] = stats.get('following_count', 0) if stats else 0

        return jsonify({
            'code': 0,
            'message': 'success',
            'data': profile_data
        })
    except Exception as e:
        current_app.logger.error(f"获取用户资料异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500


@app.route('/profile', methods=['PUT'])
@token_required
def update_profile(current_user):
    try:
        user_id = current_user['id']
        data = request.get_json()

        if not data:
            return jsonify({'code': 400, 'message': '请求数据不能为空'}), 400

        allowed_fields = ['username', 'email', 'bio', 'gender', 'location', 'occupation', 'website']
        update_data = {}

        for field in allowed_fields:
            if field in data:
                update_data[field] = data.get(field)

        if 'username' in update_data and update_data['username']:
            existing_user = db.query_one(
                'SELECT id FROM users WHERE username = %s AND id != %s',
                (update_data['username'], user_id)
            )
            if existing_user:
                return jsonify({'code': 400, 'message': '用户名已存在'}), 400

        if 'email' in update_data and update_data['email']:
            existing_email = db.query_one(
                'SELECT id FROM users WHERE email = %s AND id != %s',
                (update_data['email'], user_id)
            )
            if existing_email:
                return jsonify({'code': 400, 'message': '邮箱已存在'}), 400

        update_data['updated_at'] = datetime.datetime.now()

        if update_data:
            db.update('users', update_data, where='id = %s', where_params=(user_id,))

        user_query = '''
                     SELECT id,
                            username,
                            email,
                            avatar,
                            bio,
                            gender,
                            location,
                            occupation,
                            website,
                            achievement_points,
                            created_at,
                            updated_at
                     FROM users
                     WHERE id = %s
                     '''
        user = db.query_one(user_query, (user_id,))

        return jsonify({
            'code': 0,
            'message': '资料更新成功',
            'data': user
        })
    except Exception as e:
        current_app.logger.error(f"更新用户资料异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'更新失败: {str(e)}'}), 500


@app.route('/avatar', methods=['POST'])
@token_required
def upload_avatar(current_user):
    try:
        user_id = current_user['id']

        if 'avatar' not in request.files:
            return jsonify({'code': 400, 'message': '没有选择图片'}), 400

        file = request.files['avatar']

        if not file or file.filename == '':
            return jsonify({'code': 400, 'message': '没有选择图片'}), 400

        if not allowed_file(file.filename):
            return jsonify({'code': 400, 'message': '文件类型不支持'}), 400

        avatar_url = save_avatar(file)

        if not avatar_url:
            return jsonify({'code': 500, 'message': '头像上传失败'}), 500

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
        current_app.logger.error(f"上传头像异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'上传失败: {str(e)}'}), 500


@app.route('/stats/<int:user_id>', methods=['GET'])
@token_required
def get_user_stats(current_user, user_id):
    try:
        user = db.query_one('SELECT id, username FROM users WHERE id = %s', (user_id,))
        if not user:
            return jsonify({'code': 404, 'message': '用户不存在'}), 404

        stats_query = '''
                      SELECT (SELECT COUNT(*) FROM mood WHERE user_id = %s) as moods_count,
                             (SELECT COUNT(*)
                              FROM mood_likes
                              WHERE mood_id IN (SELECT id FROM mood WHERE user_id = %s)) as total_likes,
                             (SELECT COUNT(*)
                              FROM mood_comments
                              WHERE mood_id IN (SELECT id FROM mood WHERE user_id = %s)) as total_comments,
                             (SELECT COUNT(*)
                              FROM user_friends
                              WHERE user_id = %s
                                AND status = 'accepted') as following_count,
                             (SELECT COUNT(*)
                              FROM user_friends
                              WHERE friend_id = %s
                                AND status = 'accepted') as followers_count
                      '''
        stats = db.query_one(stats_query, (user_id, user_id, user_id, user_id, user_id))

        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'moods_count': stats.get('moods_count', 0) if stats else 0,
                'followers_count': stats.get('followers_count', 0) if stats else 0,
                'following_count': stats.get('following_count', 0) if stats else 0,
                'total_likes': stats.get('total_likes', 0) if stats else 0,
                'total_comments': stats.get('total_comments', 0) if stats else 0
            }
        })
    except Exception as e:
        print(f"获取用户统计数据异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500

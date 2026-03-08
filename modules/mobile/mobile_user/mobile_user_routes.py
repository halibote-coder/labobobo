"""
移动端用户模块路由
"""
import datetime
import os
import uuid
from flask import Blueprint, request, jsonify, render_template, current_app
from werkzeug.utils import secure_filename
from config.database import BaseMySql
from common.auth.decorators import token_required
from modules.mobile.mobile_user.mobile_user_services import MobileUserService

bp = Blueprint('mobile_user', __name__, url_prefix='/mobile/user', template_folder='templates')
mobile_user_service = MobileUserService()
db = BaseMySql()

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def save_avatar(file):
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        ext = filename.rsplit('.', 1)[1].lower()
        unique_filename = f"{uuid.uuid4().hex}.{ext}"

        upload_folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'uploads', 'avatars')
        os.makedirs(upload_folder, exist_ok=True)

        filepath = os.path.join(upload_folder, unique_filename)
        file.save(filepath)

        return f"/uploads/avatars/{unique_filename}"

    return None


@bp.route('/index')
def index():
    """移动端用户主页"""
    user_id = request.args.get('userid')

    return render_template('mobile_user_profile.html')


@bp.route('/edit')
def edit():
    """编辑个人资料"""
    return render_template('mobile_edit_profile.html')


@bp.route('/visit', methods=['GET'])
def visit():
    """访问其他用户主页"""
    user_id = request.args.get('userid')
    if not user_id:
        return jsonify({'code': 400, 'message': '用户ID不能为空'}), 400
    return render_template('mobile_visit.html')


@bp.route('/profile', methods=['GET'])
@token_required
def get_profile(current_user):
    """获取用户资料"""
    try:
        user_id = current_user['id']
        result = mobile_user_service.get_profile(user_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取用户资料失败: {str(e)}'}), 500


@bp.route('/profile', methods=['PUT'])
@token_required
def update_profile(current_user):
    """更新用户资料"""
    try:
        user_id = current_user['id']
        data = request.get_json()

        result = mobile_user_service.update_profile(user_id, data)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'更新用户资料失败: {str(e)}'}), 500


def _upload_avatar_logic(user_id):
    """上传头像逻辑"""
    if 'avatar' not in request.files:
        return {'code': 400, 'message': '未上传头像文件'}

    file = request.files['avatar']

    if file.filename == '':
        return {'code': 400, 'message': '未选择文件'}

    avatar_url = save_avatar(file)

    if not avatar_url:
        return {'code': 400, 'message': '头像上传失败'}

    result = mobile_user_service.update_avatar(user_id, avatar_url)
    return result


@bp.route('/avatar', methods=['POST'])
@token_required
def upload_avatar(current_user):
    """上传头像"""
    try:
        user_id = current_user['id']
        result = _upload_avatar_logic(user_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'上传头像失败: {str(e)}'}), 500


@bp.route('/insertavatar', methods=['POST'])
@token_required
def insert_avatar(current_user):
    """上传头像"""
    try:
        user_id = current_user['id']
        result = _upload_avatar_logic(user_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'上传头像失败: {str(e)}'}), 500


@bp.route('/stats', methods=['GET'])
@token_required
def get_stats(current_user):
    """获取用户统计信息"""
    try:
        user_id = current_user['id']
        result = mobile_user_service.get_stats(user_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取统计信息失败: {str(e)}'}), 500


@bp.route('/stats/<int:user_id>', methods=['GET'])
def get_user_stats(user_id):
    """获取指定用户的统计信息"""
    try:
        user = db.select_one('users', fields=['id', 'username'], where='id = %s', where_params=(user_id,))
        if not user:
            return jsonify({'code': 404, 'message': '用户不存在'}), 404

        moods_count = db.count('mood', where='user_id = %s', where_params=(user_id,))

        total_likes = db.count(
            'mood_likes',
            where='mood_id IN (SELECT id FROM mood WHERE user_id = %s)',
            where_params=(user_id,)
        )

        total_comments = db.count(
            'mood_comments',
            where='mood_id IN (SELECT id FROM mood WHERE user_id = %s)',
            where_params=(user_id,)
        )

        following_count = db.count('user_follows', where='user_id = %s', where_params=(user_id,))

        followers_count = db.count('user_follows', where='following_id = %s', where_params=(user_id,))

        friends_count = db.count(
            'user_friends',
            where='(user_id = %s OR friend_id = %s) AND status = %s',
            where_params=(user_id, user_id, 'accepted')
        )

        stats = {
            'moods_count': moods_count,
            'total_likes': total_likes,
            'total_comments': total_comments,
            'following_count': following_count,
            'followers_count': followers_count,
            'friends_count': friends_count
        }

        return jsonify({
            'code': 0,
            'message': '获取成功',
            'data': stats
        })
    except Exception as e:
        print(f"获取用户统计数据异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500


@bp.route('/settings', methods=['GET'])
@token_required
def get_settings(current_user):
    """获取用户设置"""
    try:
        user_id = current_user['id']
        result = mobile_user_service.get_settings(user_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取用户设置失败: {str(e)}'}), 500


@bp.route('/settings', methods=['PUT'])
@token_required
def update_settings(current_user):
    """更新用户设置"""
    try:
        user_id = current_user['id']
        data = request.get_json()

        result = mobile_user_service.update_settings(user_id, data)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'更新用户设置失败: {str(e)}'}), 500


@bp.route('/follow/<int:following_id>', methods=['POST'])
@token_required
def follow_user(current_user, following_id):
    """关注用户"""
    try:
        user_id = current_user['id']
        result = mobile_user_service.follow_user(user_id, following_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'关注用户失败: {str(e)}'}), 500


@bp.route('/insertfollow/<int:following_id>', methods=['POST'])
@token_required
def insertfollow(current_user, following_id):
    """关注用户"""
    try:
        user_id = current_user['id']
        result = mobile_user_service.follow_user(user_id, following_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'关注用户失败: {str(e)}'}), 500


@bp.route('/follow/<int:following_id>', methods=['DELETE'])
@token_required
def unfollow_user(current_user, following_id):
    """取消关注"""
    try:
        user_id = current_user['id']
        result = mobile_user_service.unfollow_user(user_id, following_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'取消关注失败: {str(e)}'}), 500


@bp.route('/deletefollow/<int:following_id>', methods=['DELETE'])
@token_required
def deletefollow(current_user, following_id):
    """取消关注"""
    try:
        user_id = current_user['id']
        result = mobile_user_service.unfollow_user(user_id, following_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'取消关注失败: {str(e)}'}), 500


@bp.route('/followers', methods=['GET'])
@token_required
def get_followers(current_user):
    """获取粉丝列表"""
    try:
        user_id = current_user['id']
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 20, type=int)

        result = mobile_user_service.get_followers(user_id, page, page_size)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取粉丝列表失败: {str(e)}'}), 500


@bp.route('/following', methods=['GET'])
@token_required
def get_following(current_user):
    """获取关注列表"""
    try:
        user_id = current_user['id']
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 20, type=int)

        result = mobile_user_service.get_following(user_id, page, page_size)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取关注列表失败: {str(e)}'}), 500


@bp.route('/notifications', methods=['GET'])
@token_required
def get_notifications(current_user):
    """获取通知列表"""
    try:
        user_id = current_user['id']
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 20, type=int)

        result = mobile_user_service.get_notifications(user_id, page, page_size)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取通知列表失败: {str(e)}'}), 500


@bp.route('/notifications/<int:notification_id>/read', methods=['PUT'])
@token_required
def mark_notification_read(current_user, notification_id):
    """标记通知为已读"""
    try:
        user_id = current_user['id']
        result = mobile_user_service.mark_notification_read(user_id, notification_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'标记通知失败: {str(e)}'}), 500


@bp.route('/notifications/read-all', methods=['PUT'])
@token_required
def mark_all_notifications_read(current_user):
    """标记所有通知为已读"""
    try:
        user_id = current_user['id']
        result = mobile_user_service.mark_all_notifications_read(user_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'标记所有通知失败: {str(e)}'}), 500


@bp.route('/search', methods=['GET'])
@token_required
def search_users(current_user):
    """搜索用户"""
    try:
        user_id = current_user['id']
        keyword = request.args.get('keyword', '')
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 20, type=int)

        result = mobile_user_service.search_users(user_id, keyword, page, page_size)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'搜索用户失败: {str(e)}'}), 500


@bp.route('/listuser/<int:user_id>', methods=['GET'])
@token_required
def get_user_profile(current_user, user_id):
    """获取指定用户的资料"""
    try:
        user = db.select_one(
            'users',
            fields=['id', 'username', 'email', 'avatar', 'bio', 'gender', 'location', 'occupation', 'website', 'achievement_points', 'is_verified','created_at', 'updated_at'],
            where='id = %s',
            where_params=(user_id,)
        )

        if not user:
            return jsonify({'code': 404, 'message': '用户不存在'}), 404

        moods_count = db.count('mood', where='user_id = %s', where_params=(user_id,))
        following_count = db.count('user_follows', where='user_id = %s', where_params=(user_id,))
        followers_count = db.count('user_follows', where='following_id = %s', where_params=(user_id,))
        friends_count = db.count(
            'user_friends',
            where='(user_id = %s OR friend_id = %s) AND status = %s',
            where_params=(user_id, user_id, 'accepted')
        )

        # 检查当前用户是否关注了该用户
        current_user_id = current_user['id']
        is_following = False
        if current_user_id != user_id:
            existing_follow = db.select_one(
                'user_follows',
                where='user_id = %s AND following_id = %s',
                where_params=(current_user_id, user_id)
            )
            is_following = existing_follow is not None

        # 检查好友状态
        friend_status = 'none'
        is_friend = False
        if current_user_id != user_id:
            friend = db.select_one(
                'user_friends',
                where='((user_id = %s AND friend_id = %s) OR (user_id = %s AND friend_id = %s))',
                where_params=(current_user_id, user_id, user_id, current_user_id)
            )
            if friend:
                friend_status = friend.get('status', 'none')
                is_friend = friend_status == 'accepted'

        stats = {
            'moods_count': moods_count,
            'following_count': following_count,
            'followers_count': followers_count,
            'friends_count': friends_count,
            'is_following': is_following,
            'friend_status': friend_status,
            'is_friend': is_friend
        }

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

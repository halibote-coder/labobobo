"""
移动端动态模块路由
"""
import datetime
import os
import uuid
import re
import json
from flask import Blueprint, request, jsonify, render_template, current_app, redirect
from werkzeug.utils import secure_filename
from config.database import BaseMySql
from common.auth.decorators import token_required
from modules.mobile.mobile_mood.mobile_mood_services import MobileMoodService

bp = Blueprint('mobile_mood', __name__, url_prefix='/mobile/mood', template_folder='templates')
mobile_mood_service = MobileMoodService()
db = BaseMySql()

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def save_image(file):
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        ext = filename.rsplit('.', 1)[1].lower()
        unique_filename = f"{uuid.uuid4().hex}.{ext}"

        upload_folder = os.path.join(current_app.root_path, 'uploads', 'images')
        os.makedirs(upload_folder, exist_ok=True)

        filepath = os.path.join(upload_folder, unique_filename)
        file.save(filepath)

        return f"/uploads/images/{unique_filename}"

    return None


@bp.route('/index')
def index():
    """手机端动态首页"""
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    if not token:
        token = request.args.get('token', '')
    if not token:
        token = request.cookies.get('token', '')
    
    if not token:
        return redirect('/mobile/ad/splash?redirect=/mobile/mood/index')
    
    try:
        import jwt
        from config import JWT_SECRET
        from modules.mobile.mobile_auth.mobile_auth_services import MobileAuthService
        
        data = jwt.decode(token, JWT_SECRET, algorithms=['HS256'])
        mobile_auth_service = MobileAuthService()
        current_user = mobile_auth_service.get_user(data['user_id'])
        
        if not current_user:
            return redirect('/mobile/ad/splash?redirect=/mobile/mood/index')
    except:
        return redirect('/mobile/ad/splash?redirect=/mobile/mood/index')
    
    return render_template('mobile_mood.html')


@bp.route('/detail')
def detail():
    """动态详情页"""
    return render_template('mobile_mood_detail.html')


@bp.route('/listmood', methods=['GET'])
@token_required
def get_moods(current_user):
    try:
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('pageSize', 20, type=int)
        userid = request.args.get('userid', type=int)

        result = mobile_mood_service.get_moods(page, page_size, userid, current_user['id'])
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500


@bp.route('/list', methods=['GET'])
@token_required
def get_moods_alias(current_user):
    """获取动态列表（别名路由）"""
    try:
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('pageSize', 20, type=int)
        userid = request.args.get('userid', type=int)

        result = mobile_mood_service.get_moods(page, page_size, userid, current_user['id'])
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500


@bp.route('/listmood/<int:mood_id>', methods=['GET'])
@token_required
def get_mood(current_user, mood_id):
    try:
        result = mobile_mood_service.get_mood(mood_id, current_user['id'])

        if result['code'] != 0:
            return jsonify(result), 404

        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500


@bp.route('/insertmood', methods=['POST'])
@token_required
def insert_mood(current_user):
    try:
        content = request.form.get('content', '').strip()
        location = request.form.get('location', '').strip()
        visibility = request.form.get('visibility', 'public')
        uploaded_images = request.form.get('uploaded_images', '[]')

        images = []
        if uploaded_images:
            try:
                images = json.loads(uploaded_images)
            except json.JSONDecodeError:
                images = []

        result = mobile_mood_service.create_mood(current_user['id'], content, location, visibility, images)

        if result['code'] != 0:
            return jsonify(result), 400

        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'发布失败: {str(e)}'}), 500


@bp.route('/updatemood/<int:mood_id>', methods=['PUT'])
@token_required
def updatemood(current_user, mood_id):
    try:
        data = request.get_json()

        if not data or not data.get('content'):
            return jsonify({'code': 400, 'message': '内容不能为空'}), 400

        result = mobile_mood_service.update_mood(current_user['id'], mood_id, data['content'], data.get('location'), data.get('visibility'))

        if result['code'] != 0:
            return jsonify(result), result['code']

        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'更新失败: {str(e)}'}), 500


@bp.route('/deletemood/<int:mood_id>', methods=['DELETE'])
@token_required
def deletemood(current_user, mood_id):
    try:
        result = mobile_mood_service.delete_mood(current_user['id'], mood_id)

        if result['code'] != 0:
            return jsonify(result), result['code']

        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'删除失败: {str(e)}'}), 500


@bp.route('/insertlike/<int:mood_id>', methods=['POST'])
@token_required
def like_mood(current_user, mood_id):
    try:
        result = mobile_mood_service.like_mood(current_user['id'], mood_id)

        if result['code'] != 0:
            return jsonify(result), 400

        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'点赞失败: {str(e)}'}), 500


@bp.route('/deletelike/<int:mood_id>', methods=['DELETE'])
@token_required
def unlike_mood(current_user, mood_id):
    try:
        result = mobile_mood_service.unlike_mood(current_user['id'], mood_id)

        if result['code'] != 0:
            return jsonify(result), 400

        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'取消点赞失败: {str(e)}'}), 500


@bp.route('/listcomment/<int:mood_id>', methods=['GET'])
@token_required
def get_comments(current_user, mood_id):
    try:
        result = mobile_mood_service.get_comments(mood_id, user_id=current_user['id'])
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取评论失败: {str(e)}'}), 500


@bp.route('/comments/<int:mood_id>', methods=['GET'])
@token_required
def get_comments_alias(current_user, mood_id):
    """获取评论（别名路由）"""
    return get_comments(current_user, mood_id)


@bp.route('/insertcomment/<int:mood_id>', methods=['POST'])
@token_required
def add_comment(current_user, mood_id):
    try:
        data = request.get_json()

        if not data or not data.get('content'):
            return jsonify({'code': 400, 'message': '内容不能为空'}), 400

        reply_to = data.get('reply_to')
        result = mobile_mood_service.add_comment(current_user['id'], mood_id, data['content'], reply_to)

        if result['code'] != 0:
            return jsonify(result), 400

        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'评论失败: {str(e)}'}), 500


@bp.route('/comment/<int:mood_id>', methods=['POST'])
@token_required
def add_comment_alias(current_user, mood_id):
    """添加评论（别名路由）"""
    return add_comment(current_user, mood_id)


@bp.route('/deletecomment/<int:comment_id>', methods=['DELETE'])
@token_required
def delete_comment(current_user, comment_id):
    try:
        result = mobile_mood_service.delete_comment(comment_id, current_user['id'])

        if result['code'] != 0:
            return jsonify(result), 400

        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'删除评论失败: {str(e)}'}), 500


@bp.route('/insertcommentlike/<int:comment_id>', methods=['POST'])
@token_required
def like_comment(current_user, comment_id):
    try:
        result = mobile_mood_service.like_comment(current_user['id'], comment_id)

        if result['code'] != 0:
            return jsonify(result), 400

        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'点赞评论失败: {str(e)}'}), 500


@bp.route('/insertimage', methods=['POST'])
@token_required
def upload_images(current_user):
    try:
        if 'images' not in request.files:
            return jsonify({'code': 400, 'message': '没有上传文件'}), 400

        files = request.files.getlist('images')
        image_urls = []

        for file in files:
            if file and allowed_file(file.filename):
                image_url = save_image(file)
                if image_url:
                    image_urls.append(image_url)

        return jsonify({
            'code': 0,
            'message': '上传成功',
            'data': {
                'urls': image_urls
            }
        })
    except Exception as e:
        return jsonify({'code': 500, 'message': f'上传失败: {str(e)}'}), 500


@bp.route('/insertreport', methods=['POST'])
@token_required
def report_mood(current_user):
    try:
        data = request.get_json()

        if not data or not data.get('mood_id') or not data.get('reason'):
            return jsonify({'code': 400, 'message': '缺少必要参数'}), 400

        result = mobile_mood_service.report_mood(
            current_user['id'],
            data['mood_id'],
            data['reason'],
            data.get('description', '')
        )

        if result['code'] != 0:
            return jsonify(result), 400

        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'举报失败: {str(e)}'}), 500


@bp.route('/insertviews/<int:mood_id>', methods=['POST'])
@token_required
def increment_views(current_user, mood_id):
    try:
        result = mobile_mood_service.increment_views(mood_id)

        if result['code'] != 0:
            return jsonify(result), 400

        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'增加浏览数失败: {str(e)}'}), 500

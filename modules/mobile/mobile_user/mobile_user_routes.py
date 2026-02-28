"""


移动端用户模块路由


"""





import datetime


import os


import uuid


from flask import Blueprint, request, jsonify, render_template, current_app


from werkzeug.utils import secure_filename


from config.database import BaseMySql


from modules.mobile.mobile_auth.mobile_auth_routes import token_required


from modules.mobile.mobile_user.mobile_user_services import MobileUserService





bp = Blueprint('mobile_user', __name__, url_prefix='/mobile/user', template_folder='templates')


mobile_user_service = MobileUserService()


db = BaseMySql()





ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}








def allowed_file(filename):


    return '.' in filename and filename.rsplit('.',1)[1].lower() in ALLOWED_EXTENSIONS








def save_avatar(file):


    if file and allowed_file(file.filename):


        filename = secure_filename(file.filename)


        ext = filename.rsplit('.',1)[1].lower()


        unique_filename = f"{uuid.uuid4().hex}.{ext}"





        upload_folder = os.path.join(current_app.root_path, 'static', 'uploads', 'avatars')


        os.makedirs(upload_folder, exist_ok=True)





        filepath = os.path.join(upload_folder, unique_filename)


        file.save(filepath)





        return f"/static/uploads/avatars/{unique_filename}"


    return None








@bp.route('/index')


def index():


    """手机端个人主页"""


    return render_template('mobile_user_profile.html')








@bp.route('/visit')


def visit():


    """手机端访问用户主页"""


    return render_template('mobile_visit.html')








@bp.route('/listuser', methods=['GET'])
@token_required
def get_current_user_profile(current_user):
    try:
        user_id = current_user['id']
        result = mobile_user_service.get_profile(user_id)
        return jsonify(result)
    except Exception as e:
        current_app.logger.error(f"获取用户资料异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500


@bp.route('/listuser/<int:user_id>', methods=['GET'])
@token_required
def get_user_profile(current_user, user_id):
    try:
        result = mobile_user_service.get_profile(user_id)
        return jsonify(result)
    except Exception as e:
        current_app.logger.error(f"获取用户资料异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500


@bp.route('/updateuser', methods=['PUT'])
@token_required
def updateuser(current_user):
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

        update_data['updated_at'] = datetime.datetime.now()

        result = mobile_user_service.update_profile(user_id, update_data)
        return jsonify(result)
    except Exception as e:
        current_app.logger.error(f"更新用户资料异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'更新失败: {str(e)}'}), 500


@bp.route('/insertavatar', methods=['POST'])
@token_required
def insertavatar(current_user):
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
        mobile_user_service.update_profile(user_id, update_data)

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


@bp.route('/insertfollow/<int:user_id>', methods=['POST'])
@token_required
def insertfollow(current_user, user_id):
    try:
        user_id_current = current_user['id']
        result = mobile_user_service.follow_user(user_id_current, user_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'关注失败: {str(e)}'}), 500


@bp.route('/deletefollow/<int:user_id>', methods=['DELETE'])
@token_required
def deletefollow(current_user, user_id):
    try:
        user_id_current = current_user['id']
        result = mobile_user_service.unfollow_user(user_id_current, user_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'取消关注失败: {str(e)}'}), 500



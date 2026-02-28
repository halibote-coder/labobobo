"""


用户模块路由


"""





import datetime


import os


import uuid


from flask import Blueprint, request, jsonify, current_app, render_template


from werkzeug.utils import secure_filename


from config.database import BaseMySql


from common.auth.decorators import token_required


from modules.web.user.user_services import UserService





bp = Blueprint('user', __name__, url_prefix='/user', template_folder='templates')


user_service = UserService()


db = BaseMySql()





ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}








def allowed_file(filename):


    """检查文件类型是否允许"""


    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS








def save_avatar(file):


    """保存头像到服务器"""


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








@bp.route('/index')


def index():


    """首页"""


    return render_template('profile.html')








@bp.route('/visit', methods=['GET'])


def visit():


    """访问其他用户主页"""


    user_id = request.args.get('userid')


    if not user_id:


        return jsonify({'code': 400, 'message': '用户ID不能为空'}), 400


    return render_template('profile.html')








@bp.route('/listuser', methods=['GET'])


@token_required


def get_current_user_profile(current_user):


    """获取当前用户的完整资料"""


    try:


        user_id = current_user['id']





        user = db.select_one(


            'users',


            fields=['id', 'username', 'email', 'avatar', 'bio', 'gender', 'location', 'occupation', 'website', 'achievement_points', 'created_at', 'updated_at'],


            where='id = %s',


            where_params=(user_id,)


        )





        if not user:


            return jsonify({'code': 404, 'message': '用户不存在'}), 404





        stats = db.select_with_subquery(


            table='users',


            fields='1',


            subqueries=[


                {'query': 'SELECT COUNT(*) FROM mood WHERE user_id = %s' % user_id, 'alias': 'moods_count'},


                {'query': 'SELECT COUNT(*) FROM user_follows WHERE user_id = %s' % user_id, 'alias': 'following_count'},


                {'query': 'SELECT COUNT(*) FROM user_follows WHERE following_id = %s' % user_id, 'alias': 'followers_count'},


                {'query': 'SELECT COUNT(*) FROM user_friends WHERE (user_id = %s OR friend_id = %s) AND status = "accepted"' % (user_id, user_id), 'alias': 'friends_count'}


            ]


        )


        stats = stats[0] if stats else {}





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








@bp.route('/insertfollow/<int:user_id>', methods=['POST'])


@token_required


def follow_user(current_user, user_id):


    """关注用户"""


    try:


        follower_id = current_user['id']





        if follower_id == user_id:


            return jsonify({'code': 400, 'message': '不能关注自己'}), 400





        target_user = db.select_one('users', fields=['id'], where='id = %s', where_params=(user_id,))


        if not target_user:


            return jsonify({'code': 404, 'message': '用户不存在'}), 404





        existing_follow = db.select_one(


            'user_follows',


            where='user_id = %s AND following_id = %s',


            where_params=(follower_id, user_id)


        )


        if existing_follow:


            return jsonify({'code': 400, 'message': '已经关注过该用户'}), 400





        db.insert('user_follows', {


            'user_id': follower_id,


            'following_id': user_id,


            'created_at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')


        })





        follower = db.select_one('users', fields=['username'], where='id = %s', where_params=(follower_id,))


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





        message_id = db.insert('messages', message_data)





        return jsonify({


            'code': 0,


            'message': '关注成功'


        })


    except Exception as e:


        print(f"关注用户异常: {str(e)}")


        return jsonify({'code': 500, 'message': f'关注失败: {str(e)}'}), 500








@bp.route('/deletefollow/<int:user_id>', methods=['DELETE'])


@token_required


def unfollow_user(current_user, user_id):


    """取消关注用户"""


    try:


        follower_id = current_user['id']





        if follower_id == user_id:


            return jsonify({'code': 400, 'message': '不能取消关注自己'}), 400





        existing_follow = db.select_one(


            'user_follows',


            fields='id',


            where='user_id = %s AND following_id = %s',


            where_params=(follower_id, user_id)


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








@bp.route('/listuser/<int:user_id>', methods=['GET'])


def get_user_profile(user_id):


    """获取指定用户的资料"""


    try:


        user = db.select_one(


            'users',


            fields=['id', 'username', 'email', 'avatar', 'bio', 'gender', 'location', 'occupation', 'website', 'achievement_points', 'created_at', 'updated_at'],


            where='id = %s',


            where_params=(user_id,)


        )





        if not user:


            return jsonify({'code': 404, 'message': '用户不存在'}), 404





        stats = db.select_with_subquery(


            table='users',


            fields='1',


            subqueries=[


                {'query': 'SELECT COUNT(*) FROM mood WHERE user_id = %s' % user_id, 'alias': 'moods_count'},


                {'query': 'SELECT COUNT(*) FROM user_follows WHERE user_id = %s' % user_id, 'alias': 'following_count'},


                {'query': 'SELECT COUNT(*) FROM user_follows WHERE following_id = %s' % user_id, 'alias': 'followers_count'},


                {'query': 'SELECT COUNT(*) FROM user_friends WHERE (user_id = %s OR friend_id = %s) AND status = "accepted"' % (user_id, user_id), 'alias': 'friends_count'}


            ]


        )


        stats = stats[0] if stats else {}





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








@bp.route('/updateuser', methods=['PUT'])


@token_required


def update_profile(current_user):


    """更新用户资料"""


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


            existing_user = db.select_one(


                'users',


                fields=['id'],


                where='username = %s AND id != %s',


                where_params=(update_data['username'], user_id)


            )


            if existing_user:


                return jsonify({'code': 400, 'message': '用户名已存在'}), 400





        if 'email' in update_data and update_data['email']:


            existing_email = db.select_one(


                'users',


                fields=['id'],


                where='email = %s AND id != %s',


                where_params=(update_data['email'], user_id)


            )


            if existing_email:


                return jsonify({'code': 400, 'message': '邮箱已存在'}), 400





        update_data['updated_at'] = datetime.datetime.now()





        if update_data:


            db.update('users', update_data, where='id = %s', where_params=(user_id,))





        user = db.select_one(


            'users',


            fields=['id', 'username', 'email', 'avatar', 'bio', 'gender', 'location', 'occupation', 'website', 'achievement_points', 'created_at', 'updated_at'],


            where='id = %s',


            where_params=(user_id,)


        )





        return jsonify({


            'code': 0,


            'message': '资料更新成功',


            'data': user


        })


    except Exception as e:


        print(f"更新用户资料异常: {str(e)}")


        return jsonify({'code': 500, 'message': f'更新失败: {str(e)}'}), 500








@bp.route('/insertavatar', methods=['POST'])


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


        print(f"上传头像异常: {str(e)}")


        return jsonify({'code': 500, 'message': f'上传失败: {str(e)}'}), 500








@bp.route('/updatepassword', methods=['PUT'])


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





        if old_password == new_password:


            return jsonify({'code': 400, 'message': '原密码和新密码不能一致'}), 400





        user = db.select_one('users', fields=['password_hash'], where='id = %s', where_params=(user_id,))


        if not user:


            return jsonify({'code': 404, 'message': '用户不存在'}), 404





        if not user_service.verify_password(user, old_password):


            return jsonify({'code': 400, 'message': '原密码错误'}), 400





        hashed_password = user_service.bcrypt.generate_password_hash(new_password).decode('utf-8')





        update_data = {


            'password_hash': hashed_password,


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








@bp.route('/search', methods=['GET'])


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





        search_query = '''


                       SELECT u.id, 


                              u.username, 


                              u.avatar, 


                              u.bio, 


                              u.location,


                              (SELECT COUNT(*) 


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


                       OFFSET %s 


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








@bp.route('/stats/<int:user_id>', methods=['GET'])


@token_required


def get_user_stats(current_user, user_id):


    """获取用户统计数据"""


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



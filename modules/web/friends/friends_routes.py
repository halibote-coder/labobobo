"""


PC端好友模块路由


"""





import datetime


from flask import Blueprint, request, jsonify, render_template


from config.database import BaseMySql


from common.auth.decorators import token_required


from modules.web.friends.friends_services import FriendsService





bp = Blueprint('pc_friends', __name__, url_prefix='/friends', template_folder='templates')


friends_service = FriendsService()


db = BaseMySql()








@bp.route('/index')


def index():


    """首页"""


    return render_template('friends.html')








@bp.route('/listfriend', methods=['GET'])


@token_required


def get_friend_list(current_user):


    """获取好友列表"""


    try:


        user_id = current_user['id']


        page = request.args.get('page', 1, type=int)


        page_size = request.args.get('pageSize', 20, type=int)


        


        result = friends_service.get_friend_list(user_id, page, page_size)


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500








@bp.route('/insertfriendrequest', methods=['POST'])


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


        


        result = friends_service.send_friend_request(user_id, friend_id, message)

        if result['code'] != 0:
            return jsonify(result), 400

        sender = db.select_one('users', fields=['username', 'avatar'], where='id = %s', where_params=(user_id,))
        result['data']['sender'] = sender
        
        sender_name = sender.get('username', '用户') if sender else '用户'
        message_content = f'{sender_name} 请求添加您为好友'
        if message:
            message_content += f'，附言：{message}'

        notification = {
            'sender_id': user_id,
            'receiver_id': friend_id,
            'subject': '好友申请',
            'content': message_content,
            'is_read': 0,
            'is_deleted_by_sender': 0,
            'is_deleted_by_receiver': 0,
            'created_at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        db.insert('messages', notification)

        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'发送失败: {str(e)}'}), 500








@bp.route('/listfriendrequest', methods=['GET'])


@token_required


def get_friend_requests(current_user):


    """获取收到的好友请求列表"""


    try:


        user_id = current_user['id']


        page = request.args.get('page', 1, type=int)


        page_size = request.args.get('pageSize', 20, type=int)


        


        result = friends_service.get_friend_requests(user_id, page, page_size)


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500








@bp.route('/updatefriendrequest/<int:request_id>', methods=['PUT'])


@token_required


def handle_friend_request(current_user, request_id):


    """处理好友请求（接受/拒绝）"""


    try:


        user_id = current_user['id']


        data = request.get_json()


        


        if not data:


            return jsonify({'code': 400, 'message': '请求数据不能为空'}), 400


        


        action = data.get('action', '').strip().lower()


        


        result = friends_service.handle_friend_request(user_id, request_id, action)


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'处理失败: {str(e)}'}), 500








@bp.route('/listfriendstatus/<int:friend_id>', methods=['GET'])


@token_required


def check_friend_status(current_user, friend_id):


    """检查好友状态"""


    try:


        user_id = current_user['id']


        result = friends_service.check_friend_status(user_id, friend_id)


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'检查失败: {str(e)}'}), 500








@bp.route('/deletefriend/<int:friend_id>', methods=['DELETE'])


@token_required


def delete_friend(current_user, friend_id):


    """删除好友"""


    try:


        user_id = current_user['id']


        result = friends_service.delete_friend(user_id, friend_id)


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'删除失败: {str(e)}'}), 500








@bp.route('/recommendations', methods=['GET'])


@token_required


def get_friend_recommendations(current_user):


    """获取推荐好友列表"""


    try:


        user_id = current_user['id']


        page = request.args.get('page', 1, type=int)


        page_size = request.args.get('pageSize', 20, type=int)


        


        result = friends_service.get_recommendations(user_id, page, page_size)


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500








@bp.route('/groups', methods=['GET'])


@token_required


def get_friend_groups(current_user):


    """获取好友分组"""


    try:


        user_id = current_user['id']


        result = friends_service.get_friend_groups(user_id)


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500








@bp.route('/group', methods=['POST'])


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


        


        result = friends_service.create_friend_group(user_id, name, description)


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'创建失败: {str(e)}'}), 500








@bp.route('/group/<int:group_id>', methods=['PUT'])


@token_required


def update_friend_group(current_user, group_id):


    """更新好友分组"""


    try:


        user_id = current_user['id']


        data = request.get_json()


        


        if not data:


            return jsonify({'code': 400, 'message': '请求数据不能为空'}), 400


        


        name = data.get('name', '').strip() if 'name' in data else None


        description = data.get('description', '').strip() if 'description' in data else None


        


        result = friends_service.update_friend_group(user_id, group_id, name, description)


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'更新失败: {str(e)}'}), 500








@bp.route('/group/<int:group_id>', methods=['DELETE'])


@token_required


def delete_friend_group(current_user, group_id):


    """删除好友分组"""


    try:


        user_id = current_user['id']


        result = friends_service.delete_friend_group(user_id, group_id)


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'删除失败: {str(e)}'}), 500








@bp.route('/group/<int:group_id>/add/<int:friend_id>', methods=['POST'])


@token_required


def add_friend_to_group(current_user, group_id, friend_id):


    """将好友添加到分组"""


    try:


        user_id = current_user['id']


        result = friends_service.add_friend_to_group(user_id, group_id, friend_id)


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'添加失败: {str(e)}'}), 500








@bp.route('/group/<int:group_id>/remove/<int:friend_id>', methods=['DELETE'])


@token_required


def remove_friend_from_group(current_user, group_id, friend_id):


    """从分组中移除好友"""


    try:


        user_id = current_user['id']


        result = friends_service.remove_friend_from_group(user_id, group_id, friend_id)


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'移除失败: {str(e)}'}), 500








@bp.route('/group/<int:group_id>/friends', methods=['GET'])


@token_required


def get_group_friends(current_user, group_id):


    """获取分组中的好友"""


    try:


        user_id = current_user['id']


        result = friends_service.get_group_friends(user_id, group_id)


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500



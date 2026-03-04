"""
管理员用户管理模块路由
"""
import datetime
from flask import Blueprint, request, jsonify, render_template
from config.database import BaseMySql
from common.auth.admin_decorators import admin_required

bp = Blueprint('admin_users', __name__, url_prefix='/admin/users', template_folder='templates')
db = BaseMySql()


@bp.route('/')
def index():
    """用户管理页面"""
    return render_template('users.html')


@bp.route('/list', methods=['GET'])
@admin_required
def get_users():
    """获取所有用户列表"""
    try:
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('pageSize', 10, type=int)
        offset = (page - 1) * page_size

        search = request.args.get('search', '')
        status = request.args.get('status', '')

        where_conditions = []
        where_params = []

        if search:
            where_conditions.append('(username LIKE %s OR email LIKE %s)')
            where_params.extend([f'%{search}%', f'%{search}%'])

        if status:
            where_conditions.append('status = %s')
            where_params.append(status)

        where_clause = ' AND '.join(where_conditions) if where_conditions else '1=1'

        total = db.count('users', where=where_clause, where_params=tuple(where_params) if where_params else None)

        where_params.extend([page_size, offset])
        users = db.select('users', where=where_clause, where_params=tuple(where_params), order_by='created_at DESC', limit=page_size, offset=offset)

        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'users': users,
                'total': total,
                'page': page,
                'pageSize': page_size
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取用户列表失败: {str(e)}'
        }), 500


@bp.route('/', methods=['POST'])
@admin_required
def create_user():
    """创建用户"""
    try:
        data = request.get_json()

        username = data.get('username', '')
        email = data.get('email', '')
        password = data.get('password', '')
        bio = data.get('bio', '')
        gender = data.get('gender', 'other')
        location = data.get('location', '')
        occupation = data.get('occupation', '')
        website = data.get('website', '')
        status = data.get('status', 'active')

        if not username:
            return jsonify({
                'code': 400,
                'message': '用户名不能为空'
            }), 400

        if not email:
            return jsonify({
                'code': 400,
                'message': '邮箱不能为空'
            }), 400

        if not password:
            return jsonify({
                'code': 400,
                'message': '密码不能为空'
            }), 400

        from flask_bcrypt import Bcrypt
        bcrypt = Bcrypt()
        password_hash = bcrypt.generate_password_hash(password).decode('utf-8')

        user_data = {
            'username': username,
            'email': email,
            'password_hash': password_hash,
            'bio': bio,
            'gender': gender,
            'location': location,
            'occupation': occupation,
            'website': website,
            'status': status,
            'achievement_points': 0,
            'created_at': datetime.datetime.now()
        }

        user_id = db.insert('users', user_data)

        return jsonify({
            'code': 0,
            'message': '创建成功',
            'data': {'user_id': user_id}
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'创建用户失败: {str(e)}'
        }), 500


@bp.route('/<int:user_id>', methods=['GET'])
@admin_required
def get_user(user_id):
    """获取单个用户详情"""
    try:
        user = db.select_one('users', where='id = %s', where_params=(user_id,))

        if not user:
            return jsonify({
                'code': 404,
                'message': '用户不存在'
            }), 404

        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {'user': user}
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取用户详情失败: {str(e)}'
        }), 500


@bp.route('/<int:user_id>', methods=['PUT'])
@admin_required
def update_user(user_id):
    """更新用户"""
    try:
        data = request.get_json()

        update_data = {}
        for field in ['username', 'email', 'bio', 'gender', 'location', 'occupation', 'website', 'status']:
            if field in data:
                update_data[field] = data[field]

        if update_data:
            update_data['updated_at'] = datetime.datetime.now()
            db.update('users', update_data, where='id = %s', where_params=(user_id,))

        return jsonify({
            'code': 0,
            'message': '更新成功'
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'更新用户失败: {str(e)}'
        }), 500


@bp.route('/<int:user_id>', methods=['DELETE'])
@admin_required
def delete_user(user_id):
    """删除用户"""
    try:
        db.delete_one('users', where='id = %s', where_params=(user_id,))
        return jsonify({
            'code': 0,
            'message': '删除成功'
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'删除用户失败: {str(e)}'
        }), 500

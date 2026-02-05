import datetime
import bcrypt
from flask import Blueprint, request, jsonify, render_template
from core.config import BaseMySql
from utils.admin_decorators import admin_required

app = Blueprint('admin_users', __name__, url_prefix='/admin/users')
db = BaseMySql()


@app.route('/')
@admin_required
def index():
    """用户管理页面"""
    return render_template('admin/users.html')


@app.route('/list', methods=['GET'])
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
        
        count_query = f'SELECT COUNT(*) as total FROM users WHERE {where_clause}'
        total_result = db.query_one(count_query, tuple(where_params) if where_params else ())
        total = total_result['total'] if total_result else 0
        
        query = f'''
            SELECT *
            FROM users
            WHERE {where_clause}
            ORDER BY created_at DESC
            LIMIT %s OFFSET %s
        '''
        where_params.extend([page_size, offset])
        users = db.query(query, tuple(where_params))
        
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


@app.route('/<int:user_id>', methods=['GET'])
@admin_required
def get_user(user_id):
    """获取单个用户详情"""
    try:
        query = '''
            SELECT *
            FROM users
            WHERE id = %s
        '''
        user = db.query_one(query, (user_id,))
        
        if not user:
            return jsonify({
                'code': 404,
                'message': '用户不存在'
            }), 404
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'user': user
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取用户详情失败: {str(e)}'
        }), 500


@app.route('/', methods=['POST'])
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
        
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        
        query = '''
            INSERT INTO users (username, email, password, bio, gender, location, occupation, website, created_at, updated_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        '''
        params = (
            username, email, hashed_password.decode('utf-8'), bio, gender, 
            location, occupation, website, status,
            datetime.datetime.now(), datetime.datetime.now()
        )
        
        user_id = db.execute(query, params)
        
        return jsonify({
            'code': 0,
            'message': '用户创建成功',
            'data': {
                'user_id': user_id
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'创建用户失败: {str(e)}'
        }), 500


@app.route('/<int:user_id>', methods=['PUT'])
@admin_required
def update_user(user_id):
    """更新用户"""
    try:
        data = request.get_json()
        
        username = data.get('username')
        email = data.get('email')
        bio = data.get('bio')
        gender = data.get('gender')
        location = data.get('location')
        occupation = data.get('occupation')
        website = data.get('website')
        achievement_points = data.get('achievement_points')
        status = data.get('status')
        password = data.get('password')
        
        update_fields = []
        update_params = []
        
        if username is not None:
            update_fields.append('username = %s')
            update_params.append(username)
        
        if email is not None:
            update_fields.append('email = %s')
            update_params.append(email)
        
        if bio is not None:
            update_fields.append('bio = %s')
            update_params.append(bio)
        
        if gender is not None:
            update_fields.append('gender = %s')
            update_params.append(gender)
        
        if location is not None:
            update_fields.append('location = %s')
            update_params.append(location)
        
        if occupation is not None:
            update_fields.append('occupation = %s')
            update_params.append(occupation)
        
        if website is not None:
            update_fields.append('website = %s')
            update_params.append(website)
        
        if achievement_points is not None:
            update_fields.append('achievement_points = %s')
            update_params.append(achievement_points)
        
        if status is not None:
            update_fields.append('status = %s')
            update_params.append(status)
        
        if password:
            hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
            update_fields.append('password = %s')
            update_params.append(hashed_password.decode('utf-8'))
        
        if not update_fields:
            return jsonify({
                'code': 400,
                'message': '没有要更新的字段'
            }), 400
        
        update_fields.append('updated_at = %s')
        update_params.append(datetime.datetime.now())
        update_params.append(user_id)
        
        query = f'UPDATE users SET {", ".join(update_fields)} WHERE id = %s'
        db.execute(query, tuple(update_params))
        
        return jsonify({
            'code': 0,
            'message': '用户更新成功'
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'更新用户失败: {str(e)}'
        }), 500


@app.route('/<int:user_id>', methods=['DELETE'])
@admin_required
def delete_user(user_id):
    """删除用户"""
    try:
        query = 'DELETE FROM users WHERE id = %s'
        db.execute(query, (user_id,))
        
        return jsonify({
            'code': 0,
            'message': '用户删除成功'
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'删除用户失败: {str(e)}'
        }), 500

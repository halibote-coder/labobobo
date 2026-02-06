import datetime
import bcrypt
from flask import Blueprint, request, jsonify, render_template
from core.config import BaseMySql
from utils.admin_decorators import admin_required

app = Blueprint('admin_admins', __name__, url_prefix='/admin/admins')
db = BaseMySql()





@app.route('/')
@admin_required
def index():
    
    return render_template('admin/admins.html')


@app.route('/list', methods=['GET'])
@admin_required
def get_admins():
    
    
    try:
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('pageSize', 10, type=int)
        offset = (page - 1) * page_size
        
        search = request.args.get('search', '')
        status = request.args.get('status', '')
        
        where_conditions = []
        where_params = []
        
        if search:
            where_conditions.append('username LIKE %s')
            where_params.append(f'%{search}%')
        
        if status:
            where_conditions.append('status = %s')
            where_params.append(status)
        
        where_clause = ' AND '.join(where_conditions) if where_conditions else '1=1'
        
        count_query = f'SELECT COUNT(*) as total FROM system_users WHERE {where_clause}'
        total_result = db.query_one(count_query, tuple(where_params) if where_params else ())
        total = total_result['total'] if total_result else 0
        
        query = f'''
            SELECT id, username, role, status, created_at, updated_at
            FROM system_users
            WHERE {where_clause}
            ORDER BY id DESC
            LIMIT %s OFFSET %s
        '''
        where_params.extend([page_size, offset])
        admins = db.query(query, tuple(where_params))
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'admins': admins,
                'total': total,
                'page': page,
                'pageSize': page_size
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取管理员列表失败: {str(e)}'
        }), 500


@app.route('/<int:admin_id>', methods=['GET'])
@admin_required
def get_admin(admin_id):
    
    
    try:
        query = '''
            SELECT id, username, role, status, created_at, updated_at
            FROM system_users
            WHERE id = %s
        '''
        admin = db.query_one(query, (admin_id,))
        
        if not admin:
            return jsonify({
                'code': 404,
                'message': '管理员不存在'
            }), 404
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'admin': admin
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取管理员详情失败: {str(e)}'
        }), 500


@app.route('/', methods=['POST'])
@admin_required
def create_admin():
    
    
    try:
        data = request.get_json()
        
        username = data.get('username', '')
        password = data.get('password', '')
        role = data.get('role', 'admin')
        status = data.get('status', 'active')
        
        if not username:
            return jsonify({
                'code': 400,
                'message': '用户名不能为空'
            }), 400
        
        if not password:
            return jsonify({
                'code': 400,
                'message': '密码不能为空'
            }), 400
        
        existing_admin = db.query_one('SELECT id FROM system_users WHERE username = %s', (username,))
        if existing_admin:
            return jsonify({
                'code': 400,
                'message': '用户名已存在'
            }), 400
        
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        
        query = '''
            INSERT INTO system_users (username, password, salt, role, status, created_at, updated_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        '''
        params = (
            username, hashed_password.decode('utf-8'), 'admin', role, status,
            datetime.datetime.now(), datetime.datetime.now()
        )
        
        admin_id = db.execute(query, params)
        
        return jsonify({
            'code': 0,
            'message': '管理员创建成功',
            'data': {
                'admin_id': admin_id
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'创建管理员失败: {str(e)}'
        }), 500


@app.route('/<int:admin_id>', methods=['PUT'])
@admin_required
def update_admin(admin_id):
    
    
    try:
        admin = db.query_one('SELECT * FROM system_users WHERE id = %s', (admin_id,))
        if not admin:
            return jsonify({
                'code': 404,
                'message': '管理员不存在'
            }), 404
        
        if admin['username'] != 'admin':
            return jsonify({
                'code': 400,
                'message': '不能修改默认管理员'
            }), 400
        
        data = request.get_json()
        
        username = data.get('username')
        password = data.get('password')
        role = data.get('role')
        status = data.get('status')
        
        update_fields = []
        update_params = []
        
        if username is not None:
            existing_admin = db.query_one('SELECT id FROM system_users WHERE username = %s AND id != %s', 
                                       (username, admin_id))
            if existing_admin:
                return jsonify({
                    'code': 400,
                    'message': '用户名已存在'
                }), 400
            update_fields.append('username = %s')
            update_params.append(username)
        
        if password:
            hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
            update_fields.append('password = %s')
            update_params.append(hashed_password.decode('utf-8'))
        
        if role is not None:
            update_fields.append('role = %s')
            update_params.append(role)
        
        if status is not None:
            update_fields.append('status = %s')
            update_params.append(status)
        
        if not update_fields:
            return jsonify({
                'code': 400,
                'message': '没有要更新的字段'
            }), 400
        
        update_fields.append('updated_at = %s')
        update_params.append(datetime.datetime.now())
        update_params.append(admin_id)
        
        query = f'UPDATE system_users SET {", ".join(update_fields)} WHERE id = %s'
        db.execute(query, tuple(update_params))
        
        return jsonify({
            'code': 0,
            'message': '管理员更新成功'
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'更新管理员失败: {str(e)}'
        }), 500


@app.route('/<int:admin_id>', methods=['DELETE'])
@admin_required
def delete_admin(admin_id):
    
    
    try:
        admin = db.query_one('SELECT * FROM system_users WHERE id = %s', (admin_id,))
        if not admin:
            return jsonify({
                'code': 404,
                'message': '管理员不存在'
            }), 404
        
        if admin['username'] != 'admin':
            return jsonify({
                'code': 400,
                'message': '不能删除默认管理员'
            }), 400
        
        query = 'DELETE FROM system_users WHERE id = %s'
        db.execute(query, (admin_id,))
        
        return jsonify({
            'code': 0,
            'message': '管理员删除成功'
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'删除管理员失败: {str(e)}'
        }), 500

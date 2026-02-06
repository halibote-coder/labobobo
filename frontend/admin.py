import datetime

from flask import Blueprint, request, jsonify
from flask_bcrypt import Bcrypt

from core.config import BaseMySql
from frontend.auth import token_required

app = Blueprint('admin', __name__, url_prefix='/admin')
bcrypt = Bcrypt()
db = BaseMySql()


def ensure_system_users_table():
    try:
        table_exists = db.table_exists('system_users')
        if not table_exists:
            system_users_table = {
                'id': 'INT AUTO_INCREMENT',
                'username': 'VARCHAR(50) NOT NULL',
                'password': 'VARCHAR(255) NOT NULL',
                'salt': 'VARCHAR(255) NOT NULL',
                'role': "VARCHAR(20) NOT NULL DEFAULT 'admin'",
                'status': "VARCHAR(20) NOT NULL DEFAULT 'active'",
                'created_at': 'TIMESTAMP DEFAULT CURRENT_TIMESTAMP',
                'updated_at': 'TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP'
            }
            db.create_table('system_users', system_users_table, primary_key='id')
            db.execute('CREATE UNIQUE INDEX idx_username ON system_users(username)')
            
            default_admin = {
                'username': 'admin',
                'password': bcrypt.generate_password_hash('admin').decode('utf-8'),
                'salt': 'admin',
                'role': 'admin',
                'status': 'active'
            }
            db.insert('system_users', default_admin)
    except Exception as e:
        print(f"Error ensuring system_users table: {e}")


@app.route('/admins', methods=['GET'])
def get_admins():
    ensure_system_users_table()
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    search = request.args.get('search', '')
    status = request.args.get('status', '')
    
    offset = (page - 1) * per_page
    
    where_clause = '1=1'
    where_params = []
    
    if search:
        where_clause += ' AND username LIKE %s'
        where_params.append(f'%{search}%')
    
    if status:
        where_clause += ' AND status = %s'
        where_params.append(status)
    
    admins = db.select('system_users',
                      where=where_clause,
                      where_params=tuple(where_params) if where_params else None,
                      order_by='id DESC',
                      limit=per_page,
                      offset=offset)
    
    total = db.count('system_users', where=where_clause, where_params=tuple(where_params) if where_params else None)
    has_more = offset + len(admins) < total
    
    for admin in admins:
        admin.pop('password', None)
        admin.pop('salt', None)
    
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': {
            'admins': admins,
            'has_more': has_more,
            'total': total
        }
    })


@app.route('/admins/<int:admin_id>', methods=['GET'])
def get_admin(admin_id):
    ensure_system_users_table()
    
    admin = db.query_one('SELECT * FROM system_users WHERE id = %s', (admin_id,))
    if not admin:
        return jsonify({
            'code': 1,
            'message': 'Admin not found'
        }), 404
    
    admin.pop('password', None)
    admin.pop('salt', None)
    
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': admin
    })


@app.route('/admins', methods=['POST'])
def create_admin():
    ensure_system_users_table()
    
    data = request.get_json()
    
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({
            'code': 1,
            'message': 'Missing required fields'
        }), 400
    
    username_exists = db.count('system_users', 'username = %s', (data['username'],))
    if username_exists:
        return jsonify({
            'code': 1,
            'message': 'Username already exists'
        }), 400
    
    hashed_password = bcrypt.generate_password_hash(data['password']).decode('utf-8')
    
    admin_data = {
        'username': data['username'],
        'password': hashed_password,
        'salt': 'admin',
        'role': data.get('role', 'admin'),
        'status': data.get('status', 'active')
    }
    
    admin_id = db.insert('system_users', admin_data)
    admin_data['id'] = admin_id
    admin_data.pop('password', None)
    admin_data.pop('salt', None)
    
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': admin_data
    }), 201


@app.route('/admins/<int:admin_id>', methods=['PUT'])
def update_admin(admin_id):
    ensure_system_users_table()
    
    admin = db.query_one('SELECT * FROM system_users WHERE id = %s', (admin_id,))
    if not admin:
        return jsonify({
            'code': 1,
            'message': 'Admin not found'
        }), 404
    
    data = request.get_json()
    
    update_data = {}
    
    if data.get('username'):
        username_exists = db.count('system_users', 'username = %s AND id != %s', 
                                 (data['username'], admin_id))
        if username_exists:
            return jsonify({
                'code': 1,
                'message': 'Username already exists'
            }), 400
        update_data['username'] = data['username']
    
    if data.get('password'):
        update_data['password'] = bcrypt.generate_password_hash(data['password']).decode('utf-8')
    
    if data.get('role'):
        update_data['role'] = data['role']
    
    if data.get('status'):
        update_data['status'] = data['status']
    
    db.update('system_users', update_data, where='id = %s', where_params=(admin_id,))
    
    updated_admin = db.query_one('SELECT * FROM system_users WHERE id = %s', (admin_id,))
    updated_admin.pop('password', None)
    updated_admin.pop('salt', None)
    
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': updated_admin
    })


@app.route('/admins/<int:admin_id>', methods=['DELETE'])
def delete_admin(admin_id):
    ensure_system_users_table()
    
    admin = db.query_one('SELECT * FROM system_users WHERE id = %s', (admin_id,))
    if not admin:
        return jsonify({
            'code': 1,
            'message': 'Admin not found'
        }), 404
    
    if admin['username'] == 'admin':
        return jsonify({
            'code': 1,
            'message': 'Cannot delete default admin'
        }), 400
    
    db.delete_one('system_users', where='id = %s', where_params=(admin_id,))
    
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': {'id': admin_id}
    })

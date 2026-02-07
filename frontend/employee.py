import datetime
from flask import Blueprint, request, jsonify, render_template
from core.config import BaseMySql
from frontend.auth import token_required

app = Blueprint('employee', __name__, url_prefix='/employee')
db = BaseMySql()


@app.route('/')
@token_required
def index(current_user):
    """员工管理页面"""
    return render_template('employee.html')


@app.route('/list', methods=['GET'])
@token_required
def get_employees(current_user):
    """获取员工列表"""
    try:
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('pageSize', 10, type=int)
        offset = (page - 1) * page_size
        
        search = request.args.get('search', '')
        status = request.args.get('status', '')
        department = request.args.get('department', '')
        
        where_conditions = []
        where_params = []
        
        if search:
            where_conditions.append('(name LIKE %s OR email LIKE %s OR phone LIKE %s)')
            where_params.extend([f'%{search}%', f'%{search}%', f'%{search}%'])
        
        if status:
            where_conditions.append('status = %s')
            where_params.append(status)
        
        if department:
            where_conditions.append('department = %s')
            where_params.append(department)
        
        where_clause = ' AND '.join(where_conditions) if where_conditions else '1=1'
        
        count_query = f'SELECT COUNT(*) as total FROM employee WHERE {where_clause}'
        total_result = db.query_one(count_query, tuple(where_params) if where_params else ())
        total = total_result['total'] if total_result else 0
        
        query = f'''
            SELECT *
            FROM employee
            WHERE {where_clause}
            ORDER BY created_at DESC
            LIMIT %s OFFSET %s
        '''
        where_params.extend([page_size, offset])
        employees = db.query(query, tuple(where_params))
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'employees': employees,
                'total': total,
                'page': page,
                'pageSize': page_size,
                'has_more': page * page_size < total
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取员工列表失败: {str(e)}'
        }), 500


@app.route('/<int:employee_id>', methods=['GET'])
@token_required
def get_employee(current_user, employee_id):
    """获取单个员工详情"""
    try:
        query = '''
            SELECT *
            FROM employee
            WHERE id = %s
        '''
        employee = db.query_one(query, (employee_id,))
        
        if not employee:
            return jsonify({
                'code': 404,
                'message': '员工不存在'
            }), 404
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'employee': employee
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取员工详情失败: {str(e)}'
        }), 500


@app.route('/', methods=['POST'])
@token_required
def create_employee(current_user):
    """创建员工"""
    try:
        data = request.get_json()
        
        name = data.get('name', '')
        email = data.get('email', '')
        phone = data.get('phone', '')
        department = data.get('department', '')
        position = data.get('position', '')
        status = data.get('status', 'active')
        hire_date = data.get('hire_date')
        salary = data.get('salary')
        
        if not name:
            return jsonify({
                'code': 400,
                'message': '员工姓名不能为空'
            }), 400
        
        if not email:
            return jsonify({
                'code': 400,
                'message': '员工邮箱不能为空'
            }), 400
        
        query = '''
            INSERT INTO employee (name, email, phone, department, position, status, hire_date, salary, created_at, updated_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        '''
        params = (
            name, email, phone, department, position, status, 
            hire_date, salary, datetime.datetime.now(), datetime.datetime.now()
        )
        
        employee_id = db.execute(query, params)
        
        return jsonify({
            'code': 0,
            'message': '员工创建成功',
            'data': {
                'employee_id': employee_id
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'创建员工失败: {str(e)}'
        }), 500


@app.route('/<int:employee_id>', methods=['PUT'])
@token_required
def update_employee(current_user, employee_id):
    """更新员工"""
    try:
        data = request.get_json()
        
        name = data.get('name')
        email = data.get('email')
        phone = data.get('phone')
        department = data.get('department')
        position = data.get('position')
        status = data.get('status')
        hire_date = data.get('hire_date')
        salary = data.get('salary')
        
        update_fields = []
        update_params = []
        
        if name is not None:
            update_fields.append('name = %s')
            update_params.append(name)
        
        if email is not None:
            update_fields.append('email = %s')
            update_params.append(email)
        
        if phone is not None:
            update_fields.append('phone = %s')
            update_params.append(phone)
        
        if department is not None:
            update_fields.append('department = %s')
            update_params.append(department)
        
        if position is not None:
            update_fields.append('position = %s')
            update_params.append(position)
        
        if status is not None:
            update_fields.append('status = %s')
            update_params.append(status)
        
        if hire_date is not None:
            update_fields.append('hire_date = %s')
            update_params.append(hire_date)
        
        if salary is not None:
            update_fields.append('salary = %s')
            update_params.append(salary)
        
        if not update_fields:
            return jsonify({
                'code': 400,
                'message': '没有要更新的字段'
            }), 400
        
        update_fields.append('updated_at = %s')
        update_params.append(datetime.datetime.now())
        update_params.append(employee_id)
        
        query = f'UPDATE employee SET {", ".join(update_fields)} WHERE id = %s'
        db.execute(query, tuple(update_params))
        
        return jsonify({
            'code': 0,
            'message': '员工更新成功'
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'更新员工失败: {str(e)}'
        }), 500


@app.route('/<int:employee_id>', methods=['DELETE'])
@token_required
def delete_employee(current_user, employee_id):
    """删除员工"""
    try:
        query = 'DELETE FROM employee WHERE id = %s'
        db.execute(query, (employee_id,))
        
        return jsonify({
            'code': 0,
            'message': '员工删除成功'
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'删除员工失败: {str(e)}'
        }), 500


@app.route('/departments', methods=['GET'])
@token_required
def get_departments(current_user):
    """获取所有部门列表"""
    try:
        query = '''
            SELECT DISTINCT department
            FROM employee
            WHERE department IS NOT NULL AND department != ''
            ORDER BY department
        '''
        departments = db.query(query)
        
        department_list = [dept['department'] for dept in departments]
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'departments': department_list
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取部门列表失败: {str(e)}'
        }), 500


@app.route('/stats', methods=['GET'])
@token_required
def get_stats(current_user):
    """获取员工统计信息"""
    try:
        total_query = 'SELECT COUNT(*) as total FROM employee'
        total_result = db.query_one(total_query)
        total = total_result['total'] if total_result else 0
        
        active_query = "SELECT COUNT(*) as active FROM employee WHERE status = 'active'"
        active_result = db.query_one(active_query)
        active = active_result['active'] if active_result else 0
        
        inactive_query = "SELECT COUNT(*) as inactive FROM employee WHERE status = 'inactive'"
        inactive_result = db.query_one(inactive_query)
        inactive = inactive_result['inactive'] if inactive_result else 0
        
        department_query = '''
            SELECT department, COUNT(*) as count
            FROM employee
            WHERE department IS NOT NULL AND department != ''
            GROUP BY department
            ORDER BY count DESC
        '''
        departments = db.query(department_query)
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'total': total,
                'active': active,
                'inactive': inactive,
                'departments': departments
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取统计信息失败: {str(e)}'
        }), 500

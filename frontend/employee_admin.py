import datetime
from flask import Blueprint, request, jsonify, send_file
from core.config import BaseMySql
from frontend.auth import token_required
import io
import csv

app = Blueprint('employee_admin', __name__, url_prefix='/employee/admin')
db = BaseMySql()


@app.route('/batch_delete', methods=['POST'])
@token_required
def batch_delete(current_user):
    """批量删除员工"""
    try:
        data = request.get_json()
        employee_ids = data.get('employee_ids', [])
        
        if not employee_ids:
            return jsonify({
                'code': 400,
                'message': '请选择要删除的员工'
            }), 400
        
        placeholders = ', '.join(['%s'] * len(employee_ids))
        query = f'DELETE FROM employee WHERE id IN ({placeholders})'
        db.execute(query, tuple(employee_ids))
        
        return jsonify({
            'code': 0,
            'message': f'成功删除 {len(employee_ids)} 个员工'
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'批量删除失败: {str(e)}'
        }), 500


@app.route('/batch_update_status', methods=['POST'])
@token_required
def batch_update_status(current_user):
    """批量更新员工状态"""
    try:
        data = request.get_json()
        employee_ids = data.get('employee_ids', [])
        status = data.get('status', 'active')
        
        if not employee_ids:
            return jsonify({
                'code': 400,
                'message': '请选择要更新的员工'
            }), 400
        
        placeholders = ', '.join(['%s'] * len(employee_ids))
        query = f'UPDATE employee SET status = %s, updated_at = %s WHERE id IN ({placeholders})'
        params = [status, datetime.datetime.now()] + employee_ids
        db.execute(query, tuple(params))
        
        return jsonify({
            'code': 0,
            'message': f'成功更新 {len(employee_ids)} 个员工的状态'
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'批量更新状态失败: {str(e)}'
        }), 500


@app.route('/export', methods=['GET'])
@token_required
def export_employees(current_user):
    """导出员工数据为CSV"""
    try:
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
        
        query = f'''
            SELECT id, name, email, phone, department, position, status, hire_date, salary, created_at, updated_at
            FROM employee
            WHERE {where_clause}
            ORDER BY created_at DESC
        '''
        employees = db.query(query, tuple(where_params))
        
        output = io.StringIO()
        writer = csv.writer(output)
        
        writer.writerow(['ID', '姓名', '邮箱', '电话', '部门', '职位', '状态', '入职日期', '薪资', '创建时间', '更新时间'])
        
        for emp in employees:
            writer.writerow([
                emp['id'],
                emp['name'],
                emp['email'],
                emp['phone'],
                emp['department'],
                emp['position'],
                emp['status'],
                emp['hire_date'],
                emp['salary'],
                emp['created_at'],
                emp['updated_at']
            ])
        
        output.seek(0)
        
        return send_file(
            io.BytesIO(output.getvalue().encode('utf-8-sig')),
            mimetype='text/csv',
            as_attachment=True,
            download_name=f'employees_{datetime.datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
        )
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'导出失败: {str(e)}'
        }), 500


@app.route('/import', methods=['POST'])
@token_required
def import_employees(current_user):
    """导入员工数据"""
    try:
        if 'file' not in request.files:
            return jsonify({
                'code': 400,
                'message': '请选择要导入的文件'
            }), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({
                'code': 400,
                'message': '请选择要导入的文件'
            }), 400
        
        if not file.filename.endswith('.csv'):
            return jsonify({
                'code': 400,
                'message': '只支持CSV文件格式'
            }), 400
        
        stream = io.StringIO(file.stream.read().decode('utf-8-sig'))
        reader = csv.DictReader(stream)
        
        success_count = 0
        error_count = 0
        errors = []
        
        for row_num, row in enumerate(reader, start=2):
            try:
                if not row.get('name') or not row.get('email'):
                    errors.append(f'第{row_num}行：姓名和邮箱不能为空')
                    error_count += 1
                    continue
                
                query = '''
                    INSERT INTO employee (name, email, phone, department, position, status, hire_date, salary, created_at, updated_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                '''
                params = (
                    row.get('name', ''),
                    row.get('email', ''),
                    row.get('phone', ''),
                    row.get('department', ''),
                    row.get('position', ''),
                    row.get('status', 'active'),
                    row.get('hire_date'),
                    row.get('salary'),
                    datetime.datetime.now(),
                    datetime.datetime.now()
                )
                
                db.execute(query, params)
                success_count += 1
                
            except Exception as e:
                errors.append(f'第{row_num}行：{str(e)}')
                error_count += 1
        
        return jsonify({
            'code': 0,
            'message': f'导入完成，成功 {success_count} 条，失败 {error_count} 条',
            'data': {
                'success_count': success_count,
                'error_count': error_count,
                'errors': errors[:10]
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'导入失败: {str(e)}'
        }), 500


@app.route('/advanced_search', methods=['POST'])
@token_required
def advanced_search(current_user):
    """高级搜索"""
    try:
        data = request.get_json()
        
        page = data.get('page', 1)
        page_size = data.get('pageSize', 10)
        offset = (page - 1) * page_size
        
        name = data.get('name', '')
        email = data.get('email', '')
        phone = data.get('phone', '')
        department = data.get('department', '')
        position = data.get('position', '')
        status = data.get('status', '')
        salary_min = data.get('salary_min')
        salary_max = data.get('salary_max')
        hire_date_start = data.get('hire_date_start')
        hire_date_end = data.get('hire_date_end')
        
        where_conditions = []
        where_params = []
        
        if name:
            where_conditions.append('name LIKE %s')
            where_params.append(f'%{name}%')
        
        if email:
            where_conditions.append('email LIKE %s')
            where_params.append(f'%{email}%')
        
        if phone:
            where_conditions.append('phone LIKE %s')
            where_params.append(f'%{phone}%')
        
        if department:
            where_conditions.append('department = %s')
            where_params.append(department)
        
        if position:
            where_conditions.append('position LIKE %s')
            where_params.append(f'%{position}%')
        
        if status:
            where_conditions.append('status = %s')
            where_params.append(status)
        
        if salary_min is not None:
            where_conditions.append('salary >= %s')
            where_params.append(salary_min)
        
        if salary_max is not None:
            where_conditions.append('salary <= %s')
            where_params.append(salary_max)
        
        if hire_date_start:
            where_conditions.append('hire_date >= %s')
            where_params.append(hire_date_start)
        
        if hire_date_end:
            where_conditions.append('hire_date <= %s')
            where_params.append(hire_date_end)
        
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
            'message': f'高级搜索失败: {str(e)}'
        }), 500

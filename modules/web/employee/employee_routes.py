"""


PC端员工模块路由


"""





import datetime


from flask import Blueprint, request, jsonify, render_template


from config.database import BaseMySql


from common.auth.decorators import token_required


from modules.web.employee.employee_services import EmployeeService





bp = Blueprint('pc_employee', __name__, url_prefix='/employee', template_folder='templates')


employee_service = EmployeeService()


db = BaseMySql()








@bp.route('/')


@token_required


def index(current_user):


    """员工管理页面"""


    return render_template('employee.html')








@bp.route('/list', methods=['GET'])


@token_required


def get_employees(current_user):


    """获取员工列表"""


    try:


        page = request.args.get('page', 1, type=int)


        page_size = request.args.get('pageSize', 10, type=int)


        


        search = request.args.get('search', '')


        status = request.args.get('status', '')


        department = request.args.get('department', '')


        


        result = employee_service.get_employees(search, status, department, page, page_size)


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'获取员工列表失败: {str(e)}'}), 500








@bp.route('/<int:employee_id>', methods=['GET'])


@token_required


def get_employee(current_user, employee_id):


    """获取单个员工详情"""


    try:


        result = employee_service.get_employee(employee_id)


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'获取员工详情失败: {str(e)}'}), 500








@bp.route('/', methods=['POST'])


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


        


        result = employee_service.create_employee(name, email, phone, department, position, status, hire_date, salary)


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'创建员工失败: {str(e)}'}), 500








@bp.route('/<int:employee_id>', methods=['PUT'])


@token_required


def update_employee(current_user, employee_id):


    """更新员工"""


    try:


        data = request.get_json()


        


        update_data = {}


        


        if data.get('name') is not None:


            update_data['name'] = data.get('name')


        


        if data.get('email') is not None:


            update_data['email'] = data.get('email')


        


        if data.get('phone') is not None:


            update_data['phone'] = data.get('phone')


        


        if data.get('department') is not None:


            update_data['department'] = data.get('department')


        


        if data.get('position') is not None:


            update_data['position'] = data.get('position')


        


        if data.get('status') is not None:


            update_data['status'] = data.get('status')


        


        if data.get('hire_date') is not None:


            update_data['hire_date'] = data.get('hire_date')


        


        if data.get('salary') is not None:


            update_data['salary'] = data.get('salary')


        


        update_data['updated_at'] = datetime.datetime.now()


        


        result = employee_service.update_employee(employee_id, update_data)


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'更新员工失败: {str(e)}'}), 500








@bp.route('/<int:employee_id>', methods=['DELETE'])


@token_required


def delete_employee(current_user, employee_id):


    """删除员工"""


    try:


        result = employee_service.delete_employee(employee_id)


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'删除员工失败: {str(e)}'}), 500








@bp.route('/departments', methods=['GET'])


@token_required


def get_departments(current_user):


    """获取所有部门列表"""


    try:


        result = employee_service.get_departments()


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'获取部门列表失败: {str(e)}'}), 500








@bp.route('/stats', methods=['GET'])


@token_required


def get_stats(current_user):


    """获取员工统计信息"""


    try:


        result = employee_service.get_stats()


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'获取统计信息失败: {str(e)}'}), 500



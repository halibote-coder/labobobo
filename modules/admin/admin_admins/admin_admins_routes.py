"""


管理员管理模块路由


"""





import datetime


import bcrypt


from flask import Blueprint, request, jsonify, render_template


from config.database import BaseMySql


from common.auth.admin_decorators import admin_required


from modules.admin.admin_admins.admin_admins_services import AdminService





bp = Blueprint('admin_admins', __name__, url_prefix='/admin/admins')


admin_service = AdminService()


db = BaseMySql()








@bp.route('/')
def index():
    return jsonify({'code': 0, 'message': 'Admin management API'})








@bp.route('/list', methods=['GET'])


@admin_required


def get_admins():


    try:


        page = request.args.get('page', 1, type=int)


        page_size = request.args.get('pageSize', 10, type=int)


        


        search = request.args.get('search', '')


        status = request.args.get('status', '')


        


        result = admin_service.get_admins(search, status, page, page_size)


        return jsonify(result)


    except Exception as e:


        return jsonify({


            'code': 500,


            'message': f'获取管理员列表失败: {str(e)}'


        }), 500








@bp.route('/<int:admin_id>', methods=['GET'])


@admin_required


def get_admin(admin_id):


    try:


        result = admin_service.get_admin(admin_id)


        return jsonify(result)


    except Exception as e:


        return jsonify({


            'code': 500,


            'message': f'获取管理员详情失败: {str(e)}'


        }), 500








@bp.route('/', methods=['POST'])


@admin_required


def create_admin():


    try:


        data = request.get_json()


        


        username = data.get('username', '')


        password = data.get('password', '')


        role = data.get('role', 'admin')


        status = data.get('status', 'active')


        


        result = admin_service.create_admin(username, password, role, status)


        return jsonify(result)


    except Exception as e:


        return jsonify({


            'code': 500,


            'message': f'创建管理员失败: {str(e)}'


        }), 500








@bp.route('/<int:admin_id>', methods=['PUT'])


@admin_required


def update_admin(admin_id):


    try:


        admin = db.select_one('system_users', where='id = %s', where_params=(admin_id,))


        if not admin:


            return jsonify({


                'code': 404,


                'message': '管理员不存在'


            }), 404


        


        if admin['username'] == 'admin':


            return jsonify({


                'code': 400,


                'message': '不能修改默认管理员'


            }), 400


        


        data = request.get_json()


        


        username = data.get('username')


        password = data.get('password')


        role = data.get('role')


        status = data.get('status')


        


        result = admin_service.update_admin(admin_id, username, password, role, status)


        return jsonify(result)


    except Exception as e:


        return jsonify({


            'code': 500,


            'message': f'更新管理员失败: {str(e)}'


        }), 500








@bp.route('/<int:admin_id>', methods=['DELETE'])


@admin_required


def delete_admin(admin_id):


    try:


        admin = db.select_one('system_users', where='id = %s', where_params=(admin_id,))


        if not admin:


            return jsonify({


                'code': 404,


                'message': '管理员不存在'


            }), 404


        


        if admin['username'] == 'admin':


            return jsonify({


                'code': 400,


                'message': '不能删除默认管理员'


            }), 400


        


        result = admin_service.delete_admin(admin_id)


        return jsonify(result)


    except Exception as e:


        return jsonify({


            'code': 500,


            'message': f'删除管理员失败: {str(e)}'


        }), 500



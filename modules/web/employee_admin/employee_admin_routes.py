"""


员工管理模块路由


"""





import datetime


from flask import Blueprint, request, jsonify, send_file


from config.database import BaseMySql


from common.auth.decorators import token_required





bp = Blueprint('employee_admin', __name__, url_prefix='/employee/admin')


db = BaseMySql()








@bp.route('/batch_delete', methods=['POST'])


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


        


        db.bulk_delete('employee', 'id', employee_ids)


        


        return jsonify({


            'code': 0,


            'message': f'成功删除 {len(employee_ids)} 个员工'


        })


    except Exception as e:


        return jsonify({


            'code': 500,


            'message': f'批量删除失败: {str(e)}'


        }), 500








@bp.route('/batch_update_status', methods=['POST'])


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


        


        update_data = {


            'status': status,


            'updated_at': datetime.datetime.now()


        }


        


        for employee_id in employee_ids:


            db.update('employee', update_data, where='id = %s', where_params=(employee_id,))


        


        return jsonify({


            'code': 0,


            'message': f'成功更新 {len(employee_ids)} 个员工状态'


        })


    except Exception as e:


        return jsonify({


            'code': 500,


            'message': f'批量更新失败: {str(e)}'


        }), 500








@bp.route('/export', methods=['GET'])


@token_required


def export_employees(current_user):


    """导出员工数据"""


    try:


        import io


        import csv


        


        employees = db.select('employee', order_by='created_at DESC')


        


        output = io.StringIO()


        writer = csv.writer(output)


        


        writer.writerow(['ID', '姓名', '邮箱', '部门', '职位', '状态', '创建时间'])


        


        for emp in employees:


            writer.writerow([


                emp.get('id', ''),


                emp.get('name', ''),


                emp.get('email', ''),


                emp.get('department', ''),


                emp.get('position', ''),


                emp.get('status', ''),


                emp.get('created_at', '')


            ])


        


        output.seek(0)


        


        return send_file(


            io.BytesIO(output.getvalue().encode('utf-8-sig')),


            mimetype='text/csv',


            as_attachment=True,


            download_name=f'employees_{datetime.datetime.now().strftime("%Y%m%d")}.csv'


        )


    except Exception as e:


        return jsonify({


            'code': 500,


            'message': f'导出失败: {str(e)}'


        }), 500



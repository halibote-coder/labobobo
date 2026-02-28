"""

移动端任务模块路由

"""



import datetime

from flask import Blueprint, request, jsonify, render_template

from config.database import BaseMySql

from modules.mobile.mobile_auth.mobile_auth_routes import token_required

from modules.mobile.mobile_tasks.mobile_tasks_services import MobileTasksService



bp = Blueprint('mobile_tasks', __name__, url_prefix='/mobile/tasks', template_folder='templates')

mobile_tasks_service = MobileTasksService()

db = BaseMySql()





@bp.route('/index')

def index():

    """手机端任务首页"""

    return render_template('mobile_tasks.html')





@bp.route('/stats')

def stats():

    """手机端任务统计页面"""

    return render_template('mobile_tasks_stats.html')





@bp.route('/listtask', methods=['GET'])
@token_required
def get_tasks(current_user):
    try:
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('pageSize', 20, type=int)
        
        result = mobile_tasks_service.get_tasks(current_user['id'], page, page_size)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500


@bp.route('/listtask/stats', methods=['GET'])
@token_required
def get_stats(current_user):
    try:
        result = mobile_tasks_service.get_stats(current_user['id'])
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500


@bp.route('/list/detailed_stats', methods=['GET'])
@token_required
def get_detailed_stats(current_user):
    try:
        period = request.args.get('period', 'week')
        result = mobile_tasks_service.get_detailed_stats(current_user['id'], period)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500


@bp.route('/inserttask', methods=['POST'])
@token_required
def insert_task(current_user):
    try:
        data = request.get_json()
        
        if not data or not data.get('title'):
            return jsonify({'code': 400, 'message': '标题不能为空'}), 400
        
        task_data = {
            'title': data.get('title'),
            'content': data.get('content', ''),
            'quadrant': data.get('quadrant', '1'),
            'due_date': data.get('due_date'),
            'completed': data.get('completed', False)
        }
        
        result = mobile_tasks_service.create_task(current_user['id'], task_data)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'创建失败: {str(e)}'}), 500


@bp.route('/updatetask/<int:task_id>', methods=['PUT'])
@token_required
def updatetask(current_user, task_id):
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'code': 400, 'message': '请求数据不能为空'}), 400
        
        result = mobile_tasks_service.update_task(current_user['id'], task_id, data)
        
        if result['code'] != 0:
            return jsonify(result), 404
        
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'更新失败: {str(e)}'}), 500


@bp.route('/deletetask/<int:task_id>', methods=['DELETE'])
@token_required
def deletetask(current_user, task_id):
    try:
        result = mobile_tasks_service.delete_task(current_user['id'], task_id)
        
        if result['code'] != 0:
            return jsonify(result), 404
        
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'删除失败: {str(e)}'}), 500


"""

任务模块路由

"""





import datetime


import logging


from flask import Blueprint, request, jsonify, render_template, g


from config.database import BaseMySql


from common.auth.decorators import token_required


from modules.web.task.task_services import TaskService





bp = Blueprint('tasks', __name__, url_prefix='/tasks', template_folder='templates')


api_bp = Blueprint('tasks_api', __name__, url_prefix='/api')


task_service = TaskService()


logger = logging.getLogger(__name__)








@bp.route('/index')


def index():


    """首页"""


    return render_template('taskslist.html')








@bp.route('/stats')


def stats():


    """任务统计页面"""


    return render_template('taskstats.html')








@bp.route('/today')


def today():


    """今日任务页面"""


    return render_template('taskstoday.html')








@bp.route('/week')


def week():


    """7天内任务页面"""


    return render_template('tasksweek.html')








@bp.route('/overdue')


def overdue():


    """已逾期任务页面"""


    return render_template('tasksoverdue.html')








@bp.route('/completed')


def completed():


    """已完成任务页面"""


    return render_template('taskscompleted.html')








@bp.route('/calendar')


def calendar():


    """日历页面"""


    return render_template('calendar.html')








@bp.route('/listtask', methods=['GET'])
@token_required
def get_tasks(current_user):
    """获取任务列表"""
    result = task_service.get_user_tasks(current_user['id'])
    return jsonify(result)


@bp.route('/listtask/today', methods=['GET'])
@token_required
def get_today_tasks(current_user):
    """获取今日任务"""
    result = task_service.get_today_tasks(current_user['id'])
    return jsonify(result)


@bp.route('/listtask/week', methods=['GET'])
@token_required
def get_week_tasks(current_user):
    """获取7天内任务"""
    result = task_service.get_week_tasks(current_user['id'])
    return jsonify(result)


@bp.route('/listtask/overdue', methods=['GET'])
@token_required
def get_overdue_tasks(current_user):
    """获取已逾期任务"""
    result = task_service.get_overdue_tasks(current_user['id'])
    return jsonify(result)


@bp.route('/listtask/completed', methods=['GET'])
@token_required
def get_completed_tasks(current_user):
    """获取已完成任务"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)

    if page < 1:
        page = 1
    if per_page < 1 or per_page > 100:
        per_page = 10

    result = task_service.get_completed_tasks(current_user['id'])
    tasks = result['data']['tasks']

    total_count = len(tasks)
    start_idx = (page - 1) * per_page
    end_idx = start_idx + per_page
    paginated_tasks = tasks[start_idx:end_idx]
    has_more = end_idx < total_count

    return jsonify({
        'code': 0,
        'message': 'success',
        'data': {
            'tasks': paginated_tasks,
            'total': total_count,
            'page': page,
            'per_page': per_page,
            'has_more': has_more
        }
    })


@bp.route('/listtask/<int:task_id>', methods=['GET'])
def get_task(task_id):
    """获取单个任务"""
    db = BaseMySql()
    task = db.select_one('tasks', where='id = %s', where_params=(task_id,))
    if not task:
        return jsonify({'code': 1, 'message': 'Task not found!'}), 404

    return jsonify({
        'code': 0,
        'message': 'success',
        'data': task
    })


@bp.route('/updatetask/<int:task_id>', methods=['PUT'])
@token_required
def update_one_task(current_user, task_id):
    """更新单个任务"""
    data = request.get_json()
    result = task_service.update_task(task_id, data, current_user['id'])
    return jsonify(result)


@bp.route('/inserttask', methods=['POST'])
@token_required
def create_task(current_user):
    """创建任务"""
    data = request.get_json()
    result = task_service.create_task(data, current_user['id'])
    return jsonify(result)


@bp.route('/deletetask/<int:task_id>', methods=['DELETE'])
@token_required
def delete_task(current_user, task_id):
    """删除任务"""
    result = task_service.delete_task(task_id, current_user['id'])
    return jsonify(result)


@bp.route('/completetask/<int:task_id>', methods=['POST'])
@token_required
def complete_task(current_user, task_id):
    """完成任务"""
    result = task_service.complete_task(task_id, current_user['id'])
    return jsonify(result)


@bp.route('/listtask/stats', methods=['GET'])
@token_required
def get_stats_data(current_user):
    """获取统计数据"""
    result = task_service.get_task_stats(current_user['id'])
    return jsonify(result)


@bp.route('/listtask/stats/daily', methods=['GET'])
@token_required
def get_daily_stats(current_user):
    """获取每日统计数据"""
    days = request.args.get('days', 7, type=int)
    result = task_service.get_daily_stats(current_user['id'], days)
    return jsonify(result)


@bp.route('/listtask/stats/monthly', methods=['GET'])
@token_required
def get_monthly_stats(current_user):
    """获取每月统计数据"""
    months = request.args.get('months', 6, type=int)
    result = task_service.get_monthly_stats(current_user['id'], months)
    return jsonify(result)


@bp.route('/listtask/stats/yearly', methods=['GET'])
@token_required
def get_yearly_stats(current_user):
    """获取每年统计数据"""
    years = request.args.get('years', 3, type=int)
    result = task_service.get_yearly_stats(current_user['id'], years)
    return jsonify(result)


@bp.route('/listtask/calendar', methods=['GET'])
@token_required
def get_calendar_tasks(current_user):
    """获取日历任务"""
    year = request.args.get('year', datetime.datetime.now().year, type=int)
    month = request.args.get('month', datetime.datetime.now().month, type=int)

    result = task_service.get_calendar_tasks(current_user['id'], year, month)
    return jsonify(result)



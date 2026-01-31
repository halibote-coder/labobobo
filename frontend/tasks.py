import datetime

from flask import Blueprint, request, jsonify, render_template,json

from core.config import BaseMySql
from frontend.auth import token_required

app = Blueprint('tasks', __name__, url_prefix='/tasks')
db = BaseMySql()

@app.route('/index')
def index():
    """首页"""
    return render_template('taskslist.html')


@app.route('/list', methods=['GET'])
@token_required
def get_tasks(current_user):
    tasks = db.select('tasks', where='user_id = %s', where_params=(current_user['id'],),
                      order_by='completed ASC, id DESC')

    return jsonify([task for task in tasks])

# 今天任务
@app.route('/list/today', methods=['GET'])
def get_today_tasks():
    # 获取分页参数
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)

    # 验证参数
    if page < 1:
        page = 1
    if per_page < 1 or per_page > 100:
        per_page = 10

    tasks = db.select('tasks', where='user_id = %s',
                          where_params=(5,), order_by='completed ASC, id DESC',
                          limit=per_page, offset=(page - 1) * per_page)

    return render_template('taskstoday.html',today_tasks=tasks,page=page,per_page=per_page)


@app.route('/list/<int:task_id>', methods=['GET'])
def get_task(task_id):
    task = db.query_one('SELECT * FROM tasks WHERE id = %s', (task_id,))
    if not task:
        return jsonify({'message': 'Task not found!'}), 404

    return jsonify(task)


@app.route('/onetask/<int:task_id>', methods=['PUT'])
@token_required
# 更新单个任务的完成状态
def update_onetask(current_user, task_id):
    user_id = current_user['id']
    task = db.query_one('SELECT * FROM tasks WHERE id = %s AND user_id = %s', (task_id, user_id))
    if not task:
        return jsonify({'message': 'Task not found!'}), 404
    data = request.get_json()

    # 准备要插入的数据字典
    task_data = {
        'completed': data.get('completed'),
        'user_id': user_id  # user_id 现在是整数 ID
    }

    db.update('tasks', task_data, where='id = %s AND user_id = %s', where_params=(task_id, user_id))

    return jsonify(task)


@app.route('/list/<int:task_id>', methods=['PUT'])
@token_required
def update_task(current_user, task_id):
    user_id = current_user['id']
    task = db.query_one('SELECT * FROM tasks WHERE id = %s AND user_id = %s', (task_id, user_id))
    if not task:
        return jsonify({'message': 'Task not found!'}), 404

    data = request.get_json()

    due_date = data.get('due_date')
    if due_date:
        if isinstance(due_date, str):
            due_date = datetime.datetime.strptime(due_date, '%Y-%m-%d').date()
        # 如果已经是 date 对象，直接使用
    else:
        due_date = None

    # 准备要插入的数据字典
    task_data = {
        'title': data['title'],
        'description': data.get('description', ''),
        'quadrant': data['quadrant'],
        'due_date': due_date,
        'completed': data.get('completed'),
        'user_id': user_id  # user_id 现在是整数 ID
    }

    db.update('tasks', task_data, where='id = %s AND user_id = %s', where_params=(task_id, user_id))

    return jsonify(task_data)


@app.route('/list', methods=['POST'])
@token_required
def create_task(current_user):
    if not current_user:
        return jsonify({'message': 'User not authenticated!'}), 401

    data = request.get_json()
    if not data or not data.get('title') or not data.get('quadrant'):
        return jsonify({'message': 'Missing required fields!'}), 400

    due_date = data.get('due_date')
    if due_date:
        if isinstance(due_date, str):
            due_date = datetime.datetime.strptime(due_date, '%Y-%m-%d').date()
        # 如果已经是 date 对象，直接使用
    else:
        due_date = None

    # 准备要插入的数据字典
    task_data = {
        'title': data['title'],
        'description': data.get('description', ''),
        'quadrant': data['quadrant'],
        'due_date': due_date,
        'completed': data.get('completed', False),
        'user_id': current_user['id']  # user_id 现在是整数 ID
    }

    # 插入数据并获取新记录的 ID
    task_id = db.insert('tasks', task_data)
    task_data['id'] = task_id  # 添加 ID 到返回的数据中

    return jsonify(task_data), 201


@app.route('/list/delete/<int:task_id>', methods=['DELETE'])
@token_required
def delete_task(current_user, task_id):
    user_id = current_user['id']
    task = db.query_one('SELECT * FROM tasks WHERE id = %s AND user_id = %s', (task_id, user_id))
    if not task:
        return jsonify({'message': 'Task not found!'}), 404

    db.delete_one('tasks', where='id = %s AND user_id = %s', where_params=(task_id, user_id))
    return jsonify({'message': 'Task deleted successfully!'})


@app.route('/list/stats', methods=['GET'])
@token_required
def get_stats(current_user):
    user_id = current_user['id']

    if not user_id:
        return jsonify({'message': 'User not authenticated!'}), 401

    total_tasks = db.count('tasks', where='user_id = %s', where_params=(user_id,))

    # 统计已完成任务数
    completed_tasks = db.count('tasks', where='user_id = %s AND completed = 1', where_params=(user_id,))

    # 统计逾期任务
    overdue_tasks = db.count('tasks', where='user_id = %s AND due_date < CURDATE() AND completed = 0',
                             where_params=(user_id,))

    '''
    quadrant_stats = {}
    for quadrant in ['1', '2', '3', '4']:
        count = Task.query.filter_by(user_id=user_id.id, quadrant=quadrant).count()
        completed = Task.query.filter_by(user_id=user_id.id, quadrant=quadrant, completed=True).count()
        quadrant_stats[quadrant] = {
            'total': count,
            'completed': completed,
            'percentage': (completed / count * 100) if count > 0 else 0
        }
    '''
    return jsonify({
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
        'completion_rate': (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0,
        'overdue_tasks': overdue_tasks
    })

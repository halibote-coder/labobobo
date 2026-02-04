import datetime

from flask import Blueprint, request, jsonify

from core.config import BaseMySql
from frontend.auth import token_required

app = Blueprint('api', __name__, url_prefix='/api')
db = BaseMySql()


# 任务API
@app.route('/tasks', methods=['GET'])
@token_required
def get_tasks(current_user):
    tasks = db.select('tasks', where='user_id = %s', where_params=(current_user['id'],),
                      order_by='completed ASC, id DESC')

    return jsonify([task for task in tasks])


@app.route('/tasks/<int:task_id>', methods=['GET'])
@token_required
def get_task(current_user, task_id):
    user_id = current_user['id']
    task = db.query_one('SELECT * FROM tasks WHERE id = %s AND user_id = %s', (task_id, user_id))
    if not task:
        return jsonify({'message': 'Task not found!'}), 404

    return jsonify(task)


@app.route('/tasks', methods=['POST'])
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
        'content': data.get('content', ''),
        'quadrant': data['quadrant'],
        'due_date': due_date,
        'completed': data.get('completed', False),
        'user_id': current_user['id']  # user_id 现在是整数 ID
    }

    # 插入数据并获取新记录的 ID
    task_id = db.insert('tasks', task_data)
    task_data['id'] = task_id  # 添加 ID 到返回的数据中

    return jsonify(task_data), 201


@app.route('/tasks/<int:task_id>', methods=['PUT'])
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
        'content': data.get('content', ''),
        'quadrant': data['quadrant'],
        'due_date': due_date,
        'completed': data.get('completed'),
        'user_id': user_id  # user_id 现在是整数 ID
    }

    db.update('tasks', task_data, where='id = %s AND user_id = %s', where_params=(task_id, user_id))

    return jsonify(task_data)


# 移动象限
@app.route('/tasks/move/<int:task_id>', methods=['PUT'])
@token_required
def move_task(current_user, task_id):
    user_id = current_user['id']
    task = db.query_one('SELECT * FROM tasks WHERE id = %s AND user_id = %s', (task_id, user_id))
    if not task:
        return jsonify({'message': 'Task not found!'}), 404

    data = request.get_json()

    # 准备要插入的数据字典 只改变象限值
    task_data = {
        'quadrant': data['quadrant'],
        'user_id': user_id  # user_id 现在是整数 ID
    }

    db.update('tasks', task_data, where='id = %s AND user_id = %s', where_params=(task_id, user_id))

    return jsonify(task_data)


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


@app.route('/tasks/<int:task_id>', methods=['DELETE'])
@token_required
def delete_task(current_user, task_id):
    user_id = current_user['id']
    task = db.query_one('SELECT * FROM tasks WHERE id = %s AND user_id = %s', (task_id, user_id))
    if not task:
        return jsonify({'message': 'Task not found!'}), 404

    db.delete_one('tasks', where='id = %s AND user_id = %s', where_params=(task_id, user_id))
    return jsonify({'message': 'Task deleted successfully!'})


'''
@app.route('/tasks/quadrant/<quadrant>', methods=['GET'])
def get_tasks_by_quadrant(user_id, quadrant):
    tasks = Task.query.filter_by(user_id=user_id.id, quadrant=quadrant).all()
    return jsonify([task.to_dict() for task in tasks])
'''

# 任务数据统计
@app.route('/stats', methods=['GET'])
@token_required
def get_stats(current_user):
    user_id = current_user['id']
    if not user_id:
        return jsonify({'message': 'User not authenticated!'}), 401

    total_tasks = db.count('tasks', where='user_id = %s', where_params=(user_id,))

    # 统计已完成任务数
    completed_tasks = db.count('tasks', where='user_id = %s AND completed = 1', where_params=(user_id,))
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
        'completion_rate': (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
        # 'quadrant_stats': quadrant_stats
    })

# 逾期任务数据统计
@app.route('/overduestats', methods=['GET'])
@token_required
def get_overduestats(current_user):
    user_id = current_user['id']
    if not user_id:
        return jsonify({'message': 'User not authenticated!'}), 401


    one_day_ago = datetime.date.today() - datetime.timedelta(days=1)
    three_day_ago = datetime.date.today() - datetime.timedelta(days=3)
    # 统计逾期任务
    all_day_count = db.count('tasks', where='user_id = %s AND due_date < CURDATE() AND completed = 0',
                             where_params=(user_id,))
    one_day_count = db.count('tasks', where='user_id = %s AND due_date < %s AND completed = 0', where_params=(user_id, one_day_ago))
    three_day_count = db.count('tasks', where='user_id = %s AND due_date < %s AND completed = 0', where_params=(user_id, three_day_ago))
    return jsonify({
        'all_day': all_day_count,
        'one_day': one_day_count,
        'three_day': three_day_count,
    })


# 意见反馈API
@app.route('/feedback', methods=['POST'])
@token_required
def create_feedback(current_user):
    user_id = current_user['id']
    if not user_id:
        return jsonify({'message': 'User not authenticated!'}), 401

    data = request.get_json()
    if not data or not data.get('content') or not data.get('type'):
        return jsonify({'message': 'Missing required fields!'}), 400

    # 确保反馈表存在
    try:
        # 检查表是否存在
        table_exists = db.table_exists('feedback')
        if not table_exists:
            # 创建反馈表
            feedback_table = {
                'id': 'INT AUTO_INCREMENT',
                'user_id': 'INT',
                'content': 'TEXT NOT NULL',
                'type': 'VARCHAR(50) NOT NULL',
                'status': "VARCHAR(50) DEFAULT 'pending'",
                'created_at': 'TIMESTAMP DEFAULT CURRENT_TIMESTAMP',
                'updated_at': 'TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP'
            }
            db.create_table('feedback', feedback_table, primary_key='id')
            # 尝试添加外键约束（如果users表存在）
            try:
                db.execute('ALTER TABLE feedback ADD CONSTRAINT fk_feedback_user FOREIGN KEY (user_id) REFERENCES users(id)')
            except:
                pass
    except Exception as e:
        print(f'Error checking/creating feedback table: {e}')

    # 准备要插入的数据字典
    feedback_data = {
        'user_id': user_id,
        'content': data['content'],
        'type': data['type'],
        'status': 'pending'
    }

    # 插入数据并获取新记录的 ID
    feedback_id = db.insert('feedback', feedback_data)
    feedback_data['id'] = feedback_id

    return jsonify({
        'code': 0,
        'message': 'success',
        'data': feedback_data
    })


@app.route('/feedback', methods=['GET'])
@token_required
def get_feedback_list(current_user):
    user_id = current_user['id']
    if not user_id:
        return jsonify({'message': 'User not authenticated!'}), 401

    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    offset = (page - 1) * per_page

    # 获取用户的反馈列表
    feedback_list = db.select('feedback', 
                            where='user_id = %s', 
                            where_params=(user_id,),
                            order_by='created_at DESC',
                            limit=per_page,
                            offset=offset)

    # 获取总数
    total = db.count('feedback', where='user_id = %s', where_params=(user_id,))
    has_more = offset + len(feedback_list) < total

    return jsonify({
        'code': 0,
        'message': 'success',
        'data': {
            'feedback_list': feedback_list,
            'has_more': has_more
        }
    })


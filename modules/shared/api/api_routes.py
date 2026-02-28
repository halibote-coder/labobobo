"""


API模块路由


"""





import datetime


from flask import Blueprint, request, jsonify


from config.database import BaseMySql


from common.auth.decorators import token_required





bp = Blueprint('api', __name__, url_prefix='/api')


db = BaseMySql()








@bp.route('/listtask', methods=['GET'])
@token_required
def get_tasks(current_user):
    tasks = db.select('tasks', where='user_id = %s', where_params=(current_user['id'],),
                      order_by='completed ASC, id DESC')

    return jsonify([task for task in tasks])


@bp.route('/listtask/<int:task_id>', methods=['GET'])
@token_required
def get_task(current_user, task_id):
    user_id = current_user['id']
    task = db.select_one('tasks', where='id = %s AND user_id = %s', where_params=(task_id, user_id))
    if not task:
        return jsonify({'message': 'Task not found!'}), 404

    return jsonify(task)


@bp.route('/inserttask', methods=['POST'])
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
    else:
        due_date = None

    task_data = {
        'title': data['title'],
        'content': data.get('content', ''),
        'quadrant': data['quadrant'],
        'due_date': due_date,
        'completed': data.get('completed', False),
        'user_id': current_user['id']
    }

    task_id = db.insert('tasks', task_data)
    task_data['id'] = task_id

    return jsonify(task_data), 201


@bp.route('/updatetask/<int:task_id>', methods=['PUT'])
@token_required
def update_task(current_user, task_id):
    user_id = current_user['id']
    task = db.select_one('tasks', where='id = %s AND user_id = %s', where_params=(task_id, user_id))
    if not task:
        return jsonify({'message': 'Task not found!'}), 404

    data = request.get_json()

    due_date = data.get('due_date')
    if due_date:
        if isinstance(due_date, str):
            due_date = datetime.datetime.strptime(due_date, '%Y-%m-%d').date()
    else:
        due_date = None

    task_data = {
        'title': data['title'],
        'content': data.get('content', ''),
        'quadrant': data['quadrant'],
        'due_date': due_date,
        'completed': data.get('completed')
    }

    db.update('tasks', task_data, where='id = %s', where_params=(task_id,))

    return jsonify(task_data)


@bp.route('/deletetask/<int:task_id>', methods=['DELETE'])
@token_required
def delete_task(current_user, task_id):
    user_id = current_user['id']
    task = db.select_one('tasks', where='id = %s AND user_id = %s', where_params=(task_id, user_id))
    
    if not task:
        return jsonify({'message': 'Task not found!'}), 404
    
    db.delete_one('tasks', where='id = %s', where_params=(task_id,))
    
    return jsonify({'message': 'Task deleted successfully!'})


@bp.route('/updatetask/move/<int:task_id>', methods=['PUT'])
@token_required
def move_task(current_user, task_id):
    user_id = current_user['id']
    task = db.select_one('tasks', where='id = %s AND user_id = %s', where_params=(task_id, user_id))
    
    if not task:
        return jsonify({'message': 'Task not found!'}), 404
    
    data = request.get_json()
    if not data or 'quadrant' not in data:
        return jsonify({'message': 'Missing quadrant field!'}), 400
    
    db.update('tasks', {'quadrant': data['quadrant']}, where='id = %s', where_params=(task_id,))
    
    return jsonify({'message': 'Task moved successfully!'})


@bp.route('/listtask/stats', methods=['GET'])
@token_required
def get_stats(current_user):
    user_id = current_user['id']
    
    total_tasks = db.select_count('tasks', where='user_id = %s', where_params=(user_id,))
    completed_tasks = db.select_count('tasks', where='user_id = %s AND completed = 1', where_params=(user_id,))
    
    return jsonify({
        'total': total_tasks,
        'completed': completed_tasks,
        'pending': total_tasks - completed_tasks
    })


@bp.route('/listtask/overdue', methods=['GET'])
@token_required
def get_overdue_stats(current_user):
    user_id = current_user['id']
    today = datetime.date.today()
    
    overdue_tasks = db.select('tasks', 
        where='user_id = %s AND due_date < %s AND completed = 0', 
        where_params=(user_id, today),
        order_by='due_date ASC')
    
    return jsonify({
        'overdue_count': len(overdue_tasks),
        'overdue_tasks': overdue_tasks
    })


@bp.route('/insertfeedback', methods=['POST'])
@token_required
def create_feedback(current_user):
    data = request.get_json()
    
    if not data or not data.get('content'):
        return jsonify({'message': 'Missing required fields!'}), 400
    
    feedback_data = {
        'user_id': current_user['id'],
        'content': data['content'],
        'type': data.get('type', 'general'),
        'created_at': datetime.datetime.now()
    }
    
    feedback_id = db.insert('feedback', feedback_data)
    feedback_data['id'] = feedback_id
    
    return jsonify(feedback_data), 201


@bp.route('/listfeedback', methods=['GET'])
@token_required
def get_feedback(current_user):
    feedback_list = db.select('feedback', order_by='id DESC', limit=50)
    
    return jsonify(feedback_list)



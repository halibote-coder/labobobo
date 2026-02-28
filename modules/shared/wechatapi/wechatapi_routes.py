"""


微信API模块路由


"""





import datetime


from flask import Blueprint, request, jsonify, render_template


from config.database import BaseMySql


from common.auth.decorators import token_required





bp = Blueprint('wechatapi', __name__, url_prefix='/wechatapi', template_folder='templates')


db = BaseMySql()








@bp.route('/tasks', methods=['GET'])


def get_tasks():


    tasks = db.select('tasks', order_by='completed ASC, id DESC')





    return jsonify({


        'success': True,


        'data': [task for task in tasks],


        'timestamp': '',


        'stats': {


            'total': len(tasks),


            'completed': sum(1 for task in tasks if task.get('completed', False))


        }


    })








@bp.route('/tasks/<int:task_id>', methods=['GET'])


@token_required


def get_task(current_user, task_id):


    user_id = current_user['id']


    task = db.select_one('tasks', where='id = %s AND user_id = %s', where_params=(task_id, user_id))


    if not task:


        return jsonify({'message': 'Task not found!'}), 404





    return jsonify(task)








@bp.route('/tasks', methods=['POST'])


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








@bp.route('/tasks/<int:task_id>', methods=['PUT'])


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








@bp.route('/tasks/<int:task_id>', methods=['DELETE'])


@token_required


def delete_task(current_user, task_id):


    user_id = current_user['id']


    task = db.select_one('tasks', where='id = %s AND user_id = %s', where_params=(task_id, user_id))


    if not task:


        return jsonify({'message': 'Task not found!'}), 404





    db.delete_one('tasks', where='id = %s', where_params=(task_id,))





    return jsonify({'message': 'Task deleted successfully!'})



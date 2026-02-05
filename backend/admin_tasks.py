import datetime
from flask import Blueprint, request, jsonify, render_template
from core.config import BaseMySql
from utils.admin_decorators import admin_required

app = Blueprint('admin_tasks', __name__, url_prefix='/admin/tasks')
db = BaseMySql()


@app.route('/')
@admin_required
def index():
    """任务管理页面"""
    return render_template('admin/tasks.html')


@app.route('/list', methods=['GET'])
@admin_required
def get_tasks():
    """获取所有任务列表"""
    try:
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('pageSize', 10, type=int)
        offset = (page - 1) * page_size
        
        search = request.args.get('search', '')
        status = request.args.get('status', '')
        
        where_conditions = []
        where_params = []
        
        if search:
            where_conditions.append('(title LIKE %s OR description LIKE %s)')
            where_params.extend([f'%{search}%', f'%{search}%'])
        
        if status:
            where_conditions.append('completed = %s')
            where_params.append(1 if status == 'completed' else 0)
        
        where_clause = ' AND '.join(where_conditions) if where_conditions else '1=1'
        
        count_query = f'SELECT COUNT(*) as total FROM tasks WHERE {where_clause}'
        total_result = db.query_one(count_query, tuple(where_params) if where_params else ())
        total = total_result['total'] if total_result else 0
        
        query = f'''
            SELECT t.*, u.username, u.email
            FROM tasks t
            LEFT JOIN users u ON t.user_id = u.id
            WHERE {where_clause}
            ORDER BY t.created_at DESC
            LIMIT %s OFFSET %s
        '''
        where_params.extend([page_size, offset])
        tasks = db.query(query, tuple(where_params))
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'tasks': tasks,
                'total': total,
                'page': page,
                'pageSize': page_size
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取任务列表失败: {str(e)}'
        }), 500


@app.route('/<int:task_id>', methods=['GET'])
@admin_required
def get_task(task_id):
    """获取单个任务详情"""
    try:
        query = '''
            SELECT t.*, u.username, u.email
            FROM tasks t
            LEFT JOIN users u ON t.user_id = u.id
            WHERE t.id = %s
        '''
        task = db.query_one(query, (task_id,))
        
        if not task:
            return jsonify({
                'code': 404,
                'message': '任务不存在'
            }), 404
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'task': task
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取任务详情失败: {str(e)}'
        }), 500


@app.route('/', methods=['POST'])
@admin_required
def create_task():
    """创建任务"""
    try:
        data = request.get_json()
        
        title = data.get('title', '')
        description = data.get('description', '')
        due_date = data.get('due_date')
        priority = data.get('priority', 2)
        quadrant = data.get('quadrant', 1)
        user_id = data.get('user_id')
        
        if not title:
            return jsonify({
                'code': 400,
                'message': '任务标题不能为空'
            }), 400
        
        if not user_id:
            return jsonify({
                'code': 400,
                'message': '用户ID不能为空'
            }), 400
        
        query = '''
            INSERT INTO tasks (user_id, title, description, due_date, priority, quadrant, completed, created_at, updated_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        '''
        params = (
            user_id, title, description, due_date, priority, quadrant,
            0, datetime.datetime.now(), datetime.datetime.now()
        )
        
        task_id = db.execute(query, params)
        
        return jsonify({
            'code': 0,
            'message': '任务创建成功',
            'data': {
                'task_id': task_id
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'创建任务失败: {str(e)}'
        }), 500


@app.route('/<int:task_id>', methods=['PUT'])
@admin_required
def update_task(task_id):
    """更新任务"""
    try:
        data = request.get_json()
        
        title = data.get('title')
        description = data.get('description')
        due_date = data.get('due_date')
        priority = data.get('priority')
        quadrant = data.get('quadrant')
        completed = data.get('completed')
        user_id = data.get('user_id')
        
        update_fields = []
        update_params = []
        
        if title is not None:
            update_fields.append('title = %s')
            update_params.append(title)
        
        if description is not None:
            update_fields.append('description = %s')
            update_params.append(description)
        
        if due_date is not None:
            update_fields.append('due_date = %s')
            update_params.append(due_date)
        
        if priority is not None:
            update_fields.append('priority = %s')
            update_params.append(priority)
        
        if quadrant is not None:
            update_fields.append('quadrant = %s')
            update_params.append(quadrant)
        
        if completed is not None:
            update_fields.append('completed = %s')
            update_params.append(completed)
        
        if user_id is not None:
            update_fields.append('user_id = %s')
            update_params.append(user_id)
        
        if not update_fields:
            return jsonify({
                'code': 400,
                'message': '没有要更新的字段'
            }), 400
        
        update_fields.append('updated_at = %s')
        update_params.append(datetime.datetime.now())
        update_params.append(task_id)
        
        query = f'UPDATE tasks SET {", ".join(update_fields)} WHERE id = %s'
        db.execute(query, tuple(update_params))
        
        return jsonify({
            'code': 0,
            'message': '任务更新成功'
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'更新任务失败: {str(e)}'
        }), 500


@app.route('/<int:task_id>', methods=['DELETE'])
@admin_required
def delete_task(task_id):
    """删除任务"""
    try:
        query = 'DELETE FROM tasks WHERE id = %s'
        db.execute(query, (task_id,))
        
        return jsonify({
            'code': 0,
            'message': '任务删除成功'
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'删除任务失败: {str(e)}'
        }), 500

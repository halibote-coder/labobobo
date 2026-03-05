"""
管理员任务管理模块路由
"""
import datetime
from flask import Blueprint, request, jsonify, render_template
from config.database import BaseMySql
from common.auth.admin_decorators import admin_required

bp = Blueprint('admin_tasks', __name__, url_prefix='/admin/tasks', template_folder='templates')
db = BaseMySql()


@bp.route('/')
def index():
    """任务管理页面"""
    return render_template('tasks.html')


@bp.route('/list', methods=['GET'])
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
            search_pattern = f'%{search}%'
            where_params.extend([search_pattern, search_pattern])

        if status:
            where_conditions.append('completed = %s')
            where_params.append(1 if status == 'completed' else 0)

        where_clause = ' AND '.join(where_conditions) if where_conditions else '1=1'

        total = db.count('tasks', where=where_clause, where_params=tuple(where_params) if where_params else None)

        tasks = db.select_join(
            table='tasks t',
            joins=[{'table': 'users u', 'on': 't.user_id = u.id', 'type': 'LEFT'}],
            fields='t.*, u.username, u.email',
            where=where_clause,
            where_params=tuple(where_params) if where_params else None,
            order_by='t.created_at DESC',
            limit=page_size,
            offset=offset
        )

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


@bp.route('/', methods=['POST'])
@admin_required
def create_task():
    """创建任务"""
    try:
        data = request.get_json()

        title = data.get('title', '')
        description = data.get('description', '')
        user_id = data.get('user_id')
        priority = data.get('priority', 2)
        quadrant = data.get('quadrant', 1)
        due_date = data.get('due_date')
        completed = data.get('completed', 0)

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

        task_data = {
            'title': title,
            'description': description,
            'user_id': user_id,
            'priority': priority,
            'quadrant': quadrant,
            'due_date': due_date,
            'completed': completed,
            'created_at': datetime.datetime.now()
        }

        task_id = db.insert('tasks', task_data)

        return jsonify({
            'code': 0,
            'message': '创建成功',
            'data': {'task_id': task_id}
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'创建任务失败: {str(e)}'
        }), 500


@bp.route('/<int:task_id>', methods=['GET'])
@admin_required
def get_task(task_id):
    """获取单个任务详情"""
    try:
        task = db.select_join_one(
            table='tasks t',
            joins=[{'table': 'users u', 'on': 't.user_id = u.id', 'type': 'LEFT'}],
            fields='t.*, u.username, u.email',
            where='t.id = %s',
            where_params=(task_id,)
        )

        if not task:
            return jsonify({
                'code': 404,
                'message': '任务不存在'
            }), 404

        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {'task': task}
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取任务详情失败: {str(e)}'
        }), 500


@bp.route('/<int:task_id>', methods=['PUT'])
@admin_required
def update_task(task_id):
    """更新任务"""
    try:
        data = request.get_json()

        update_data = {}
        for field in ['title', 'description', 'priority', 'due_date', 'completed']:
            if field in data:
                update_data[field] = data[field]

        if update_data:
            update_data['updated_at'] = datetime.datetime.now()
            db.update('tasks', update_data, where='id = %s', where_params=(task_id,))

        return jsonify({
            'code': 0,
            'message': '更新成功'
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'更新任务失败: {str(e)}'
        }), 500


@bp.route('/<int:task_id>', methods=['DELETE'])
@admin_required
def delete_task(task_id):
    """删除任务"""
    try:
        db.delete_one('tasks', where='id = %s', where_params=(task_id,))
        return jsonify({
            'code': 0,
            'message': '删除成功'
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'删除任务失败: {str(e)}'
        }), 500
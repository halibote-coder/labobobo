# mobiletasks.py - 手机端任务API
import datetime
from flask import Blueprint, request, jsonify, render_template
from core.config import BaseMySql
from frontend.mobileauth import token_required

app = Blueprint('mobiletasks', __name__, url_prefix='/mobiletasks')
db = BaseMySql()


@app.route('/index')
def index():
    """手机端任务首页"""
    return render_template('mobile_tasks.html')


@app.route('/stats')
def stats():
    """手机端任务统计页面"""
    return render_template('mobile_tasks_stats.html')


@app.route('/list', methods=['GET'])
@token_required
def get_tasks(current_user):
    try:
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('pageSize', 20, type=int)
        offset = (page - 1) * page_size

        tasks = db.select('tasks', where='user_id = %s', where_params=(current_user['id'],),
                          order_by='completed ASC, id DESC',
                          limit=page_size,
                          offset=offset)

        for task in tasks:
            if task.get('due_date'):
                if hasattr(task['due_date'], 'strftime'):
                    task['due_date'] = task['due_date'].strftime('%Y-%m-%d')
            if task.get('created_at'):
                if hasattr(task['created_at'], 'strftime'):
                    task['created_at'] = task['created_at'].strftime('%Y-%m-%d %H:%M:%S')
            if task.get('updated_at'):
                if hasattr(task['updated_at'], 'strftime'):
                    task['updated_at'] = task['updated_at'].strftime('%Y-%m-%d %H:%M:%S')

        total = db.count('tasks', where='user_id = %s', where_params=(current_user['id'],))

        has_more = len(tasks) == page_size and (page * page_size) < total

        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'tasks': [task for task in tasks],
                'has_more': has_more,
                'total': total
            }
        })
    except Exception as e:
        print(f"获取任务列表异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500


@app.route('/list/stats', methods=['GET'])
@token_required
def get_stats(current_user):
    try:
        user_id = current_user['id']

        total_tasks = db.count('tasks', where='user_id = %s', where_params=(user_id,))

        completed_tasks = db.count('tasks', where='user_id = %s AND completed = 1', where_params=(user_id,))

        overdue_tasks = db.count('tasks', where='user_id = %s AND due_date < CURDATE() AND completed = 0',
                                 where_params=(user_id,))

        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'total_tasks': total_tasks,
                'completed_tasks': completed_tasks,
                'completion_rate': (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0,
                'overdue_tasks': overdue_tasks
            }
        })
    except Exception as e:
        print(f"获取统计数据异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500


@app.route('/list/detailed_stats', methods=['GET'])
@token_required
def get_detailed_stats(current_user):
    try:
        user_id = current_user['id']
        period = request.args.get('period', 'day')

        now = datetime.datetime.now()
        date_condition = ''
        group_by = ''

        if period == 'day':
            start_date = now - datetime.timedelta(days=6)
            date_condition = f"AND created_at >= '{start_date.strftime('%Y-%m-%d')}'"
            group_by = 'DATE(created_at)'
        elif period == 'week':
            start_date = now - datetime.timedelta(weeks=3)
            date_condition = f"AND created_at >= '{start_date.strftime('%Y-%m-%d')}'"
            group_by = 'DATE(created_at)'
        elif period == 'month':
            start_date = now - datetime.timedelta(days=89)
            date_condition = f"AND created_at >= '{start_date.strftime('%Y-%m-%d')}'"
            group_by = 'DATE(created_at)'

        total_tasks = db.count('tasks', where=f'user_id = %s {date_condition}', where_params=(user_id,))

        completed_tasks = db.count('tasks', where=f'user_id = %s AND completed = 1 {date_condition}', where_params=(user_id,))

        overdue_tasks = db.count('tasks', where=f'user_id = %s AND due_date < CURDATE() AND completed = 0 {date_condition}', where_params=(user_id,))

        trend_query = f"""
            SELECT 
                DATE(created_at) as date,
                COUNT(*) as total,
                SUM(CASE WHEN completed = 1 THEN 1 ELSE 0 END) as completed
            FROM tasks 
            WHERE user_id = %s {date_condition}
            GROUP BY {group_by}
            ORDER BY date ASC
        """
        trend_data = db.query(trend_query, (user_id,))
        print(f"Debug trend_data: {trend_data}")

        trend_list = []
        for row in trend_data:
            if row['date']:
                trend_list.append({
                    'date': row['date'].strftime('%Y-%m-%d'),
                    'total': row['total'],
                    'completed': row['completed']
                })
        print(f"Debug trend_list: {trend_list}")

        quadrant_query = f"""
            SELECT 
                quadrant,
                COUNT(*) as count
            FROM tasks 
            WHERE user_id = %s {date_condition}
            GROUP BY quadrant
            ORDER BY quadrant
        """
        quadrant_data = db.query(quadrant_query, (user_id,))
        print(f"Debug quadrant_data: {quadrant_data}")

        quadrant_counts = [0, 0, 0, 0]
        for row in quadrant_data:
            quadrant_index = int(row['quadrant']) - 1
            if 0 <= quadrant_index < 4:
                quadrant_counts[quadrant_index] = row['count']
        print(f"Debug quadrant_counts: {quadrant_counts}")

        completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0

        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'total_tasks': total_tasks,
                'completed_tasks': completed_tasks,
                'overdue_tasks': overdue_tasks,
                'completion_rate': completion_rate,
                'trend_data': trend_list,
                'quadrant_data': quadrant_counts
            }
        })
    except Exception as e:
        print(f"获取详细统计数据异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500


@app.route('/list', methods=['POST'])
@token_required
def create_task(current_user):
    try:
        if not current_user:
            return jsonify({'code': 401, 'message': 'User not authenticated!'}), 401

        data = request.get_json()
        if not data or not data.get('title') or not data.get('quadrant'):
            return jsonify({'code': 400, 'message': 'Missing required fields!'}), 400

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
            'due_date': due_date.strftime('%Y-%m-%d') if due_date else None,
            'completed': data.get('completed', False),
            'repeat_type': data.get('repeat_type', ''),
            'created_at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'updated_at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'user_id': current_user['id']
        }

        task_id = db.insert('tasks', task_data)
        task_data['id'] = task_id

        return jsonify({
            'code': 0,
            'message': 'success',
            'data': task_data
        }), 201
    except Exception as e:
        print(f"创建任务异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'创建失败: {str(e)}'}), 500


@app.route('/onetask/<int:task_id>', methods=['PUT'])
@token_required
def update_onetask(current_user, task_id):
    try:
        user_id = current_user['id']
        task = db.query_one('SELECT * FROM tasks WHERE id = %s AND user_id = %s', (task_id, user_id))
        if not task:
            return jsonify({'code': 404, 'message': 'Task not found!'}), 404

        data = request.get_json()

        task_data = {
            'completed': data.get('completed'),
            'updated_at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }

        db.update('tasks', task_data, where='id = %s AND user_id = %s', where_params=(task_id, user_id))

        if task_data.get('completed'):
            try:
                from frontend.achievements import record_task_completion_achievement
                success, message, points = record_task_completion_achievement(user_id)
            except Exception as e:
                print(f"记录任务完成成就失败: {str(e)}")

        return jsonify({
            'code': 0,
            'message': 'success',
            'data': task_data
        })
    except Exception as e:
        print(f"更新任务状态异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'更新失败: {str(e)}'}), 500


@app.route('/list/<int:task_id>', methods=['PUT'])
@token_required
def update_task(current_user, task_id):
    try:
        user_id = current_user['id']
        task = db.query_one('SELECT * FROM tasks WHERE id = %s AND user_id = %s', (task_id, user_id))
        if not task:
            return jsonify({'code': 404, 'message': 'Task not found!'}), 404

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
            'due_date': due_date.strftime('%Y-%m-%d') if due_date else None,
            'completed': data.get('completed'),
            'repeat_type': data.get('repeat_type', ''),
            'updated_at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }

        db.update('tasks', task_data, where='id = %s AND user_id = %s', where_params=(task_id, user_id))

        return jsonify({
            'code': 0,
            'message': 'success',
            'data': task_data
        })
    except Exception as e:
        print(f"更新任务异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'更新失败: {str(e)}'}), 500


@app.route('/list/delete/<int:task_id>', methods=['DELETE'])
@token_required
def delete_task(current_user, task_id):
    try:
        user_id = current_user['id']
        task = db.query_one('SELECT * FROM tasks WHERE id = %s AND user_id = %s', (task_id, user_id))
        if not task:
            return jsonify({'code': 404, 'message': 'Task not found!'}), 404

        db.delete_one('tasks', where='id = %s AND user_id = %s', where_params=(task_id, user_id))
        return jsonify({
            'code': 0,
            'message': 'Task deleted successfully!',
            'data': {}
        })
    except Exception as e:
        print(f"删除任务异常: {str(e)}")
        return jsonify({'code': 500, 'message': f'删除失败: {str(e)}'}), 500

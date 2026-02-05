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

@app.route('/mobile')
def mobile():
    """手机端首页"""
    return render_template('mobile_tasks.html')


@app.route('/stats')
def stats():
    """任务统计页面"""
    return render_template('taskstats.html')


@app.route('/today')
def today():
    """今日任务页面"""
    return render_template('taskstoday.html')


@app.route('/week')
def week():
    """7天内任务页面"""
    return render_template('tasksweek.html')


@app.route('/overdue')
def overdue():
    """已逾期任务页面"""
    return render_template('tasksoverdue.html')


@app.route('/completed')
def completed():
    """已完成任务页面"""
    return render_template('taskscompleted.html')


@app.route('/calendar')
def calendar():
    """日历页面"""
    return render_template('calendar.html')


@app.route('/calendar/tasks', methods=['GET'])
@token_required
def get_calendar_tasks(current_user):
    """获取日历任务"""
    year = request.args.get('year', datetime.datetime.now().year, type=int)
    month = request.args.get('month', datetime.datetime.now().month, type=int)

    start_date = datetime.date(year, month, 1)
    if month == 12:
        end_date = datetime.date(year + 1, 1, 1)
    else:
        end_date = datetime.date(year, month + 1, 1)

    tasks = db.select('tasks',
                    where='user_id = %s AND due_date >= %s AND due_date < %s',
                    where_params=(current_user['id'], start_date, end_date),
                    order_by='due_date ASC, completed ASC, id DESC')

    return jsonify({
        'code': 0,
        'message': 'success',
        'data': {
            'tasks': [task for task in tasks]
        }
    })


@app.route('/list', methods=['GET'])
@token_required
def get_tasks(current_user):
    tasks = db.select('tasks', where='user_id = %s', where_params=(current_user['id'],),
                      order_by='completed ASC, id DESC')

    return jsonify({
        'code': 0,
        'message': 'success',
        'data': {
            'tasks': [task for task in tasks]
        }
    })


@app.route('/list/today', methods=['GET'])
@token_required
def get_today_tasks(current_user):
    """获取今日任务"""
    tasks = db.select('tasks', 
                     where='user_id = %s AND DATE(due_date) = CURDATE()',
                     where_params=(current_user['id'],),
                     order_by='completed ASC, id DESC')
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': {
            'tasks': [task for task in tasks]
        }
    })


@app.route('/list/week', methods=['GET'])
@token_required
def get_week_tasks(current_user):
    """获取7天内任务"""
    tasks = db.select('tasks',
                     where='user_id = %s AND due_date >= CURDATE() AND due_date <= DATE_ADD(CURDATE(), INTERVAL 7 DAY)',
                     where_params=(current_user['id'],),
                     order_by='completed ASC, due_date ASC, id DESC')
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': {
            'tasks': [task for task in tasks]
        }
    })


@app.route('/list/overdue', methods=['GET'])
@token_required
def get_overdue_tasks(current_user):
    """获取已逾期任务"""
    tasks = db.select('tasks',
                     where='user_id = %s AND due_date < CURDATE() AND completed = 0',
                     where_params=(current_user['id'],),
                     order_by='due_date ASC, id DESC')
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': {
            'tasks': [task for task in tasks]
        }
    })


@app.route('/list/completed', methods=['GET'])
@token_required
def get_completed_tasks(current_user):
    """获取已完成任务"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)

    if page < 1:
        page = 1
    if per_page < 1 or per_page > 100:
        per_page = 10

    tasks = db.select('tasks',
                     where='user_id = %s AND completed = 1',
                     where_params=(current_user['id'],),
                     order_by='updated_at DESC, id DESC',
                     limit=per_page, offset=(page - 1) * per_page)

    total_count = db.count('tasks', where='user_id = %s AND completed = 1', where_params=(current_user['id'],))
    has_more = page * per_page < total_count

    return jsonify({
        'code': 0,
        'message': 'success',
        'data': {
            'tasks': [task for task in tasks],
            'total': total_count,
            'page': page,
            'per_page': per_page,
            'has_more': has_more
        }
    })



@app.route('/list/<int:task_id>', methods=['GET'])
def get_task(task_id):
    task = db.query_one('SELECT * FROM tasks WHERE id = %s', (task_id,))
    if not task:
        return jsonify({'code': 1, 'message': 'Task not found!'}), 404

    return jsonify({
        'code': 0,
        'message': 'success',
        'data': task
    })


@app.route('/onetask/<int:task_id>', methods=['PUT'])
@token_required
def update_onetask(current_user, task_id):
    user_id = current_user['id']
    task = db.query_one('SELECT * FROM tasks WHERE id = %s AND user_id = %s', (task_id, user_id))
    if not task:
        return jsonify({'code': 1, 'message': 'Task not found!'}), 404
    data = request.get_json()

    # 准备要插入的数据字典
    task_data = {
        'completed': data.get('completed'),
        'updated_at': datetime.datetime.now(),
        'user_id': user_id  # user_id 现在是整数 ID
    }

    db.update('tasks', task_data, where='id = %s AND user_id = %s', where_params=(task_id, user_id))

    # 记录任务完成成就（当任务被标记为完成时）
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


@app.route('/list/<int:task_id>', methods=['PUT'])
@token_required
def update_task(current_user, task_id):
    user_id = current_user['id']
    task = db.query_one('SELECT * FROM tasks WHERE id = %s AND user_id = %s', (task_id, user_id))
    if not task:
        return jsonify({'code': 1, 'message': 'Task not found!'}), 404

    data = request.get_json()

    due_date = data.get('due_date')
    if due_date:
        if isinstance(due_date, str):
            due_date = datetime.datetime.strptime(due_date, '%Y-%m-%d').date()
    else:
        due_date = None

    # 准备要插入的数据字典
    task_data = {
        'title': data['title'],
        'content': data.get('content', ''),
        'quadrant': data['quadrant'],
        'due_date': due_date,
        'completed': data.get('completed'),
        'updated_at': datetime.datetime.now(),
        'user_id': user_id
    }

    db.update('tasks', task_data, where='id = %s AND user_id = %s', where_params=(task_id, user_id))

    return jsonify({
        'code': 0,
        'message': 'success',
        'data': task_data
    })


@app.route('/list', methods=['POST'])
@token_required
def create_task(current_user):
    if not current_user:
        return jsonify({'code': 1, 'message': 'User not authenticated!'}), 401

    data = request.get_json()
    if not data or not data.get('title') or not data.get('quadrant'):
        return jsonify({'code': 1, 'message': 'Missing required fields!'}), 400

    due_date = data.get('due_date')
    if due_date:
        if isinstance(due_date, str):
            due_date = datetime.datetime.strptime(due_date, '%Y-%m-%d').date()
    else:
        due_date = None

    # 准备要插入的数据字典
    task_data = {
        'title': data['title'],
        'content': data.get('content', ''),
        'quadrant': data['quadrant'],
        'due_date': due_date,
        'completed': data.get('completed', False),
        'created_at': datetime.datetime.now(),
        'updated_at': datetime.datetime.now(),
        'user_id': current_user['id']
    }

    # 插入数据并获取新记录的 ID
    task_id = db.insert('tasks', task_data)
    task_data['id'] = task_id

    return jsonify({
        'code': 0,
        'message': 'success',
        'data': task_data
    }), 201


@app.route('/list/delete/<int:task_id>', methods=['DELETE'])
@token_required
def delete_task(current_user, task_id):
    user_id = current_user['id']
    task = db.query_one('SELECT * FROM tasks WHERE id = %s AND user_id = %s', (task_id, user_id))
    if not task:
        return jsonify({'code': 1, 'message': 'Task not found!'}), 404

    db.delete_one('tasks', where='id = %s AND user_id = %s', where_params=(task_id, user_id))
    return jsonify({
        'code': 0,
        'message': 'Task deleted successfully!',
        'data': {}
    })


@app.route('/list/stats', methods=['GET'])
@token_required
def get_stats(current_user):
    user_id = current_user['id']

    if not user_id:
        return jsonify({'code': 1, 'message': 'User not authenticated!'}), 401

    total_tasks = db.count('tasks', where='user_id = %s', where_params=(user_id,))

    # 统计已完成任务数
    completed_tasks = db.count('tasks', where='user_id = %s AND completed = 1', where_params=(user_id,))

    # 统计逾期任务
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


@app.route('/list/stats/daily', methods=['GET'])
@token_required
def get_daily_stats(current_user):
    import logging
    logger = logging.getLogger(__name__)
    
    user_id = current_user['id']
    days = request.args.get('days', 30, type=int)
    test_mode = request.args.get('test', 'false').lower() == 'true'
    
    logger.info(f"获取每日统计数据，用户ID: {user_id}, 天数: {days}, 测试模式: {test_mode}")
    
    # 测试模式：返回模拟数据
    if test_mode:
        logger.info("使用测试模式，返回模拟数据")
        result = []
        for i in range(days):
            date = (datetime.datetime.now() - datetime.timedelta(days=i)).strftime('%Y-%m-%d')
            result.append({
                'date': date,
                'completed_tasks': i % 5 + 1  # 模拟每天完成1-5个任务
            })
        result.reverse()  # 按日期升序排序
        logger.info(f"测试数据: {result}")
        return jsonify({
        'code': 0,
        'message': 'success',
        'data': result
    })

    # 统计最近N天每天完成的任务数
    # 先检查数据库中是否有任务数据
    try:
        all_tasks = db.query("SELECT * FROM tasks WHERE user_id = %s LIMIT 10", (user_id,))
        logger.info(f"用户所有任务: {len(all_tasks)} 条记录")
        for task in all_tasks:
            logger.info(f"任务: {task['id']}, 标题: {task['title']}, 完成状态: {task['completed']}, 更新时间: {task['updated_at']}")
    except Exception as e:
        logger.error(f"检查任务数据失败: {e}")
    
    # 检查当前日期和日期范围
    current_date = datetime.datetime.now().strftime('%Y-%m-%d')
    logger.info(f"当前日期: {current_date}")
    logger.info(f"查询日期范围: 最近 {days} 天")
    
    # 尝试不同的查询条件，使用更宽松的日期处理
    try:
        # 1. 尝试不使用 DATE() 函数，直接按日期字符串分组
        query1 = '''
        SELECT 
            updated_at as date,
            COUNT(*) as completed_tasks
        FROM tasks 
        WHERE user_id = %s AND completed = 1
        GROUP BY DATE(updated_at)
        ORDER BY updated_at ASC
        LIMIT 10
        '''
        result1 = db.query(query1, (user_id,))
        logger.info(f"查询1结果: {len(result1)} 条记录")
        logger.info(f"查询1结果详情: {result1}")
        
        # 2. 尝试使用不同的完成状态值
        query2 = '''
        SELECT 
            DATE(updated_at) as date,
            COUNT(*) as completed_tasks
        FROM tasks 
        WHERE user_id = %s AND (completed = 1 OR completed = TRUE OR completed = '1')
        GROUP BY DATE(updated_at)
        ORDER BY date ASC
        LIMIT 10
        '''
        result2 = db.query(query2, (user_id,))
        logger.info(f"查询2结果: {len(result2)} 条记录")
        logger.info(f"查询2结果详情: {result2}")
        
        # 3. 尝试使用固定的日期范围，不依赖于 NOW() 函数
        query3 = '''
        SELECT 
            DATE(updated_at) as date,
            COUNT(*) as completed_tasks
        FROM tasks 
        WHERE user_id = %s AND completed = 1
        GROUP BY DATE(updated_at)
        ORDER BY date DESC
        LIMIT 30
        '''
        result3 = db.query(query3, (user_id,))
        logger.info(f"查询3结果: {len(result3)} 条记录")
        logger.info(f"查询3结果详情: {result3}")
        
        # 4. 尝试使用原始的查询条件，但添加更多的调试信息
        query4 = '''
        SELECT 
            *
        FROM tasks 
        WHERE user_id = %s AND completed = 1
        ORDER BY updated_at DESC
        LIMIT 10
        '''
        result4 = db.query(query4, (user_id,))
        logger.info(f"查询4结果: {len(result4)} 条记录")
        for task in result4:
            logger.info(f"任务: {task['id']}, 标题: {task['title']}, 完成状态: {task['completed']}, 更新时间: {task['updated_at']}, 日期部分: {task['updated_at'][:10]}")
        
        # 5. 尝试使用最终的查询条件，但添加更多的调试信息
        final_query = '''
        SELECT 
            DATE(updated_at) as date,
            COUNT(*) as completed_tasks
        FROM tasks 
        WHERE user_id = %s AND completed = 1 AND updated_at >= DATE_SUB(NOW(), INTERVAL %s DAY)
        GROUP BY DATE(updated_at)
        ORDER BY date ASC
        '''
        daily_stats = db.query(final_query, (user_id, days))
        logger.info(f"最终查询结果: {len(daily_stats)} 条记录")
        logger.info(f"最终查询结果详情: {daily_stats}")
        
        # 如果没有结果，尝试使用更宽松的条件
        if not daily_stats:
            logger.info("没有找到符合条件的任务，尝试使用更宽松的条件...")
            loose_query = '''
            SELECT 
                DATE(updated_at) as date,
                COUNT(*) as completed_tasks
            FROM tasks 
            WHERE user_id = %s
            GROUP BY DATE(updated_at)
            ORDER BY date ASC
            '''
            loose_stats = db.query(loose_query, (user_id,))
            logger.info(f"宽松条件查询结果: {len(loose_stats)} 条记录")
            logger.info(f"宽松条件查询结果详情: {loose_stats}")
            daily_stats = loose_stats
            
    except Exception as e:
        logger.error(f"查询失败: {e}")
        return jsonify([])

    # 填充缺失的日期
    stats_dict = {item['date']: item['completed_tasks'] for item in daily_stats}
    result = []

    for i in range(days):
        date = (datetime.datetime.now() - datetime.timedelta(days=i)).strftime('%Y-%m-%d')
        result.append({
            'date': date,
            'completed_tasks': stats_dict.get(date, 0)
        })

    # 按日期升序排序
    result.reverse()
    
    logger.info(f"最终结果: {len(result)} 条记录")
    logger.info(f"最终结果详情: {result}")
    
    # 检查返回数据格式
    logger.info(f"返回数据类型: {type(result)}")
    if result:
        logger.info(f"第一条数据: {result[0]}")

    return jsonify(result)


@app.route('/list/stats/monthly', methods=['GET'])
@token_required
def get_monthly_stats(current_user):
    user_id = current_user['id']
    months = request.args.get('months', 12, type=int)

    # 统计最近N个月每月完成的任务数
    query = '''
    SELECT 
        DATE_FORMAT(updated_at, '%Y-%m') as month,
        COUNT(*) as completed_tasks
    FROM tasks 
    WHERE user_id = %s AND completed = 1 AND updated_at >= DATE_SUB(NOW(), INTERVAL %s MONTH)
    GROUP BY DATE_FORMAT(updated_at, '%Y-%m')
    ORDER BY month ASC
    '''
    monthly_stats = db.query(query, (user_id, months))

    # 填充缺失的月份
    stats_dict = {item['month']: item['completed_tasks'] for item in monthly_stats}
    result = []

    for i in range(months):
        month = (datetime.datetime.now() - datetime.timedelta(days=i*30)).strftime('%Y-%m')
        result.append({
            'month': month,
            'completed_tasks': stats_dict.get(month, 0)
        })

    # 按月份升序排序
    result.reverse()

    return jsonify(result)


@app.route('/list/stats/yearly', methods=['GET'])
@token_required
def get_yearly_stats(current_user):
    user_id = current_user['id']
    years = request.args.get('years', 5, type=int)

    # 统计最近N年每年完成的任务数
    query = '''
    SELECT 
        YEAR(updated_at) as year,
        COUNT(*) as completed_tasks
    FROM tasks 
    WHERE user_id = %s AND completed = 1 AND updated_at >= DATE_SUB(NOW(), INTERVAL %s YEAR)
    GROUP BY YEAR(updated_at)
    ORDER BY year ASC
    '''
    yearly_stats = db.query(query, (user_id, years))

    # 填充缺失的年份
    stats_dict = {item['year']: item['completed_tasks'] for item in yearly_stats}
    result = []

    for i in range(years):
        year = (datetime.datetime.now() - datetime.timedelta(days=i*365)).year
        result.append({
            'year': year,
            'completed_tasks': stats_dict.get(year, 0)
        })

    # 按年份升序排序
    result.reverse()

    return jsonify(result)

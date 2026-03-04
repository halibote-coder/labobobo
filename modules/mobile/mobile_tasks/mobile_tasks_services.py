"""
移动端任务模块业务逻辑服务
"""
import datetime
from config.database import BaseMySql
from modules.mobile.mobile_tasks.mobile_tasks_models import MobileTasksModel


class MobileTasksService:
    """移动端任务业务逻辑服务"""

    def __init__(self):
        self.mobile_tasks_model = MobileTasksModel()
        self.db = BaseMySql()

    def format_response(self, data=None, message='success', has_more=False):
        """格式化响应"""
        return {
            'code': 0,
            'message': message,
            'data': data,
            'has_more': has_more
        }

    def format_error(self, code, message):
        """格式化错误响应"""
        return {
            'code': code,
            'message': message,
            'data': None
        }

    def get_tasks(self, user_id, page, page_size):
        """获取任务列表"""
        offset = (page - 1) * page_size
        tasks = self.mobile_tasks_model.get_tasks(user_id, page_size, offset)
        total = self.mobile_tasks_model.get_tasks_count(user_id)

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

        has_more = len(tasks) == page_size and (page * page_size) < total

        return self.format_response(data={
            'tasks': tasks,
            'has_more': has_more,
            'total': total
        })

    def get_stats(self, user_id):
        """获取任务统计"""
        stats = self.mobile_tasks_model.get_stats(user_id)
        return self.format_response(data=stats)

    def get_detailed_stats(self, user_id, period='week'):
        """获取详细统计数据"""
        stats = self.mobile_tasks_model.get_detailed_stats(user_id, period)
        return self.format_response(data=stats)

    def create_task(self, user_id, task_data):
        """创建任务"""
        task_data['user_id'] = user_id
        
        allowed_fields = {'title', 'content', 'quadrant', 'due_date', 'completed'}
        filtered_task_data = {k: v for k, v in task_data.items() if k in allowed_fields}
        
        due_date = filtered_task_data.get('due_date')
        if due_date and isinstance(due_date, str):
            try:
                filtered_task_data['due_date'] = datetime.datetime.strptime(due_date, '%Y-%m-%d').date()
            except ValueError:
                filtered_task_data['due_date'] = None
        
        filtered_task_data['created_at'] = datetime.datetime.now()
        filtered_task_data['updated_at'] = datetime.datetime.now()

        task_id = self.mobile_tasks_model.create_task(filtered_task_data)
        
        task = self.mobile_tasks_model.get_task(task_id, user_id)
        if task:
            formatted_task = {}
            for key, value in task.items():
                if key == 'due_date':
                    if isinstance(value, str) and value in ('0000-00-00', ''):
                        formatted_task[key] = ''
                    elif hasattr(value, 'strftime'):
                        formatted_task[key] = value.strftime('%Y-%m-%d')
                    else:
                        formatted_task[key] = value
                elif key in ('created_at', 'updated_at'):
                    if isinstance(value, str) and value in ('0000-00-00 00:00:00', ''):
                        formatted_task[key] = ''
                    elif hasattr(value, 'strftime'):
                        formatted_task[key] = value.strftime('%Y-%m-%d %H:%M:%S')
                    else:
                        formatted_task[key] = value
                else:
                    formatted_task[key] = value
            return self.format_response(data=formatted_task, message='创建成功')
        else:
            formatted_task = {
                'id': task_id,
                'user_id': user_id,
                'title': task_data.get('title', ''),
                'content': task_data.get('content', ''),
                'quadrant': task_data.get('quadrant', '1'),
                'due_date': task_data.get('due_date', ''),
                'completed': task_data.get('completed', False),
                'created_at': filtered_task_data.get('created_at', datetime.datetime.now()).strftime('%Y-%m-%d %H:%M:%S') if hasattr(filtered_task_data.get('created_at'), 'strftime') else '',
                'updated_at': filtered_task_data.get('updated_at', datetime.datetime.now()).strftime('%Y-%m-%d %H:%M:%S') if hasattr(filtered_task_data.get('updated_at'), 'strftime') else ''
            }
            return self.format_response(data=formatted_task, message='创建成功')

    def update_task(self, user_id, task_id, update_data):
        """更新任务"""
        task = self.mobile_tasks_model.get_task(task_id, user_id)
        if not task:
            return self.format_error(404, '任务不存在')

        update_data['updated_at'] = datetime.datetime.now()
        
        allowed_fields = {'title', 'content', 'quadrant', 'due_date', 'completed'}
        filtered_update_data = {k: v for k, v in update_data.items() if k in allowed_fields}
        
        due_date = filtered_update_data.get('due_date')
        if due_date and isinstance(due_date, str):
            try:
                filtered_update_data['due_date'] = datetime.datetime.strptime(due_date, '%Y-%m-%d').date()
            except ValueError:
                filtered_update_data['due_date'] = None
        
        self.mobile_tasks_model.update_task(task_id, user_id, filtered_update_data)
        
        updated_task = self.mobile_tasks_model.get_task(task_id, user_id)
        if updated_task:
            formatted_task = {}
            for key, value in updated_task.items():
                if key == 'due_date':
                    if isinstance(value, str) and value in ('0000-00-00', ''):
                        formatted_task[key] = ''
                    elif hasattr(value, 'strftime'):
                        formatted_task[key] = value.strftime('%Y-%m-%d')
                    else:
                        formatted_task[key] = value
                elif key in ('created_at', 'updated_at'):
                    if isinstance(value, str) and value in ('0000-00-00 00:00:00', ''):
                        formatted_task[key] = ''
                    elif hasattr(value, 'strftime'):
                        formatted_task[key] = value.strftime('%Y-%m-%d %H:%M:%S')
                    else:
                        formatted_task[key] = value
                else:
                    formatted_task[key] = value
            return self.format_response(data=formatted_task, message='更新成功')
        
        return self.format_response(message='更新成功')

    def delete_task(self, user_id, task_id):
        """删除任务"""
        task = self.mobile_tasks_model.get_task(task_id, user_id)
        if not task:
            return self.format_error(404, '任务不存在')

        self.mobile_tasks_model.delete_task(task_id, user_id)
        return self.format_response(message='删除成功')

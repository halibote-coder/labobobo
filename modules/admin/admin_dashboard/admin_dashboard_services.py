"""
管理员仪表盘模块业务逻辑服务
"""
from config.database import BaseMySql


class AdminDashboardService:
    """管理员仪表盘业务逻辑服务"""

    def __init__(self):
        self.db = BaseMySql()

    def format_response(self, data=None, message='success', has_more=False):
        """格式化响应"""
        response = {
            'code': 0,
            'message': message
        }
        if data is not None:
            response['data'] = data
        if has_more:
            response['has_more'] = has_more
        return response

    def get_stats(self):
        """获取统计数据"""
        tasks_total = self.db.count('tasks')
        tasks_completed = self.db.count('tasks', where='completed = %s', where_params=(1,))
        moods_total = self.db.count('mood')
        users_total = self.db.count('users')
        users_active = self.db.count('users', where='status = %s', where_params=('active',))

        return self.format_response(data={
            'tasks': {
                'total': tasks_total,
                'completed': tasks_completed
            },
            'moods': {
                'total': moods_total
            },
            'users': {
                'total': users_total,
                'active': users_active
            }
        })

    def get_activities(self):
        """获取活动记录"""
        activities = []
        
        recent_tasks = self.db.select('tasks', order_by='created_at DESC', limit=5)
        for task in recent_tasks:
            user = self.db.select_one('users', where='id = %s', where_params=(task['user_id'],))
            activities.append({
                'id': task['id'],
                'type': 'task',
                'icon': 'fas fa-tasks',
                'title': '新任务',
                'description': f'{user["username"] if user else "未知用户"} 创建了任务: {task["title"]}',
                'time': task['created_at']
            })

        recent_moods = self.db.select('mood', order_by='created_at DESC', limit=5)
        for mood in recent_moods:
            user = self.db.select_one('users', where='id = %s', where_params=(mood['user_id'],))
            activities.append({
                'id': mood['id'],
                'type': 'mood',
                'icon': 'fas fa-heart',
                'title': '新心情',
                'description': f'{user["username"] if user else "未知用户"} 发布了心情',
                'time': mood['created_at']
            })

        activities.sort(key=lambda x: x['time'], reverse=True)
        activities = activities[:10]

        return self.format_response(data={'activities': activities})

    def format_error(self, code, message):
        """格式化错误响应"""
        return {
            'code': code,
            'message': message,
            'data': None
        }

    def get_stats(self):
        """获取仪表盘统计数据"""
        tasks_result = self.admin_dashboard_model.get_tasks_stats()
        moods_result = self.admin_dashboard_model.get_moods_stats()
        users_result = self.admin_dashboard_model.get_users_stats()

        return self.format_response(data={
            'tasks': {
                'total': tasks_result['total'] if tasks_result else 0,
                'completed': tasks_result['completed'] if tasks_result else 0,
                'pending': tasks_result['pending'] if tasks_result else 0
            },
            'moods': {
                'total': moods_result['total'] if moods_result else 0,
                'unique_users': moods_result['unique_users'] if moods_result else 0
            },
            'users': {
                'total': users_result['total'] if users_result else 0,
                'active': users_result['active'] if users_result else 0,
                'inactive': users_result['inactive'] if users_result else 0
            }
        })

    def get_activities(self, limit=10):
        """获取最近活动记录"""
        activities = []

        recent_tasks = self.admin_dashboard_model.get_recent_tasks(limit)

        for task in recent_tasks:
            activities.append({
                'id': f'task_{task["id"]}',
                'type': 'update',
                'icon': 'fas fa-tasks',
                'title': '任务更新',
                'description': f'任务 "{task["title"]}" 已更新',
                'time': task['updated_at']
            })

        recent_moods = self.admin_dashboard_model.get_recent_moods(limit)

        for mood in recent_moods:
            content = mood['content'][:50] + '...' if len(mood['content']) > 50 else mood['content']
            activities.append({
                'id': f'mood_{mood["id"]}',
                'type': 'create',
                'icon': 'fas fa-heart',
                'title': '新动态',
                'description': f'发布了新动态: {content}',
                'time': mood['created_at']
            })

        activities.sort(key=lambda x: x['time'], reverse=True)
        activities = activities[:limit]

        return self.format_response(data={'activities': activities})

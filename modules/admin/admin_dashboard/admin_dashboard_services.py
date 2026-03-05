"""
管理员仪表盘模块业务逻辑服务
"""
from config.database import BaseMySql
from modules.admin.admin_dashboard.admin_dashboard_models import AdminDashboardModel


class AdminDashboardService:
    """管理员仪表盘业务逻辑服务"""

    def __init__(self):
        self.db = BaseMySql()
        self.admin_dashboard_model = AdminDashboardModel()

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

    def format_error(self, code, message):
        """格式化错误响应"""
        return {
            'code': code,
            'message': message,
            'data': None
        }

    def get_stats(self):
        """获取仪表盘统计数据"""
        try:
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
        except Exception as e:
            return self.format_error(500, f'获取统计数据失败: {str(e)}')

    def get_activities(self, limit=10):
        """获取最近活动记录"""
        try:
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
        except Exception as e:
            return self.format_error(500, f'获取活动记录失败: {str(e)}')
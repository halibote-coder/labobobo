"""
移动端任务模块数据模型
"""
from config.database import BaseMySql


class MobileTasksModel:
    """移动端任务数据模型"""

    def __init__(self):
        self.db = BaseMySql()

    def get_tasks(self, user_id, page_size, offset):
        """获取任务列表"""
        return self.db.select('tasks', where='user_id = %s', where_params=(user_id,),
                          order_by='completed ASC, id DESC', limit=page_size, offset=offset)

    def get_tasks_count(self, user_id):
        """获取任务数量"""
        return self.db.count('tasks', where='user_id = %s', where_params=(user_id,))

    def get_task(self, task_id, user_id):
        """获取任务详情"""
        return self.db.select_one('tasks', where='id = %s AND user_id = %s', where_params=(task_id, user_id))

    def create_task(self, task_data):
        """创建任务"""
        return self.db.insert('tasks', task_data)

    def update_task(self, task_id, user_id, update_data):
        """更新任务"""
        return self.db.update('tasks', update_data, where='id = %s AND user_id = %s', where_params=(task_id, user_id))

    def delete_task(self, task_id, user_id):
        """删除任务"""
        return self.db.delete_one('tasks', where='id = %s AND user_id = %s', where_params=(task_id, user_id))

    def get_stats(self, user_id):
        """获取任务统计"""
        total_tasks = self.db.count('tasks', where='user_id = %s', where_params=(user_id,))
        completed_tasks = self.db.count('tasks', where='user_id = %s AND completed = 1', where_params=(user_id,))
        overdue_tasks = self.db.count('tasks', where='user_id = %s AND due_date < CURDATE() AND completed = 0', where_params=(user_id,))

        return {
            'total_tasks': total_tasks,
            'completed_tasks': completed_tasks,
            'completion_rate': (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0,
            'overdue_tasks': overdue_tasks
        }

    def get_detailed_stats(self, user_id, period='week'):
        """获取详细统计数据"""
        total_tasks = self.db.count('tasks', where='user_id = %s', where_params=(user_id,))
        completed_tasks = self.db.count('tasks', where='user_id = %s AND completed = 1', where_params=(user_id,))
        overdue_tasks = self.db.count('tasks', where='user_id = %s AND due_date < CURDATE() AND completed = 0', where_params=(user_id,))
        completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0

        quadrant_data = []
        for quadrant in range(1, 5):
            quadrant_count = self.db.count('tasks', where='user_id = %s AND quadrant = %s', where_params=(user_id, quadrant))
            quadrant_data.append({
                'quadrant': quadrant,
                'count': quadrant_count
            })

        trend_data = []
        if period == 'week':
            query = """
                SELECT 
                    DATE(due_date) as date,
                    COUNT(*) as total,
                    SUM(CASE WHEN completed = 1 THEN 1 ELSE 0 END) as completed,
                    SUM(CASE WHEN completed = 0 THEN 1 ELSE 0 END) as pending
                FROM tasks
                WHERE user_id = %s 
                    AND due_date >= DATE_SUB(CURDATE(), INTERVAL 7 DAY)
                    AND due_date <= CURDATE()
                GROUP BY DATE(due_date)
                ORDER BY date ASC
            """
            trend_data = self.db.query(query, (user_id,))
        elif period == 'month':
            query = """
                SELECT 
                    DATE(due_date) as date,
                    COUNT(*) as total,
                    SUM(CASE WHEN completed = 1 THEN 1 ELSE 0 END) as completed,
                    SUM(CASE WHEN completed = 0 THEN 1 ELSE 0 END) as pending
                FROM tasks
                WHERE user_id = %s 
                    AND due_date >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)
                    AND due_date <= CURDATE()
                GROUP BY DATE(due_date)
                ORDER BY date ASC
            """
            trend_data = self.db.query(query, (user_id,))
        elif period == 'year':
            query = """
                SELECT 
                    DATE_FORMAT(due_date, '%%Y-%%m') as date,
                    COUNT(*) as total,
                    SUM(CASE WHEN completed = 1 THEN 1 ELSE 0 END) as completed,
                    SUM(CASE WHEN completed = 0 THEN 1 ELSE 0 END) as pending
                FROM tasks
                WHERE user_id = %s 
                    AND due_date >= DATE_SUB(CURDATE(), INTERVAL 365 DAY)
                    AND due_date <= CURDATE()
                GROUP BY DATE_FORMAT(due_date, '%%Y-%%m')
                ORDER BY date ASC
            """
            trend_data = self.db.query(query, (user_id,))
        elif period == 'day':
            query = """
                SELECT 
                    DATE(due_date) as date,
                    COUNT(*) as total,
                    SUM(CASE WHEN completed = 1 THEN 1 ELSE 0 END) as completed,
                    SUM(CASE WHEN completed = 0 THEN 1 ELSE 0 END) as pending
                FROM tasks
                WHERE user_id = %s 
                    AND due_date = CURDATE()
                GROUP BY DATE(due_date)
                ORDER BY date ASC
            """
            trend_data = self.db.query(query, (user_id,))

        return {
            'total_tasks': total_tasks,
            'completed_tasks': completed_tasks,
            'overdue_tasks': overdue_tasks,
            'completion_rate': completion_rate,
            'trend_data': trend_data,
            'quadrant_data': quadrant_data
        }

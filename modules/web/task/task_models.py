"""


任务模块数据模型


"""





from common.base_model import BaseModel








class TaskModel(BaseModel):


    """任务数据模型"""





    def __init__(self):


        super().__init__('tasks')





    def get_by_user(self, user_id, order_by='completed ASC, id DESC'):


        """获取用户的所有任务"""


        return self.get_all(where='user_id = %s', where_params=(user_id,), order_by=order_by)





    def get_by_id_and_user(self, task_id, user_id):


        """根据ID和用户ID获取任务"""


        return self.db.select_one('tasks', where='id = %s AND user_id = %s', where_params=(task_id, user_id))





    def get_today_tasks(self, user_id):


        """获取今日任务"""


        return self.db.select('tasks',


                             where='user_id = %s AND DATE(due_date) = CURDATE()',


                             where_params=(user_id,),


                             order_by='completed ASC, id DESC')





    def get_week_tasks(self, user_id):


        """获取7天内任务"""


        return self.db.select('tasks',


                             where='user_id = %s AND due_date >= CURDATE() AND due_date <= DATE_ADD(CURDATE(), INTERVAL 7 DAY)',


                             where_params=(user_id,),


                             order_by='completed ASC, id DESC')





    def get_overdue_tasks(self, user_id):


        """获取逾期任务"""


        return self.db.select('tasks',


                             where='user_id = %s AND due_date < CURDATE() AND completed = 0',


                             where_params=(user_id,),


                             order_by='due_date ASC, id DESC')





    def get_completed_tasks(self, user_id):


        """获取已完成任务"""


        return self.db.select('tasks',


                             where='user_id = %s AND completed = 1',


                             where_params=(user_id,),


                             order_by='id DESC')





    def get_calendar_tasks(self, user_id, start_date, end_date):


        """获取日历任务"""


        return self.db.select('tasks',


                             where='user_id = %s AND due_date >= %s AND due_date < %s',


                             where_params=(user_id, start_date, end_date),


                             order_by='due_date ASC, completed ASC, id DESC')





    def get_tasks_by_quadrant(self, user_id, quadrant):


        """根据象限获取任务"""


        return self.db.select('tasks',


                             where='user_id = %s AND quadrant = %s',


                             where_params=(user_id, quadrant),


                             order_by='completed ASC, id DESC')





    def update_completion(self, task_id, user_id, completed):


        """更新任务完成状态"""


        return self.update({'completed': completed}, 'id = %s AND user_id = %s', (task_id, user_id))





    def delete_by_id_and_user(self, task_id, user_id):


        """根据ID和用户ID删除任务"""


        return self.delete('id = %s AND user_id = %s', (task_id, user_id))





    def get_task_stats(self, user_id):
        """获取任务统计"""
        total = self.count('user_id = %s', (user_id,))
        completed = self.count('user_id = %s AND completed = 1', (user_id,))
        pending = self.count('user_id = %s AND completed = 0', (user_id,))
        overdue = self.count('user_id = %s AND due_date < CURDATE() AND completed = 0', (user_id,))

        return {
            'total': total,
            'completed': completed,
            'pending': pending,
            'overdue': overdue
        }

    def get_daily_stats(self, user_id, days=7):
        """获取每日统计数据"""
        query = """
            SELECT 
                DATE(due_date) as date,
                COUNT(*) as total,
                SUM(CASE WHEN completed = 1 THEN 1 ELSE 0 END) as completed,
                SUM(CASE WHEN completed = 0 THEN 1 ELSE 0 END) as pending
            FROM tasks
            WHERE user_id = %s 
                AND due_date >= DATE_SUB(CURDATE(), INTERVAL %s DAY)
                AND due_date <= CURDATE()
            GROUP BY DATE(due_date)
            ORDER BY date DESC
        """
        return self.db.query(query, (user_id, days))

    def get_monthly_stats(self, user_id, months=6):
        """获取每月统计数据"""
        query = """
            SELECT 
                DATE_FORMAT(due_date, '%%Y-%%m') as month,
                COUNT(*) as total,
                SUM(CASE WHEN completed = 1 THEN 1 ELSE 0 END) as completed,
                SUM(CASE WHEN completed = 0 THEN 1 ELSE 0 END) as pending
            FROM tasks
            WHERE user_id = %s 
                AND due_date >= DATE_SUB(CURDATE(), INTERVAL %s MONTH)
                AND due_date <= CURDATE()
            GROUP BY DATE_FORMAT(due_date, '%%Y-%%m')
            ORDER BY month DESC
        """
        return self.db.query(query, (user_id, months))

    def get_yearly_stats(self, user_id, years=3):
        """获取每年统计数据"""
        query = """
            SELECT 
                YEAR(due_date) as year,
                COUNT(*) as total,
                SUM(CASE WHEN completed = 1 THEN 1 ELSE 0 END) as completed,
                SUM(CASE WHEN completed = 0 THEN 1 ELSE 0 END) as pending
            FROM tasks
            WHERE user_id = %s 
                AND due_date >= DATE_SUB(CURDATE(), INTERVAL %s YEAR)
                AND due_date <= CURDATE()
            GROUP BY YEAR(due_date)
            ORDER BY year DESC
        """
        return self.db.query(query, (user_id, years))



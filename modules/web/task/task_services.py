"""


任务模块服务层


"""





import datetime


from common.base_service import BaseService


from modules.web.task.task_models import TaskModel








class TaskService(BaseService):


    """任务业务逻辑服务"""





    def __init__(self):


        self.task_model = TaskModel()





    def get_user_tasks(self, user_id):


        """获取用户的所有任务"""


        tasks = self.task_model.get_by_user(user_id)


        return self.format_response(data={'tasks': tasks})





    def get_task_by_id(self, task_id, user_id):


        """根据ID获取任务"""


        task = self.task_model.get_by_id_and_user(task_id, user_id)


        if not task:


            return self.format_error(404, 'Task not found')


        return self.format_response(data={'task': task})





    def create_task(self, task_data, user_id):


        """创建任务"""


        required_fields = ['title', 'quadrant']


        is_valid, error_msg = self.validate_required_fields(task_data, required_fields)


        if not is_valid:


            return self.format_error(400, error_msg)





        due_date = task_data.get('due_date')


        if due_date:


            if isinstance(due_date, str):


                due_date = datetime.datetime.strptime(due_date, '%Y-%m-%d').date()





        task_data['user_id'] = user_id


        task_data['due_date'] = due_date


        task_data['completed'] = task_data.get('completed', False)





        task_id = self.task_model.create(task_data)


        task_data['id'] = task_id





        return self.format_response(data={'task': task_data})





    def update_task(self, task_id, task_data, user_id):


        """更新任务"""


        task = self.task_model.get_by_id_and_user(task_id, user_id)


        if not task:


            return self.format_error(404, 'Task not found')





        due_date = task_data.get('due_date')


        if due_date:


            if isinstance(due_date, str):


                due_date = datetime.datetime.strptime(due_date, '%Y-%m-%d').date()





        update_data = {


            'title': task_data.get('title', task['title']),


            'content': task_data.get('content', task.get('content', '')),


            'quadrant': task_data.get('quadrant', task['quadrant']),


            'due_date': due_date,


            'completed': task_data.get('completed', task['completed'])


        }





        self.task_model.update(update_data, 'id = %s AND user_id = %s', (task_id, user_id))


        return self.format_response(data={'task': update_data})





    def delete_task(self, task_id, user_id):


        """删除任务"""


        task = self.task_model.get_by_id_and_user(task_id, user_id)


        if not task:


            return self.format_error(404, 'Task not found')





        self.task_model.delete_by_id_and_user(task_id, user_id)


        return self.format_response(message='Task deleted successfully')





    def complete_task(self, task_id, user_id):


        """完成任务"""


        task = self.task_model.get_by_id_and_user(task_id, user_id)


        if not task:


            return self.format_error(404, 'Task not found')





        self.task_model.update_completion(task_id, user_id, True)


        return self.format_response(message='Task completed successfully')





    def get_today_tasks(self, user_id):


        """获取今日任务"""


        tasks = self.task_model.get_today_tasks(user_id)


        return self.format_response(data={'tasks': tasks})





    def get_week_tasks(self, user_id):


        """获取7天内任务"""


        tasks = self.task_model.get_week_tasks(user_id)


        return self.format_response(data={'tasks': tasks})





    def get_overdue_tasks(self, user_id):


        """获取逾期任务"""


        tasks = self.task_model.get_overdue_tasks(user_id)


        return self.format_response(data={'tasks': tasks})





    def get_completed_tasks(self, user_id):


        """获取已完成任务"""


        tasks = self.task_model.get_completed_tasks(user_id)


        return self.format_response(data={'tasks': tasks})





    def get_calendar_tasks(self, user_id, year, month):
        """获取日历任务"""
        start_date = datetime.date(year, month, 1)
        if month == 12:
            end_date = datetime.date(year + 1, 1, 1)
        else:
            end_date = datetime.date(year, month + 1, 1)
        tasks = self.task_model.get_calendar_tasks(user_id, start_date, end_date)
        return self.format_response(data={'tasks': tasks})





    def get_task_stats(self, user_id):
        """获取任务统计"""
        stats = self.task_model.get_task_stats(user_id)
        return self.format_response(data={'stats': stats})

    def get_daily_stats(self, user_id, days=7):
        """获取每日统计数据"""
        stats = self.task_model.get_daily_stats(user_id, days)
        return self.format_response(data={'stats': stats})

    def get_monthly_stats(self, user_id, months=6):
        """获取每月统计数据"""
        stats = self.task_model.get_monthly_stats(user_id, months)
        return self.format_response(data={'stats': stats})

    def get_yearly_stats(self, user_id, years=3):
        """获取每年统计数据"""
        stats = self.task_model.get_yearly_stats(user_id, years)
        return self.format_response(data={'stats': stats})



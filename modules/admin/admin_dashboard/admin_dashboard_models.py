"""


管理员仪表盘模块数据模型


"""





from config.database import BaseMySql








class AdminDashboardModel:


    """管理员仪表盘数据模型"""


    


    def __init__(self):


        self.db = BaseMySql()


    


    def get_tasks_stats(self):


        """获取任务统计"""


        query = '''


            SELECT 


                COUNT(*) as total,


                SUM(CASE WHEN completed = 1 THEN 1 ELSE 0 END) as completed,


                SUM(CASE WHEN completed = 0 THEN 1 ELSE 0 END) as pending


            FROM tasks


        '''


        return self.db.query_one(query)


    


    def get_moods_stats(self):


        """获取动态统计"""


        query = '''


            SELECT 


                COUNT(*) as total,


                COUNT(DISTINCT user_id) as unique_users


            FROM mood


        '''


        return self.db.query_one(query)


    


    def get_users_stats(self):


        """获取用户统计"""


        query = '''


            SELECT 


                COUNT(*) as total,


                SUM(CASE WHEN status = 'active' THEN 1 ELSE 0 END) as active,


                SUM(CASE WHEN status = 'inactive' THEN 1 ELSE 0 END) as inactive


            FROM users


        '''


        return self.db.query_one(query)


    


    def get_recent_tasks(self, limit=10):


        """获取最近任务"""


        return self.db.query('''


            SELECT id, title, created_at, updated_at, 'task' as type


            FROM tasks


            ORDER BY updated_at DESC


            LIMIT %s


        ''', (limit,))


    


    def get_recent_moods(self, limit=10):


        """获取最近动态"""


        return self.db.query('''


            SELECT id, content, created_at, 'mood' as type


            FROM mood


            ORDER BY created_at DESC


            LIMIT %s


        ''', (limit,))



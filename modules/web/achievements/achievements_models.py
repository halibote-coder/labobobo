"""


PC端成就模块数据模型


"""





from config.database import BaseMySql








class AchievementsModel:


    """成就数据模型"""


    


    def __init__(self):


        self.db = BaseMySql()


    


    def ensure_user_achievements_table(self):


        """确保user_achievements表存在"""


        try:


            self.db.execute("""


                CREATE TABLE IF NOT EXISTS user_achievements (


                    id INT AUTO_INCREMENT PRIMARY KEY,


                    user_id INT NOT NULL,


                    action_type VARCHAR(50) NOT NULL,


                    points INT NOT NULL DEFAULT 0,


                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,


                    INDEX idx_user_id (user_id),


                    INDEX idx_action_type (action_type),


                    INDEX idx_created_at (created_at)


                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4


            """)


        except Exception as e:


            print(f"创建user_achievements表失败: {e}")


    


    def ensure_users_achievement_points(self):


        """确保users表有achievement_points字段"""


        try:


            columns = self.db.query("SHOW COLUMNS FROM users LIKE 'achievement_points'")


            if not columns:


                self.db.execute("ALTER TABLE users ADD COLUMN achievement_points INT DEFAULT 0 COMMENT '成就分'")


        except Exception as e:


            pass


    


    def get_user_achievement_points(self, user_id):


        """获取用户当前成就分"""


        user = self.db.select_one('users', fields=['achievement_points'], where='id = %s', where_params=(user_id,))


        if user:


            return user.get('achievement_points', 0) or 0


        return 0


    


    def add_achievement_log(self, user_id, action_type, points):


        """添加成就日志记录"""


        log_data = {


            'user_id': user_id,


            'action_type': action_type,


            'points': points


        }


        return self.db.insert('user_achievements', log_data)


    


    def update_user_achievement_points(self, user_id, points):


        """更新用户的成就分"""


        self.ensure_users_achievement_points()


        


        current_points = self.get_user_achievement_points(user_id)


        new_points = current_points + points


        


        self.db.update('users', {'achievement_points': new_points}, 'id = %s', (user_id,))


        return new_points


    


    def check_today_login(self, user_id, today):


        """检查今天是否已经登录过"""


        return self.db.select_one(


            'user_achievements',


            where='user_id = %s AND action_type = %s AND DATE(created_at) = %s',


            where_params=(user_id, 'login', today)


        )


    


    def get_achievement_logs(self, user_id, page=1, page_size=20):


        """获取用户成就日志"""


        offset = (page - 1) * page_size


        


        logs = self.db.select(


            'user_achievements',


            where='user_id = %s',


            where_params=(user_id,),


            order_by='created_at DESC',


            limit=page_size + 1,


            offset=offset


        )


        


        has_more = len(logs) > page_size


        if has_more:


            logs = logs[:page_size]


        


        return logs, has_more


    


    def get_recent_logs(self, user_id, limit=10):


        """获取最近的成就日志"""


        return self.db.select(


            'user_achievements',


            where='user_id = %s',


            where_params=(user_id,),


            order_by='created_at DESC',


            limit=limit


        )



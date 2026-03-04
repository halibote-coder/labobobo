"""


PC端成就模块业务逻辑服务


"""





import datetime


from config.database import BaseMySql


from modules.web.achievements.achievements_models import AchievementsModel








class AchievementsService:


    """成就业务逻辑服务"""


    


    def __init__(self):


        self.achievements_model = AchievementsModel()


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


    


    def record_login_achievement(self, user_id):


        """记录用户登录成就，每天加1分"""


        self.achievements_model.ensure_user_achievements_table()


        


        today = datetime.date.today().strftime('%Y-%m-%d')


        


        today_login = self.achievements_model.check_today_login(user_id, today)


        


        if today_login:


            return self.format_error(400, '今天已经登录过')


        


        self.achievements_model.add_achievement_log(user_id, 'login', 1)


        new_points = self.achievements_model.update_user_achievement_points(user_id, 1)


        


        return self.format_response(message='登录成功，获得1点成就分', data={'achievement_points': new_points})


    


    def record_task_completion_achievement(self, user_id):


        """记录用户完成任务成就，每条任务加5分"""


        self.achievements_model.ensure_user_achievements_table()


        


        self.achievements_model.add_achievement_log(user_id, 'task_complete', 5)


        new_points = self.achievements_model.update_user_achievement_points(user_id, 5)


        


        return self.format_response(message='完成任务成功，获得5点成就分', data={'achievement_points': new_points})


    


    def record_mood_post_achievement(self, user_id):


        """记录用户发布动态成就，每条动态加3分"""


        self.achievements_model.ensure_user_achievements_table()


        


        self.achievements_model.add_achievement_log(user_id, 'mood_post', 3)


        new_points = self.achievements_model.update_user_achievement_points(user_id, 3)


        


        return self.format_response(message='发布动态成功，获得3点成就分', data={'achievement_points': new_points})


    


    def get_achievement_info(self, user_id):


        """获取用户成就信息"""


        achievement_points = self.achievements_model.get_user_achievement_points(user_id)


        recent_logs = self.achievements_model.get_recent_logs(user_id, 10)


        


        return self.format_response(data={


            'achievement_points': achievement_points,


            'recent_logs': recent_logs


        })


    


    def get_achievement_logs(self, user_id, page=1, page_size=20):


        """获取用户成就日志"""


        logs, has_more = self.achievements_model.get_achievement_logs(user_id, page, page_size)


        


        return self.format_response(data={


            'logs': logs,


            'has_more': has_more


        })



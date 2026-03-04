"""


反馈模块业务逻辑服务


"""





import datetime


from config.database import BaseMySql


from modules.web.feedback.feedback_models import FeedbackModel








class FeedbackService:


    """反馈业务逻辑服务"""


    


    def __init__(self):


        self.feedback_model = FeedbackModel()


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


    


    def get_feedback_list(self, user_id, page, per_page):


        """获取反馈列表"""


        offset = (page - 1) * per_page


        feedback_list = self.feedback_model.get_feedback_list(user_id, per_page, offset)


        total = self.feedback_model.get_feedback_count(user_id)


        has_more = offset + len(feedback_list) < total


        


        return self.format_response(data={


            'feedback_list': feedback_list,


            'has_more': has_more


        })


    


    def create_feedback(self, user_id, content, feedback_type):


        """创建反馈"""


        feedback_data = {


            'user_id': user_id,


            'content': content,


            'feedback_type': feedback_type,


            'status': 'pending',


            'created_at': datetime.datetime.now()


        }


        


        feedback_id = self.feedback_model.create_feedback(feedback_data)


        return self.format_response(data={'feedback_id': feedback_id}, message='反馈提交成功')



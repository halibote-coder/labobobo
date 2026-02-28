"""


反馈模块数据模型


"""





from config.database import BaseMySql








class FeedbackModel:


    """反馈数据模型"""


    


    def __init__(self):


        self.db = BaseMySql()


    


    def get_feedback_list(self, user_id, page_size, offset):


        """获取反馈列表"""


        return self.db.select('feedback', 


                                where='user_id = %s', 


                                where_params=(user_id,),


                                order_by='created_at DESC',


                                limit=page_size,


                                offset=offset)


    


    def get_feedback_count(self, user_id):


        """获取反馈数量"""


        return self.db.count('feedback', where='user_id = %s', where_params=(user_id,))


    


    def create_feedback(self, feedback_data):


        """创建反馈"""


        return self.db.insert('feedback', feedback_data)



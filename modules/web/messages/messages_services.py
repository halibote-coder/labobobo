"""


PC端消息模块业务逻辑服务


"""





from config.database import BaseMySql


from modules.web.messages.messages_models import MessagesModel


from modules.web.user.user_models import UserModel








class MessagesService:


    """消息业务逻辑服务"""


    


    def __init__(self):


        self.messages_model = MessagesModel()


        self.user_model = UserModel()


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


    


    def get_inbox(self, user_id, page=1, per_page=20, is_read=None):


        """获取收件箱消息"""


        if page < 1:


            page = 1


        if per_page < 1 or per_page > 100:


            per_page = 20


        


        messages, total_count, has_more = self.messages_model.get_inbox_messages(user_id, page, per_page, is_read)


        


        return self.format_response(data={


            'messages': messages,


            'total': total_count,


            'page': page,


            'per_page': per_page,


            'has_more': has_more


        })


    


    def get_sent(self, user_id, page=1, per_page=20):


        """获取发件箱消息"""


        if page < 1:


            page = 1


        if per_page < 1 or per_page > 100:


            per_page = 20


        


        messages, total_count, has_more = self.messages_model.get_sent_messages(user_id, page, per_page)


        


        return self.format_response(data={


            'messages': messages,


            'total': total_count,


            'page': page,


            'per_page': per_page,


            'has_more': has_more


        })


    


    def get_unread_count(self, user_id):


        """获取未读消息数量"""


        count = self.messages_model.get_unread_count(user_id)


        return self.format_response(data={'unread_count': count})


    


    def send_message(self, sender_id, receiver_id, subject, content):


        """发送消息"""


        if not receiver_id or not subject or not content:


            return self.format_error(400, '缺少必要参数')


        


        if receiver_id == sender_id:


            return self.format_error(400, '不能给自己发送消息')


        


        receiver = self.user_model.get_by_id(receiver_id)


        if not receiver:


            return self.format_error(404, '接收者不存在')


        


        message_id = self.messages_model.create_message(sender_id, receiver_id, subject, content)


        


        if message_id:


            return self.format_response(message='发送成功', data={'id': message_id})


        else:


            return self.format_error(500, '发送失败')


    


    def mark_as_read(self, user_id, message_id):


        """标记消息为已读"""


        message = self.messages_model.get_message(message_id)


        


        if not message:


            return self.format_error(404, '消息不存在')


        


        if message['receiver_id'] != user_id:


            return self.format_error(403, '无权操作此消息')


        


        self.messages_model.mark_as_read(message_id)


        return self.format_response(message='标记成功')


    


    def delete_message(self, user_id, message_id):


        """删除消息"""


        message = self.messages_model.get_message(message_id)


        


        if not message:


            return self.format_error(404, '消息不存在')


        


        if message['sender_id'] == user_id:


            self.messages_model.delete_message_by_sender(message_id)


        elif message['receiver_id'] == user_id:


            self.messages_model.delete_message_by_receiver(message_id)


        else:


            return self.format_error(403, '无权操作此消息')


        


        return self.format_response(message='删除成功')


    


    def get_message_detail(self, user_id, message_id):


        """获取消息详情"""


        message = self.messages_model.get_message(message_id)


        


        if not message:


            return self.format_error(404, '消息不存在')


        


        if message['sender_id'] != user_id and message['receiver_id'] != user_id:


            return self.format_error(403, '无权查看此消息')


        


        if message['receiver_id'] == user_id and message['is_read'] == 0:


            self.messages_model.mark_as_read(message_id)


        


        return self.format_response(data=message)


    


    def mark_all_as_read(self, user_id):


        """标记所有未读消息为已读"""


        affected_rows = self.messages_model.mark_all_as_read(user_id)


        return self.format_response(message=f'已标记 {affected_rows} 条消息为已读', data={'affected_count': affected_rows})


    


    def delete_all_read(self, user_id):


        """删除所有已读消息"""


        affected_rows = self.messages_model.delete_all_read(user_id)


        return self.format_response(message=f'已删除 {affected_rows} 条已读消息', data={'affected_count': affected_rows})



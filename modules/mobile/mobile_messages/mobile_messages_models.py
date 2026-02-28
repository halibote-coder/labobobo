"""


移动端消息模块数据模型


"""





from config.database import BaseMySql








class MobileMessagesModel:


    """移动端消息数据模型"""


    


    def __init__(self):


        self.db = BaseMySql()


    


    def send_message(self, message_data):


        """发送消息"""


        return self.db.insert('messages', message_data)


    


    def get_inbox(self, user_id, where_clause, where_params, page_size, offset):


        """获取收件箱消息"""


        return self.db.select('messages', where=where_clause, where_params=where_params,


                          order_by='created_at DESC', limit=page_size, offset=offset)


    


    def get_inbox_count(self, user_id, where_clause, where_params):


        """获取收件箱消息数量"""


        return self.db.count('messages', where=where_clause, where_params=where_params)


    


    def get_sent(self, user_id, page_size, offset):


        """获取发件箱消息"""


        return self.db.select('messages', where='sender_id = %s AND is_deleted_by_sender = 0', where_params=(user_id,),


                          order_by='created_at DESC', limit=page_size, offset=offset)


    


    def get_sent_count(self, user_id):


        """获取发件箱消息数量"""


        return self.db.count('messages', 'sender_id = %s AND is_deleted_by_sender = 0', (user_id,))


    


    def get_message(self, message_id):


        """获取消息"""


        return self.db.select_one('messages', where='id = %s', where_params=(message_id,))


    


    def mark_as_read(self, message_id, user_id):


        """标记消息为已读"""


        return self.db.update('messages', {'is_read': 1}, 'id = %s AND receiver_id = %s', (message_id, user_id))


    


    def delete_message(self, message_id, user_id, is_sender):


        """删除消息"""


        if is_sender:


            return self.db.update('messages', {'is_deleted_by_sender': 1}, 'id = %s', (message_id,))


        else:


            return self.db.update('messages', {'is_deleted_by_receiver': 1}, 'id = %s', (message_id,))


    


    def clear_read_messages(self, user_id):


        """清空已读消息"""


        return self.db.update('messages', {'is_deleted_by_receiver': 1},


                 'receiver_id = %s AND is_read = 1 AND is_deleted_by_receiver = 0', (user_id,))



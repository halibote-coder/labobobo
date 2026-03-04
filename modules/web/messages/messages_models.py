"""


PC端消息模块数据模型


"""





from config.database import BaseMySql








class MessagesModel:


    """消息数据模型"""


    


    def __init__(self):


        self.db = BaseMySql()


    


    def get_inbox_messages(self, user_id, page=1, per_page=20, is_read=None):


        """获取收件箱消息"""


        offset = (page - 1) * per_page


        


        where_conditions = ['m.receiver_id = %s', 'm.is_deleted_by_receiver = 0']


        params = [user_id]


        


        if is_read is not None:


            where_conditions.append('m.is_read = %s')


            params.append(is_read)


        


        where_clause = ' AND '.join(where_conditions)


        


        query = f'''


            SELECT m.*, u.username as sender_name, u.avatar as sender_avatar 


            FROM messages m 


            LEFT JOIN users u ON m.sender_id = u.id 


            WHERE {where_clause}


            ORDER BY m.created_at DESC 


            LIMIT %s OFFSET %s


        '''


        


        messages = self.db.query(query, params + [per_page, offset])


        


        total_count = self.db.count('messages', where_clause, tuple(params))


        has_more = page * per_page < total_count


        


        return messages, total_count, has_more


    


    def get_sent_messages(self, user_id, page=1, per_page=20):


        """获取发件箱消息"""


        offset = (page - 1) * per_page


        


        query = '''


            SELECT m.*, u.username as receiver_name, u.avatar as receiver_avatar 


            FROM messages m 


            LEFT JOIN users u ON m.receiver_id = u.id 


            WHERE m.sender_id = %s AND m.is_deleted_by_sender = 0 


            ORDER BY m.created_at DESC 


            LIMIT %s OFFSET %s


        '''


        


        messages = self.db.query(query, (user_id, per_page, offset))


        


        total_count = self.db.count('messages', 'sender_id = %s AND is_deleted_by_sender = 0', (user_id,))


        has_more = page * per_page < total_count


        


        return messages, total_count, has_more


    


    def get_unread_count(self, user_id):


        """获取未读消息数量"""


        return self.db.count('messages', 'receiver_id = %s AND is_read = 0 AND is_deleted_by_receiver = 0', (user_id,))


    


    def create_message(self, sender_id, receiver_id, subject, content):


        """发送消息"""


        new_message = {


            'sender_id': sender_id,


            'receiver_id': receiver_id,


            'subject': subject,


            'content': content,


            'is_read': 0,


            'is_deleted_by_sender': 0,


            'is_deleted_by_receiver': 0


        }


        return self.db.insert('messages', new_message)


    


    def get_message(self, message_id):


        """获取消息详情"""


        query = '''


            SELECT m.*, 


                   sender.username as sender_name, 


                   sender.avatar as sender_avatar,


                   receiver.username as receiver_name,


                   receiver.avatar as receiver_avatar


            FROM messages m 


            LEFT JOIN users sender ON m.sender_id = sender.id 


            LEFT JOIN users receiver ON m.receiver_id = receiver.id 


            WHERE m.id = %s


        '''


        return self.db.query_one(query, (message_id,))


    


    def mark_as_read(self, message_id):


        """标记消息为已读"""


        return self.db.update('messages', {'is_read': 1}, where='id = %s', where_params=(message_id,))


    


    def delete_message_by_sender(self, message_id):


        """发送者删除消息"""


        return self.db.update('messages', {'is_deleted_by_sender': 1}, where='id = %s', where_params=(message_id,))


    


    def delete_message_by_receiver(self, message_id):


        """接收者删除消息"""


        return self.db.update('messages', {'is_deleted_by_receiver': 1}, where='id = %s', where_params=(message_id,))


    


    def mark_all_as_read(self, user_id):


        """标记所有未读消息为已读"""


        return self.db.update('messages',


                             {'is_read': 1},


                             where='receiver_id = %s AND is_read = 0 AND is_deleted_by_receiver = 0',


                             where_params=(user_id,))


    


    def delete_all_read(self, user_id):


        """删除所有已读消息"""


        return self.db.update('messages',


                             {'is_deleted_by_receiver': 1},


                             where='receiver_id = %s AND is_read = 1 AND is_deleted_by_receiver = 0',


                             where_params=(user_id,))



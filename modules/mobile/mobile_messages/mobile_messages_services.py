"""
移动端消息模块业务逻辑服务
"""

import datetime
from config.database import BaseMySql
from modules.mobile.mobile_messages.mobile_messages_models import MobileMessagesModel


class MobileMessagesService:
    """移动端消息业务逻辑服务"""
    
    def __init__(self):
        self.mobile_messages_model = MobileMessagesModel()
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
    
    def send_message(self, sender_id, receiver_id, content):
        """发送消息"""
        if sender_id == receiver_id:
            return self.format_error(400, '不能给自己发送消息')
        
        new_message = {
            'sender_id': sender_id,
            'receiver_id': receiver_id,
            'subject': '',
            'content': content,
            'is_read': 0,
            'is_deleted_by_sender': 0,
            'is_deleted_by_receiver': 0,
            'created_at': datetime.datetime.now()
        }
        
        message_id = self.mobile_messages_model.send_message(new_message)
        
        if message_id:
            new_message['id'] = message_id
            return self.format_response(data=new_message, message='发送成功')
        else:
            return self.format_error(500, '发送失败')
    
    def get_unread_count(self, user_id):
        """获取未读消息数量"""
        count = self.db.count('messages', 'receiver_id = %s AND is_read = 0 AND is_deleted_by_receiver = 0', (user_id,))
        return self.format_response(data={'unread_count': count})
    
    def get_inbox(self, user_id, page, page_size, is_read=None):
        """获取收件箱"""
        offset = (page - 1) * page_size
        
        where_clause = 'receiver_id = %s AND is_deleted_by_receiver = 0'
        where_params = [user_id]
        
        if is_read is not None:
            where_clause += ' AND is_read = %s'
            where_params.append(is_read)
        
        messages = self.mobile_messages_model.get_inbox(user_id, where_clause, tuple(where_params), page_size, offset)
        total = self.mobile_messages_model.get_inbox_count(user_id, where_clause, tuple(where_params))
        
        for message in messages:
            sender = self.db.select_one('users', where='id = %s', where_params=(message['sender_id'],))
            if sender:
                message['sender_name'] = sender.get('username', '')
                message['sender_avatar'] = sender.get('avatar', '')
            else:
                message['sender_name'] = '未知用户'
                message['sender_avatar'] = ''
            
            if message.get('created_at'):
                if hasattr(message['created_at'], 'strftime'):
                    message['created_at'] = message['created_at'].strftime('%Y-%m-%d %H:%M:%S')
        
        has_more = len(messages) == page_size and (page * page_size) < total
        
        return self.format_response(data={
            'messages': messages,
            'has_more': has_more,
            'total': total
        })
    
    def get_sent(self, user_id, page, page_size):
        """获取发件箱"""
        offset = (page - 1) * page_size
        
        messages = self.mobile_messages_model.get_sent(user_id, page_size, offset)
        total = self.mobile_messages_model.get_sent_count(user_id)
        
        for message in messages:
            receiver = self.db.select_one('users', where='id = %s', where_params=(message['receiver_id'],))
            if receiver:
                message['receiver_name'] = receiver.get('username', '')
                message['receiver_avatar'] = receiver.get('avatar', '')
            else:
                message['receiver_name'] = '未知用户'
                message['receiver_avatar'] = ''
            
            if message.get('created_at'):
                if hasattr(message['created_at'], 'strftime'):
                    message['created_at'] = message['created_at'].strftime('%Y-%m-%d %H:%M:%S')
        
        has_more = len(messages) == page_size and (page * page_size) < total
        
        return self.format_response(data={
            'messages': messages,
            'has_more': has_more,
            'total': total
        })
    
    def mark_as_read(self, message_id, user_id):
        """标记消息为已读"""
        message = self.mobile_messages_model.get_message(message_id)
        
        if not message:
            return self.format_error(404, '消息不存在')
        
        self.mobile_messages_model.mark_as_read(message_id, user_id)
        return self.format_response(message='标记成功')
    
    def delete_message(self, message_id, user_id):
        """删除消息"""
        message = self.mobile_messages_model.get_message(message_id)
        
        if not message:
            return self.format_error(404, '消息不存在')
        
        if message['sender_id'] == user_id:
            self.mobile_messages_model.delete_message(message_id, user_id, True)
        elif message['receiver_id'] == user_id:
            self.mobile_messages_model.delete_message(message_id, user_id, False)
        else:
            return self.format_error(403, '无权删除此消息')
        
        return self.format_response(message='删除成功')
    
    def clear_read_messages(self, user_id):
        """清空已读消息"""
        self.mobile_messages_model.clear_read_messages(user_id)
        return self.format_response(message='清空成功')

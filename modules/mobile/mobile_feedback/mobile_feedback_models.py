"""
移动端问题反馈模块数据模型
"""
from config.database import BaseMySql


class MobileFeedbackModel:
    """移动端问题反馈数据模型"""

    def __init__(self):
        self.db = BaseMySql()

    def get_feedback_count(self, user_id):
        """获取反馈数量"""
        result = self.db.select_one(
            'SELECT COUNT(*) as count FROM feedback WHERE user_id = %s',
            params=(user_id,)
        )
        return result['count'] if result else 0

    def get_user_feedback(self, user_id, limit=20, offset=0):
        """获取用户反馈列表"""
        feedbacks = self.db.select(
            'feedback',
            where='user_id = %s',
            where_params=(user_id,),
            order_by='created_at DESC',
            limit=limit,
            offset=offset
        )
        for feedback in feedbacks:
            if feedback.get('created_at') and hasattr(feedback['created_at'], 'strftime'):
                feedback['created_at'] = feedback['created_at'].strftime('%Y-%m-%d %H:%M:%S')
        return feedbacks

    def get_feedback(self, feedback_id, user_id):
        """获取反馈详情"""
        feedback = self.db.select_one(
            'feedback',
            where='id = %s AND user_id = %s',
            where_params=(feedback_id, user_id)
        )
        if feedback and feedback.get('created_at') and hasattr(feedback['created_at'], 'strftime'):
            feedback['created_at'] = feedback['created_at'].strftime('%Y-%m-%d %H:%M:%S')
        return feedback

    def add_feedback(self, user_id, feedback_type, content):
        """添加反馈"""
        feedback_data = {
            'user_id': user_id,
            'type': feedback_type,
            'content': content,
            'status': 'pending'
        }
        feedback_id = self.db.insert('feedback', feedback_data)
        return feedback_id

    def delete_feedback(self, feedback_id, user_id):
        """删除反馈"""
        result = self.db.delete_one(
            'feedback',
            where='id = %s AND user_id = %s',
            where_params=(feedback_id, user_id)
        )
        return result

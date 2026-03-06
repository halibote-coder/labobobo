"""
移动端问题反馈模块业务逻辑服务
"""
from config.database import BaseMySql
from modules.mobile.mobile_feedback.mobile_feedback_models import MobileFeedbackModel


class MobileFeedbackService:
    """移动端问题反馈业务逻辑服务"""

    def __init__(self):
        self.mobile_feedback_model = MobileFeedbackModel()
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

    def get_feedbacks(self, user_id, page=1, page_size=20):
        """获取反馈列表"""
        offset = (page - 1) * page_size
        feedbacks = self.mobile_feedback_model.get_user_feedback(user_id, limit=page_size, offset=offset)
        
        total_count = self.mobile_feedback_model.get_feedback_count(user_id)
        has_more = offset + page_size < total_count
        
        return self.format_response(data={'feedbacks': feedbacks, 'totalCount': total_count}, has_more=has_more)

    def get_feedback(self, user_id, feedback_id):
        """获取反馈详情"""
        feedback = self.mobile_feedback_model.get_feedback(feedback_id, user_id)
        if not feedback:
            return self.format_error(404, '反馈不存在')
        return self.format_response(data=feedback)

    def add_feedback(self, user_id, feedback_type, content):
        """添加反馈"""
        if not content or not content.strip():
            return self.format_error(400, '反馈内容不能为空')
        
        if not feedback_type:
            return self.format_error(400, '反馈类型不能为空')
        
        feedback_id = self.mobile_feedback_model.add_feedback(user_id, feedback_type, content.strip())
        if feedback_id:
            feedback = self.mobile_feedback_model.get_feedback(feedback_id, user_id)
            return self.format_response(message='提交成功', data={'feedback_id': feedback_id, 'feedback': feedback})
        return self.format_error(400, '提交失败')

    def delete_feedback(self, user_id, feedback_id):
        """删除反馈"""
        feedback = self.mobile_feedback_model.get_feedback(feedback_id, user_id)
        if not feedback:
            return self.format_error(404, '反馈不存在')
        
        result = self.mobile_feedback_model.delete_feedback(feedback_id, user_id)
        if result:
            return self.format_response(message='删除成功')
        return self.format_error(400, '删除失败')

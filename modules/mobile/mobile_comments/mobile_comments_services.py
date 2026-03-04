"""
移动端评论模块业务逻辑服务
"""
from config.database import BaseMySql
from modules.mobile.mobile_comments.mobile_comments_models import MobileCommentsModel


class MobileCommentsService:
    """移动端评论业务逻辑服务"""

    def __init__(self):
        self.mobile_comments_model = MobileCommentsModel()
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

    def get_comments(self, user_id, page=1, page_size=20):
        """获取评论列表"""
        offset = (page - 1) * page_size
        comments = self.mobile_comments_model.get_user_comments(user_id, limit=page_size, offset=offset)
        
        total_count = self.mobile_comments_model.get_comment_count(user_id)
        has_more = offset + page_size < total_count
        
        return self.format_response(data={'comments': comments, 'totalCount': total_count}, has_more=has_more)

    def delete_comment(self, user_id, comment_id):
        """删除评论"""
        result = self.mobile_comments_model.delete_comment(comment_id, user_id)
        if result:
            return self.format_response(message='删除成功')
        return self.format_error(400, '删除失败')

    def add_comment(self, user_id, mood_id, content):
        """添加评论"""
        if not content or not content.strip():
            return self.format_error(400, '评论内容不能为空')
        
        comment_id = self.mobile_comments_model.add_comment(user_id, mood_id, content)
        if comment_id:
            return self.format_response(message='评论成功', data={'comment_id': comment_id})
        return self.format_error(400, '评论失败')

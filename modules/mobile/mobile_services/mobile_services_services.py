"""
移动端全部服务模块业务逻辑服务
"""
from config.database import BaseMySql
from modules.mobile.mobile_services.mobile_services_models import MobileServicesModel


class MobileServicesService:
    """移动端全部服务业务逻辑服务"""

    def __init__(self):
        self.mobile_services_model = MobileServicesModel()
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

    def get_services_stats(self, user_id):
        """获取服务统计信息"""
        stats = {
            'message_count': self.mobile_services_model.get_message_count(user_id),
            'favorite_count': self.mobile_services_model.get_favorite_count(user_id),
            'comment_count': self.mobile_services_model.get_comment_count(user_id),
            'browsing_history_count': self.mobile_services_model.get_browsing_history_count(user_id),
            'badge_count': self.mobile_services_model.get_badge_count(user_id),
            'achievement_points': self.mobile_services_model.get_achievement_points(user_id),
            'certification': self.mobile_services_model.get_user_certification(user_id),
            'available_tables': self.mobile_services_model.get_available_tables()
        }
        return self.format_response(data=stats)

    def get_badges(self, user_id, page=1, page_size=10):
        """获取徽章列表"""
        offset = (page - 1) * page_size
        badges = self.mobile_services_model.get_user_badges(user_id, limit=page_size, offset=offset)
        
        total_count = self.mobile_services_model.get_badge_count(user_id)
        has_more = offset + page_size < total_count
        
        return self.format_response(data={'badges': badges}, has_more=has_more)

    def get_browsing_history(self, user_id, page=1, page_size=20):
        """获取浏览历史"""
        offset = (page - 1) * page_size
        history = self.mobile_services_model.get_browsing_history(user_id, limit=page_size, offset=offset)
        
        total_count = self.mobile_services_model.get_browsing_history_count(user_id)
        has_more = offset + page_size < total_count
        
        return self.format_response(data={'history': history}, has_more=has_more)

    def get_favorites(self, user_id, page=1, page_size=20):
        """获取收藏列表"""
        offset = (page - 1) * page_size
        favorites = self.mobile_services_model.get_user_favorites(user_id, limit=page_size, offset=offset)
        
        total_count = self.mobile_services_model.get_favorite_count(user_id)
        has_more = offset + page_size < total_count
        
        return self.format_response(data={'favorites': favorites}, has_more=has_more)

    def get_comments(self, user_id, page=1, page_size=20):
        """获取评论列表"""
        offset = (page - 1) * page_size
        comments = self.mobile_services_model.get_user_comments(user_id, limit=page_size, offset=offset)
        
        total_count = self.mobile_services_model.get_comment_count(user_id)
        has_more = offset + page_size < total_count
        
        return self.format_response(data={'comments': comments}, has_more=has_more)

    def get_messages(self, user_id, page=1, page_size=20):
        """获取消息列表"""
        offset = (page - 1) * page_size
        messages = self.mobile_services_model.get_messages(user_id, limit=page_size, offset=offset)
        
        total_count = self.mobile_services_model.get_message_count(user_id)
        has_more = offset + page_size < total_count
        
        return self.format_response(data={'messages': messages}, has_more=has_more)

    def mark_message_read(self, user_id, message_id):
        """标记消息为已读"""
        result = self.mobile_services_model.mark_message_as_read(message_id, user_id)
        if result:
            return self.format_response(message='标记成功')
        return self.format_error(400, '标记失败')

    def delete_history_item(self, user_id, history_id):
        """删除浏览历史"""
        result = self.mobile_services_model.delete_browsing_history(history_id, user_id)
        if result:
            return self.format_response(message='删除成功')
        return self.format_error(400, '删除失败')

    def delete_favorite_item(self, user_id, favorite_id):
        """删除收藏"""
        result = self.mobile_services_model.delete_favorite(favorite_id, user_id)
        if result:
            return self.format_response(message='删除成功')
        return self.format_error(400, '删除失败')

    def delete_comment_item(self, user_id, comment_id):
        """删除评论"""
        result = self.mobile_services_model.delete_comment(comment_id, user_id)
        if result:
            return self.format_response(message='删除成功')
        return self.format_error(400, '删除失败')

    def get_applications(self, page=1, page_size=20):
        """获取应用列表"""
        offset = (page - 1) * page_size
        applications = self.mobile_services_model.get_applications(limit=page_size, offset=offset)
        
        return self.format_response(data={'applications': applications}, has_more=len(applications) == page_size)

    def get_games(self, page=1, page_size=20):
        """获取游戏列表"""
        offset = (page - 1) * page_size
        games = self.mobile_services_model.get_games(limit=page_size, offset=offset)
        
        return self.format_response(data={'games': games}, has_more=len(games) == page_size)

    def get_certification(self, user_id):
        """获取认证信息"""
        certification = self.mobile_services_model.get_user_certification(user_id)
        return self.format_response(data={'certification': certification})

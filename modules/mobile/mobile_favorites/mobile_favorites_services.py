"""
移动端收藏模块业务逻辑服务
"""
from config.database import BaseMySql
from modules.mobile.mobile_favorites.mobile_favorites_models import MobileFavoritesModel


class MobileFavoritesService:
    """移动端收藏业务逻辑服务"""

    def __init__(self):
        self.mobile_favorites_model = MobileFavoritesModel()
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

    def get_favorites(self, user_id, page=1, page_size=20):
        """获取收藏列表"""
        offset = (page - 1) * page_size
        favorites = self.mobile_favorites_model.get_user_favorites(user_id, limit=page_size, offset=offset)
        
        total_count = self.mobile_favorites_model.get_favorite_count(user_id)
        has_more = offset + page_size < total_count
        
        return self.format_response(data={'favorites': favorites}, has_more=has_more)

    def delete_favorite(self, user_id, favorite_id):
        """删除收藏"""
        result = self.mobile_favorites_model.delete_favorite(favorite_id, user_id)
        if result:
            return self.format_response(message='删除成功')
        return self.format_error(400, '删除失败')

    def add_favorite(self, user_id, mood_id):
        """添加收藏"""
        favorite_id = self.mobile_favorites_model.add_favorite(user_id, mood_id)
        if favorite_id:
            return self.format_response(message='收藏成功', data={'favorite_id': favorite_id})
        return self.format_error(400, '收藏失败')

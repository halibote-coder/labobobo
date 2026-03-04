"""
移动端浏览历史模块业务逻辑服务
"""
from config.database import BaseMySql
from modules.mobile.mobile_browsing_history.mobile_browsing_history_models import MobileBrowsingHistoryModel


class MobileBrowsingHistoryService:
    """移动端浏览历史业务逻辑服务"""

    def __init__(self):
        self.mobile_browsing_history_model = MobileBrowsingHistoryModel()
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

    def get_browsing_history(self, user_id, page=1, page_size=20):
        """获取浏览历史列表"""
        offset = (page - 1) * page_size
        history = self.mobile_browsing_history_model.get_user_browsing_history(user_id, limit=page_size, offset=offset)
        
        total_count = self.mobile_browsing_history_model.get_browsing_history_count(user_id)
        has_more = offset + page_size < total_count
        
        return self.format_response(data={'history': history}, has_more=has_more)

    def delete_browsing_history(self, user_id, history_id):
        """删除浏览历史"""
        result = self.mobile_browsing_history_model.delete_browsing_history(history_id, user_id)
        if result:
            return self.format_response(message='删除成功')
        return self.format_error(400, '删除失败')

    def clear_browsing_history(self, user_id):
        """清空浏览历史"""
        result = self.mobile_browsing_history_model.clear_browsing_history(user_id)
        if result:
            return self.format_response(message='清空成功')
        return self.format_error(400, '清空失败')

    def add_browsing_history(self, user_id, mood_id):
        """添加浏览历史"""
        history_id = self.mobile_browsing_history_model.add_browsing_history(user_id, mood_id)
        if history_id:
            return self.format_response(message='记录成功', data={'history_id': history_id})
        return self.format_error(400, '记录失败')

"""
基础服务类
"""


class BaseService:
    """基础服务类，提供通用的业务逻辑方法"""

    @staticmethod
    def format_response(code=0, message='success', data=None, has_more=False):
        """格式化API响应"""
        response = {
            'code': code,
            'message': message
        }
        if data is not None:
            response['data'] = data
        if has_more:
            response['has_more'] = has_more
        return response

    @staticmethod
    def format_error(code=1, message='error'):
        """格式化错误响应"""
        return {
            'code': code,
            'message': message,
            'data': None
        }

    @staticmethod
    def validate_required_fields(data, required_fields):
        """验证必填字段"""
        missing_fields = [field for field in required_fields if field not in data or not data[field]]
        if missing_fields:
            return False, f"Missing required fields: {', '.join(missing_fields)}"
        return True, None

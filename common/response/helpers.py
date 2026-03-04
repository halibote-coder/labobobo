"""
响应辅助类
"""

from flask import jsonify


class ResponseHelper:
    """响应辅助类"""

    @staticmethod
    def success(data=None, message='success', code=0):
        """
        成功响应

        Args:
            data: 响应数据
            message: 响应消息
            code: 响应码

        Returns:
            JSON响应
        """
        return jsonify({
            'code': code,
            'message': message,
            'data': data
        })

    @staticmethod
    def error(message, code=1, data=None):
        """
        错误响应

        Args:
            message: 错误消息
            code: 错误码
            data: 响应数据

        Returns:
            JSON响应
        """
        return jsonify({
            'code': code,
            'message': message,
            'data': data
        })

    @staticmethod
    def paginate(data, page, page_size, total, has_more):
        """
        分页响应

        Args:
            data: 数据列表
            page: 当前页
            page_size: 每页数量
            total: 总数
            has_more: 是否有更多

        Returns:
            JSON响应
        """
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'items': data,
                'page': page,
                'page_size': page_size,
                'total': total,
                'has_more': has_more
            }
        })

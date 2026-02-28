"""
基础模型类
"""

from config.database import BaseMySql


class BaseModel:
    """基础模型类，提供通用的数据库操作方法"""

    def __init__(self, table_name=None):
        self.table_name = table_name
        self.db = BaseMySql()

    def get_by_id(self, record_id):
        """根据ID获取记录"""
        return self.db.select_one(self.table_name, where='id = %s', where_params=(record_id,))

    def get_by_username(self, username):
        """根据用户名获取记录"""
        return self.db.select_one(self.table_name, where='username = %s', where_params=(username,))

    def get_all(self, where=None, where_params=None, order_by=None, limit=None, offset=None):
        """获取所有记录"""
        return self.db.select(self.table_name, where=where, where_params=where_params,
                            order_by=order_by, limit=limit, offset=offset)

    def create(self, data):
        """创建记录"""
        return self.db.insert(self.table_name, data)

    def update(self, data, where, where_params=None):
        """更新记录"""
        return self.db.update(self.table_name, data, where, where_params)

    def delete(self, where, where_params=None):
        """删除记录"""
        return self.db.delete_one(self.table_name, where=where, where_params=where_params)

    def count(self, where=None, where_params=None):
        """统计记录数"""
        return self.db.count(self.table_name, where=where, where_params=where_params)

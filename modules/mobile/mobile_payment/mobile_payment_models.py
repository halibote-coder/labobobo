"""
手机端支付模块数据模型
"""
from config.database import BaseMySql


class MobilePaymentModel:
    """手机端支付数据模型"""

    def __init__(self):
        self.db = BaseMySql()

    def create_payment(self, payment_data):
        """创建支付记录"""
        return self.db.insert('shop_payments', payment_data)

    def get_payment(self, payment_no):
        """获取支付记录"""
        return self.db.select_one('shop_payments', where='payment_no = %s', where_params=(payment_no,))

    def get_payment_by_id(self, payment_id):
        """通过ID获取支付记录"""
        return self.db.select_one('shop_payments', where='id = %s', where_params=(payment_id,))

    def update_payment(self, payment_no, update_data):
        """更新支付状态"""
        return self.db.update('shop_payments', update_data, where='payment_no = %s', where_params=(payment_no,))

    def get_order_payments(self, order_id):
        """获取订单的所有支付记录"""
        return self.db.select('shop_payments', where='order_id = %s', where_params=(order_id))

    def get_user_payments(self, user_id, page=1, page_size=10):
        """获取用户的支付记录"""
        offset = (page - 1) * page_size

        query = """
            SELECT p.*, o.order_no, o.total_amount
            FROM shop_payments p
            LEFT JOIN shop_orders o ON p.order_id = o.id
            WHERE o.user_id = %s
            ORDER BY p.created_at DESC
            LIMIT %s OFFSET %s
        """

        payments = self.db.query(query, (user_id, page_size, offset))

        count_query = """
            SELECT COUNT(*) as total
            FROM shop_payments p
            LEFT JOIN shop_orders o ON p.order_id = o.id
            WHERE o.user_id = %s
        """

        total_result = self.db.query_one(count_query, (user_id,))
        total = total_result['total'] if total_result else 0
        has_more = (page * page_size) < total

        return payments, total, has_more

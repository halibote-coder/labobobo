"""
手机端支付模块业务逻辑服务
"""
import datetime
import uuid
import hashlib
import json
from config.database import BaseMySql
from modules.mobile.mobile_payment.mobile_payment_models import MobilePaymentModel


class MobilePaymentService:
    """手机端支付业务逻辑服务"""

    def __init__(self):
        self.mobile_payment_model = MobilePaymentModel()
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

    def create_payment(self, user_id, order_id, pay_type='wechat'):
        """创建支付"""
        if not order_id:
            return self.format_error(400, '订单ID不能为空')

        order = self.db.select_one('shop_orders', where='id = %s AND user_id = %s', where_params=(order_id, user_id))

        if not order:
            return self.format_error(404, '订单不存在')

        if order['status'] != 0:
            return self.format_error(400, '订单状态不支持支付')

        if order['pay_status'] == 1:
            return self.format_error(400, '订单已支付')

        payment_no = datetime.datetime.now().strftime('%Y%m%d%H%M%S') + str(uuid.uuid4().hex)[:8]

        payment_data = {
            'order_id': order_id,
            'payment_no': payment_no,
            'amount': order['pay_amount'],
            'pay_type': pay_type,
            'status': 0
        }

        payment_id = self.mobile_payment_model.create_payment(payment_data)

        pay_info = self._generate_pay_info(payment_no, order['pay_amount'], pay_type, order['order_no'])

        return self.format_response(message='创建支付成功', data={
            'payment_id': payment_id,
            'payment_no': payment_no,
            'amount': order['pay_amount'],
            'pay_type': pay_type,
            'pay_info': pay_info
        })

    def _generate_pay_info(self, payment_no, amount, pay_type, order_no):
        """生成支付信息"""
        if pay_type == 'wechat':
            return self._generate_wechat_pay_info(payment_no, amount, order_no)
        elif pay_type == 'alipay':
            return self._generate_alipay_info(payment_no, amount, order_no)
        else:
            return {}

    def _generate_wechat_pay_info(self, payment_no, amount, order_no):
        """生成微信支付信息"""
        return {
            'appid': 'your_wechat_appid',
            'partnerid': 'your_wechat_mch_id',
            'prepayid': f'prepay_{payment_no}',
            'package': 'Sign=WXPay',
            'noncestr': self._generate_nonce_str(),
            'timestamp': str(int(datetime.datetime.now().timestamp())),
            'sign': self._generate_wechat_sign(payment_no, amount)
        }

    def _generate_alipay_info(self, payment_no, amount, order_no):
        """生成支付宝支付信息"""
        return {
            'order_string': self._generate_alipay_order_string(payment_no, amount, order_no)
        }

    def _generate_nonce_str(self):
        """生成随机字符串"""
        import random
        import string
        return ''.join(random.choices(string.ascii_letters + string.digits, k=32))

    def _generate_wechat_sign(self, payment_no, amount):
        """生成微信支付签名"""
        params = {
            'appid': 'your_wechat_appid',
            'mch_id': 'your_wechat_mch_id',
            'nonce_str': self._generate_nonce_str(),
            'body': '商品支付',
            'out_trade_no': payment_no,
            'total_fee': int(amount * 100),
            'spbill_create_ip': '127.0.0.1',
            'notify_url': '/mobile/payment/wechat/notify',
            'trade_type': 'APP'
        }

        sorted_params = sorted(params.items())
        sign_str = '&'.join([f'{k}={v}' for k, v in sorted_params])
        sign_str += '&key=your_wechat_api_key'

        return hashlib.md5(sign_str.encode('utf-8')).hexdigest().upper()

    def _generate_alipay_order_string(self, payment_no, amount, order_no):
        """生成支付宝订单字符串"""
        params = {
            'app_id': 'your_alipay_appid',
            'method': 'alipay.trade.app.pay',
            'charset': 'utf-8',
            'sign_type': 'RSA2',
            'timestamp': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'version': '1.0',
            'notify_url': '/mobile/payment/alipay/notify',
            'biz_content': json.dumps({
                'out_trade_no': payment_no,
                'total_amount': str(amount),
                'subject': '商品支付',
                'product_code': 'QUICK_MSECURITY_PAY'
            }, ensure_ascii=False)
        }

        return '&'.join([f'{k}={v}' for k, v in params.items()])

    def wechat_callback(self, payment_no, transaction_id, pay_time):
        """微信支付回调"""
        if not payment_no:
            return self.format_error(400, '支付流水号不能为空')

        payment = self.mobile_payment_model.get_payment(payment_no)

        if not payment:
            return self.format_error(404, '支付记录不存在')

        if payment['status'] == 1:
            return self.format_response(message='支付成功')

        update_data = {
            'status': 1,
            'transaction_id': transaction_id,
            'pay_time': pay_time or datetime.datetime.now()
        }

        self.mobile_payment_model.update_payment(payment_no, update_data)

        order_update_data = {
            'status': 1,
            'pay_status': 1,
            'pay_time': pay_time or datetime.datetime.now(),
            'pay_type': 'wechat'
        }

        self.db.update('shop_orders', order_update_data, where='id = %s', where_params=(payment['order_id'],))

        return self.format_response(message='支付成功')

    def alipay_callback(self, payment_no, transaction_id, pay_time):
        """支付宝支付回调"""
        if not payment_no:
            return self.format_error(400, '支付流水号不能为空')

        payment = self.mobile_payment_model.get_payment(payment_no)

        if not payment:
            return self.format_error(404, '支付记录不存在')

        if payment['status'] == 1:
            return self.format_response(message='支付成功')

        update_data = {
            'status': 1,
            'transaction_id': transaction_id,
            'pay_time': pay_time or datetime.datetime.now()
        }

        self.mobile_payment_model.update_payment(payment_no, update_data)

        order_update_data = {
            'status': 1,
            'pay_status': 1,
            'pay_time': pay_time or datetime.datetime.now(),
            'pay_type': 'alipay'
        }

        self.db.update('shop_orders', order_update_data, where='id = %s', where_params=(payment['order_id'],))

        return self.format_response(message='支付成功')

    def get_payment_detail(self, user_id, payment_id):
        """获取支付详情"""
        payment = self.mobile_payment_model.get_payment_by_id(payment_id)

        if not payment:
            return self.format_error(404, '支付记录不存在')

        order = self.db.select_one('shop_orders', where='id = %s AND user_id = %s', where_params=(payment['order_id'], user_id))

        if not order:
            return self.format_error(404, '订单不存在')

        payment['order_no'] = order['order_no']
        payment['total_amount'] = order['total_amount']

        return self.format_response(data={'payment': payment})

    def get_payment_list(self, user_id, page=1, page_size=10):
        """获取支付列表"""
        payments, total, has_more = self.mobile_payment_model.get_user_payments(user_id, page, page_size)

        return self.format_response(data={
            'payments': payments,
            'has_more': has_more,
            'total': total,
            'page': page,
            'page_size': page_size
        })

    def cancel_payment(self, user_id, payment_id):
        """取消支付"""
        payment = self.mobile_payment_model.get_payment_by_id(payment_id)

        if not payment:
            return self.format_error(404, '支付记录不存在')

        if payment['status'] != 0:
            return self.format_error(400, '只能取消待支付的订单')

        order = self.db.select_one('shop_orders', where='id = %s AND user_id = %s', where_params=(payment['order_id'], user_id))

        if not order:
            return self.format_error(404, '订单不存在')

        update_data = {
            'status': 2
        }

        self.mobile_payment_model.update_payment(payment['payment_no'], update_data)

        return self.format_response(message='取消支付成功')

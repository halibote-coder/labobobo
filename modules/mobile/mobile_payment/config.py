"""
手机端支付模块配置
"""

PAYMENT_CONFIG = {
    'wechat': {
        'app_id': '',
        'mch_id': '',
        'api_key': '',
        'notify_url': '/mobile/payment/wechat/notify',
        'trade_type': 'APP'
    },
    'alipay': {
        'app_id': '',
        'private_key': '',
        'public_key': '',
        'notify_url': '/mobile/payment/alipay/notify',
        'charset': 'utf-8',
        'sign_type': 'RSA2',
        'format': 'JSON'
    }
}

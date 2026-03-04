"""
认证模块配置
"""

MODULE_CONFIG = {
    'name': 'auth',
    'url_prefix': '/auth',
    'version': '1.0.0',
    'description': '认证模块，支持用户注册、登录、微信登录等功能',
    'author': 'Labobo Team',
    'enabled': True,
    'dependencies': [],
    'static_url_prefix': '/static/auth',
    'features': [
        'register',
        'login',
        'logout',
        'verify_email',
        'reset_password',
        'wechat_login',
        'refresh_token'
    ]
}

"""
用户模块配置
"""

MODULE_CONFIG = {
    'name': 'user',
    'url_prefix': '/user',
    'version': '1.0.0',
    'description': '用户模块，支持用户资料、关注、粉丝等功能',
    'author': 'Labobo Team',
    'enabled': True,
    'dependencies': ['auth'],
    'static_url_prefix': '/static/user',
    'features': [
        'get_profile',
        'update_profile',
        'upload_avatar',
        'follow_user',
        'unfollow_user',
        'get_followers',
        'get_following',
        'get_user_stats',
        'search_users'
    ]
}

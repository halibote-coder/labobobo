"""
动态模块配置
"""

MODULE_CONFIG = {
    'name': 'mood',
    'url_prefix': '/mood',
    'version': '1.0.0',
    'description': '动态/心情模块，支持发布、评论、点赞等功能',
    'author': 'Labobo Team',
    'enabled': True,
    'dependencies': ['user', 'auth'],
    'static_url_prefix': '/static/mood',
    'features': [
        'create_mood',
        'update_mood',
        'delete_mood',
        'like_mood',
        'comment_mood',
        'get_mood_list',
        'get_mood_detail',
        'upload_images'
    ]
}

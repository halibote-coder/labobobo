"""
OneNote模块配置
"""

MODULE_CONFIG = {
    'name': 'onenote',
    'url_prefix': '/onenote',
    'version': '1.0.0',
    'description': 'OneNote笔记模块，支持分类管理和笔记编辑',
    'author': 'Labobo Team',
    'enabled': True,
    'dependencies': ['user', 'auth'],
    'static_url_prefix': '/static/onenote',
    'features': [
        'create_category',
        'update_category',
        'delete_category',
        'get_categories',
        'create_note',
        'update_note',
        'delete_note',
        'get_notes',
        'get_category_notes',
        'search_notes'
    ]
}

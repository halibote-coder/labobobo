import os
import re

def update_api_paths(file_path):
    """更新文件中的API路径"""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 替换手机端API路径
    replacements = {
        r'/mobileauth/': '/mobile_auth/',
        r'/mobileuser/': '/mobile_user/',
        r'/mobiletasks/': '/mobile_tasks/',
        r'/mobilemood/': '/mobile_mood/',
        r'/mobilefriends/': '/mobile_friends/',
        r'/mobilemessages/': '/mobile_messages/',
    }
    
    for old, new in replacements.items():
        content = re.sub(old, new, content)
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"Updated: {file_path}")

if __name__ == '__main__':
    test_files = [
        'e:\\PythonProject\\labobo\\tests\\test_mobile_auth.py',
        'e:\\PythonProject\\labobo\\tests\\test_mobile_user.py',
        'e:\\PythonProject\\labobo\\tests\\test_mobile_tasks.py',
        'e:\\PythonProject\\labobo\\tests\\test_mobile_mood.py',
        'e:\\PythonProject\\labobo\\tests\\test_mobile_friends.py',
        'e:\\PythonProject\\labobo\\tests\\test_mobile_messages.py',
    ]
    
    for file_path in test_files:
        if os.path.exists(file_path):
            update_api_paths(file_path)
        else:
            print(f"File not found: {file_path}")

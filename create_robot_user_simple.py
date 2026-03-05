#!/usr/bin/env python3
"""
创建AI机器人用户 - 简化版
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("开始创建AI机器人用户...")

try:
    from config.database import BaseMySql
    from datetime import datetime
    from werkzeug.security import generate_password_hash
    
    db = BaseMySql()
    
    # 检查用户是否已存在
    print("检查用户是否已存在...")
    existing_user = db.select_one('users', where="username = %s", where_params=('AI机器人',))
    
    if existing_user:
        print(f"✓ AI机器人用户已存在 (ID: {existing_user['id']})")
    else:
        print("创建新用户...")
        
        # 创建用户数据
        user_data = {
            'username': 'AI机器人',
            'password_hash': generate_password_hash('123456'),
            'email': 'ai_robot@example.com',
            'created_at': datetime.now(),
            'updated_at': datetime.now()
        }
        
        # 插入用户
        user_id = db.insert('users', user_data)
        
        if user_id:
            print(f"✓ AI机器人用户创建成功 (ID: {user_id})")
        else:
            print("✗ 创建用户失败")
            
except Exception as e:
    print(f"错误: {e}")
    import traceback
    traceback.print_exc()
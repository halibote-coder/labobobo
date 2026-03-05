#!/usr/bin/env python3
"""
创建AI机器人用户
"""

import sys
import os
from datetime import datetime
from werkzeug.security import generate_password_hash

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from config.database import BaseMySql
    
    db = BaseMySql()
    
    print("=== 创建AI机器人用户 ===")
    
    # 检查用户是否已存在
    existing_user = db.select_one('users', where="username = %s", where_params=('AI机器人',))
    
    if existing_user:
        print(f"✓ AI机器人用户已存在 (ID: {existing_user['id']})")
        print(f"   用户名: {existing_user['username']}")
        print(f"   邮箱: {existing_user.get('email', 'N/A')}")
    else:
        print("AI机器人用户不存在，正在创建...")
        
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
            print(f"   用户名: AI机器人")
            print(f"   密码: 123456")
            print(f"   邮箱: ai_robot@example.com")
        else:
            print("✗ 创建用户失败")
            
except Exception as e:
    print(f"创建用户失败: {e}")
    import traceback
    traceback.print_exc()
#!/usr/bin/env python3
"""
详细诊断数据库查询错误
"""

import sys
import os
import traceback

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from config.database import BaseMySql
    
    db = BaseMySql()
    
    print("=== 详细诊断数据库查询错误 ===")
    
    # 测试1: 直接查询
    print("\n1. 测试直接查询users表")
    try:
        result = db.query("SELECT * FROM users LIMIT 1")
        print(f"   ✓ 直接查询成功")
        if result:
            print(f"   用户示例: {result[0].get('username', 'N/A')}")
    except Exception as e:
        print(f"   ✗ 直接查询失败: {e}")
    
    # 测试2: 使用select_one方法
    print("\n2. 测试select_one方法")
    try:
        result = db.select_one('users', where="username = %s", where_params=('AI机器人',))
        print(f"   ✓ select_one查询成功")
        if result:
            print(f"   用户: {result.get('username', 'N/A')}, ID: {result.get('id', 'N/A')}")
        else:
            print(f"   未找到用户'AI机器人'")
    except Exception as e:
        print(f"   ✗ select_one查询失败: {e}")
        traceback.print_exc()
    
    # 测试3: 检查users表结构
    print("\n3. 检查users表结构")
    try:
        result = db.query("DESCRIBE users")
        print(f"   ✓ 表结构查询成功")
        print(f"   字段:")
        for field in result:
            print(f"      - {field['Field']} ({field['Type']})")
    except Exception as e:
        print(f"   ✗ 表结构查询失败: {e}")
    
    # 测试4: 检查是否有AI机器人用户
    print("\n4. 检查是否有AI机器人用户")
    try:
        result = db.query("SELECT * FROM users WHERE username = 'AI机器人' LIMIT 1")
        if result:
            print(f"   ✓ 找到AI机器人用户")
            print(f"   用户ID: {result[0]['id']}")
            print(f"   用户名: {result[0]['username']}")
        else:
            print(f"   ⚠ 未找到AI机器人用户")
    except Exception as e:
        print(f"   ✗ 查询失败: {e}")
    
except Exception as e:
    print(f"诊断失败: {e}")
    traceback.print_exc()
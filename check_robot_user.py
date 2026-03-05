#!/usr/bin/env python3
"""
检查AI机器人用户状态
"""

import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from config.database import BaseMySql
    
    db = BaseMySql()
    
    print("=== AI机器人用户状态检查 ===")
    
    # 检查AI机器人用户是否存在
    robot_user = db.select_one('users', "username = 'AI机器人'")
    
    if robot_user:
        print(f"✓ AI机器人用户存在")
        print(f"   用户ID: {robot_user['id']}")
        print(f"   用户名: {robot_user['username']}")
        print(f"   邮箱: {robot_user.get('email', '未设置')}")
        print(f"   创建时间: {robot_user.get('created_at', '未知')}")
        
        # 检查该用户是否发布过动态
        moods = db.select('mood', f"user_id = {robot_user['id']}", limit=5, order_by='created_at DESC')
        
        if moods:
            print(f"\n✓ 该用户已发布 {len(moods)} 条动态")
            print("   最近5条动态:")
            for i, mood in enumerate(moods, 1):
                print(f"   {i}. {mood['content'][:50]}... ({mood['created_at']})")
        else:
            print("\n⚠ 该用户还没有发布过动态")
            
    else:
        print("✗ AI机器人用户不存在")
        print("\n系统将在首次使用时自动创建该用户")
        
        # 显示users表中的其他用户
        all_users = db.select('users', limit=10, order_by='id DESC')
        print(f"\n当前users表中的用户 (最多显示10个):")
        for user in all_users:
            print(f"   - {user['username']} (ID: {user['id']})")
            
except Exception as e:
    print(f"检查失败: {e}")
    import traceback
    traceback.print_exc()
#!/usr/bin/env python3
"""
测试get_robot_user方法返回的数据
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from modules.shared.ai_robot.ai_robot_services import AIRobotService
    
    service = AIRobotService()
    
    print("=== 测试get_robot_user方法 ===")
    
    robot_user = service.get_robot_user()
    
    if robot_user:
        print(f"✓ 查询成功")
        print(f"   数据类型: {type(robot_user)}")
        print(f"   数据内容: {robot_user}")
        
        if isinstance(robot_user, dict):
            print(f"   字段列表: {list(robot_user.keys())}")
            
            if 'id' in robot_user:
                print(f"   ✓ ID字段存在: {robot_user['id']}")
            else:
                print(f"   ✗ ID字段不存在")
        else:
            print(f"   ⚠ 返回类型不是dict")
    else:
        print(f"✗ 查询失败，返回None")
        
except Exception as e:
    print(f"测试失败: {e}")
    import traceback
    traceback.print_exc()
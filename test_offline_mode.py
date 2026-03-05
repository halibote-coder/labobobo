#!/usr/bin/env python3
"""
测试AI机器人离线模式
"""

import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from modules.shared.ai_robot.ai_robot_services import AIRobotService
    
    print("=== AI机器人离线模式测试 ===")
    
    # 创建服务实例
    service = AIRobotService()
    
    # 测试离线模式
    print("\n1. 测试离线模式生成内容...")
    offline_result = service.generate_life_insight_offline()
    
    if offline_result['success']:
        print("   ✓ 离线模式生成成功")
        print(f"   内容: {offline_result['content']}")
        print(f"   来源: {offline_result['source']}")
    else:
        print("   ✗ 离线模式生成失败")
    
    # 测试带离线模式的生成（模拟API失败）
    print("\n2. 测试带离线模式的生成（模拟API失败）...")
    result = service.generate_life_insight("invalid_api_key", enable_offline=True)
    
    if result['success']:
        print("   ✓ 离线模式切换成功")
        print(f"   内容: {result['content'][:100]}...")
        print(f"   来源: {result['source']}")
        if 'api_error' in result:
            print(f"   API错误: {result['api_error']}")
    else:
        print("   ✗ 生成失败")
        print(f"   错误: {result['error']}")
    
    # 测试发布动态
    print("\n3. 测试发布动态...")
    
    # 先检查AI机器人用户
    robot_user = service.get_robot_user()
    
    if robot_user:
        print(f"   ✓ AI机器人用户存在 (ID: {robot_user['id']})")
        
        # 测试发布
        test_content = "测试离线模式发布功能 - " + result['content'][:50]
        post_result = service.post_mood_as_robot(test_content)
        
        if post_result['success']:
            print("   ✓ 动态发布成功")
            print(f"   动态ID: {post_result['mood_id']}")
        else:
            print(f"   ✗ 动态发布失败: {post_result['error']}")
    else:
        print("   ✗ AI机器人用户不存在")
        
    print("\n🎉 离线模式测试完成！")
    
except Exception as e:
    print(f"测试失败: {e}")
    import traceback
    traceback.print_exc()
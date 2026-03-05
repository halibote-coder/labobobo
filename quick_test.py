#!/usr/bin/env python3
"""
快速测试DeepSeek API连接
"""

import requests

def quick_test(api_key):
    """快速测试API连接"""
    
    print("=== 快速API测试 ===")
    
    # 测试网络连接
    try:
        print("1. 测试网络连接...")
        test_response = requests.get('https://api.deepseek.com', timeout=5)
        print(f"   ✓ 网络连接正常")
    except:
        print("   ✗ 网络连接失败")
        return False
    
    # 测试API调用
    try:
        print("2. 测试API调用...")
        
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {api_key}'
        }
        
        data = {
            'model': 'deepseek-chat',
            'messages': [{'role': 'user', 'content': '测试'}],
            'max_tokens': 10
        }
        
        response = requests.post('https://api.deepseek.com/v1/chat/completions', 
                                headers=headers, json=data, timeout=10)
        
        print(f"   HTTP状态码: {response.status_code}")
        
        if response.status_code == 200:
            print("   ✓ API调用成功")
            return True
        elif response.status_code == 401:
            print("   ✗ API密钥无效")
        elif response.status_code == 429:
            print("   ✗ API调用频率限制")
        else:
            print(f"   ✗ API调用失败: {response.text[:100]}")
            
    except Exception as e:
        print(f"   ✗ 请求异常: {e}")
    
    return False

if __name__ == '__main__':
    # 请在这里输入您的API密钥
    api_key = "您的API密钥"  # 请替换为您的实际API密钥
    
    if quick_test(api_key):
        print("\n🎉 API测试通过！")
    else:
        print("\n❌ API测试失败")
        print("\n建议:")
        print("1. 检查API密钥是否正确")
        print("2. 检查网络连接")
        print("3. 运行完整诊断脚本: python debug_api.py")
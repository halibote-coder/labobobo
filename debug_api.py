#!/usr/bin/env python3
"""
诊断DeepSeek API调用问题
"""

import sys
import os
import requests
import json

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_deepseek_api(api_key):
    """测试DeepSeek API连接"""
    
    print("=== DeepSeek API诊断测试 ===")
    print(f"API密钥: {api_key[:10]}...{api_key[-10:] if len(api_key) > 20 else api_key}")
    
    # DeepSeek API配置
    api_url = 'https://api.deepseek.com/v1/chat/completions'
    
    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {api_key}'
    }
    
    data = {
        'model': 'deepseek-chat',
        'messages': [
            {
                'role': 'system',
                'content': '你是一个测试助手'
            },
            {
                'role': 'user',
                'content': '请回复"测试成功"'
            }
        ],
        'temperature': 0.7,
        'max_tokens': 50,
        'stream': False
    }
    
    try:
        print("\n1. 测试网络连接...")
        # 先测试网络连接
        test_response = requests.get('https://api.deepseek.com', timeout=10)
        print(f"   ✓ 网络连接正常 (状态码: {test_response.status_code})")
        
    except requests.exceptions.ConnectionError:
        print("   ✗ 网络连接失败 - 请检查网络连接")
        return False
    except requests.exceptions.Timeout:
        print("   ✗ 网络连接超时 - 请检查网络设置")
        return False
    except Exception as e:
        print(f"   ✗ 网络测试异常: {e}")
        return False
    
    try:
        print("\n2. 测试API调用...")
        response = requests.post(api_url, headers=headers, json=data, timeout=30)
        
        print(f"   HTTP状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            content = result['choices'][0]['message']['content']
            print(f"   ✓ API调用成功")
            print(f"   响应内容: {content}")
            return True
            
        elif response.status_code == 401:
            print("   ✗ API密钥无效或过期")
            print(f"   错误信息: {response.text}")
            
        elif response.status_code == 429:
            print("   ✗ API调用频率限制")
            print(f"   错误信息: {response.text}")
            
        elif response.status_code == 400:
            print("   ✗ 请求参数错误")
            print(f"   错误信息: {response.text}")
            
        else:
            print(f"   ✗ API调用失败 (状态码: {response.status_code})")
            print(f"   错误信息: {response.text}")
            
    except requests.exceptions.RequestException as e:
        print(f"   ✗ 请求异常: {e}")
        
    except Exception as e:
        print(f"   ✗ 处理响应异常: {e}")
    
    return False

def test_with_proxy():
    """测试是否需要代理"""
    print("\n3. 测试代理设置...")
    
    # 尝试常见的代理设置
    proxies = {
        'http': None,
        'https': None
    }
    
    # 测试不使用代理
    try:
        response = requests.get('https://httpbin.org/ip', timeout=10, proxies=proxies)
        print("   ✓ 不使用代理连接正常")
    except:
        print("   ✗ 不使用代理连接失败")
    
    return False

def check_api_key_format(api_key):
    """检查API密钥格式"""
    print("\n4. 检查API密钥格式...")
    
    if not api_key or len(api_key) < 10:
        print("   ✗ API密钥格式错误: 密钥太短")
        return False
    
    if api_key.startswith('sk-') or 'deepseek' in api_key.lower():
        print("   ✓ API密钥格式看起来正常")
    else:
        print("   ⚠ API密钥格式可能不正确 (通常以'sk-'开头)")
    
    return True

if __name__ == '__main__':
    # 请在这里输入您的API密钥
    api_key = input("请输入您的DeepSeek API密钥: ").strip()
    
    if not api_key:
        print("错误: 请输入有效的API密钥")
        sys.exit(1)
    
    # 执行诊断测试
    check_api_key_format(api_key)
    
    if test_deepseek_api(api_key):
        print("\n🎉 API诊断测试通过！AI机器人应该可以正常工作。")
    else:
        print("\n❌ API诊断测试失败，请检查以上错误信息。")
        print("\n常见问题解决方案:")
        print("1. 检查API密钥是否正确")
        print("2. 检查网络连接")
        print("3. 检查是否需要在代理环境下运行")
        print("4. 联系DeepSeek技术支持")
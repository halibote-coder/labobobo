import requests
import json
import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from tests.config import BASE_URL, TEST_USER

class TestUtils:
    """测试工具类"""
    
    @staticmethod
    def get_headers():
        """获取请求头"""
        # 这里假设测试用户已经登录，实际测试时可能需要先登录获取token
        # 暂时使用固定的认证信息
        return {
            "Content-Type": "application/json",
            "Authorization": f"Bearer test-token"
        }
    
    @staticmethod
    def get(url, params=None):
        """发送GET请求"""
        headers = TestUtils.get_headers()
        response = requests.get(f"{BASE_URL}{url}", headers=headers, params=params)
        return response
    
    @staticmethod
    def post(url, data=None, files=None):
        """发送POST请求"""
        headers = TestUtils.get_headers()
        if files:
            # 如果有文件上传，不需要Content-Type
            headers.pop("Content-Type", None)
            response = requests.post(f"{BASE_URL}{url}", headers=headers, files=files, data=data)
        else:
            response = requests.post(f"{BASE_URL}{url}", headers=headers, json=data)
        return response
    
    @staticmethod
    def put(url, data=None):
        """发送PUT请求"""
        headers = TestUtils.get_headers()
        response = requests.put(f"{BASE_URL}{url}", headers=headers, json=data)
        return response
    
    @staticmethod
    def delete(url):
        """发送DELETE请求"""
        headers = TestUtils.get_headers()
        response = requests.delete(f"{BASE_URL}{url}", headers=headers)
        return response
    
    @staticmethod
    def assert_response_success(response):
        """断言响应成功"""
        assert response.status_code == 200
        data = response.json()
        assert data.get("code") == 0 or "message" in data
        return data
    
    @staticmethod
    def assert_response_error(response, status_code=400):
        """断言响应失败"""
        assert response.status_code == status_code
        data = response.json()
        assert data.get("code") != 0 or "message" in data
        return data

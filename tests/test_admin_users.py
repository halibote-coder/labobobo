import unittest
import requests
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests.config_final import BASE_URL, ADMIN_USER


class TestAdminUsers(unittest.TestCase):
    """Admin端用户管理模块测试"""

    def setUp(self):
        """测试前准备"""
        self.base_url = BASE_URL
        
        # 先登录获取token
        login_data = {
            "username": ADMIN_USER['username'],
            "password": ADMIN_USER['password']
        }
        response = requests.post(
            f"{self.base_url}/admin/auth/login",
            json=login_data
        )
        if response.status_code == 200:
            data = response.json()
            if data.get('code') == 0 and 'data' in data and 'token' in data['data']:
                ADMIN_USER['token'] = data['data']['token']
        
        self.headers = {
            "Authorization": f"Bearer {ADMIN_USER.get('token', '')}",
            "Content-Type": "application/json"
        }

    def test_get_all_users(self):
        """测试获取所有用户列表"""
        response = requests.get(
            f"{self.base_url}/admin/users/list",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)

    def test_get_user_by_id(self):
        """测试根据ID获取用户详情"""
        response = requests.get(
            f"{self.base_url}/admin/users/1",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)

    def test_update_user(self):
        """测试更新用户"""
        update_data = {
            "username": "管理员更新的用户",
            "bio": "管理员更新的简介",
            "status": "active"
        }
        response = requests.put(
            f"{self.base_url}/admin/users/1",
            headers=self.headers,
            json=update_data
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)

    def test_delete_user(self):
        """测试删除用户"""
        response = requests.delete(
            f"{self.base_url}/admin/users/1",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)

    def test_search_users(self):
        """测试搜索用户"""
        response = requests.get(
            f"{self.base_url}/admin/users/list?search=test",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)


if __name__ == '__main__':
    unittest.main()

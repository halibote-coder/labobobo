import unittest
import requests
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests.config_final import BASE_URL, ADMIN_USER


class TestAdminAuth(unittest.TestCase):
    """Admin端认证模块测试"""

    def setUp(self):
        """测试前准备"""
        self.base_url = BASE_URL
        self.headers = {
            "Authorization": f"Bearer {ADMIN_USER.get('token', '')}",
            "Content-Type": "application/json"
        }

    def test_admin_login(self):
        """测试管理员登录"""
        login_data = {
            "username": ADMIN_USER['username'],
            "password": ADMIN_USER['password']
        }
        response = requests.post(
            f"{self.base_url}/admin/auth/login",
            json=login_data
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)
        self.assertIn('token', data['data'])
        self.assertIn('user', data['data'])

    def test_admin_dashboard(self):
        """测试管理员仪表板"""
        response = requests.get(
            f"{self.base_url}/admin",
            headers=self.headers
        )
        self.assertIn(response.status_code, [200, 302, 401])


if __name__ == '__main__':
    unittest.main()

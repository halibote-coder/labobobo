import unittest
import requests
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests.config_final import BASE_URL, TEST_USER


class TestMobileAuth(unittest.TestCase):
    """Mobile端认证模块测试"""

    def setUp(self):
        """测试前准备"""
        self.base_url = BASE_URL
        self.headers = {
            "Authorization": f"Bearer {TEST_USER.get('token', '')}",
            "Content-Type": "application/json"
        }

    def test_login_success(self):
        """测试成功登录"""
        login_data = {
            "username": TEST_USER['username'],
            "password": TEST_USER['password']
        }
        response = requests.post(
            f"{self.base_url}/mobile/auth/login",
            json=login_data
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)
        self.assertIn('token', data['data'])
        self.assertIn('user', data['data'])

    def test_login_invalid_credentials(self):
        """测试无效凭据登录"""
        login_data = {
            "username": "invalid",
            "password": "invalid"
        }
        response = requests.post(
            f"{self.base_url}/mobile/auth/login",
            json=login_data
        )
        self.assertEqual(response.status_code, 401)

    def test_register_success(self):
        """测试成功注册"""
        import random
        import string
        random_suffix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=8))
        register_data = {
            "username": f"testuser_{random_suffix}",
            "email": f"testuser_{random_suffix}@example.com",
            "password": "Test123456"
        }
        response = requests.post(
            f"{self.base_url}/mobile/auth/register",
            json=register_data
        )
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertIn('User created successfully', data['message'])

    def test_forgot_password(self):
        """测试忘记密码"""
        reset_data = {
            "email": TEST_USER['email']
        }
        response = requests.post(
            f"{self.base_url}/mobile/auth/forgot_password",
            json=reset_data
        )
        self.assertEqual(response.status_code, 200)

    def test_reset_password(self):
        """测试重置密码"""
        reset_data = {
            "token": "test_token",
            "password": "NewPassword123"
        }
        response = requests.post(
            f"{self.base_url}/mobile/auth/reset_password",
            json=reset_data
        )
        self.assertEqual(response.status_code, 200)


if __name__ == '__main__':
    unittest.main()

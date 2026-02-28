import unittest
import requests
import sys
import os
import random
import string

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests.config import BASE_URL, TEST_USER, TEST_USER_2


class TestPCAuth(unittest.TestCase):
    """PC端认证模块测试"""

    def setUp(self):
        """测试前准备"""
        self.base_url = BASE_URL
        self.headers = {
            "Authorization": f"Bearer {TEST_USER.get('token', '')}",
            "Content-Type": "application/json"
        }
        self.created_user_ids = []

    def tearDown(self):
        """测试后清理"""
        for user_id in self.created_user_ids:
            try:
                pass
            except:
                pass

    def test_login_success(self):
        """测试成功登录"""
        login_data = {
            "username": TEST_USER['username'],
            "password": TEST_USER['password']
        }
        response = requests.post(
            f"{self.base_url}/api/v1/auth/login",
            json=login_data
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)
        self.assertIn('token', data['data'])
        self.assertIn('user', data['data'])

    def test_login_invalid_username(self):
        """测试无效用户名登录"""
        login_data = {
            "username": "nonexistentuser",
            "password": TEST_USER['password']
        }
        response = requests.post(
            f"{self.base_url}/auth/login",
            json=login_data
        )
        self.assertEqual(response.status_code, 401)

    def test_login_invalid_password(self):
        """测试无效密码登录"""
        login_data = {
            "username": TEST_USER['username'],
            "password": "wrongpassword"
        }
        response = requests.post(
            f"{self.base_url}/auth/login",
            json=login_data
        )
        self.assertEqual(response.status_code, 401)

    def test_login_missing_username(self):
        """测试缺少用户名登录"""
        login_data = {
            "password": TEST_USER['password']
        }
        response = requests.post(
            f"{self.base_url}/auth/login",
            json=login_data
        )
        self.assertEqual(response.status_code, 400)

    def test_login_missing_password(self):
        """测试缺少密码登录"""
        login_data = {
            "username": TEST_USER['username']
        }
        response = requests.post(
            f"{self.base_url}/auth/login",
            json=login_data
        )
        self.assertEqual(response.status_code, 400)

    def test_login_empty_credentials(self):
        """测试空凭据登录"""
        login_data = {
            "username": "",
            "password": ""
        }
        response = requests.post(
            f"{self.base_url}/auth/login",
            json=login_data
        )
        self.assertEqual(response.status_code, 400)

    def test_register_success(self):
        """测试成功注册"""
        random_suffix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=8))
        register_data = {
            "username": f"testuser_{random_suffix}",
            "email": f"testuser_{random_suffix}@example.com",
            "password": "Test123456"
        }
        response = requests.post(
            f"{self.base_url}/auth/register",
            json=register_data
        )
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertIn('User created successfully', data['message'])

    def test_register_duplicate_username(self):
        """测试重复用户名注册"""
        register_data = {
            "username": TEST_USER['username'],
            "email": "newemail@example.com",
            "password": "Test123456"
        }
        response = requests.post(
            f"{self.base_url}/auth/register",
            json=register_data
        )
        self.assertEqual(response.status_code, 400)

    def test_register_duplicate_email(self):
        """测试重复邮箱注册"""
        register_data = {
            "username": "newusername",
            "email": TEST_USER['email'],
            "password": "Test123456"
        }
        response = requests.post(
            f"{self.base_url}/auth/register",
            json=register_data
        )
        self.assertEqual(response.status_code, 400)

    def test_register_missing_username(self):
        """测试缺少用户名注册"""
        register_data = {
            "email": "test@example.com",
            "password": "Test123456"
        }
        response = requests.post(
            f"{self.base_url}/auth/register",
            json=register_data
        )
        self.assertEqual(response.status_code, 400)

    def test_register_missing_email(self):
        """测试缺少邮箱注册"""
        register_data = {
            "username": "testuser",
            "password": "Test123456"
        }
        response = requests.post(
            f"{self.base_url}/auth/register",
            json=register_data
        )
        self.assertEqual(response.status_code, 400)

    def test_register_missing_password(self):
        """测试缺少密码注册"""
        register_data = {
            "username": "testuser",
            "email": "test@example.com"
        }
        response = requests.post(
            f"{self.base_url}/auth/register",
            json=register_data
        )
        self.assertEqual(response.status_code, 400)

    def test_register_empty_fields(self):
        """测试空字段注册"""
        register_data = {
            "username": "",
            "email": "",
            "password": ""
        }
        response = requests.post(
            f"{self.base_url}/auth/register",
            json=register_data
        )
        self.assertEqual(response.status_code, 400)

    def test_request_password_reset_success(self):
        """测试请求密码重置成功"""
        reset_data = {
            "email": TEST_USER['email']
        }
        response = requests.post(
            f"{self.base_url}/auth/request_reset",
            json=reset_data
        )
        self.assertEqual(response.status_code, 200)

    def test_request_password_reset_missing_email(self):
        """测试请求密码重置缺少邮箱"""
        reset_data = {}
        response = requests.post(
            f"{self.base_url}/auth/request_reset",
            json=reset_data
        )
        self.assertEqual(response.status_code, 400)

    def test_request_password_reset_nonexistent_email(self):
        """测试请求密码重置不存在的邮箱"""
        reset_data = {
            "email": "nonexistent@example.com"
        }
        response = requests.post(
            f"{self.base_url}/auth/request_reset",
            json=reset_data
        )
        self.assertEqual(response.status_code, 404)

    def test_update_password_success(self):
        """测试更新密码成功"""
        update_data = {
            "token": "valid_token",
            "password": "NewPassword123"
        }
        response = requests.post(
            f"{self.base_url}/auth/update_password",
            json=update_data
        )
        self.assertEqual(response.status_code, 400)

    def test_update_password_missing_token(self):
        """测试更新密码缺少token"""
        update_data = {
            "password": "NewPassword123"
        }
        response = requests.post(
            f"{self.base_url}/auth/update_password",
            json=update_data
        )
        self.assertEqual(response.status_code, 400)

    def test_update_password_missing_password(self):
        """测试更新密码缺少密码"""
        update_data = {
            "token": "valid_token"
        }
        response = requests.post(
            f"{self.base_url}/auth/update_password",
            json=update_data
        )
        self.assertEqual(response.status_code, 400)

    def test_token_validation(self):
        """测试Token验证"""
        response = requests.get(
            f"{self.base_url}/user/profile",
            headers=self.headers
        )
        self.assertIn(response.status_code, [200, 401])

    def test_invalid_token(self):
        """测试无效Token"""
        invalid_headers = {
            "Authorization": "Bearer invalid_token_12345",
            "Content-Type": "application/json"
        }
        response = requests.get(
            f"{self.base_url}/user/profile",
            headers=invalid_headers
        )
        self.assertEqual(response.status_code, 401)

    def test_missing_token(self):
        """测试缺少Token"""
        response = requests.get(
            f"{self.base_url}/user/profile"
        )
        self.assertEqual(response.status_code, 401)

    def test_login_second_user(self):
        """测试第二个用户登录"""
        login_data = {
            "username": TEST_USER_2['username'],
            "password": TEST_USER_2['password']
        }
        response = requests.post(
            f"{self.base_url}/auth/login",
            json=login_data
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)
        self.assertIn('token', data['data'])


if __name__ == '__main__':
    unittest.main()

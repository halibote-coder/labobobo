import unittest
import requests
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests.config import BASE_URL, TEST_USER


class TestPCAchievements(unittest.TestCase):
    """PC端成就模块测试"""

    def setUp(self):
        """测试前准备"""
        self.base_url = BASE_URL
        self.headers = {
            "Authorization": f"Bearer {TEST_USER.get('token', '')}",
            "Content-Type": "application/json"
        }

    def test_get_achievements(self):
        """测试获取成就列表"""
        response = requests.get(
            f"{self.base_url}/achievements",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)

    def test_get_user_achievements(self):
        """测试获取用户成就"""
        response = requests.get(
            f"{self.base_url}/achievements/user",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)


if __name__ == '__main__':
    unittest.main()

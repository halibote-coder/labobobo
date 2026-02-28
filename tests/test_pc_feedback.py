import unittest
import requests
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests.config import BASE_URL, TEST_USER


class TestPCFeedback(unittest.TestCase):
    """PC端反馈模块测试"""

    def setUp(self):
        """测试前准备"""
        self.base_url = BASE_URL
        self.headers = {
            "Authorization": f"Bearer {TEST_USER.get('token', '')}",
            "Content-Type": "application/json"
        }

    def test_submit_feedback(self):
        """测试提交反馈"""
        feedback_data = {
            "content": "测试反馈内容",
            "type": "bug"
        }
        response = requests.post(
            f"{self.base_url}/feedback",
            headers=self.headers,
            json=feedback_data
        )
        self.assertEqual(response.status_code, 201)

    def test_submit_feedback_missing_content(self):
        """测试提交缺少内容的反馈"""
        feedback_data = {
            "type": "bug"
        }
        response = requests.post(
            f"{self.base_url}/feedback",
            headers=self.headers,
            json=feedback_data
        )
        self.assertEqual(response.status_code, 400)


if __name__ == '__main__':
    unittest.main()

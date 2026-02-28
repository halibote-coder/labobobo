import unittest
import requests
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests.config_final import BASE_URL, TEST_USER


class TestWebMessages(unittest.TestCase):
    """Web端消息模块测试"""

    def setUp(self):
        """测试前准备"""
        self.base_url = BASE_URL
        
        # 先登录获取token
        login_data = {
            "username": TEST_USER['username'],
            "password": TEST_USER['password']
        }
        response = requests.post(
            f"{self.base_url}/auth/login",
            json=login_data
        )
        if response.status_code == 200:
            data = response.json()
            if data.get('code') == 0 and 'data' in data and 'token' in data['data']:
                TEST_USER['token'] = data['data']['token']
        
        self.headers = {
            "Authorization": f"Bearer {TEST_USER.get('token', '')}",
            "Content-Type": "application/json"
        }

    def test_get_inbox(self):
        """测试获取收件箱"""
        response = requests.get(
            f"{self.base_url}/messages/inbox",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)

    def test_get_sent(self):
        """测试获取发件箱"""
        response = requests.get(
            f"{self.base_url}/messages/sent",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)

    def test_send_message(self):
        """测试发送消息"""
        message_data = {
            "receiver_id": 2,
            "subject": "测试消息",
            "content": "这是一条测试消息"
        }
        response = requests.post(
            f"{self.base_url}/messages/send",
            headers=self.headers,
            json=message_data
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)

    def test_mark_as_read(self):
        """测试标记消息为已读"""
        response = requests.put(
            f"{self.base_url}/messages/read/1",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)

    def test_delete_message(self):
        """测试删除消息"""
        response = requests.delete(
            f"{self.base_url}/messages/delete/1",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)

    def test_get_unread_count(self):
        """测试获取未读消息数量"""
        response = requests.get(
            f"{self.base_url}/messages/unread",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)


if __name__ == '__main__':
    unittest.main()

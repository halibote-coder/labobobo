import unittest
import requests
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests.config_final import BASE_URL, TEST_USER, TEST_USER_2


class TestMobileMessages(unittest.TestCase):
    """Mobile端消息模块测试"""

    def setUp(self):
        """测试前准备"""
        self.base_url = BASE_URL
        
        # 先登录获取token
        login_data = {
            "username": TEST_USER['username'],
            "password": TEST_USER['password']
        }
        response = requests.post(
            f"{self.base_url}/mobile/auth/login",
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
        self.created_message_ids = []

    def tearDown(self):
        """测试后清理"""
        for message_id in self.created_message_ids:
            try:
                requests.delete(
                    f"{self.base_url}/mobile/messages/deletemessage/{message_id}",
                    headers=self.headers
                )
            except:
                pass

    def test_get_inbox(self):
        """测试获取收件箱"""
        response = requests.get(
            f"{self.base_url}/mobile/messages/listmessage",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)

    def test_get_sent(self):
        """测试获取发件箱"""
        response = requests.get(
            f"{self.base_url}/mobile/messages/listmessage/sent",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)

    def test_send_message(self):
        """测试发送消息"""
        message_data = {
            "receiver_id": TEST_USER_2.get('id', 1),
            "content": "测试消息",
            "subject": "测试主题"
        }
        response = requests.post(
            f"{self.base_url}/mobile/messages/insertmessage",
            headers=self.headers,
            json=message_data
        )
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertIn('id', data)
        self.created_message_ids.append(data['id'])

    def test_mark_as_read(self):
        """测试标记消息为已读"""
        response = requests.put(
            f"{self.base_url}/mobile/messages/updatemessage/1",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)

    def test_delete_message(self):
        """测试删除消息"""
        response = requests.delete(
            f"{self.base_url}/mobile/messages/deletemessage/1",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)

    def test_get_unread_count(self):
        """测试获取未读消息数量"""
        response = requests.get(
            f"{self.base_url}/mobile/messages/listmessage/unread",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)


if __name__ == '__main__':
    unittest.main()
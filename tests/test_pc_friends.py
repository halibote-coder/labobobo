import unittest
import requests
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests.config import BASE_URL, TEST_USER, TEST_USER_2


class TestPCFriends(unittest.TestCase):
    """PC端好友模块测试"""

    def setUp(self):
        """测试前准备"""
        self.base_url = BASE_URL
        self.headers = {
            "Authorization": f"Bearer {TEST_USER.get('token', '')}",
            "Content-Type": "application/json"
        }
        self.created_request_ids = []

    def tearDown(self):
        """测试后清理"""
        for request_id in self.created_request_ids:
            try:
                pass
            except:
                pass

    def test_get_friends(self):
        """测试获取好友列表"""
        response = requests.get(
            f"{self.base_url}/friends",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)

    def test_send_friend_request(self):
        """测试发送好友请求"""
        request_data = {
            "friend_id": TEST_USER_2.get('id', 1),
            "message": "测试添加好友"
        }
        response = requests.post(
            f"{self.base_url}/friends/request",
            headers=self.headers,
            json=request_data
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn('id', data)
        self.created_request_ids.append(data['id'])

    def test_get_friend_requests(self):
        """测试获取好友请求列表"""
        response = requests.get(
            f"{self.base_url}/friends/requests",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)

    def test_accept_friend_request(self):
        """测试接受好友请求"""
        request_data = {
            "friend_id": TEST_USER_2.get('id', 1),
            "message": "测试添加好友"
        }
        create_response = requests.post(
            f"{self.base_url}/friends/request",
            headers=self.headers,
            json=request_data
        )
        if create_response.status_code == 200:
            request_id = create_response.json()['id']
            self.created_request_ids.append(request_id)

            accept_response = requests.put(
                f"{self.base_url}/friends/request/{request_id}",
                headers=self.headers,
                json={"action": "accept"}
            )
            self.assertEqual(accept_response.status_code, 200)

    def test_reject_friend_request(self):
        """测试拒绝好友请求"""
        request_data = {
            "friend_id": TEST_USER_2.get('id', 1),
            "message": "测试添加好友"
        }
        create_response = requests.post(
            f"{self.base_url}/friends/request",
            headers=self.headers,
            json=request_data
        )
        if create_response.status_code == 200:
            request_id = create_response.json()['id']
            self.created_request_ids.append(request_id)

            reject_response = requests.put(
                f"{self.base_url}/friends/request/{request_id}",
                headers=self.headers,
                json={"action": "reject"}
            )
            self.assertEqual(reject_response.status_code, 200)

    def test_delete_friend(self):
        """测试删除好友"""
        response = requests.delete(
            f"{self.base_url}/friends/{TEST_USER_2.get('id', 1)}",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)


if __name__ == '__main__':
    unittest.main()

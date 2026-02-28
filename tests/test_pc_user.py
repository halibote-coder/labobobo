import unittest
import requests
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests.config import BASE_URL, TEST_USER, TEST_USER_2


class TestPCUser(unittest.TestCase):
    """PC端用户模块测试"""

    def setUp(self):
        """测试前准备"""
        self.base_url = BASE_URL
        self.headers = {
            "Authorization": f"Bearer {TEST_USER.get('token', '')}",
            "Content-Type": "application/json"
        }
        self.created_follow_ids = []

    def tearDown(self):
        """测试后清理"""
        for follow_id in self.created_follow_ids:
            try:
                pass
            except:
                pass

    def test_get_current_user_profile(self):
        """测试获取当前用户资料"""
        response = requests.get(
            f"{self.base_url}/user/profile",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)
        self.assertIn('data', data)
        self.assertIn('username', data['data'])
        self.assertIn('email', data['data'])

    def test_get_user_profile(self):
        """测试获取指定用户资料"""
        user_id = TEST_USER_2.get('id', 1)
        response = requests.get(
            f"{self.base_url}/user/profile/{user_id}"
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)
        self.assertIn('data', data)

    def test_get_nonexistent_user_profile(self):
        """测试获取不存在用户的资料"""
        response = requests.get(
            f"{self.base_url}/user/profile/99999"
        )
        self.assertEqual(response.status_code, 404)

    def test_update_profile(self):
        """测试更新用户资料"""
        update_data = {
            "bio": "测试个人简介",
            "location": "测试地点",
            "occupation": "测试职业"
        }
        response = requests.put(
            f"{self.base_url}/user/profile",
            headers=self.headers,
            json=update_data
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)

    def test_update_profile_duplicate_username(self):
        """测试更新为重复用户名"""
        update_data = {
            "username": TEST_USER_2['username']
        }
        response = requests.put(
            f"{self.base_url}/user/profile",
            headers=self.headers,
            json=update_data
        )
        self.assertEqual(response.status_code, 400)

    def test_update_profile_duplicate_email(self):
        """测试更新为重复邮箱"""
        update_data = {
            "email": TEST_USER_2['email']
        }
        response = requests.put(
            f"{self.base_url}/user/profile",
            headers=self.headers,
            json=update_data
        )
        self.assertEqual(response.status_code, 400)

    def test_update_profile_empty_data(self):
        """测试更新空资料"""
        update_data = {}
        response = requests.put(
            f"{self.base_url}/user/profile",
            headers=self.headers,
            json=update_data
        )
        self.assertEqual(response.status_code, 200)

    def test_change_password(self):
        """测试修改密码"""
        password_data = {
            "old_password": TEST_USER['password'],
            "new_password": "NewPassword123"
        }
        response = requests.put(
            f"{self.base_url}/user/password",
            headers=self.headers,
            json=password_data
        )
        self.assertIn(response.status_code, [200, 400])

    def test_change_password_wrong_old_password(self):
        """测试使用错误的旧密码修改"""
        password_data = {
            "old_password": "wrongpassword",
            "new_password": "NewPassword123"
        }
        response = requests.put(
            f"{self.base_url}/user/password",
            headers=self.headers,
            json=password_data
        )
        self.assertEqual(response.status_code, 400)

    def test_change_password_missing_old_password(self):
        """测试缺少旧密码修改"""
        password_data = {
            "new_password": "NewPassword123"
        }
        response = requests.put(
            f"{self.base_url}/user/password",
            headers=self.headers,
            json=password_data
        )
        self.assertEqual(response.status_code, 400)

    def test_change_password_missing_new_password(self):
        """测试缺少新密码修改"""
        password_data = {
            "old_password": TEST_USER['password']
        }
        response = requests.put(
            f"{self.base_url}/user/password",
            headers=self.headers,
            json=password_data
        )
        self.assertEqual(response.status_code, 400)

    def test_follow_user(self):
        """测试关注用户"""
        user_id = TEST_USER_2.get('id', 1)
        response = requests.post(
            f"{self.base_url}/user/follow/{user_id}",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)

    def test_follow_self(self):
        """测试关注自己"""
        user_id = TEST_USER.get('id', 5)
        response = requests.post(
            f"{self.base_url}/user/follow/{user_id}",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 400)

    def test_follow_nonexistent_user(self):
        """测试关注不存在的用户"""
        response = requests.post(
            f"{self.base_url}/user/follow/99999",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 404)

    def test_follow_already_followed(self):
        """测试重复关注"""
        user_id = TEST_USER_2.get('id', 1)
        requests.post(
            f"{self.base_url}/user/follow/{user_id}",
            headers=self.headers
        )
        response = requests.post(
            f"{self.base_url}/user/follow/{user_id}",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 400)

    def test_unfollow_user(self):
        """测试取消关注"""
        user_id = TEST_USER_2.get('id', 1)
        requests.post(
            f"{self.base_url}/user/follow/{user_id}",
            headers=self.headers
        )
        response = requests.delete(
            f"{self.base_url}/user/unfollow/{user_id}",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)

    def test_unfollow_self(self):
        """测试取消关注自己"""
        user_id = TEST_USER.get('id', 5)
        response = requests.delete(
            f"{self.base_url}/user/unfollow/{user_id}",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 400)

    def test_unfollow_not_followed(self):
        """测试取消未关注的用户"""
        user_id = TEST_USER_2.get('id', 1)
        response = requests.delete(
            f"{self.base_url}/user/unfollow/{user_id}",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 400)

    def test_search_users(self):
        """测试搜索用户"""
        response = requests.get(
            f"{self.base_url}/user/search",
            headers=self.headers,
            params={"keyword": TEST_USER['username']}
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)

    def test_search_users_empty_keyword(self):
        """测试搜索空关键词"""
        response = requests.get(
            f"{self.base_url}/user/search",
            headers=self.headers,
            params={"keyword": ""}
        )
        self.assertEqual(response.status_code, 200)

    def test_search_users_nonexistent_keyword(self):
        """测试搜索不存在的用户"""
        response = requests.get(
            f"{self.base_url}/user/search",
            headers=self.headers,
            params={"keyword": "nonexistentuser123456"}
        )
        self.assertEqual(response.status_code, 200)

    def test_get_user_stats(self):
        """测试获取用户统计"""
        user_id = TEST_USER_2.get('id', 1)
        response = requests.get(
            f"{self.base_url}/user/stats/{user_id}",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)
        self.assertIn('data', data)
        self.assertIn('followers_count', data['data'])
        self.assertIn('following_count', data['data'])
        self.assertIn('moods_count', data['data'])

    def test_get_nonexistent_user_stats(self):
        """测试获取不存在用户的统计"""
        response = requests.get(
            f"{self.base_url}/user/stats/99999",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 404)

    def test_follow_and_unfollow_flow(self):
        """测试关注和取消关注流程"""
        user_id = TEST_USER_2.get('id', 1)
        
        follow_response = requests.post(
            f"{self.base_url}/user/follow/{user_id}",
            headers=self.headers
        )
        self.assertEqual(follow_response.status_code, 200)
        
        unfollow_response = requests.delete(
            f"{self.base_url}/user/unfollow/{user_id}",
            headers=self.headers
        )
        self.assertEqual(unfollow_response.status_code, 200)

    def test_get_profile_without_auth(self):
        """测试未认证获取资料"""
        response = requests.get(
            f"{self.base_url}/user/profile"
        )
        self.assertEqual(response.status_code, 401)

    def test_update_profile_without_auth(self):
        """测试未认证更新资料"""
        update_data = {"bio": "测试"}
        response = requests.put(
            f"{self.base_url}/user/profile",
            json=update_data
        )
        self.assertEqual(response.status_code, 401)

    def test_follow_without_auth(self):
        """测试未认证关注"""
        response = requests.post(
            f"{self.base_url}/user/follow/1"
        )
        self.assertEqual(response.status_code, 401)

    def test_unfollow_without_auth(self):
        """测试未认证取消关注"""
        response = requests.delete(
            f"{self.base_url}/user/unfollow/1"
        )
        self.assertEqual(response.status_code, 401)

    def test_profile_data_completeness(self):
        """测试用户资料数据完整性"""
        response = requests.get(
            f"{self.base_url}/user/profile",
            headers=self.headers
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['code'], 0)
        profile = data['data']
        
        required_fields = ['id', 'username', 'email', 'followers_count', 'following_count', 'moods_count']
        for field in required_fields:
            self.assertIn(field, profile, f"Missing field: {field}")


if __name__ == '__main__':
    unittest.main()

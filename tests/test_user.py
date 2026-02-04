import unittest
from tests.utils import TestUtils

class TestUser(unittest.TestCase):
    """用户模块测试"""
    
    def test_get_current_user_profile(self):
        """测试获取当前用户信息"""
        response = TestUtils.get("/user/profile")
        data = TestUtils.assert_response_success(response)
        self.assertIn("id", data["data"])
        self.assertIn("username", data["data"])
        self.assertIn("email", data["data"])
    
    def test_update_profile(self):
        """测试更新用户信息"""
        update_data = {
            "username": "测试用户",
            "bio": "测试用户简介",
            "location": "测试地点",
            "occupation": "测试职业",
            "website": "https://test.com"
        }
        response = TestUtils.put("/user/profile", data=update_data)
        data = TestUtils.assert_response_success(response)
        self.assertEqual(data["message"], "资料更新成功")
    
    def test_change_password(self):
        """测试修改密码"""
        password_data = {
            "old_password": "password123",
            "new_password": "newpassword123",
            "confirm_password": "newpassword123"
        }
        response = TestUtils.put("/user/password", data=password_data)
        data = TestUtils.assert_response_success(response)
        self.assertEqual(data["message"], "密码修改成功")
    
    def test_search_users(self):
        """测试搜索用户"""
        response = TestUtils.get("/user/search", params={"keyword": "test", "page": 1, "pageSize": 20})
        data = TestUtils.assert_response_success(response)
        self.assertIn("data", data)
        self.assertIn("has_more", data)
    
    def test_get_user_stats(self):
        """测试获取用户统计数据"""
        # 假设测试用户ID为5
        user_id = 5
        response = TestUtils.get(f"/user/stats/{user_id}")
        data = TestUtils.assert_response_success(response)
        self.assertIn("moods_count", data["data"])
        self.assertIn("total_likes", data["data"])
        self.assertIn("total_comments", data["data"])
        self.assertIn("following_count", data["data"])
        self.assertIn("followers_count", data["data"])
    
    def test_get_user_moods(self):
        """测试获取用户动态"""
        # 假设测试用户ID为5
        user_id = 5
        response = TestUtils.get(f"/user/moods/{user_id}", params={"page": 1, "pageSize": 10})
        data = TestUtils.assert_response_success(response)
        self.assertIn("moods", data["data"])
        self.assertIn("total", data["data"])
        self.assertIn("user", data["data"])
        self.assertIn("has_more", data)

if __name__ == '__main__':
    unittest.main()

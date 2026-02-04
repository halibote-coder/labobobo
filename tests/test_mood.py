import unittest
from tests.utils import TestUtils
from tests.config import TEST_MOOD

class TestMood(unittest.TestCase):
    """动态模块测试"""
    
    def setUp(self):
        """测试前置准备"""
        self.mood_id = None
        self.comment_id = None
    
    def test_get_mood_list(self):
        """测试获取心情列表"""
        response = TestUtils.get("/mood/list", params={"page": 1, "pageSize": 10})
        data = TestUtils.assert_response_success(response)
        self.assertIn("moods", data["data"])
        self.assertIn("has_more", data["data"])
    
    def test_create_mood(self):
        """测试创建心情"""
        response = TestUtils.post("/mood/insertmood", data=TEST_MOOD)
        data = TestUtils.assert_response_success(response)
        self.assertEqual(data["data"]["content"], TEST_MOOD["content"])
        self.assertEqual(data["data"]["location"], TEST_MOOD["location"])
        self.assertEqual(data["data"]["visibility"], TEST_MOOD["visibility"])
        self.mood_id = data["data"]["id"]
    
    def test_toggle_like(self):
        """测试点赞/取消点赞"""
        # 先创建一个心情
        create_response = TestUtils.post("/mood/insertmood", data=TEST_MOOD)
        create_data = TestUtils.assert_response_success(create_response)
        mood_id = create_data["data"]["id"]
        
        # 点赞
        like_response = TestUtils.post(f"/mood/like/{mood_id}")
        like_data = TestUtils.assert_response_success(like_response)
        self.assertEqual(like_data["data"]["mood_id"], mood_id)
        self.assertTrue(like_data["data"]["is_liked"])
        
        # 取消点赞
        unlike_response = TestUtils.post(f"/mood/like/{mood_id}")
        unlike_data = TestUtils.assert_response_success(unlike_response)
        self.assertEqual(unlike_data["data"]["mood_id"], mood_id)
        self.assertFalse(unlike_data["data"]["is_liked"])
    
    def test_add_comment(self):
        """测试添加评论"""
        # 先创建一个心情
        create_response = TestUtils.post("/mood/insertmood", data=TEST_MOOD)
        create_data = TestUtils.assert_response_success(create_response)
        mood_id = create_data["data"]["id"]
        
        # 添加评论
        comment_data = {
            "content": "测试评论"
        }
        response = TestUtils.post(f"/mood/comment/{mood_id}", data=comment_data)
        data = TestUtils.assert_response_success(response)
        self.assertEqual(data["data"]["content"], comment_data["content"])
        self.assertEqual(data["data"]["mood_id"], mood_id)
        self.comment_id = data["data"]["id"]
    
    def test_get_comments(self):
        """测试获取评论列表"""
        # 先创建一个心情
        create_response = TestUtils.post("/mood/insertmood", data=TEST_MOOD)
        create_data = TestUtils.assert_response_success(create_response)
        mood_id = create_data["data"]["id"]
        
        # 获取评论列表
        response = TestUtils.get(f"/mood/comments/{mood_id}", params={"page": 1, "pageSize": 20})
        data = TestUtils.assert_response_success(response)
        self.assertIn("comments", data["data"])
        self.assertIn("has_more", data["data"])
    
    def test_delete_comment(self):
        """测试删除评论"""
        # 先创建一个心情
        create_response = TestUtils.post("/mood/insertmood", data=TEST_MOOD)
        create_data = TestUtils.assert_response_success(create_response)
        mood_id = create_data["data"]["id"]
        
        # 添加评论
        comment_data = {
            "content": "测试评论"
        }
        comment_response = TestUtils.post(f"/mood/comment/{mood_id}", data=comment_data)
        comment_data = TestUtils.assert_response_success(comment_response)
        comment_id = comment_data["data"]["id"]
        
        # 删除评论
        response = TestUtils.delete(f"/mood/comment/{comment_id}")
        data = TestUtils.assert_response_success(response)
        self.assertEqual(data["message"], "删除成功")
    
    def test_delete_mood(self):
        """测试删除心情"""
        # 先创建一个心情
        create_response = TestUtils.post("/mood/insertmood", data=TEST_MOOD)
        create_data = TestUtils.assert_response_success(create_response)
        mood_id = create_data["data"]["id"]
        
        # 删除心情
        response = TestUtils.delete(f"/mood/deletemood/{mood_id}")
        data = TestUtils.assert_response_success(response)
        self.assertEqual(data["message"], "删除成功")

if __name__ == '__main__':
    unittest.main()

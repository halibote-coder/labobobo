import unittest
import requests
import json
import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from tests.config import BASE_URL, TEST_USER

class TestMobileMood(unittest.TestCase):
    """手机端动态模块测试"""
    
    def setUp(self):
        """测试前置准备"""
        self.base_url = BASE_URL
        self.token = TEST_USER.get("token", "test-token")
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }
        self.mood_id = None
        self.comment_id = None
    
    def test_get_mood_list_all(self):
        """测试获取全部动态列表"""
        url = f"{self.base_url}/mobilemood/list"
        params = {
            "page": 1,
            "pageSize": 10
        }
        
        response = requests.get(url, headers=self.headers, params=params)
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertEqual(data["code"], 0)
        self.assertIn("data", data)
        self.assertIn("moods", data["data"])
        self.assertIn("has_more", data["data"])
        
        print(f"✅ 获取全部动态列表成功，共 {len(data['data']['moods'])} 条动态")
    
    def test_get_mood_list_my(self):
        """测试获取我的动态列表"""
        url = f"{self.base_url}/mobilemood/list"
        params = {
            "page": 1,
            "pageSize": 10,
            "userid": TEST_USER["id"]
        }
        
        response = requests.get(url, headers=self.headers, params=params)
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertEqual(data["code"], 0)
        self.assertIn("data", data)
        self.assertIn("moods", data["data"])
        
        print(f"✅ 获取我的动态列表成功，共 {len(data['data']['moods'])} 条动态")
    
    def test_get_mood_list_with_pagination(self):
        """测试分页获取动态列表"""
        url = f"{self.base_url}/mobilemood/list"
        
        # 获取第一页
        params1 = {"page": 1, "pageSize": 5}
        response1 = requests.get(url, headers=self.headers, params=params1)
        data1 = response1.json()
        
        self.assertEqual(data1["code"], 0)
        self.assertIn("moods", data1["data"])
        self.assertIn("has_more", data1["data"])
        
        print(f"✅ 第一页获取成功，共 {len(data1['data']['moods'])} 条动态")
        
        # 如果有更多数据，获取第二页
        if data1["data"]["has_more"]:
            params2 = {"page": 2, "pageSize": 5}
            response2 = requests.get(url, headers=self.headers, params=params2)
            data2 = response2.json()
            
            self.assertEqual(data2["code"], 0)
            self.assertIn("moods", data2["data"])
            
            print(f"✅ 第二页获取成功，共 {len(data2['data']['moods'])} 条动态")
    
    def test_create_mood(self):
        """测试创建动态"""
        url = f"{self.base_url}/mobilemood/insertmood"
        
        mood_data = {
            "content": "这是一条手机端测试动态",
            "location": "测试地点",
            "visibility": "public"
        }
        
        response = requests.post(url, headers=self.headers, json=mood_data)
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertEqual(data["code"], 0)
        self.assertIn("data", data)
        
        # 验证返回的动态数据
        mood = data["data"]
        self.assertEqual(mood["content"], mood_data["content"])
        self.assertEqual(mood["location"], mood_data["location"])
        self.assertEqual(mood["visibility"], mood_data["visibility"])
        self.assertIn("id", mood)
        
        self.mood_id = mood["id"]
        print(f"✅ 创建动态成功，动态ID: {self.mood_id}")
    
    def test_create_mood_with_validation(self):
        """测试创建动态的验证"""
        url = f"{self.base_url}/mobilemood/insertmood"
        
        # 测试缺少必填字段
        invalid_data = {
            "location": "测试地点"
            # 缺少 content
        }
        
        response = requests.post(url, headers=self.headers, json=invalid_data)
        # 期望返回错误状态码或错误信息
        self.assertIn(response.status_code, [400, 422])
        
        print("✅ 动态验证测试通过，缺少必填字段时返回错误")
    
    def test_create_mood_with_different_visibility(self):
        """测试创建不同可见范围的动态"""
        visibility_options = ["public", "friends", "private"]
        visibility_names = {
            "public": "全部可见",
            "friends": "仅好友可见",
            "private": "仅自己可见"
        }
        
        for visibility in visibility_options:
            url = f"{self.base_url}/mobilemood/insertmood"
            mood_data = {
                "content": f"测试{visibility_names[visibility]}的动态",
                "location": "测试地点",
                "visibility": visibility
            }
            
            response = requests.post(url, headers=self.headers, json=mood_data)
            self.assertEqual(response.status_code, 200)
            
            data = response.json()
            self.assertEqual(data["code"], 0)
            self.assertEqual(data["data"]["visibility"], visibility)
            
            print(f"✅ {visibility_names[visibility]}测试通过")
    
    def test_toggle_like(self):
        """测试点赞/取消点赞"""
        # 先创建一个动态
        create_url = f"{self.base_url}/mobilemood/insertmood"
        create_data = {
            "content": "测试点赞功能的动态",
            "location": "测试地点",
            "visibility": "public"
        }
        
        create_response = requests.post(create_url, headers=self.headers, json=create_data)
        create_result = create_response.json()
        
        if create_result["code"] != 0:
            self.skipTest("无法创建测试动态，跳过点赞测试")
        
        mood_id = create_result["data"]["id"]
        
        # 点赞
        like_url = f"{self.base_url}/mobilemood/like/{mood_id}"
        response = requests.post(like_url, headers=self.headers)
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["code"], 0)
        self.assertIn("data", data)
        self.assertTrue(data["data"]["is_liked"])
        
        print(f"✅ 点赞成功，动态ID: {mood_id}")
        
        # 取消点赞
        response2 = requests.post(like_url, headers=self.headers)
        
        self.assertEqual(response2.status_code, 200)
        data2 = response2.json()
        self.assertEqual(data2["code"], 0)
        self.assertFalse(data2["data"]["is_liked"])
        
        print(f"✅ 取消点赞成功，动态ID: {mood_id}")
    
    def test_add_comment(self):
        """测试添加评论"""
        # 先创建一个动态
        create_url = f"{self.base_url}/mobilemood/insertmood"
        create_data = {
            "content": "测试评论功能的动态",
            "location": "测试地点",
            "visibility": "public"
        }
        
        create_response = requests.post(create_url, headers=self.headers, json=create_data)
        create_result = create_response.json()
        
        if create_result["code"] != 0:
            self.skipTest("无法创建测试动态，跳过评论测试")
        
        mood_id = create_result["data"]["id"]
        
        # 添加评论
        comment_url = f"{self.base_url}/mobilemood/comment/{mood_id}"
        comment_data = {
            "content": "这是一条测试评论"
        }
        
        response = requests.post(comment_url, headers=self.headers, json=comment_data)
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertEqual(data["code"], 0)
        self.assertIn("data", data)
        
        # 验证评论数据
        comment = data["data"]
        self.assertEqual(comment["content"], comment_data["content"])
        self.assertEqual(comment["mood_id"], mood_id)
        self.assertIn("id", comment)
        
        self.comment_id = comment["id"]
        print(f"✅ 添加评论成功，评论ID: {self.comment_id}")
    
    def test_get_comments(self):
        """测试获取评论列表"""
        # 先创建一个动态
        create_url = f"{self.base_url}/mobilemood/insertmood"
        create_data = {
            "content": "测试获取评论列表的动态",
            "location": "测试地点",
            "visibility": "public"
        }
        
        create_response = requests.post(create_url, headers=self.headers, json=create_data)
        create_result = create_response.json()
        
        if create_result["code"] != 0:
            self.skipTest("无法创建测试动态，跳过获取评论测试")
        
        mood_id = create_result["data"]["id"]
        
        # 添加几条评论
        for i in range(3):
            comment_url = f"{self.base_url}/mobilemood/comment/{mood_id}"
            comment_data = {
                "content": f"测试评论{i + 1}"
            }
            requests.post(comment_url, headers=self.headers, json=comment_data)
        
        # 获取评论列表
        comments_url = f"{self.base_url}/mobilemood/comments/{mood_id}"
        response = requests.get(comments_url, headers=self.headers)
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["code"], 0)
        self.assertIn("data", data)
        self.assertIn("comments", data["data"])
        
        comments = data["data"]["comments"]
        self.assertGreater(len(comments), 0)
        
        print(f"✅ 获取评论列表成功，共 {len(comments)} 条评论")
    
    def test_delete_comment(self):
        """测试删除评论"""
        # 先创建一个动态
        create_url = f"{self.base_url}/mobilemood/insertmood"
        create_data = {
            "content": "测试删除评论的动态",
            "location": "测试地点",
            "visibility": "public"
        }
        
        create_response = requests.post(create_url, headers=self.headers, json=create_data)
        create_result = create_response.json()
        
        if create_result["code"] != 0:
            self.skipTest("无法创建测试动态，跳过删除评论测试")
        
        mood_id = create_result["data"]["id"]
        
        # 添加评论
        comment_url = f"{self.base_url}/mobilemood/comment/{mood_id}"
        comment_data = {
            "content": "待删除的评论"
        }
        
        comment_response = requests.post(comment_url, headers=self.headers, json=comment_data)
        comment_result = comment_response.json()
        
        if comment_result["code"] != 0:
            self.skipTest("无法创建测试评论，跳过删除评论测试")
        
        comment_id = comment_result["data"]["id"]
        
        # 删除评论
        delete_url = f"{self.base_url}/mobilemood/comment/{comment_id}"
        response = requests.delete(delete_url, headers=self.headers)
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["code"], 0)
        
        print(f"✅ 删除评论成功，评论ID: {comment_id}")
    
    def test_delete_mood(self):
        """测试删除动态"""
        # 先创建一个动态
        create_url = f"{self.base_url}/mobilemood/insertmood"
        create_data = {
            "content": "待删除的动态",
            "location": "测试地点",
            "visibility": "public"
        }
        
        create_response = requests.post(create_url, headers=self.headers, json=create_data)
        create_result = create_response.json()
        
        if create_result["code"] != 0:
            self.skipTest("无法创建测试动态，跳过删除动态测试")
        
        mood_id = create_result["data"]["id"]
        
        # 删除动态
        delete_url = f"{self.base_url}/mobilemood/deletemood/{mood_id}"
        response = requests.delete(delete_url, headers=self.headers)
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["code"], 0)
        
        print(f"✅ 删除动态成功，动态ID: {mood_id}")
    
    def test_get_user_stats(self):
        """测试获取用户统计数据"""
        url = f"{self.base_url}/user/stats/{TEST_USER['id']}"
        
        response = requests.get(url, headers=self.headers)
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertEqual(data["code"], 0)
        self.assertIn("data", data)
        
        # 验证统计数据
        stats = data["data"]
        self.assertIn("moods_count", stats)
        self.assertIn("followers_count", stats)
        self.assertIn("following_count", stats)
        self.assertIn("total_likes", stats)
        self.assertIn("total_comments", stats)
        
        print(f"✅ 获取用户统计成功")
        print(f"   动态数: {stats['moods_count']}")
        print(f"   粉丝数: {stats['followers_count']}")
        print(f"   关注数: {stats['following_count']}")
        print(f"   总点赞: {stats['total_likes']}")
        print(f"   总评论: {stats['total_comments']}")
    
    def test_mood_with_location(self):
        """测试带位置的动态"""
        url = f"{self.base_url}/mobilemood/insertmood"
        
        mood_data = {
            "content": "测试带位置的动态",
            "location": "北京市朝阳区",
            "visibility": "public"
        }
        
        response = requests.post(url, headers=self.headers, json=mood_data)
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertEqual(data["code"], 0)
        self.assertEqual(data["data"]["location"], mood_data["location"])
        
        print(f"✅ 带位置的动态测试通过，位置: {mood_data['location']}")
    
    def test_mood_content_validation(self):
        """测试动态内容验证"""
        url = f"{self.base_url}/mobilemood/insertmood"
        
        # 测试空内容
        empty_data = {
            "content": "",
            "location": "测试地点",
            "visibility": "public"
        }
        
        response = requests.post(url, headers=self.headers, json=empty_data)
        # 期望返回错误状态码
        self.assertIn(response.status_code, [400, 422])
        
        print("✅ 动态内容验证测试通过，空内容时返回错误")
    
    def test_get_mood_by_user_id(self):
        """测试根据用户ID获取动态"""
        # 先创建一个动态
        create_url = f"{self.base_url}/mobilemood/insertmood"
        create_data = {
            "content": "测试根据用户ID获取动态",
            "location": "测试地点",
            "visibility": "public"
        }
        
        create_response = requests.post(create_url, headers=self.headers, json=create_data)
        create_result = create_response.json()
        
        if create_result["code"] != 0:
            self.skipTest("无法创建测试动态，跳过根据用户ID获取动态测试")
        
        # 根据用户ID获取动态
        url = f"{self.base_url}/mobilemood/list"
        params = {
            "page": 1,
            "pageSize": 10,
            "userid": TEST_USER["id"]
        }
        
        response = requests.get(url, headers=self.headers, params=params)
        self.assertEqual(response.status_code, 200)
        
        data = response.json()
        self.assertEqual(data["code"], 0)
        self.assertIn("moods", data["data"])
        
        # 验证返回的动态都是该用户的
        moods = data["data"]["moods"]
        for mood in moods:
            self.assertEqual(mood["user_id"], TEST_USER["id"])
        
        print(f"✅ 根据用户ID获取动态成功，共 {len(moods)} 条动态")

if __name__ == '__main__':
    unittest.main()

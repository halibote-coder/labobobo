import unittest
from tests.utils import TestUtils
from tests.config import TEST_TASK

class TestTasks(unittest.TestCase):
    """任务模块测试"""
    
    def setUp(self):
        """测试前置准备"""
        self.task_id = None
    
    def test_get_tasks(self):
        """测试获取任务列表"""
        response = TestUtils.get("/tasks/list")
        data = TestUtils.assert_response_success(response)
        self.assertIsInstance(data, list)
    
    def test_create_task(self):
        """测试创建任务"""
        response = TestUtils.post("/tasks/list", data=TEST_TASK)
        data = TestUtils.assert_response_success(response)
        self.assertEqual(data["title"], TEST_TASK["title"])
        self.assertEqual(data["content"], TEST_TASK["content"])
        self.assertEqual(data["quadrant"], TEST_TASK["quadrant"])
        self.task_id = data["id"]
    
    def test_update_task(self):
        """测试更新任务"""
        # 先创建一个任务
        create_response = TestUtils.post("/tasks/list", data=TEST_TASK)
        create_data = TestUtils.assert_response_success(create_response)
        task_id = create_data["id"]
        
        # 更新任务
        update_data = {
            "title": "更新后的任务",
            "content": "更新后的任务内容",
            "quadrant": "2",
            "due_date": "2024-12-31",
            "completed": True
        }
        response = TestUtils.put(f"/tasks/list/{task_id}", data=update_data)
        data = TestUtils.assert_response_success(response)
        self.assertEqual(data["title"], update_data["title"])
        self.assertEqual(data["content"], update_data["content"])
        self.assertEqual(data["quadrant"], update_data["quadrant"])
        self.assertEqual(data["completed"], update_data["completed"])
    
    def test_delete_task(self):
        """测试删除任务"""
        # 先创建一个任务
        create_response = TestUtils.post("/tasks/list", data=TEST_TASK)
        create_data = TestUtils.assert_response_success(create_response)
        task_id = create_data["id"]
        
        # 删除任务
        response = TestUtils.delete(f"/tasks/list/delete/{task_id}")
        data = TestUtils.assert_response_success(response)
        self.assertEqual(data["message"], "Task deleted successfully!")
    
    def test_get_task_stats(self):
        """测试获取任务统计"""
        response = TestUtils.get("/tasks/list/stats")
        data = TestUtils.assert_response_success(response)
        self.assertIn("total_tasks", data)
        self.assertIn("completed_tasks", data)
        self.assertIn("completion_rate", data)
        self.assertIn("overdue_tasks", data)
    
    def test_get_daily_stats(self):
        """测试获取每日统计"""
        response = TestUtils.get("/tasks/list/stats/daily", params={"days": 7})
        data = TestUtils.assert_response_success(response)
        self.assertIsInstance(data, list)
    
    def test_get_monthly_stats(self):
        """测试获取每月统计"""
        response = TestUtils.get("/tasks/list/stats/monthly", params={"months": 6})
        data = TestUtils.assert_response_success(response)
        self.assertIsInstance(data, list)
    
    def test_get_yearly_stats(self):
        """测试获取每年统计"""
        response = TestUtils.get("/tasks/list/stats/yearly", params={"years": 3})
        data = TestUtils.assert_response_success(response)
        self.assertIsInstance(data, list)

if __name__ == '__main__':
    unittest.main()

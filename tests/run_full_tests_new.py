import unittest
import sys
import os
import json
import time
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# PC端测试模块
from tests.test_pc_auth import TestPCAuth
from tests.test_pc_user import TestPCUser
from tests.test_pc_tasks import TestPCTasks
from tests.test_pc_mood import TestPCMood
from tests.test_pc_onenote import TestPCOneNote
from tests.test_pc_friends import TestPCFriends
from tests.test_pc_messages import TestPCMessages
from tests.test_pc_achievements import TestPCAchievements
from tests.test_pc_feedback import TestPCFeedback

# 手机端测试模块
from tests.test_mobile_auth import TestMobileAuth
from tests.test_mobile_user import TestMobileUser
from tests.test_mobile_tasks import TestMobileTasks
from tests.test_mobile_mood import TestMobileMood
from tests.test_mobile_onenote import TestMobileOneNote
from tests.test_mobile_friends import TestMobileFriends
from tests.test_mobile_messages import TestMobileMessages
from tests.test_mobile_ad import TestMobileAd

# 管理员端测试模块
from tests.test_admin_auth import TestAdminAuth
from tests.test_admin_dashboard import TestAdminDashboard
from tests.test_admin_tasks import TestAdminTasks
from tests.test_admin_moods import TestAdminMoods
from tests.test_admin_users import TestAdminUsers


def generate_report(start_time, test_result, report_file):
    """生成测试报告"""
    duration = time.time() - start_time
    
    total = test_result.testsRun
    failures = len(test_result.failures)
    errors = len(test_result.errors)
    skipped = len(test_result.skipped)
    passed = total - failures - errors - skipped
    
    report = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "duration": round(duration, 2),
        "test_type": "full",
        "modules": {
            "pc": [
                "pc_auth", "pc_user", "pc_tasks", "pc_mood", "pc_onenote", 
                "pc_friends", "pc_messages", "pc_achievements", "pc_feedback"
            ],
            "mobile": [
                "mobile_auth", "mobile_user", "mobile_tasks", "mobile_mood", 
                "mobile_onenote", "mobile_friends", "mobile_messages", "mobile_ad"
            ],
            "admin": [
                "admin_auth", "admin_dashboard", "admin_tasks", "admin_moods", "admin_users"
            ]
        },
        "results": {
            "total": total,
            "passed": passed,
            "failed": failures,
            "errors": errors,
            "skipped": skipped,
            "details": []
        }
    }
    
    for test, traceback in test_result.failures:
        report["results"]["details"].append({
            "test": str(test),
            "status": "failed",
            "traceback": traceback
        })
    
    for test, traceback in test_result.errors:
        report["results"]["details"].append({
            "test": str(test),
            "status": "error",
            "traceback": traceback
        })
    
    with open(report_file, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    
    return report


def main():
    print("=" * 80)
    print("开始运行完整自动化测试套件（新模块结构）")
    print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("测试范围: PC端9大模块 + 手机端7大模块 + 管理员端5大模块 = 21大模块")
    print("=" * 80)
    print()
    
    start_time = time.time()
    
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # 添加PC端测试
    print("添加PC端测试模块...")
    suite.addTests(loader.loadTestsFromTestCase(TestPCAuth))
    suite.addTests(loader.loadTestsFromTestCase(TestPCUser))
    suite.addTests(loader.loadTestsFromTestCase(TestPCTasks))
    suite.addTests(loader.loadTestsFromTestCase(TestPCMood))
    suite.addTests(loader.loadTestsFromTestCase(TestPCOneNote))
    suite.addTests(loader.loadTestsFromTestCase(TestPCFriends))
    suite.addTests(loader.loadTestsFromTestCase(TestPCMessages))
    suite.addTests(loader.loadTestsFromTestCase(TestPCAchievements))
    suite.addTests(loader.loadTestsFromTestCase(TestPCFeedback))
    
    # 添加手机端测试
    print("添加手机端测试模块...")
    suite.addTests(loader.loadTestsFromTestCase(TestMobileAuth))
    suite.addTests(loader.loadTestsFromTestCase(TestMobileUser))
    suite.addTests(loader.loadTestsFromTestCase(TestMobileTasks))
    suite.addTests(loader.loadTestsFromTestCase(TestMobileMood))
    suite.addTests(loader.loadTestsFromTestCase(TestMobileOneNote))
    suite.addTests(loader.loadTestsFromTestCase(TestMobileFriends))
    suite.addTests(loader.loadTestsFromTestCase(TestMobileMessages))
    suite.addTests(loader.loadTestsFromTestCase(TestMobileAd))
    
    # 添加管理员端测试
    print("添加管理员端测试模块...")
    suite.addTests(loader.loadTestsFromTestCase(TestAdminAuth))
    suite.addTests(loader.loadTestsFromTestCase(TestAdminDashboard))
    suite.addTests(loader.loadTestsFromTestCase(TestAdminTasks))
    suite.addTests(loader.loadTestsFromTestCase(TestAdminMoods))
    suite.addTests(loader.loadTestsFromTestCase(TestAdminUsers))
    
    print("\n开始执行测试...\n")
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    report_file = os.path.join(os.path.dirname(__file__), 'full_test_report_new.json')
    report = generate_report(start_time, result, report_file)
    
    print()
    print("=" * 80)
    print("完整测试报告（新模块结构）")
    print("=" * 80)
    print(f"测试时间: {report['duration']} 秒")
    print(f"总测试用例: {report['results']['total']}")
    print(f"通过: {report['results']['passed']}")
    print(f"失败: {report['results']['failed']}")
    print(f"错误: {report['results']['errors']}")
    print(f"跳过: {report['results']['skipped']}")
    if report['results']['total'] > 0:
        print(f"成功率: {(report['results']['passed'] / report['results']['total'] * 100):.2f}%")
    print()
    
    if report['results']['failed'] == 0 and report['results']['errors'] == 0:
        print("✅ 所有测试通过，系统可以安全上线！")
    else:
        print("❌ 部分测试失败，请检查错误信息！")
    
    print("=" * 80)
    
    return 0 if result.wasSuccessful() else 1


if __name__ == '__main__':
    sys.exit(main())

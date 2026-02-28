import unittest
import sys
import os
import json
import time
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests.test_mobile_tasks import TestMobileTasks
from tests.test_mobile_mood import TestMobileMood
from tests.test_mobile_friends import TestMobileFriends
from tests.test_mobile_messages import TestMobileMessages
from tests.test_mobile_auth import TestMobileAuth
from tests.test_mobile_onenote import TestMobileOneNote
from tests.test_mobile_user import TestMobileUser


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
        "test_type": "mobile",
        "modules": ["tasks", "mood", "friends", "messages", "auth", "onenote", "user"],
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
    print("开始运行手机端自动化测试")
    print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("测试范围: 手机端任务、动态、好友、私信、认证、ONENOTE、用户七大模块")
    print("=" * 80)
    print()
    
    start_time = time.time()
    
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    suite.addTests(loader.loadTestsFromTestCase(TestMobileTasks))
    suite.addTests(loader.loadTestsFromTestCase(TestMobileMood))
    suite.addTests(loader.loadTestsFromTestCase(TestMobileFriends))
    suite.addTests(loader.loadTestsFromTestCase(TestMobileMessages))
    suite.addTests(loader.loadTestsFromTestCase(TestMobileAuth))
    suite.addTests(loader.loadTestsFromTestCase(TestMobileOneNote))
    suite.addTests(loader.loadTestsFromTestCase(TestMobileUser))
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    report_file = os.path.join(os.path.dirname(__file__), 'mobile_test_report.json')
    report = generate_report(start_time, result, report_file)
    
    print()
    print("=" * 80)
    print("手机端测试报告")
    print("=" * 80)
    print(f"测试时间: {report['duration']} 秒")
    print(f"总测试用例: {report['results']['total']}")
    print(f"通过: {report['results']['passed']}")
    print(f"失败: {report['results']['failed']}")
    print(f"错误: {report['results']['errors']}")
    print(f"跳过: {report['results']['skipped']}")
    print(f"成功率: {(report['results']['passed'] / report['results']['total'] * 100):.2f}%")
    print()
    
    if report['results']['failed'] == 0 and report['results']['errors'] == 0:
        print("✅ 所有手机端测试通过，可以安全上线！")
    else:
        print("❌ 部分测试失败，请检查错误信息！")
    
    print("=" * 80)
    
    return 0 if result.wasSuccessful() else 1


if __name__ == '__main__':
    sys.exit(main())

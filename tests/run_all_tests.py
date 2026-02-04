#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自动测试脚本 - 用于每次上线前的自动测试
测试范围：任务、动态、用户、note 四大模块
"""

import unittest
import sys
import os
import time
import json
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# 导入所有测试模块
from tests.test_tasks import TestTasks
from tests.test_mood import TestMood
from tests.test_user import TestUser
from tests.test_note import TestNote

class TestRunner:
    """测试运行器"""
    
    def __init__(self):
        self.start_time = None
        self.end_time = None
        self.test_results = {
            'total': 0,
            'passed': 0,
            'failed': 0,
            'errors': 0,
            'details': []
        }
    
    def run_all_tests(self):
        """运行所有测试"""
        print("=" * 80)
        print("开始运行上线前自动测试")
        print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("测试范围: 任务、动态、用户、note 四大模块")
        print("=" * 80)
        
        self.start_time = time.time()
        
        # 创建测试套件
        test_suite = unittest.TestSuite()
        
        # 添加所有测试用例
        test_suite.addTest(unittest.makeSuite(TestTasks))
        test_suite.addTest(unittest.makeSuite(TestMood))
        test_suite.addTest(unittest.makeSuite(TestUser))
        test_suite.addTest(unittest.makeSuite(TestNote))
        
        # 创建测试运行器
        runner = unittest.TextTestRunner(verbosity=2)
        
        # 运行测试
        result = runner.run(test_suite)
        
        self.end_time = time.time()
        
        # 收集测试结果
        self.test_results['total'] = result.testsRun
        self.test_results['passed'] = result.testsRun - len(result.failures) - len(result.errors)
        self.test_results['failed'] = len(result.failures)
        self.test_results['errors'] = len(result.errors)
        
        # 收集详细信息
        for failure in result.failures:
            test_case = str(failure[0])
            error_message = str(failure[1])
            self.test_results['details'].append({
                'type': 'failure',
                'test': test_case,
                'message': error_message
            })
        
        for error in result.errors:
            test_case = str(error[0])
            error_message = str(error[1])
            self.test_results['details'].append({
                'type': 'error',
                'test': test_case,
                'message': error_message
            })
        
        # 生成测试报告
        self.generate_report()
        
        return result.wasSuccessful()
    
    def generate_report(self):
        """生成测试报告"""
        print("=" * 80)
        print("测试报告")
        print("=" * 80)
        
        # 计算测试时间
        test_time = self.end_time - self.start_time
        
        print(f"测试时间: {test_time:.2f} 秒")
        print(f"总测试用例: {self.test_results['total']}")
        print(f"通过: {self.test_results['passed']}")
        print(f"失败: {self.test_results['failed']}")
        print(f"错误: {self.test_results['errors']}")
        
        # 计算成功率
        if self.test_results['total'] > 0:
            success_rate = (self.test_results['passed'] / self.test_results['total']) * 100
            print(f"成功率: {success_rate:.2f}%")
        
        # 输出详细错误信息
        if self.test_results['details']:
            print("\n详细错误信息:")
            print("-" * 80)
            for detail in self.test_results['details']:
                print(f"{detail['type'].upper()}: {detail['test']}")
                print(f"错误信息: {detail['message']}")
                print("-" * 80)
        
        # 生成JSON格式的测试报告
        report_file = os.path.join(os.path.dirname(__file__), 'test_report.json')
        report_data = {
            'timestamp': datetime.now().isoformat(),
            'duration': test_time,
            'results': self.test_results
        }
        
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, ensure_ascii=False, indent=2)
        
        print(f"\n测试报告已保存到: {report_file}")
        print("=" * 80)

def main():
    """主函数"""
    runner = TestRunner()
    success = runner.run_all_tests()
    
    if success:
        print("✅ 所有测试通过，可以安全上线！")
        sys.exit(0)
    else:
        print("❌ 测试失败，需要修复问题后再上线！")
        sys.exit(1)

if __name__ == '__main__':
    main()

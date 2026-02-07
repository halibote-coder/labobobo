#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
手机端自动化测试脚本 - 用于测试tasks和mood模块
测试范围：手机端任务、动态两大模块
"""

import unittest
import sys
import os
import time
import json
from datetime import datetime
from io import StringIO

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# 导入手机端测试模块
from tests.test_mobile_tasks import TestMobileTasks
from tests.test_mobile_mood import TestMobileMood

class MobileTestRunner:
    """手机端测试运行器"""
    
    def __init__(self):
        self.start_time = None
        self.end_time = None
        self.test_results = {
            'total': 0,
            'passed': 0,
            'failed': 0,
            'errors': 0,
            'skipped': 0,
            'details': []
        }
        self.output_buffer = StringIO()
    
    def run_all_tests(self):
        """运行所有手机端测试"""
        print("=" * 80)
        print("开始运行手机端自动化测试")
        print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("测试范围: 手机端任务、动态两大模块")
        print("=" * 80)
        
        self.start_time = time.time()
        
        # 创建测试套件
        test_suite = unittest.TestSuite()
        
        # 创建测试加载器
        loader = unittest.TestLoader()
        
        # 添加所有测试用例
        test_suite.addTests(loader.loadTestsFromTestCase(TestMobileTasks))
        test_suite.addTests(loader.loadTestsFromTestCase(TestMobileMood))
        
        # 创建自定义测试运行器
        runner = unittest.TextTestRunner(
            stream=self.output_buffer,
            verbosity=2
        )
        
        # 运行测试
        result = runner.run(test_suite)
        
        self.end_time = time.time()
        
        # 收集测试结果
        self.test_results['total'] = result.testsRun
        self.test_results['passed'] = result.testsRun - len(result.failures) - len(result.errors) - len(result.skipped)
        self.test_results['failed'] = len(result.failures)
        self.test_results['errors'] = len(result.errors)
        self.test_results['skipped'] = len(result.skipped)
        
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
        
        for skip in result.skipped:
            test_case = str(skip[0])
            skip_message = str(skip[1])
            self.test_results['details'].append({
                'type': 'skipped',
                'test': test_case,
                'message': skip_message
            })
        
        # 输出测试结果
        print(self.output_buffer.getvalue())
        
        # 生成测试报告
        self.generate_report()
        
        return result.wasSuccessful()
    
    def generate_report(self):
        """生成测试报告"""
        print("=" * 80)
        print("手机端测试报告")
        print("=" * 80)
        
        # 计算测试时间
        test_time = self.end_time - self.start_time
        
        print(f"测试时间: {test_time:.2f} 秒")
        print(f"总测试用例: {self.test_results['total']}")
        print(f"通过: {self.test_results['passed']}")
        print(f"失败: {self.test_results['failed']}")
        print(f"错误: {self.test_results['errors']}")
        print(f"跳过: {self.test_results['skipped']}")
        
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
        report_file = os.path.join(os.path.dirname(__file__), 'mobile_test_report.json')
        report_data = {
            'timestamp': datetime.now().isoformat(),
            'duration': test_time,
            'test_type': 'mobile',
            'modules': ['tasks', 'mood'],
            'results': self.test_results
        }
        
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, ensure_ascii=False, indent=2)
        
        print(f"\n测试报告已保存到: {report_file}")
        print("=" * 80)

def main():
    """主函数"""
    runner = MobileTestRunner()
    success = runner.run_all_tests()
    
    if success:
        print("✅ 所有手机端测试通过，可以安全上线！")
        sys.exit(0)
    else:
        print("❌ 手机端测试失败，需要修复问题后再上线！")
        sys.exit(1)

if __name__ == '__main__':
    main()

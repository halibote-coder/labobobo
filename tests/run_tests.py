import unittest
import time
import os
import argparse
from unittest import TextTestRunner, TestResult

class CustomTestResult(TestResult):
    """自定义测试结果类"""
    
    def __init__(self):
        super().__init__()
        self.test_results = []
    
    def addSuccess(self, test):
        super().addSuccess(test)
        self.test_results.append((str(test), 'PASSED', None))
    
    def addFailure(self, test, err):
        super().addFailure(test, err)
        self.test_results.append((str(test), 'FAILED', str(err)))
    
    def addError(self, test, err):
        super().addError(test, err)
        self.test_results.append((str(test), 'ERROR', str(err)))

def run_all_tests(output_format='text', output_file=None):
    """运行所有测试用例"""
    # 加载所有测试用例
    test_loader = unittest.TestLoader()
    test_suite = test_loader.discover('tests', pattern='test_*.py')
    
    # 运行测试
    start_time = time.time()
    
    if output_format == 'text':
        runner = TextTestRunner(verbosity=2)
        result = runner.run(test_suite)
    else:
        # 使用自定义测试结果
        result = CustomTestResult()
        test_suite.run(result)
    
    end_time = time.time()
    execution_time = end_time - start_time
    
    # 生成测试报告
    generate_report(result, execution_time, output_format, output_file)
    
    return result.wasSuccessful()

def generate_report(result, execution_time, output_format='text', output_file=None):
    """生成测试报告"""
    if output_format == 'text':
        # 输出文本报告
        report = f"\n{'='*60}\n"
        report += f"测试报告\n"
        report += f"{'='*60}\n"
        report += f"执行时间: {execution_time:.2f} 秒\n"
        report += f"测试用例总数: {result.testsRun}\n"
        report += f"通过: {result.testsRun - len(result.failures) - len(result.errors)}\n"
        report += f"失败: {len(result.failures)}\n"
        report += f"错误: {len(result.errors)}\n"
        report += f"{'='*60}\n"
        
        if result.failures:
            report += "\n失败的测试用例:\n"
            for i, (test, err) in enumerate(result.failures, 1):
                report += f"{i}. {test}\n"
                report += f"   错误信息: {err[:100]}...\n"
        
        if result.errors:
            report += "\n错误的测试用例:\n"
            for i, (test, err) in enumerate(result.errors, 1):
                report += f"{i}. {test}\n"
                report += f"   错误信息: {err[:100]}...\n"
        
        report += f"{'='*60}\n"
        
        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(report)
            print(f"测试报告已保存到: {output_file}")
        else:
            print(report)
    
    elif output_format == 'html':
        # 生成HTML报告
        try:
            from htmltestrunner import HTMLTestRunner
            
            if not output_file:
                output_file = f"test_report_{time.strftime('%Y%m%d_%H%M%S')}.html"
            
            # 重新加载测试套件
            test_loader = unittest.TestLoader()
            test_suite = test_loader.discover('tests', pattern='test_*.py')
            
            with open(output_file, 'w', encoding='utf-8') as f:
                runner = HTMLTestRunner(
                    stream=f,
                    title='项目测试报告',
                    description='基于任务、动态、用户、note模块的自动测试'
                )
                runner.run(test_suite)
            
            print(f"HTML测试报告已生成: {output_file}")
        except ImportError:
            print("错误: 缺少htmltestrunner模块，请先安装: pip install htmltestrunner")
            # 回退到文本报告
            generate_report(result, execution_time, 'text', output_file)

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='运行项目测试脚本')
    parser.add_argument('--format', choices=['text', 'html'], default='text',
                       help='测试报告格式 (默认: text)')
    parser.add_argument('--output', type=str, default=None,
                       help='测试报告输出文件路径')
    parser.add_argument('--module', type=str, default=None,
                       help='指定测试模块 (例如: tasks, mood, user, note)')
    
    args = parser.parse_args()
    
    if args.module:
        # 运行指定模块的测试
        test_module = f"tests.test_{args.module}"
        try:
            __import__(test_module)
            module = __import__(test_module, fromlist=['*'])
            test_suite = unittest.TestLoader().loadTestsFromModule(module)
            
            start_time = time.time()
            runner = TextTestRunner(verbosity=2)
            result = runner.run(test_suite)
            end_time = time.time()
            
            generate_report(result, end_time - start_time, args.format, args.output)
            
            if not result.wasSuccessful():
                exit(1)
        except ImportError:
            print(f"错误: 找不到测试模块 '{test_module}'")
            exit(1)
    else:
        # 运行所有测试
        success = run_all_tests(args.format, args.output)
        if not success:
            exit(1)

if __name__ == '__main__':
    main()

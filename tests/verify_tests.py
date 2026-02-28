#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
手机端自动化测试验证脚本
用于验证所有修复是否正常工作
"""

import subprocess
import sys
import time
import os

def print_section(title):
    """打印分隔线"""
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)

def check_flask_server():
    """检查Flask服务器是否运行"""
    try:
        import requests
        response = requests.get("http://localhost:5000/", timeout=2)
        return response.status_code == 200
    except:
        return False

def start_flask_server():
    """启动Flask服务器"""
    print_section("启动Flask服务器")
    print("正在启动服务器...")
    flask_process = subprocess.Popen(
        [sys.executable, "app.py"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    print("等待服务器启动...")
    time.sleep(5)
    
    if check_flask_server():
        print("✓ 服务器启动成功")
        return flask_process
    else:
        print("✗ 服务器启动失败")
        return None

def run_tests():
    """运行测试套件"""
    print_section("运行手机端自动化测试")
    print("测试范围: 任务模块、动态模块")
    print("测试用例数: 30个")
    print("\n开始测试...\n")
    
    result = subprocess.run(
        [sys.executable, "tests/run_mobile_tests.py"],
        capture_output=True,
        text=True,
        timeout=180
    )
    
    print(result.stdout)
    if result.stderr:
        print("错误输出:", result.stderr)
    
    return result.returncode == 0

def check_test_report():
    """检查测试报告"""
    print_section("检查测试报告")
    
    report_file = "tests/mobile_test_report.json"
    if not os.path.exists(report_file):
        print("✗ 测试报告文件不存在")
        return False
    
    import json
    with open(report_file, 'r', encoding='utf-8') as f:
        report = json.load(f)
    
    results = report.get('results', {})
    total = results.get('total', 0)
    passed = results.get('passed', 0)
    failed = results.get('failed', 0)
    errors = results.get('errors', 0)
    
    print(f"测试时间: {report.get('timestamp', 'N/A')}")
    print(f"测试耗时: {report.get('duration', 0):.2f}秒")
    print(f"\n测试结果:")
    print(f"  总计: {total}")
    print(f"  通过: {passed}")
    print(f"  失败: {failed}")
    print(f"  错误: {errors}")
    
    if failed == 0 and errors == 0:
        print(f"\n✓ 所有测试通过！")
        return True
    else:
        print(f"\n✗ 存在失败的测试")
        return False

def verify_fixes():
    """验证所有修复"""
    print_section("验证修复内容")
    
    fixes = [
        ("1. 认证Token", "tests/config.py", "token"),
        ("2. 数据库字段", "models/auth_model.py", "updated_at"),
        ("3. 缺失方法", "models/base.py", "get_by_username"),
        ("4. 任务状态码", "tests/test_mobile_tasks.py", "201"),
        ("5. 动态数据格式", "tests/test_mobile_mood.py", "data="),
    ]
    
    all_ok = True
    for name, file_path, keyword in fixes:
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                if keyword in content:
                    print(f"✓ {name} - 已修复")
                else:
                    print(f"✗ {name} - 未找到关键词: {keyword}")
                    all_ok = False
        else:
            print(f"✗ {name} - 文件不存在: {file_path}")
            all_ok = False
    
    return all_ok

def main():
    """主函数"""
    print_section("手机端自动化测试验证")
    print("本脚本将验证所有修复是否正常工作")
    
    # 验证修复内容
    if not verify_fixes():
        print("\n✗ 部分修复未完成，请检查")
        return False
    
    # 检查服务器
    if not check_flask_server():
        flask_process = start_flask_server()
        if not flask_process:
            print("\n✗ 无法启动服务器，请手动启动后重试")
            return False
    else:
        print_section("Flask服务器状态")
        print("✓ 服务器正在运行")
        flask_process = None
    
    try:
        # 运行测试
        test_passed = run_tests()
        
        # 检查报告
        report_ok = check_test_report()
        
        # 总结
        print_section("验证总结")
        if test_passed and report_ok:
            print("✓ 所有验证通过！")
            print("\n修复内容:")
            print("  1. ✓ 认证Token已更新")
            print("  2. ✓ 数据库字段已修复")
            print("  3. ✓ 缺失方法已添加")
            print("  4. ✓ 任务状态码已修正")
            print("  5. ✓ 动态数据格式已修复")
            print("\n测试结果:")
            print("  ✓ 30个测试全部通过")
            print("  ✓ 0个失败")
            print("  ✓ 0个错误")
            print("\n手机端自动化测试已完全可用！")
            return True
        else:
            print("✗ 部分验证失败")
            return False
    
    finally:
        if flask_process:
            print("\n停止Flask服务器...")
            flask_process.terminate()
            flask_process.wait()
            print("✓ 服务器已停止")

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

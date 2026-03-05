#!/usr/bin/env python3
"""执行AI机器人SQL脚本"""

from config.database import BaseMySql

def execute_sql_file(file_path):
    """执行SQL文件中的语句"""
    db = BaseMySql()
    
    with open(file_path, 'r', encoding='utf-8') as f:
        sql_content = f.read()
    
    # 分割SQL语句
    sql_statements = sql_content.split(';')
    
    for sql in sql_statements:
        sql = sql.strip()
        if sql and not sql.startswith('--'):
            try:
                db.execute(sql)
                print(f'✓ 执行成功: {sql[:50]}...')
            except Exception as e:
                print(f'✗ 执行失败: {sql[:50]}... 错误: {e}')

if __name__ == '__main__':
    execute_sql_file('database/ai_robot.sql')
    print("AI机器人数据库表创建完成！")
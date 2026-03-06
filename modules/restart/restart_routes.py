from flask import Blueprint, request, jsonify, render_template
import subprocess
import sys
import os
import logging

restart_bp = Blueprint('restart', __name__)

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 宝塔面板项目名称配置
BAOTA_PROJECT_NAME = 'mood'  # 请根据宝塔面板中的实际项目名称修改

# 宝塔面板配置
BT_PYTHON = 'btpython'
BT_RESTART_SCRIPT = '/www/server/panel/script/restart_project.py'

def restart_with_baota():
    """使用宝塔btpython执行重启脚本 - 尝试不同参数组合"""
    
    # 方法1: 传递两个参数（项目名称 + 空字符串）
    logger.info(f"方法1: 尝试传递两个参数")
    try:
        result = subprocess.run(
            [BT_PYTHON, BT_RESTART_SCRIPT, BAOTA_PROJECT_NAME, ''],
            capture_output=True,
            text=True,
            timeout=30
        )
        logger.info(f"方法1结果: stdout={result.stdout}, stderr={result.stderr}, returncode={result.returncode}")
        
        if result.returncode == 0 and '参数传递错误' not in result.stdout and '无法执行' not in result.stdout:
            return {
                'success': True,
                'method': 'two_args',
                'output': result.stdout,
                'returncode': result.returncode
            }
    except Exception as e:
        logger.error(f"方法1失败: {str(e)}")
    
    # 方法2: 传递两个参数（项目名称 + 'python'）
    logger.info(f"方法2: 尝试传递项目名称和python")
    try:
        result = subprocess.run(
            [BT_PYTHON, BT_RESTART_SCRIPT, BAOTA_PROJECT_NAME, 'python'],
            capture_output=True,
            text=True,
            timeout=30
        )
        logger.info(f"方法2结果: stdout={result.stdout}, stderr={result.stderr}, returncode={result.returncode}")
        
        if result.returncode == 0 and '参数传递错误' not in result.stdout and '无法执行' not in result.stdout:
            return {
                'success': True,
                'method': 'project_python',
                'output': result.stdout,
                'returncode': result.returncode
            }
    except Exception as e:
        logger.error(f"方法2失败: {str(e)}")
    
    # 方法3: 不传递任何参数
    logger.info(f"方法3: 尝试不传递参数")
    try:
        result = subprocess.run(
            [BT_PYTHON, BT_RESTART_SCRIPT],
            capture_output=True,
            text=True,
            timeout=30
        )
        logger.info(f"方法3结果: stdout={result.stdout}, stderr={result.stderr}, returncode={result.returncode}")
        
        if result.returncode == 0 and '参数传递错误' not in result.stdout and '无法执行' not in result.stdout:
            return {
                'success': True,
                'method': 'no_args',
                'output': result.stdout,
                'returncode': result.returncode
            }
    except Exception as e:
        logger.error(f"方法3失败: {str(e)}")
    
    # 方法4: 只传递项目名称
    logger.info(f"方法4: 尝试只传递项目名称")
    try:
        result = subprocess.run(
            [BT_PYTHON, BT_RESTART_SCRIPT, BAOTA_PROJECT_NAME],
            capture_output=True,
            text=True,
            timeout=30
        )
        logger.info(f"方法4结果: stdout={result.stdout}, stderr={result.stderr}, returncode={result.returncode}")
        
        if result.returncode == 0 and '参数传递错误' not in result.stdout and '无法执行' not in result.stdout:
            return {
                'success': True,
                'method': 'one_arg',
                'output': result.stdout,
                'returncode': result.returncode
            }
    except Exception as e:
        logger.error(f"方法4失败: {str(e)}")
    
    # 所有方法都失败
    logger.error("所有重启方法都失败")
    return {
        'success': False,
        'error': '所有重启方法都失败，请检查宝塔面板配置',
        'suggestion': '请检查宝塔面板中的项目名称是否正确，当前配置为: ' + BAOTA_PROJECT_NAME
    }

@restart_bp.route('/restart_management.html')
def restart_management():
    """重启管理页面"""
    return render_template('restart_management.html')

# 允许跨域请求
@restart_bp.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
    # 确保返回JSON格式
    response.headers.add('Content-Type', 'application/json')
    return response

@restart_bp.route('/restart', methods=['POST', 'GET', 'OPTIONS'])
def restart_app():
    """重启Flask应用 app.py"""
    
    # 处理OPTIONS预检请求
    if request.method == 'OPTIONS':
        return jsonify({'code': 0, 'message': 'success'})
    
    # 安全验证
    password = request.args.get('password') or request.form.get('password')
    if password != 'moodrestar':
        logger.warning(f"未授权访问尝试，密码: {password}")
        return jsonify({
            'code': 401,
            'message': '未授权访问',
            'data': None
        }), 401
    
    # 获取项目根目录
    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_dir = os.path.dirname(os.path.dirname(current_dir))
    
    logger.info(f"项目目录: {project_dir}")
    
    try:
        # 检查是否在宝塔环境中
        is_baota_env = os.path.exists(BT_RESTART_SCRIPT)
        
        if is_baota_env:
            logger.info("检测到宝塔环境")
            
            # 使用宝塔重启
            baota_result = restart_with_baota()
            
            if baota_result['success']:
                # 等待一段时间让应用重启
                import time
                time.sleep(3)
                
                return jsonify({
                    'code': 0,
                    'message': f'应用重启成功（宝塔方式 - {baota_result["method"]}）',
                    'data': {
                        'status': 'restarted',
                        'method': f'baota_{baota_result["method"]}',
                        'project_name': BAOTA_PROJECT_NAME,
                        'app_file': 'app.py',
                        'output': baota_result['output'],
                        'returncode': baota_result['returncode']
                    }
                })
            else:
                return jsonify({
                    'code': 500,
                    'message': '宝塔重启失败',
                    'data': {
                        'error': baota_result.get('error'),
                        'suggestion': baota_result.get('suggestion')
                    }
                }), 500
        else:
            # 本地开发环境重启方式
            logger.info("使用本地开发环境重启方式")
            
            # 停止当前运行的Flask进程
            if sys.platform == 'win32':
                logger.info("停止Python进程...")
                result = subprocess.run(['taskkill', '/F', '/IM', 'python.exe'], 
                                     capture_output=True, text=True)
                logger.info(f"停止进程结果: {result.stdout} {result.stderr}")
            else:
                logger.info("停止app.py进程...")
                result = subprocess.run(['pkill', '-f', 'app.py'], 
                                     capture_output=True, text=True)
                logger.info(f"停止进程结果: {result.stdout} {result.stderr}")
            
            # 等待一下让进程完全停止
            import time
            time.sleep(2)
            
            # 启动Flask应用
            app_file = os.path.join(project_dir, 'app.py')
            logger.info(f"启动应用: {app_file}")
            
            if sys.platform == 'win32':
                subprocess.Popen([sys.executable, app_file], 
                              creationflags=subprocess.CREATE_NEW_CONSOLE)
            else:
                subprocess.Popen([sys.executable, app_file])
            
            logger.info("应用启动命令已执行")
            
            # 等待一段时间让应用启动
            time.sleep(3)
            
            return jsonify({
                'code': 0,
                'message': '应用重启成功（本地方式）',
                'data': {
                    'status': 'restarted',
                    'method': 'local',
                    'app_file': 'app.py',
                    'project_dir': project_dir
                }
            })
        
    except Exception as e:
        logger.error(f"重启失败: {str(e)}", exc_info=True)
        return jsonify({
            'code': 500,
            'message': f'重启失败: {str(e)}',
            'data': None
        }), 500

@restart_bp.route('/restart-status', methods=['GET'])
def get_status():
    """获取重启服务状态"""
    try:
        # 获取项目根目录
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_dir = os.path.dirname(os.path.dirname(current_dir))
        
        # 检查是否在宝塔环境中
        is_baota_env = os.path.exists(BT_RESTART_SCRIPT)
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'status': 'running',
                'restart_service': 'available',
                'project_dir': project_dir,
                'environment': 'baota' if is_baota_env else 'local',
                'app_file': 'app.py',
                'baota_project_name': BAOTA_PROJECT_NAME,
                'baota_python': BT_PYTHON,
                'baota_script': BT_RESTART_SCRIPT,
                'endpoints': {
                    'restart': '/restart?password=moodrestar',
                    'status': '/restart-status',
                    'management': '/restart_management.html'
                }
            }
        })
    except Exception as e:
        logger.error(f"获取状态失败: {str(e)}", exc_info=True)
        return jsonify({
            'code': 500,
            'message': f'获取状态失败: {str(e)}',
            'data': None
        }), 500

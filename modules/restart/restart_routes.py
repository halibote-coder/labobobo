from flask import Blueprint, request, jsonify, render_template
import subprocess
import sys
import os
import logging
import time

restart_bp = Blueprint('restart', __name__)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def get_current_app_file():
    """获取当前运行的Flask应用文件"""
    try:
        if len(sys.argv) > 0:
            script_path = sys.argv[0]
            script_name = os.path.basename(script_path)
            logger.info(f"当前脚本: {script_name}")
            
            if 'app-prod.py' in script_name:
                return 'app-prod.py'
            elif 'app1.py' in script_name:
                return 'app1.py'
            elif 'app.py' in script_name:
                return 'app.py'
        
        logger.warning("无法确定当前应用文件，默认使用 app.py")
        return 'app.py'
    except Exception as e:
        logger.error(f"获取当前应用文件失败: {str(e)}")
        return 'app.py'


def _perform_restart(target_app: str, environment: str = 'development'):
    """
    执行应用重启的核心逻辑
    
    Args:
        target_app: 目标应用文件名（如 'app.py'）
        environment: 环境标识（'development' 或 'production'）
    
    Returns:
        dict: 重启结果，包含状态、方法、环境等信息
    """
    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_dir = os.path.dirname(os.path.dirname(current_dir))
    project_name = os.path.basename(project_dir)
    
    logger.info(f"开始重启应用 - 目标: {target_app}, 环境: {environment}, 项目: {project_name}")
    
    bt_python = '/www/server/panel/pyenv/bin/python'
    bt_restart_script = '/www/server/panel/script/restart_project.py'
    
    if os.path.exists(bt_python) and os.path.exists(bt_restart_script):
        logger.info("检测到宝塔环境，使用宝塔重启方式")
        
        try:
            result = subprocess.run(
                [bt_python, bt_restart_script, project_name],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            logger.info(f"宝塔重启结果: {result.stdout}")
            if result.stderr:
                logger.warning(f"宝塔重启警告: {result.stderr}")
            
            return {
                'status': 'restarted',
                'method': 'baota',
                'environment': environment,
                'target_app': target_app,
                'project_name': project_name,
                'output': result.stdout
            }
        except subprocess.TimeoutExpired:
            logger.error("宝塔重启脚本执行超时")
            raise Exception("宝塔重启脚本执行超时")
        except Exception as e:
            logger.error(f"宝塔重启失败: {str(e)}")
            raise
    
    else:
        logger.info("使用本地开发环境重启方式")
        
        if sys.platform == 'win32':
            logger.info("停止Python进程...")
            result = subprocess.run(['taskkill', '/F', '/IM', 'python.exe'], 
                                 capture_output=True, text=True)
            logger.info(f"停止进程结果: {result.stdout} {result.stderr}")
        else:
            logger.info(f"停止{target_app}进程...")
            result = subprocess.run(['pkill', '-f', target_app], 
                                 capture_output=True, text=True)
            logger.info(f"停止进程结果: {result.stdout} {result.stderr}")
        
        time.sleep(2)
        
        app_file = os.path.join(project_dir, target_app)
        logger.info(f"启动应用: {app_file}")
        
        try:
            if sys.platform == 'win32':
                subprocess.Popen([sys.executable, app_file], 
                              creationflags=subprocess.CREATE_NEW_CONSOLE)
            else:
                subprocess.Popen([sys.executable, app_file])
            
            logger.info("应用启动命令已执行")
            
            return {
                'status': 'restarted',
                'method': 'local',
                'environment': environment,
                'target_app': target_app,
                'project_dir': project_dir,
                'app_file': app_file
            }
        except Exception as e:
            logger.error(f"启动应用失败: {str(e)}")
            raise


def _verify_password(password: str) -> bool:
    """验证重启密码"""
    return password == 'moodrestar'


def _build_restart_response(result: dict, env_name: str) -> tuple:
    """
    构建重启响应
    
    Args:
        result: 重启结果字典
        env_name: 环境名称（如 '开发环境'、'生产环境'）
    
    Returns:
        tuple: (response_dict, status_code)
    """
    method_text = '宝塔面板' if result['method'] == 'baota' else '本地方式'
    message = f'{env_name}重启成功（{method_text}方式）'
    
    return {
        'code': 0,
        'message': message,
        'data': result
    }, 200


def _handle_restart_request(env_type: str):
    """
    处理重启请求的通用逻辑
    
    Args:
        env_type: 环境类型（'dev' 或 'prod'）
    """
    if request.method == 'OPTIONS':
        return jsonify({'code': 0, 'message': 'success'})
    
    password = request.args.get('password') or request.form.get('password')
    if not _verify_password(password):
        logger.warning(f"未授权访问尝试，密码: {password}")
        return jsonify({
            'code': 401,
            'message': '未授权访问',
            'data': None
        }), 401
    
    if env_type == 'dev':
        target_app = get_current_app_file()
        environment = 'development'
        env_name = '开发环境'
    else:
        target_app = 'app.py'
        environment = 'production'
        env_name = '生产环境'
    
    logger.info(f"重启请求 - 环境: {env_name}, 目标应用: {target_app}")
    
    try:
        result = _perform_restart(target_app, environment)
        return _build_restart_response(result, env_name)
        
    except Exception as e:
        logger.error(f"重启失败: {str(e)}", exc_info=True)
        return jsonify({
            'code': 500,
            'message': f'重启失败: {str(e)}',
            'data': None
        }), 500


@restart_bp.route('/restart_management.html')
def restart_management():
    """重启管理页面"""
    return render_template('restart_management.html')


@restart_bp.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
    return response


@restart_bp.route('/restart', methods=['POST', 'GET', 'OPTIONS'])
def restart_app():
    """通过HTTP请求重启Flask应用 - 智能检测当前应用"""
    return _handle_restart_request('dev')


@restart_bp.route('/restart-prod', methods=['POST', 'GET', 'OPTIONS'])
def restart_prod_app():
    """强制重启生产环境Flask应用"""
    return _handle_restart_request('prod')


@restart_bp.route('/restart-status', methods=['GET'])
def get_status():
    """获取重启服务状态"""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_dir = os.path.dirname(os.path.dirname(current_dir))
    
    bt_python = '/www/server/panel/pyenv/bin/python'
    is_baota_env = os.path.exists(bt_python)
    
    current_app = get_current_app_file()
    
    return jsonify({
        'code': 0,
        'message': 'success',
        'data': {
            'status': 'running',
            'restart_service': 'available',
            'project_dir': project_dir,
            'environment': 'baota' if is_baota_env else 'local',
            'current_app': current_app,
            'endpoints': {
                'restart_dev': '/restart?password=moodrestar',
                'restart_prod': '/restart-prod?password=moodrestar',
                'status': '/restart-status',
                'management': '/restart_management.html'
            }
        }
    })

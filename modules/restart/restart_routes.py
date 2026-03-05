from flask import Blueprint, request, jsonify, render_template
import subprocess
import sys
import os
import logging

restart_bp = Blueprint('restart', __name__)

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def get_current_app_file():
    """获取当前运行的Flask应用文件"""
    try:
        # 从sys.argv获取当前运行的文件
        if len(sys.argv) > 0:
            script_path = sys.argv[0]
            script_name = os.path.basename(script_path)
            logger.info(f"当前脚本: {script_name}")
            
            # 检测运行的是哪个应用文件
            if 'app-prod.py' in script_name:
                return 'app-prod.py'
            elif 'app1.py' in script_name:
                return 'app1.py'
            elif 'app.py' in script_name:
                return 'app.py'
        
        # 默认返回 app.py
        logger.warning("无法确定当前应用文件，默认使用 app.py")
        return 'app.py'
    except Exception as e:
        logger.error(f"获取当前应用文件失败: {str(e)}")
        return 'app.py'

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
    return response

@restart_bp.route('/restart', methods=['POST', 'GET', 'OPTIONS'])
def restart_app():
    """通过HTTP请求重启Flask应用 - 智能检测当前应用"""
    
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
    
    # 智能检测当前运行的应用
    current_app = get_current_app_file()
    logger.info(f"当前运行的应用: {current_app}")
    
    try:
        # 检查是否在宝塔环境中
        bt_python = '/www/server/panel/pyenv/bin/python'
        bt_restart_script = '/www/server/panel/script/restart_project.py'
        
        if os.path.exists(bt_python) and os.path.exists(bt_restart_script):
            # 使用宝塔面板的重启方式
            logger.info("检测到宝塔环境，使用宝塔重启方式")
            
            # 从项目目录获取项目名称
            project_name = os.path.basename(project_dir)
            logger.info(f"项目名称: {project_name}")
            
            # 执行宝塔重启脚本
            result = subprocess.run(
                [bt_python, bt_restart_script, project_name],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            logger.info(f"宝塔重启结果: {result.stdout}")
            if result.stderr:
                logger.warning(f"宝塔重启警告: {result.stderr}")
            
            return jsonify({
                'code': 0,
                'message': '应用重启成功（宝塔方式）',
                'data': {
                    'status': 'restarted',
                    'method': 'baota',
                    'current_app': current_app,
                    'project_name': project_name,
                    'output': result.stdout
                }
            })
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
                logger.info(f"停止{current_app}进程...")
                result = subprocess.run(['pkill', '-f', current_app], 
                                     capture_output=True, text=True)
                logger.info(f"停止进程结果: {result.stdout} {result.stderr}")
            
            # 等待一下让进程完全停止
            import time
            time.sleep(2)
            
            # 启动Flask应用
            app_file = os.path.join(project_dir, current_app)
            logger.info(f"启动应用: {app_file}")
            
            if sys.platform == 'win32':
                subprocess.Popen([sys.executable, app_file], 
                              creationflags=subprocess.CREATE_NEW_CONSOLE)
            else:
                subprocess.Popen([sys.executable, app_file])
            
            logger.info("应用启动命令已执行")
            
            return jsonify({
                'code': 0,
                'message': f'应用重启成功（本地方式）',
                'data': {
                    'status': 'restarted',
                    'method': 'local',
                    'current_app': current_app,
                    'project_dir': project_dir,
                    'app_file': app_file
                }
            })
        
    except Exception as e:
        logger.error(f"重启失败: {str(e)}", exc_info=True)
        return jsonify({
            'code': 500,
            'message': f'重启失败: {str(e)}',
            'data': None
        }), 500

@restart_bp.route('/restart-prod', methods=['POST', 'GET', 'OPTIONS'])
def restart_prod_app():
    """强制重启生产环境Flask应用"""
    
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
        bt_python = '/www/server/panel/pyenv/bin/python'
        bt_restart_script = '/www/server/panel/script/restart_project.py'
        
        if os.path.exists(bt_python) and os.path.exists(bt_restart_script):
            # 使用宝塔面板的重启方式
            logger.info("检测到宝塔环境，使用宝塔重启方式")
            
            # 从项目目录获取项目名称
            project_name = os.path.basename(project_dir)
            logger.info(f"项目名称: {project_name}")
            
            # 执行宝塔重启脚本
            result = subprocess.run(
                [bt_python, bt_restart_script, project_name],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            logger.info(f"宝塔重启结果: {result.stdout}")
            if result.stderr:
                logger.warning(f"宝塔重启警告: {result.stderr}")
            
            return jsonify({
                'code': 0,
                'message': '生产环境应用重启成功（宝塔方式）',
                'data': {
                    'status': 'restarted',
                    'method': 'baota',
                    'project_name': project_name,
                    'environment': 'production',
                    'output': result.stdout
                }
            })
        else:
            # 本地开发环境重启方式
            logger.info("使用本地开发环境重启方式")
            
            # 生产环境使用 app.py
            target_app = 'app.py'
            
            # 停止当前运行的Flask进程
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
            
            # 等待一下让进程完全停止
            import time
            time.sleep(2)
            
            # 启动生产环境Flask应用
            app_file = os.path.join(project_dir, target_app)
            logger.info(f"启动生产环境应用: {app_file}")
            
            if sys.platform == 'win32':
                subprocess.Popen([sys.executable, app_file], 
                              creationflags=subprocess.CREATE_NEW_CONSOLE)
            else:
                subprocess.Popen([sys.executable, app_file])
            
            logger.info("生产环境应用启动命令已执行")
            
            return jsonify({
                'code': 0,
                'message': '生产环境应用重启成功（本地方式）',
                'data': {
                    'status': 'restarted',
                    'method': 'local',
                    'target_app': target_app,
                    'project_dir': project_dir,
                    'environment': 'production',
                    'app_file': app_file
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
    # 获取项目根目录
    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_dir = os.path.dirname(os.path.dirname(current_dir))
    
    # 检查是否在宝塔环境中
    bt_python = '/www/server/panel/pyenv/bin/python'
    is_baota_env = os.path.exists(bt_python)
    
    # 获取当前运行的应用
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

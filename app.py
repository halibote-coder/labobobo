from flask import Flask, render_template, Blueprint, send_from_directory, Response
from flask_cors import CORS
import os
from dotenv import load_dotenv

from modules.web.auth.auth_routes import bp as auth_bp
from modules.web.task.task_routes import bp as tasklist_bp, api_bp as tasks_api_bp
from modules.web.onenote.onenote_routes import bp as onenote_bp
from modules.web.mood.mood_routes import bp as mood_bp
from modules.web.friends.friends_routes import bp as friends_bp
from modules.web.user.user_routes import bp as user_bp
from modules.web.messages.messages_routes import bp as messages_bp
from modules.web.shop.shop_routes import bp as shop_bp
from modules.web.achievements.achievements_routes import bp as achievements_bp
from modules.web.employee.employee_routes import bp as employee_bp


from modules.mobile.mobile_auth.mobile_auth_routes import bp as mobileauth_bp
from modules.mobile.mobile_user.mobile_user_routes import bp as mobileuser_bp
from modules.mobile.mobile_friends.mobile_friends_routes import bp as mobilefriends_bp
from modules.mobile.mobile_messages.mobile_messages_routes import bp as mobilemessages_bp
from modules.mobile.mobile_tasks.mobile_tasks_routes import bp as mobiletasks_bp
from modules.mobile.mobile_mood.mobile_mood_routes import bp as mobilemood_bp
from modules.mobile.mobile_ad.mobile_ad_routes import bp as mobile_ad_bp
from modules.mobile.mobile_services.mobile_services_routes import bp as mobile_services_bp
from modules.mobile.mobile_favorites.mobile_favorites_routes import bp as mobile_favorites_bp
from modules.mobile.mobile_comments.mobile_comments_routes import bp as mobile_comments_bp
from modules.mobile.mobile_browsing_history.mobile_browsing_history_routes import bp as mobile_browsing_history_bp
from modules.mobile.mobile_app_version.mobile_app_version_routes import bp as mobile_app_version_bp
from modules.mobile.mobile_payment.mobile_payment_routes import bp as mobile_payment_bp
from modules.mobile.mobile_feedback.mobile_feedback_routes import bp as mobile_feedback_bp

from modules.admin.admin_auth.admin_auth_routes import bp as admin_auth_bp
from modules.admin.admin_dashboard.admin_dashboard_routes import bp as admin_bp
from modules.admin.admin_users.admin_users_routes import bp as admin_users_bp
from modules.admin.admin_tasks.admin_tasks_routes import bp as admin_tasks_bp
from modules.admin.admin_moods.admin_moods_routes import bp as admin_moods_bp
from modules.admin.admin_admins.admin_admins_routes import bp as admin_admins_bp
from modules.admin.admin_advertisement.admin_advertisement_routes import bp as admin_advertisement_bp

from modules.shared.wechatapi.wechatapi_routes import bp as wechatapi_bp
from modules.shared.product.product_routes import bp as product_bp
from modules.shared.index.index_routes import bp as index_bp
from modules.shared.weuser.weuser_routes import bp as weuser_bp
from modules.shared.api.api_routes import bp as api_bp
from modules.shared.ai_robot.ai_robot_routes import ai_robot_bp
from modules.shared.robot_users.robot_users_routes import robot_users_bp
from modules.shared.robot_users.robot_nn_routes import robot_nn_bp
from modules.shared.robot_users.robot_advanced_ai_routes import advanced_ai_routes as robot_advanced_ai_bp
from modules.shared.robot_users.robot_phase2_routes import phase2_routes as robot_phase2_bp
from modules.shared.robot_users.robot_phase3_routes import phase3_routes as robot_phase3_bp

from modules.web.feedback.feedback_routes import bp as feedback_bp
from modules.web.employee_admin.employee_admin_routes import bp as employee_admin_bp
from modules.web.product_long_image.product_long_image_routes import bp as product_long_image_bp

# from modules.restart.restart_routes import restart_bp

from config import DEBUG, SECRET_KEY, DEV_DEBUG

load_dotenv()


def create_app():
    """应用工厂函数"""
    app = Flask(__name__, 
                template_folder='templates', 
                static_folder='static', 
                static_url_path='/static')
    
    app.config['DEBUG'] = DEBUG
    app.config['SECRET_KEY'] = SECRET_KEY

    CORS(app, supports_credentials=True)

    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', SECRET_KEY)
    app.config['WECHAT_APPID'] = os.getenv('WECHAT_APPID', 'wx28148b9a6a58625a')
    app.config['WECHAT_SECRET'] = os.getenv('WECHAT_SECRET', 'c8d03c328cbb0d6fc39a1de31a0aef87')
    app.config['JWT_SECRET'] = os.getenv('JWT_SECRET', 'your-jwt-secret-key')
    app.config['TOKEN_EXPIRY'] = 24 * 3600
    app.config['REFRESH_TOKEN_EXPIRY'] = 7 * 24 * 3600
    
    from werkzeug.middleware.proxy_fix import ProxyFix
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)
    
    @app.route('/uploads/<path:filename>')
    def serve_uploads(filename):
        """提供 uploads 目录的静态文件服务"""
        uploads_folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
        full_path = os.path.join(uploads_folder, filename)
        
        if not os.path.exists(full_path):
            return 'File not found', 404
        
        try:
            with open(full_path, 'rb') as f:
                file_content = f.read()
            
            ext = os.path.splitext(filename)[1].lower()
            mime_types = {
                '.jpg': 'image/jpeg',
                '.jpeg': 'image/jpeg',
                '.png': 'image/png',
                '.gif': 'image/gif',
                '.bmp': 'image/bmp',
                '.webp': 'image/webp'
            }
            
            content_type = mime_types.get(ext, 'application/octet-stream')
            response = Response(file_content, mimetype=content_type)
            response.headers['Cache-Control'] = 'public, max-age=31536000'
            
            return response
            
        except Exception as e:
            return f'Error: {str(e)}', 500
    
    @app.route('/test-images')
    def test_images():
        """测试图片路径"""
        return render_template('test_images.html',
                               title='图片路径测试')

    

    @app.route('/robot_users/control')
    def robot_users_control():
        """机器人用户控制面板"""
        return render_template('robot_users_control.html',
                               title='机器人用户管理')

    @app.context_processor
    def utility_processor():
        from common.utils.formatters import format_price, truncate_text
        return dict(
            format_price=format_price,
            truncate_text=truncate_text
        )

    @app.errorhandler(404)
    def page_not_found(error):
        return render_template('404.html',
                               title='页面不存在',
                               message='抱歉，您访问的页面不存在'), 404

    @app.errorhandler(500)
    def internal_error(error):
        return render_template('error.html',
                               title='服务器错误',
                               message='抱歉，服务器内部发生错误'), 500

    app.register_blueprint(index_bp)
    app.register_blueprint(wechatapi_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(tasklist_bp)
    app.register_blueprint(tasks_api_bp)
    app.register_blueprint(onenote_bp)
    app.register_blueprint(mood_bp)

    app.register_blueprint(mobilemood_bp)
    app.register_blueprint(mobileauth_bp)
    app.register_blueprint(mobilefriends_bp)
    app.register_blueprint(mobileuser_bp)
    app.register_blueprint(mobilemessages_bp)
    app.register_blueprint(mobiletasks_bp)
    app.register_blueprint(friends_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(achievements_bp)
    app.register_blueprint(messages_bp)
    app.register_blueprint(shop_bp)
    app.register_blueprint(employee_bp)
    app.register_blueprint(employee_admin_bp)
    app.register_blueprint(mobile_ad_bp)
    app.register_blueprint(mobile_services_bp)
    app.register_blueprint(mobile_favorites_bp)
    app.register_blueprint(mobile_comments_bp)
    app.register_blueprint(mobile_browsing_history_bp)
    app.register_blueprint(mobile_app_version_bp)
    app.register_blueprint(mobile_payment_bp)
    app.register_blueprint(mobile_feedback_bp)
    app.register_blueprint(product_bp)
    app.register_blueprint(weuser_bp)
    app.register_blueprint(api_bp)
    app.register_blueprint(feedback_bp)
    app.register_blueprint(product_long_image_bp)
    app.register_blueprint(ai_robot_bp)
    app.register_blueprint(robot_users_bp)
    app.register_blueprint(robot_nn_bp)
    app.register_blueprint(robot_advanced_ai_bp)
    app.register_blueprint(robot_phase2_bp)
    app.register_blueprint(robot_phase3_bp)
    # app.register_blueprint(restart_bp)

    app.register_blueprint(admin_bp)
    app.register_blueprint(admin_auth_bp)
    app.register_blueprint(admin_tasks_bp)
    app.register_blueprint(admin_moods_bp)
    app.register_blueprint(admin_users_bp)
    app.register_blueprint(admin_admins_bp)
    app.register_blueprint(admin_advertisement_bp)

    return app


if __name__ == '__main__':
    print('Starting Flask application...')
    app = create_app()
    print('Flask app created, starting server...')
    print('Server will run on http://127.0.0.1:5000')
    
    try:
        app.run(debug=True, host='127.0.0.1', port=5000, use_reloader=False)
    except Exception as e:
        print(f'Error running server: {e}')
        import traceback
        traceback.print_exc()

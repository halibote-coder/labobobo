from flask import Flask, render_template

from backend.admin import app as admin_bp
from backend.admin_api import app as admin_api_bp
from backend.admin_auth import app as admin_auth_bp
from backend.admin_tasks import app as admin_tasks_bp
from backend.admin_moods import app as admin_moods_bp
from backend.admin_users import app as admin_users_bp
from backend.admin_admins import app as admin_admins_bp
from config import DEBUG, SECRET_KEY, DEV_DEBUG
from frontend.api import app as api_bp
from frontend.auth import app as auth_bp
from frontend.index import app as index_bp
from frontend.tasks import app as tasklist_bp
from frontend.wechatapi import app as wechatapi_bp
from frontend.onenote import app as onenote_bp
from frontend.weuser import app as weuser_bp
from frontend.mood import app as mood_bp
from frontend.mobilemood import app as mobilemood_bp
from frontend.mobileauth import app as mobileauth_bp
from frontend.mobilefriends import app as mobilefriends_bp
from frontend.mobileuser import app as mobileuser_bp
from frontend.mobilemessages import app as mobilemessages_bp
from frontend.mobiletasks import app as mobiletasks_bp
from frontend.friends import app as friends_bp
from frontend.user import app as user_bp
from frontend.feedback import app as feedback_bp
from frontend.achievements import app as achievements_bp
from frontend.shop import app as shop_bp
from frontend.shop_routes import shop_routes_bp
from frontend.messages import app as messages_bp
from frontend.employee import app as employee_bp
from frontend.employee_admin import app as employee_admin_bp
from backend.admin_advertisement import app as admin_advertisement_bp
from frontend.mobile_ad import app as mobile_ad_bp

from flask_cors import CORS
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()


def create_app():
    """应用工厂函数"""
    app = Flask(__name__)
    
    # 使用全局配置变量
    app.config['DEBUG'] = DEBUG
    app.config['SECRET_KEY'] = SECRET_KEY

    CORS(app, supports_credentials=True)

    # 配置
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', SECRET_KEY)
    app.config['WECHAT_APPID'] = os.getenv('WECHAT_APPID', 'wx28148b9a6a58625a')
    app.config['WECHAT_SECRET'] = os.getenv('WECHAT_SECRET', 'c8d03c328cbb0d6fc39a1de31a0aef87')
    app.config['JWT_SECRET'] = os.getenv('JWT_SECRET', 'your-jwt-secret-key')
    app.config['TOKEN_EXPIRY'] = 24 * 3600  # 24小时
    app.config['REFRESH_TOKEN_EXPIRY'] = 7 * 24 * 3600  # 7天


    # 注册蓝图
    app.register_blueprint(index_bp)
    app.register_blueprint(api_bp)
    app.register_blueprint(wechatapi_bp) #微信小程序API入口
    app.register_blueprint(auth_bp)
    app.register_blueprint(tasklist_bp)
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
    app.register_blueprint(feedback_bp)
    app.register_blueprint(achievements_bp)
    app.register_blueprint(messages_bp)

    app.register_blueprint(weuser_bp)

    app.register_blueprint(admin_bp)
    app.register_blueprint(admin_api_bp)
    app.register_blueprint(admin_auth_bp)
    app.register_blueprint(admin_tasks_bp)
    app.register_blueprint(admin_moods_bp)
    app.register_blueprint(admin_users_bp)
    app.register_blueprint(admin_admins_bp)

    # 注册商城蓝图
    app.register_blueprint(shop_bp)
    app.register_blueprint(shop_routes_bp)
    app.register_blueprint(employee_bp)
    app.register_blueprint(admin_advertisement_bp)
    app.register_blueprint(mobile_ad_bp)

    # 注册上下文处理器（使函数在所有模板中可用）
    @app.context_processor
    def utility_processor():
        from utils.helpers import format_price, truncate_text
        return dict(
            format_price=format_price,
            truncate_text=truncate_text
        )

    # 错误处理页面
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

    # 路由地图（用于测试）
    @app.route('/sitemap')
    def sitemap():
        """显示所有可访问的路由"""
        routes = []
        for rule in app.url_map.iter_rules():
            if rule.endpoint != 'static' and not rule.rule.startswith('/api/'):
                routes.append({
                    'endpoint': rule.endpoint,
                    'methods': list(rule.methods - {'OPTIONS', 'HEAD'}),
                    'path': rule.rule
                })

        routes = sorted(routes, key=lambda x: x['path'])
        return render_template('sitemap.html',
                               title='网站地图',
                               routes=routes)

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


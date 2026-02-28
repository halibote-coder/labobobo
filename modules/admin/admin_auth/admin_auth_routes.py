"""


管理员认证模块路由


"""





from flask import Blueprint, request, jsonify, render_template, session


from config.database import BaseMySql


from modules.admin.admin_auth.admin_auth_services import AdminAuthService





bp = Blueprint('admin_auth', __name__, url_prefix='/admin/auth', template_folder='templates')


admin_auth_service = AdminAuthService()


db = BaseMySql()








@bp.route('/login', methods=['GET', 'POST'])


def login():


    """后台登录"""


    if request.method == 'GET':


        return render_template('login.html')


    


    if request.method == 'POST':


        try:


            data = request.get_json()


            username = data.get('username', '')


            password = data.get('password', '')


            


            result = admin_auth_service.login(username, password)


            


            return jsonify(result)


        except Exception as e:


            return jsonify({


                'code': 500,


                'message': f'登录失败: {str(e)}'


            }), 500








@bp.route('/logout', methods=['POST'])


def logout():


    """后台登出"""


    session.clear()


    return jsonify({


        'code': 0,


        'message': '登出成功'


    })








@bp.route('/check', methods=['GET'])


def check():


    """检查登录状态"""


    auth_header = request.headers.get('Authorization')


    


    if not auth_header:


        return jsonify({


            'code': 401,


            'message': '未登录'


        }), 401


    


    try:


        token = auth_header.split(' ')[1] if auth_header.startswith('Bearer ') else auth_header


        


        result = admin_auth_service.check_login(token)


        


        return jsonify(result)


    except Exception as e:


        return jsonify({


            'code': 500,


            'message': f'检查登录状态失败: {str(e)}'


        }), 500



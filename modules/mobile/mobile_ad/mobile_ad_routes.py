"""


移动端广告模块路由


"""





import datetime


from flask import Blueprint, request, jsonify, render_template


from config.database import BaseMySql


from modules.mobile.mobile_ad.mobile_ad_services import MobileAdService





bp = Blueprint('mobile_ad', __name__, url_prefix='/mobile/ad', template_folder='templates')


mobile_ad_service = MobileAdService()


db = BaseMySql()








@bp.route('/placement', methods=['GET'])


def ad_placement():


    """广告位页面"""


    position_code = request.args.get('position_code', 'home_banner')


    ad_type = request.args.get('ad_type', 'banner')


    return render_template('mobile_ad_placement.html', position_code=position_code, ad_type=ad_type)








@bp.route('/splash', methods=['GET'])
def splash_ad():
    """开屏广告页面"""
    return render_template('mobile_splash_ad.html')


@bp.route('/splash/data', methods=['GET'])
def get_splash_ad():
    """获取开屏广告数据"""
    try:
        user_id = request.args.get('user_id', type=int)
        ip_address = request.remote_addr
        user_agent = request.headers.get('User-Agent', '')
        
        result = mobile_ad_service.get_splash_ad(user_id, ip_address, user_agent)
        return jsonify(result)
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取开屏广告失败: {str(e)}'
        }), 500


@bp.route('/get', methods=['GET'])


def get_ad():


    """获取广告"""


    try:


        position_code = request.args.get('position_code', 'home_banner')


        user_id = request.args.get('user_id', type=int)


        ip_address = request.remote_addr


        user_agent = request.headers.get('User-Agent', '')


        


        result = mobile_ad_service.get_ad(position_code, user_id, ip_address, user_agent)


        return jsonify(result)


    except Exception as e:


        return jsonify({


            'code': 500,


            'message': f'获取广告失败: {str(e)}'


        }), 500








@bp.route('/click', methods=['POST'])


def record_click():


    """记录广告点击"""


    try:


        data = request.get_json()


        ad_id = data.get('ad_id')


        user_id = data.get('user_id', type=int)


        ip_address = request.remote_addr


        user_agent = request.headers.get('User-Agent', '')


        


        result = mobile_ad_service.record_click(ad_id, user_id, ip_address, user_agent)


        


        if result['code'] != 0:


            return jsonify(result), 400


        


        return jsonify(result)


    except Exception as e:


        return jsonify({


            'code': 500,


            'message': f'记录失败: {str(e)}'


        }), 500



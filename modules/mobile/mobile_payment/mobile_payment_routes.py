"""
手机端支付模块路由
"""
from flask import Blueprint, request, jsonify, render_template
from config.database import BaseMySql
from common.auth.decorators import token_required
from modules.mobile.mobile_payment.mobile_payment_services import MobilePaymentService

bp = Blueprint('mobile_payment', __name__, url_prefix='/mobile/payment', template_folder='templates')
db = BaseMySql()
mobile_payment_service = MobilePaymentService()


@bp.route('/create', methods=['POST'])
@token_required
def create_payment(current_user):
    """创建支付"""
    try:
        user_id = current_user['id']
        data = request.get_json()

        order_id = data.get('order_id')
        pay_type = data.get('pay_type', 'wechat')

        if pay_type not in ['wechat', 'alipay']:
            return jsonify({'code': 400, 'message': '支付方式不支持'}), 400

        result = mobile_payment_service.create_payment(user_id, order_id, pay_type)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'创建支付失败: {str(e)}'}), 500


@bp.route('/wechat/notify', methods=['POST'])
def wechat_notify():
    """微信支付回调"""
    try:
        data = request.get_json()

        payment_no = data.get('out_trade_no')
        transaction_id = data.get('transaction_id')
        pay_time = data.get('time_end')

        result = mobile_payment_service.wechat_callback(payment_no, transaction_id, pay_time)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'微信支付回调处理失败: {str(e)}'}), 500


@bp.route('/alipay/notify', methods=['POST'])
def alipay_notify():
    """支付宝支付回调"""
    try:
        data = request.get_json()

        payment_no = data.get('out_trade_no')
        transaction_id = data.get('trade_no')
        pay_time = data.get('gmt_payment')

        result = mobile_payment_service.alipay_callback(payment_no, transaction_id, pay_time)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'支付宝支付回调处理失败: {str(e)}'}), 500


@bp.route('/detail/<int:payment_id>', methods=['GET'])
@token_required
def get_payment_detail(current_user, payment_id):
    """获取支付详情"""
    try:
        user_id = current_user['id']
        result = mobile_payment_service.get_payment_detail(user_id, payment_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取支付详情失败: {str(e)}'}), 500


@bp.route('/list', methods=['GET'])
@token_required
def get_payment_list(current_user):
    """获取支付列表"""
    try:
        user_id = current_user['id']
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 10, type=int)

        result = mobile_payment_service.get_payment_list(user_id, page, page_size)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取支付列表失败: {str(e)}'}), 500


@bp.route('/cancel', methods=['POST'])
@token_required
def cancel_payment(current_user):
    """取消支付"""
    try:
        user_id = current_user['id']
        data = request.get_json()

        payment_id = data.get('payment_id')

        if not payment_id:
            return jsonify({'code': 400, 'message': '支付ID不能为空'}), 400

        result = mobile_payment_service.cancel_payment(user_id, payment_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'取消支付失败: {str(e)}'}), 500


@bp.route('/pay', methods=['GET'])
@token_required
def payment_page(current_user):
    """支付页面"""
    return render_template('mobile_payment.html')

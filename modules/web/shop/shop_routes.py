"""


PC端商城模块路由


"""





import datetime


import uuid


import json


from flask import Blueprint, request, jsonify


from config.database import BaseMySql


from common.auth.decorators import token_required


from modules.web.shop.shop_services import ShopService





bp = Blueprint('pc_shop', __name__, url_prefix='/api/shop', template_folder='templates')

shop_service = ShopService()

db = BaseMySql()


@bp.route('/index')
def index():
    """商城首页"""
    return render_template('shop_index.html')


@bp.route('/product/<int:product_id>')
def product_detail(product_id):
    """商品详情页"""
    return render_template('shop_product_detail.html', product_id=product_id)


@bp.route('/cart')
def cart():
    """购物车页面"""
    return render_template('shop_cart.html')


@bp.route('/checkout')
def checkout():
    """结算页面"""
    return render_template('shop_checkout.html')


@bp.route('/orders')
def orders():
    """订单列表页面"""
    return render_template('shop_orders.html')


@bp.route('/order/<int:order_id>')
def order_detail(order_id):
    """订单详情页面"""
    return render_template('shop_order_detail.html', order_id=order_id)


@bp.route('/profile')
def profile():
    """用户中心页面"""
    return render_template('shop_profile.html')








@bp.route('/orders', methods=['POST'])


@token_required


def create_order(current_user):


    """创建订单"""


    try:


        user_id = current_user['id']


        data = request.get_json()


        


        cart_ids = data.get('cart_ids', [])


        address_id = data.get('address_id')


        remark = data.get('remark', '')


        


        result = shop_service.create_order(user_id, cart_ids, address_id, remark)


        


        if result['code'] != 0:


            return jsonify(result), 400


        


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'创建订单失败: {str(e)}'}), 500








@bp.route('/orders', methods=['GET'])


@token_required


def get_orders(current_user):


    """获取订单列表"""


    try:


        user_id = current_user['id']


        status = request.args.get('status', type=int)


        page = request.args.get('page', 1, type=int)


        page_size = request.args.get('page_size', 10, type=int)


        


        result = shop_service.get_orders(user_id, status, page, page_size)


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'获取订单列表失败: {str(e)}'}), 500








@bp.route('/order/<int:order_id>', methods=['GET'])


@token_required


def get_order_detail(current_user, order_id):


    """获取订单详情"""


    try:


        user_id = current_user['id']


        result = shop_service.get_order_detail(user_id, order_id)


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'获取订单详情失败: {str(e)}'}), 500








@bp.route('/order/<int:order_id>/cancel', methods=['PUT'])


@token_required


def cancel_order(current_user, order_id):


    """取消订单"""


    try:


        user_id = current_user['id']


        result = shop_service.cancel_order(user_id, order_id)


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'取消订单失败: {str(e)}'}), 500








@bp.route('/pay', methods=['POST'])


@token_required


def create_payment(current_user):


    """创建支付"""


    try:


        user_id = current_user['id']


        data = request.get_json()


        


        order_id = data.get('order_id')


        pay_type = data.get('pay_type', 'wechat')


        


        result = shop_service.create_payment(user_id, order_id, pay_type)


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'创建支付失败: {str(e)}'}), 500








@bp.route('/pay/callback', methods=['POST'])


def payment_callback():


    """支付回调接口（第三方支付平台调用）"""


    try:


        data = request.get_json()


        


        payment_no = data.get('payment_no')


        transaction_id = data.get('transaction_id')


        pay_time = data.get('pay_time')


        


        result = shop_service.payment_callback(payment_no, transaction_id, pay_time)


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'支付回调处理失败: {str(e)}'}), 500








@bp.route('/stats', methods=['GET'])


@token_required


def get_shop_stats(current_user):


    """获取商城统计信息"""


    try:


        user_id = current_user['id']


        result = shop_service.get_shop_stats(user_id)


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'获取统计信息失败: {str(e)}'}), 500








@bp.route('/categories', methods=['GET'])


def get_categories():


    """获取商品分类列表"""


    try:


        result = shop_service.get_categories()


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'获取分类列表失败: {str(e)}'}), 500








@bp.route('/products', methods=['GET'])


def get_products():


    """获取商品列表"""


    try:


        page = request.args.get('page', 1, type=int)


        page_size = request.args.get('page_size', 12, type=int)


        category_id = request.args.get('category_id', type=int)


        is_hot = request.args.get('is_hot', type=int)


        


        result = shop_service.get_products(category_id, is_hot, page, page_size)


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'获取商品列表失败: {str(e)}'}), 500








@bp.route('/product/<int:product_id>', methods=['GET'])


def get_product_detail(product_id):


    """获取商品详情"""


    try:


        result = shop_service.get_product_detail(product_id)


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'获取商品详情失败: {str(e)}'}), 500








@bp.route('/cart', methods=['GET'])


@token_required


def get_cart(current_user):


    """获取购物车列表"""


    try:


        user_id = current_user['id']


        result = shop_service.get_cart(user_id)


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'获取购物车失败: {str(e)}'}), 500








@bp.route('/cart', methods=['POST'])


@token_required


def add_to_cart(current_user):


    """添加商品到购物车"""


    try:


        user_id = current_user['id']


        data = request.get_json()


        


        product_id = data.get('product_id')


        sku_id = data.get('sku_id')


        quantity = data.get('quantity', 1)


        


        if not product_id:


            return jsonify({'code': 400, 'message': '商品ID不能为空'}), 400


        


        product = db.select_one('shop_products', where='id = %s AND status = 1', where_params=(product_id,))


        


        if not product:


            return jsonify({'code': 404, 'message': '商品不存在'}), 404


        


        if product['stock'] < quantity:


            return jsonify({'code': 400, 'message': '商品库存不足'}), 400


        


        result = shop_service.add_to_cart(user_id, product_id, sku_id, quantity)


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'添加到购物车失败: {str(e)}'}), 500








@bp.route('/cart/<int:cart_id>', methods=['PUT'])


@token_required


def update_cart_item(current_user, cart_id):


    """更新购物车项"""


    try:


        user_id = current_user['id']


        data = request.get_json()


        


        quantity = data.get('quantity', 1)


        


        if quantity < 1:


            return jsonify({'code': 400, 'message': '数量不能小于1'}), 400


        


        result = shop_service.update_cart_item(user_id, cart_id, quantity)


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'更新购物车失败: {str(e)}'}), 500








@bp.route('/cart/<int:cart_id>', methods=['DELETE'])


@token_required


def delete_cart_item(current_user, cart_id):


    """删除购物车项"""


    try:


        user_id = current_user['id']


        result = shop_service.delete_cart_item(user_id, cart_id)


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'删除购物车项失败: {str(e)}'}), 500








@bp.route('/addresses', methods=['GET'])


@token_required


def get_addresses(current_user):


    """获取收货地址列表"""


    try:


        user_id = current_user['id']


        result = shop_service.get_addresses(user_id)


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'获取收货地址失败: {str(e)}'}), 500








@bp.route('/address', methods=['POST'])


@token_required


def create_address(current_user):


    """创建收货地址"""


    try:


        user_id = current_user['id']


        data = request.get_json()


        


        consignee = data.get('consignee')


        phone = data.get('phone')


        province = data.get('province')


        city = data.get('city')


        district = data.get('district')


        detail_address = data.get('detail_address')


        is_default = data.get('is_default', 0)


        


        if not all([consignee, phone, province, city, district, detail_address]):


            return jsonify({'code': 400, 'message': '地址信息不完整'}), 400


        


        address_data = {


            'consignee': consignee,


            'phone': phone,


            'province': province,


            'city': city,


            'district': district,


            'detail_address': detail_address,


            'is_default': is_default


        }


        


        result = shop_service.create_address(user_id, address_data)


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'创建地址失败: {str(e)}'}), 500








@bp.route('/address/<int:address_id>', methods=['PUT'])


@token_required


def update_address(current_user, address_id):


    """更新收货地址"""


    try:


        user_id = current_user['id']


        data = request.get_json()


        


        update_data = {}


        


        if 'consignee' in data:


            update_data['consignee'] = data['consignee']


        if 'phone' in data:


            update_data['phone'] = data['phone']


        if 'province' in data:


            update_data['province'] = data['province']


        if 'city' in data:


            update_data['city'] = data['city']


        if 'district' in data:


            update_data['district'] = data['district']


        if 'detail_address' in data:


            update_data['detail_address'] = data['detail_address']


        if 'is_default' in data:


            update_data['is_default'] = data['is_default']


        


        if not update_data:


            return jsonify({'code': 400, 'message': '没有要更新的字段'}), 400


        


        result = shop_service.update_address(user_id, address_id, update_data)


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'更新地址失败: {str(e)}'}), 500








@bp.route('/address/<int:address_id>', methods=['DELETE'])


@token_required


def delete_address(current_user, address_id):


    """删除收货地址"""


    try:


        user_id = current_user['id']


        result = shop_service.delete_address(user_id, address_id)


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'删除地址失败: {str(e)}'}), 500








@bp.route('/address/<int:address_id>/default', methods=['PUT'])


@token_required


def set_default_address(current_user, address_id):


    """设置默认地址"""


    try:


        user_id = current_user['id']


        result = shop_service.set_default_address(user_id, address_id)


        return jsonify(result)


    except Exception as e:


        return jsonify({'code': 500, 'message': f'设置默认地址失败: {str(e)}'}), 500



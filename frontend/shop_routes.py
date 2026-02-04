from flask import render_template, Blueprint

# 创建商城路由蓝图
shop_routes_bp = Blueprint('shop_routes', __name__, url_prefix='/shop')

@shop_routes_bp.route('/')
def shop_index():
    """商城首页"""
    return render_template('shop_index.html')

@shop_routes_bp.route('/product')
def shop_product_detail():
    """商品详情页"""
    return render_template('shop_product_detail.html')

@shop_routes_bp.route('/cart')
def shop_cart():
    """购物车页面"""
    return render_template('shop_cart.html')

@shop_routes_bp.route('/orders')
def shop_orders():
    """订单列表页面"""
    return render_template('shop_orders.html')

@shop_routes_bp.route('/checkout')
def shop_checkout():
    """结算页面"""
    return render_template('shop_checkout.html')

@shop_routes_bp.route('/order/detail')
def shop_order_detail():
    """订单详情页面"""
    return render_template('shop_order_detail.html')

@shop_routes_bp.route('/profile')
def shop_profile():
    """个人中心页面"""
    return render_template('shop_profile.html')
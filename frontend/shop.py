import datetime

from flask import Blueprint, request, jsonify, render_template,json

from core.config import BaseMySql
from frontend.auth import token_required

# 创建商城API蓝图
app = Blueprint('shop', __name__, url_prefix='/api/shop')

db = BaseMySql()


@app.route('/orders', methods=['POST'])
@token_required
def create_order(current_user):
    """创建订单"""
    try:
        user_id = current_user['id']
        data = request.get_json()
        
        cart_ids = data.get('cart_ids', [])
        address_id = data.get('address_id')
        remark = data.get('remark', '')
        
        if not cart_ids:
            return jsonify({
                'code': 400,
                'message': '购物车项不能为空'
            }), 400
        
        if not address_id:
            return jsonify({
                'code': 400,
                'message': '收货地址不能为空'
            }), 400
        
        # 检查地址是否存在
        address = db.query_one('SELECT * FROM shop_addresses WHERE id = %s AND user_id = %s AND status = 1', (address_id, user_id))
        if not address:
            return jsonify({
                'code': 404,
                'message': '收货地址不存在'
            }), 404
        
        # 查询购物车项
        cart_items_query = """
            SELECT c.id, c.product_id, c.sku_id, c.quantity,
                   p.name, p.main_image, p.price as product_price,
                   s.price as sku_price, s.stock as sku_stock,
                   p.stock as product_stock, s.attributes
            FROM shop_carts c
            LEFT JOIN shop_products p ON c.product_id = p.id
            LEFT JOIN shop_product_skus s ON c.sku_id = s.id
            WHERE c.id IN ({}) AND c.user_id = %s AND p.status = 1
        """.format(','.join(['%s'] * len(cart_ids)))
        
        cart_items = db.query(cart_items_query, cart_ids + [user_id])
        
        if len(cart_items) != len(cart_ids):
            return jsonify({
                'code': 404,
                'message': '部分购物车项不存在或商品已下架'
            }), 404
        
        # 检查库存
        for item in cart_items:
            stock = item['sku_stock'] if item['sku_id'] else item['product_stock']
            if stock < item['quantity']:
                return jsonify({
                    'code': 400,
                    'message': f'商品"{item['name']}"库存不足'
                }), 400
        
        # 生成订单号
        order_no = datetime.now().strftime('%Y%m%d%H%M%S') + str(uuid.uuid4().hex)[:6]
        
        # 计算订单金额
        total_amount = 0
        order_items = []
        
        for item in cart_items:
            unit_price = item['sku_price'] if item['sku_price'] else item['product_price']
            total_price = unit_price * item['quantity']
            total_amount += total_price
            
            order_items.append({
                'product_id': item['product_id'],
                'sku_id': item['sku_id'],
                'product_name': item['name'],
                'product_image': item['main_image'],
                'price': unit_price,
                'quantity': item['quantity'],
                'total_price': total_price,
                'attributes': item['attributes']
            })
        
        # 创建订单
        order_data = {
            'order_no': order_no,
            'user_id': user_id,
            'total_amount': total_amount,
            'pay_amount': total_amount,
            'address_id': address_id,
            'consignee': address['consignee'],
            'phone': address['phone'],
            'address': f"{address['province']}{address['city']}{address['district']}{address['detail_address']}",
            'remark': remark
        }
        
        order_id = db.insert('shop_orders', order_data)
        
        # 创建订单商品项
        for item in order_items:
            item_data = {
                'order_id': order_id,
                'product_id': item['product_id'],
                'sku_id': item['sku_id'],
                'product_name': item['product_name'],
                'product_image': item['product_image'],
                'price': item['price'],
                'quantity': item['quantity'],
                'total_price': item['total_price'],
                'attributes': json.dumps(item['attributes']) if item['attributes'] else None
            }
            db.insert('shop_order_items', item_data)
        
        # 删除购物车项
        db.delete('shop_carts', where='id IN ({})'.format(','.join(['%s'] * len(cart_ids))), where_params=cart_ids)
        
        return jsonify({
            'code': 0,
            'message': '创建订单成功',
            'data': {
                'order_id': order_id,
                'order_no': order_no,
                'total_amount': total_amount
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'创建订单失败: {str(e)}'
        }), 500

@app.route('/orders', methods=['GET'])
@token_required
def get_orders(current_user):
    """获取订单列表"""
    try:
        user_id = current_user['id']
        status = request.args.get('status', type=int)
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 10, type=int)
        
        offset = (page - 1) * page_size
        
        where_conditions = ['o.user_id = %s']
        where_params = [user_id]
        
        if status is not None:
            where_conditions.append('o.status = %s')
            where_params.append(status)
        
        where_clause = ' AND '.join(where_conditions)
        
        # 查询订单列表
        query = f"""
            SELECT o.id, o.order_no, o.total_amount, o.pay_amount, o.status,
                   o.pay_status, o.pay_time, o.pay_type, o.remark,
                   o.created_at, o.updated_at
            FROM shop_orders o
            WHERE {where_clause}
            ORDER BY o.created_at DESC
            LIMIT %s OFFSET %s
        """
        
        orders = db.query(query, where_params + [page_size, offset])
        
        # 查询订单商品项
        for order in orders:
            items_query = """
                SELECT product_name, product_image, price, quantity, total_price
                FROM shop_order_items
                WHERE order_id = %s
            """
            order['items'] = db.query(items_query, (order['id'],))
        
        # 查询总数
        count_query = f"""
            SELECT COUNT(*) as total
            FROM shop_orders o
            WHERE {where_clause}
        """
        
        total_result = db.query_one(count_query, where_params)
        total = total_result['total'] if total_result else 0
        has_more = (page * page_size) < total
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'orders': orders,
                'has_more': has_more,
                'total': total,
                'page': page,
                'page_size': page_size
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取订单列表失败: {str(e)}'
        }), 500

@app.route('/order/<int:order_id>', methods=['GET'])
@token_required
def get_order_detail(current_user, order_id):
    """获取订单详情"""
    try:
        user_id = current_user['id']
        
        # 查询订单基本信息
        order_query = """
            SELECT o.id, o.order_no, o.total_amount, o.pay_amount, o.status,
                   o.pay_status, o.pay_time, o.pay_type, o.remark,
                   o.consignee, o.phone, o.address,
                   o.created_at, o.updated_at
            FROM shop_orders o
            WHERE o.id = %s AND o.user_id = %s
        """
        
        order = db.query_one(order_query, (order_id, user_id))
        
        if not order:
            return jsonify({
                'code': 404,
                'message': '订单不存在'
            }), 404
        
        # 查询订单商品项
        items_query = """
            SELECT product_id, sku_id, product_name, product_image, 
                   price, quantity, total_price, attributes
            FROM shop_order_items
            WHERE order_id = %s
        """
        
        items = db.query(items_query, (order_id,))
        
        # 处理规格属性
        for item in items:
            if item['attributes']:
                try:
                    item['attributes'] = json.loads(item['attributes'])
                except:
                    item['attributes'] = {}
            else:
                item['attributes'] = {}
        
        order['items'] = items
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'order': order
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取订单详情失败: {str(e)}'
        }), 500

@app.route('/order/<int:order_id>/cancel', methods=['PUT'])
@token_required
def cancel_order(current_user, order_id):
    """取消订单"""
    try:
        user_id = current_user['id']
        
        # 检查订单是否存在且状态为待支付
        order = db.query_one('SELECT * FROM shop_orders WHERE id = %s AND user_id = %s', (order_id, user_id))
        if not order:
            return jsonify({
                'code': 404,
                'message': '订单不存在'
            }), 404
        
        if order['status'] != 0:  # 0-待支付
            return jsonify({
                'code': 400,
                'message': '只能取消待支付的订单'
            }), 400
        
        # 更新订单状态为已取消
        db.update('shop_orders', 
                 {'status': 4},  # 4-已取消
                 where='id = %s', 
                 where_params=(order_id,))
        
        return jsonify({
            'code': 0,
            'message': '取消订单成功'
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'取消订单失败: {str(e)}'
        }), 500

@app.route('/pay', methods=['POST'])
@token_required
def create_payment(current_user):
    """创建支付"""
    try:
        user_id = current_user['id']
        data = request.get_json()
        
        order_id = data.get('order_id')
        pay_type = data.get('pay_type', 'wechat')  # 默认微信支付
        
        if not order_id:
            return jsonify({
                'code': 400,
                'message': '订单ID不能为空'
            }), 400
        
        # 检查订单是否存在且状态为待支付
        order = db.query_one('SELECT * FROM shop_orders WHERE id = %s AND user_id = %s', (order_id, user_id))
        if not order:
            return jsonify({
                'code': 404,
                'message': '订单不存在'
            }), 404
        
        if order['status'] != 0:  # 0-待支付
            return jsonify({
                'code': 400,
                'message': '订单状态不支持支付'
            }), 400
        
        # 生成支付流水号
        payment_no = datetime.now().strftime('%Y%m%d%H%M%S') + str(uuid.uuid4().hex)[:8]
        
        # 创建支付记录
        payment_data = {
            'order_id': order_id,
            'payment_no': payment_no,
            'amount': order['pay_amount'],
            'pay_type': pay_type,
            'status': 0  # 0-待支付
        }
        
        payment_id = db.insert('shop_payments', payment_data)
        
        # 这里应该调用第三方支付接口，这里简化处理
        # 实际项目中需要集成微信支付、支付宝等
        
        return jsonify({
            'code': 0,
            'message': '创建支付成功',
            'data': {
                'payment_id': payment_id,
                'payment_no': payment_no,
                'amount': order['pay_amount'],
                'pay_type': pay_type
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'创建支付失败: {str(e)}'
        }), 500

@app.route('/pay/callback', methods=['POST'])
def payment_callback():
    """支付回调接口（第三方支付平台调用）"""
    try:
        data = request.get_json()
        
        payment_no = data.get('payment_no')
        transaction_id = data.get('transaction_id')
        pay_time = data.get('pay_time')
        
        if not payment_no:
            return jsonify({
                'code': 400,
                'message': '支付流水号不能为空'
            }), 400
        
        # 查询支付记录
        payment = db.query_one('SELECT * FROM shop_payments WHERE payment_no = %s', (payment_no,))
        if not payment:
            return jsonify({
                'code': 404,
                'message': '支付记录不存在'
            }), 404
        
        # 更新支付状态
        update_data = {
            'status': 1,  # 1-支付成功
            'transaction_id': transaction_id,
            'pay_time': pay_time or datetime.now()
        }
        
        db.update('shop_payments', update_data, where='payment_no = %s', where_params=(payment_no,))
        
        # 更新订单状态
        order_update_data = {
            'status': 1,  # 1-已支付
            'pay_status': 1,  # 1-已支付
            'pay_time': pay_time or datetime.now(),
            'pay_type': payment['pay_type']
        }
        
        db.update('shop_orders', order_update_data, where='id = %s', where_params=(payment['order_id'],))
        
        return jsonify({
            'code': 0,
            'message': '支付成功'
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'支付回调处理失败: {str(e)}'
        }), 500

@app.route('/stats', methods=['GET'])
@token_required
def get_shop_stats(current_user):
    """获取商城统计信息"""
    try:
        user_id = current_user['id']
        
        # 购物车商品数量
        cart_count_query = """
            SELECT SUM(quantity) as cart_count
            FROM shop_carts c
            LEFT JOIN shop_products p ON c.product_id = p.id
            WHERE c.user_id = %s AND p.status = 1
        """
        cart_count_result = db.query_one(cart_count_query, (user_id,))
        cart_count = cart_count_result['cart_count'] or 0
        
        # 订单统计
        order_stats_query = """
            SELECT 
                COUNT(*) as total_orders,
                SUM(CASE WHEN status = 0 THEN 1 ELSE 0 END) as pending_payment,
                SUM(CASE WHEN status = 1 THEN 1 ELSE 0 END) as paid,
                SUM(CASE WHEN status = 2 THEN 1 ELSE 0 END) as shipped,
                SUM(CASE WHEN status = 3 THEN 1 ELSE 0 END) as completed
            FROM shop_orders
            WHERE user_id = %s
        """
        order_stats = db.query_one(order_stats_query, (user_id,))
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'cart_count': cart_count,
                'order_stats': order_stats
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取统计信息失败: {str(e)}'
        }), 500


@app.route('/categories', methods=['GET'])
def get_categories():
    """获取商品分类列表"""
    try:
        categories_query = """
            SELECT id, name, image as icon, sort_order, status
            FROM shop_categories 
            WHERE status = 1 
            ORDER BY sort_order ASC
        """
        categories = db.query(categories_query)
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'categories': categories
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取分类列表失败: {str(e)}'
        }), 500


@app.route('/products', methods=['GET'])
def get_products():
    """获取商品列表"""
    try:
        # 获取查询参数
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 12, type=int)
        category_id = request.args.get('category_id', type=int)
        is_hot = request.args.get('is_hot', type=int)
        
        # 构建查询条件
        conditions = []
        params = []
        
        conditions.append('p.status = 1')
        
        if category_id:
            conditions.append('p.category_id = %s')
            params.append(category_id)
        
        if is_hot is not None:
            conditions.append('p.is_hot = %s')
            params.append(is_hot)
        
        where_clause = ' AND '.join(conditions)
        
        # 查询商品总数
        count_query = f"""
            SELECT COUNT(*) as total
            FROM shop_products p
            WHERE {where_clause}
        """
        total_result = db.query_one(count_query, params)
        total = total_result['total']
        
        # 查询商品列表
        offset = (page - 1) * page_size
        products_query = f"""
            SELECT p.id, p.name, p.main_image, p.price, p.original_price, 
                   p.sales, p.stock, p.is_hot, p.description,
                   c.name as category_name
            FROM shop_products p
            LEFT JOIN shop_categories c ON p.category_id = c.id
            WHERE {where_clause}
            ORDER BY p.sort_order ASC, p.id DESC
            LIMIT %s OFFSET %s
        """
        params.extend([page_size, offset])
        products = db.query(products_query, params)
        
        has_more = (page * page_size) < total
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'products': products,
                'total': total,
                'page': page,
                'page_size': page_size,
                'has_more': has_more
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取商品列表失败: {str(e)}'
        }), 500


@app.route('/product/<int:product_id>', methods=['GET'])
def get_product_detail(product_id):
    """获取商品详情"""
    try:
        # 查询商品基本信息
        product_query = """
            SELECT p.id, p.name, p.main_image, p.price, p.original_price, 
                   p.sales, p.stock, p.is_hot, p.description, p.detail,
                   c.name as category_name
            FROM shop_products p
            LEFT JOIN shop_categories c ON p.category_id = c.id
            WHERE p.id = %s AND p.status = 1
        """
        product = db.query_one(product_query, (product_id,))
        
        if not product:
            return jsonify({
                'code': 404,
                'message': '商品不存在'
            }), 404
        
        # 查询商品SKU
        skus_query = """
            SELECT id, product_id, attributes, price, stock, sku_code
            FROM shop_product_skus
            WHERE product_id = %s AND status = 1
            ORDER BY id ASC
        """
        skus = db.query(skus_query, (product_id,))
        
        # 查询商品图片
        images_query = """
            SELECT image_url, sort_order
            FROM shop_product_images
            WHERE product_id = %s
            ORDER BY sort_order ASC
        """
        images = db.query(images_query, (product_id,))
        
        # 处理图片列表
        image_list = [product['main_image']]  # 主图作为第一张
        for img in images:
            image_list.append(img['image_url'])
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'product': product,
                'skus': skus,
                'images': image_list
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取商品详情失败: {str(e)}'
        }), 500


@app.route('/cart', methods=['GET'])
@token_required
def get_cart(current_user):
    """获取购物车列表"""
    try:
        user_id = current_user['id']
        
        cart_query = """
            SELECT c.id, c.product_id, c.sku_id, c.quantity, c.selected,
                   p.name as product_name, p.main_image as product_image,
                   p.price as product_price, s.price as sku_price,
                   s.attributes, s.stock as sku_stock
            FROM shop_carts c
            LEFT JOIN shop_products p ON c.product_id = p.id
            LEFT JOIN shop_product_skus s ON c.sku_id = s.id
            WHERE c.user_id = %s AND p.status = 1
            ORDER BY c.created_at DESC
        """
        cart_items = db.query(cart_query, (user_id,))
        
        # 计算总数量和总金额
        total_quantity = 0
        total_amount = 0
        
        for item in cart_items:
            # 使用SKU价格或商品价格
            unit_price = item['sku_price'] or item['product_price']
            total_quantity += item['quantity']
            if item['selected']:
                total_amount += unit_price * item['quantity']
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'cart_items': cart_items,
                'total_quantity': total_quantity,
                'total_amount': total_amount
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取购物车失败: {str(e)}'
        }), 500


@app.route('/cart', methods=['POST'])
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
            return jsonify({
                'code': 400,
                'message': '商品ID不能为空'
            }), 400
        
        # 检查商品是否存在
        product_query = """
            SELECT id, name, price, stock, status
            FROM shop_products
            WHERE id = %s AND status = 1
        """
        product = db.query_one(product_query, (product_id,))
        
        if not product:
            return jsonify({
                'code': 404,
                'message': '商品不存在'
            }), 404
        
        # 检查SKU是否存在（如果有SKU）
        if sku_id:
            sku_query = """
                SELECT id, product_id, price, stock, status
                FROM shop_product_skus
                WHERE id = %s AND product_id = %s AND status = 1
            """
            sku = db.query_one(sku_query, (sku_id, product_id))
            
            if not sku:
                return jsonify({
                    'code': 404,
                    'message': '商品规格不存在'
                }), 404
        
        # 检查购物车是否已存在相同商品
        cart_query = """
            SELECT id, quantity
            FROM shop_carts
            WHERE user_id = %s AND product_id = %s AND sku_id = %s
        """
        existing_cart = db.query_one(cart_query, (user_id, product_id, sku_id or None))
        
        if existing_cart:
            # 更新数量
            new_quantity = existing_cart['quantity'] + quantity
            update_query = """
                UPDATE shop_carts 
                SET quantity = %s, updated_at = NOW()
                WHERE id = %s
            """
            db.execute(update_query, (new_quantity, existing_cart['id']))
        else:
            # 新增购物车项
            insert_query = """
                INSERT INTO shop_carts (user_id, product_id, sku_id, quantity, selected)
                VALUES (%s, %s, %s, %s, 1)
            """
            db.execute(insert_query, (user_id, product_id, sku_id, quantity))
        
        return jsonify({
            'code': 0,
            'message': '添加购物车成功'
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'添加购物车失败: {str(e)}'
        }), 500


@app.route('/cart/<int:cart_id>', methods=['PUT'])
@token_required
def update_cart_item(current_user, cart_id):
    """更新购物车项"""
    try:
        user_id = current_user['id']
        data = request.get_json()
        
        quantity = data.get('quantity')
        selected = data.get('selected')
        
        # 检查购物车项是否存在且属于当前用户
        cart_query = """
            SELECT id, user_id
            FROM shop_carts
            WHERE id = %s AND user_id = %s
        """
        cart_item = db.query_one(cart_query, (cart_id, user_id))
        
        if not cart_item:
            return jsonify({
                'code': 404,
                'message': '购物车项不存在'
            }), 404
        
        # 构建更新字段
        update_fields = []
        update_params = []
        
        if quantity is not None:
            update_fields.append('quantity = %s')
            update_params.append(quantity)
        
        if selected is not None:
            update_fields.append('selected = %s')
            update_params.append(selected)
        
        if not update_fields:
            return jsonify({
                'code': 400,
                'message': '没有需要更新的字段'
            }), 400
        
        update_fields.append('updated_at = NOW()')
        update_params.append(cart_id)
        
        update_query = f"""
            UPDATE shop_carts 
            SET {', '.join(update_fields)}
            WHERE id = %s
        """
        db.execute(update_query, update_params)
        
        return jsonify({
            'code': 0,
            'message': '更新购物车成功'
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'更新购物车失败: {str(e)}'
        }), 500


@app.route('/cart/<int:cart_id>', methods=['DELETE'])
@token_required
def delete_cart_item(current_user, cart_id):
    """删除购物车项"""
    try:
        user_id = current_user['id']
        
        # 检查购物车项是否存在且属于当前用户
        cart_query = """
            SELECT id, user_id
            FROM shop_carts
            WHERE id = %s AND user_id = %s
        """
        cart_item = db.query_one(cart_query, (cart_id, user_id))
        
        if not cart_item:
            return jsonify({
                'code': 404,
                'message': '购物车项不存在'
            }), 404
        
        # 删除购物车项
        delete_query = """
            DELETE FROM shop_carts
            WHERE id = %s
        """
        db.execute(delete_query, (cart_id,))
        
        return jsonify({
            'code': 0,
            'message': '删除购物车项成功'
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'删除购物车项失败: {str(e)}'
        }), 500


@app.route('/addresses', methods=['GET'])
@token_required
def get_addresses(current_user):
    """获取收货地址列表"""
    try:
        user_id = current_user['id']
        
        addresses_query = """
            SELECT id, consignee, phone, province, city, district, 
                   detail_address, is_default, status
            FROM shop_addresses
            WHERE user_id = %s AND status = 1
            ORDER BY is_default DESC, id DESC
        """
        addresses = db.query(addresses_query, (user_id,))
        
        return jsonify({
            'code': 0,
            'message': 'success',
            'data': {
                'addresses': addresses
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': f'获取收货地址失败: {str(e)}'
        }), 500
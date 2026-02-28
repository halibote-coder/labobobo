"""


PC端商城模块业务逻辑服务


"""





import datetime


import uuid


import json


from config.database import BaseMySql


from modules.web.shop.shop_models import ShopModel








class ShopService:


    """商城业务逻辑服务"""


    


    def __init__(self):


        self.shop_model = ShopModel()


        self.db = BaseMySql()


    


    def format_response(self, data=None, message='success', has_more=False):


        """格式化响应"""


        return {


            'code': 0,


            'message': message,


            'data': data,


            'has_more': has_more


        }


    


    def format_error(self, code, message):


        """格式化错误响应"""


        return {


            'code': code,


            'message': message,


            'data': None


        }


    


    def create_order(self, user_id, cart_ids, address_id, remark):


        """创建订单"""


        if not cart_ids:


            return self.format_error(400, '购物车项不能为空')


        


        if not address_id:


            return self.format_error(400, '收货地址不能为空')


        


        address = self.shop_model.get_address(address_id, user_id)


        if not address:


            return self.format_error(404, '收货地址不存在')


        


        cart_items = self.shop_model.get_cart_items(cart_ids, user_id)


        


        if len(cart_items) != len(cart_ids):


            return self.format_error(404, '部分购物车项不存在或商品已下架')


        


        for item in cart_items:


            stock = item['sku_stock'] if item['sku_id'] else item['product_stock']


            if stock < item['quantity']:


                return self.format_error(400, f'商品"{item["name"]}"库存不足')


        


        order_no = datetime.datetime.now().strftime('%Y%m%d%H%M%S') + str(uuid.uuid4().hex)[:6]


        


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


        


        order_id = self.shop_model.create_order(order_data)


        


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


            self.shop_model.create_order_item(item_data)


        


        self.shop_model.delete_cart_items(cart_ids)


        


        return self.format_response(message='创建订单成功', data={


            'order_id': order_id,


            'order_no': order_no,


            'total_amount': total_amount


        })


    


    def get_orders(self, user_id, status=None, page=1, page_size=10):


        """获取订单列表"""


        orders, total, has_more = self.shop_model.get_orders(user_id, status, page, page_size)


        return self.format_response(data={


            'orders': orders,


            'has_more': has_more,


            'total': total,


            'page': page,


            'page_size': page_size


        })


    


    def get_order_detail(self, user_id, order_id):


        """获取订单详情"""


        order = self.shop_model.get_order(order_id, user_id)


        


        if not order:


            return self.format_error(404, '订单不存在')


        


        return self.format_response(data={'order': order})


    


    def cancel_order(self, user_id, order_id):


        """取消订单"""


        order = self.shop_model.get_order(order_id, user_id)


        


        if not order:


            return self.format_error(404, '订单不存在')


        


        if order['status'] != 0:


            return self.format_error(400, '只能取消待支付的订单')


        


        self.shop_model.update_order_status(order_id, 4)


        return self.format_response(message='取消订单成功')


    


    def create_payment(self, user_id, order_id, pay_type='wechat'):


        """创建支付"""


        if not order_id:


            return self.format_error(400, '订单ID不能为空')


        


        order = self.shop_model.get_order(order_id, user_id)


        


        if not order:


            return self.format_error(404, '订单不存在')


        


        if order['status'] != 0:


            return self.format_error(400, '订单状态不支持支付')


        


        payment_no = datetime.datetime.now().strftime('%Y%m%d%H%M%S') + str(uuid.uuid4().hex)[:8]


        


        payment_data = {


            'order_id': order_id,


            'payment_no': payment_no,


            'amount': order['pay_amount'],


            'pay_type': pay_type,


            'status': 0


        }


        


        payment_id = self.shop_model.create_payment(payment_data)


        


        return self.format_response(message='创建支付成功', data={


            'payment_id': payment_id,


            'payment_no': payment_no,


            'amount': order['pay_amount'],


            'pay_type': pay_type


        })


    


    def payment_callback(self, payment_no, transaction_id, pay_time):


        """支付回调"""


        if not payment_no:


            return self.format_error(400, '支付流水号不能为空')


        


        payment = self.shop_model.get_payment(payment_no)


        


        if not payment:


            return self.format_error(404, '支付记录不存在')


        


        update_data = {


            'status': 1,


            'transaction_id': transaction_id,


            'pay_time': pay_time or datetime.datetime.now()


        }


        


        self.shop_model.update_payment(payment_no, update_data)


        


        order_update_data = {


            'status': 1,


            'pay_status': 1,


            'pay_time': pay_time or datetime.datetime.now(),


            'pay_type': payment['pay_type']


        }


        


        self.shop_model.update_order_payment(payment['order_id'], order_update_data)


        


        return self.format_response(message='支付成功')


    


    def get_shop_stats(self, user_id):


        """获取商城统计信息"""


        cart_count = self.shop_model.get_cart_count(user_id)


        order_stats = self.shop_model.get_order_stats(user_id)


        


        return self.format_response(data={


            'cart_count': cart_count,


            'order_stats': order_stats


        })


    


    def get_categories(self):


        """获取商品分类列表"""


        categories = self.shop_model.get_categories()


        return self.format_response(data={'categories': categories})


    


    def get_products(self, category_id=None, is_hot=None, page=1, page_size=12):


        """获取商品列表"""


        products, total, has_more = self.shop_model.get_products(category_id, is_hot, page, page_size)


        return self.format_response(data={


            'products': products,


            'total': total,


            'page': page,


            'page_size': page_size,


            'has_more': has_more


        })


    


    def get_product_detail(self, product_id):


        """获取商品详情"""


        product = self.shop_model.get_product(product_id)


        


        if not product:


            return self.format_error(404, '商品不存在')


        


        return self.format_response(data={'product': product, 'skus': product['skus'], 'images': product['images']})


    


    def get_cart(self, user_id):


        """获取购物车列表"""


        cart_items = self.shop_model.get_cart(user_id)


        return self.format_response(data={'cart_items': cart_items})


    


    def add_to_cart(self, user_id, product_id, sku_id, quantity):


        """添加到购物车"""


        self.shop_model.add_to_cart(user_id, product_id, sku_id, quantity)


        return self.format_response(message='添加到购物车成功')


    


    def update_cart_item(self, user_id, cart_id, quantity):


        """更新购物车项"""


        self.shop_model.update_cart_item(cart_id, user_id, quantity)


        return self.format_response(message='更新购物车成功')


    


    def delete_cart_item(self, user_id, cart_id):


        """删除购物车项"""


        self.shop_model.delete_cart_item(cart_id, user_id)


        return self.format_response(message='删除购物车项成功')


    


    def get_addresses(self, user_id):


        """获取收货地址列表"""


        addresses = self.shop_model.get_addresses(user_id)


        return self.format_response(data={'addresses': addresses})


    


    def create_address(self, user_id, address_data):


        """创建收货地址"""


        self.shop_model.create_address(user_id, address_data)


        return self.format_response(message='创建地址成功')


    


    def update_address(self, user_id, address_id, update_data):


        """更新收货地址"""


        self.shop_model.update_address(address_id, user_id, update_data)


        return self.format_response(message='更新地址成功')


    


    def delete_address(self, user_id, address_id):


        """删除收货地址"""


        self.shop_model.delete_address(address_id, user_id)


        return self.format_response(message='删除地址成功')


    


    def set_default_address(self, user_id, address_id):


        """设置默认地址"""


        self.shop_model.set_default_address(address_id, user_id)


        return self.format_response(message='设置默认地址成功')



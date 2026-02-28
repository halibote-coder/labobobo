"""


PC端商城模块数据模型


"""





import json


import uuid


from config.database import BaseMySql








class ShopModel:


    """商城数据模型"""


    


    def __init__(self):


        self.db = BaseMySql()


    


    def get_address(self, address_id, user_id):


        """获取收货地址"""


        return self.db.select_one('shop_addresses', where='id = %s AND user_id = %s AND status = 1', where_params=(address_id, user_id))


    


    def get_cart_items(self, cart_ids, user_id):


        """查询购物车项"""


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


        


        return self.db.query(cart_items_query, cart_ids + [user_id])


    


    def create_order(self, order_data):


        """创建订单"""


        return self.db.insert('shop_orders', order_data)


    


    def create_order_item(self, item_data):


        """创建订单商品项"""


        return self.db.insert('shop_order_items', item_data)


    


    def delete_cart_items(self, cart_ids):


        """删除购物车项"""


        return self.db.delete('shop_carts', where='id IN ({})'.format(','.join(['%s'] * len(cart_ids))), where_params=cart_ids)


    


    def get_orders(self, user_id, status=None, page=1, page_size=10):


        """获取订单列表"""


        offset = (page - 1) * page_size


        


        where_conditions = ['o.user_id = %s']


        where_params = [user_id]


        


        if status is not None:


            where_conditions.append('o.status = %s')


            where_params.append(status)


        


        where_clause = ' AND '.join(where_conditions)


        


        query = f"""


            SELECT o.id, o.order_no, o.total_amount, o.pay_amount, o.status,


                   o.pay_status, o.pay_time, o.pay_type, o.remark,


                   o.created_at, o.updated_at


            FROM shop_orders o


            WHERE {where_clause}


            ORDER BY o.created_at DESC


            LIMIT %s OFFSET %s


        """


        


        orders = self.db.query(query, where_params + [page_size, offset])


        


        for order in orders:


            items_query = """


                SELECT product_name, product_image, price, quantity, total_price


                FROM shop_order_items


                WHERE order_id = %s


            """


            order['items'] = self.db.query(items_query, (order['id'],))


        


        count_query = f"""


            SELECT COUNT(*) as total


            FROM shop_orders o


            WHERE {where_clause}


        """


        


        total_result = self.db.query_one(count_query, where_params)


        total = total_result['total'] if total_result else 0


        has_more = (page * page_size) < total


        


        return orders, total, has_more


    


    def get_order(self, order_id, user_id):


        """获取订单详情"""


        order = self.db.select_one('shop_orders', where='id = %s AND user_id = %s', where_params=(order_id, user_id))


        


        if order:


            items_query = """


                SELECT product_id, sku_id, product_name, product_image, 


                       price, quantity, total_price, attributes


                FROM shop_order_items


                WHERE order_id = %s


            """


            


            items = self.db.query(items_query, (order_id,))


            


            for item in items:


                if item['attributes']:


                    try:


                        item['attributes'] = json.loads(item['attributes'])


                    except:


                        item['attributes'] = {}


                else:


                    item['attributes'] = {}


            


            order['items'] = items


        


        return order


    


    def update_order_status(self, order_id, status):


        """更新订单状态"""


        return self.db.update('shop_orders', {'status': status}, where='id = %s', where_params=(order_id,))


    


    def create_payment(self, payment_data):


        """创建支付记录"""


        return self.db.insert('shop_payments', payment_data)


    


    def get_payment(self, payment_no):


        """获取支付记录"""


        return self.db.select_one('shop_payments', where='payment_no = %s', where_params=(payment_no,))


    


    def update_payment(self, payment_no, update_data):


        """更新支付状态"""


        return self.db.update('shop_payments', update_data, where='payment_no = %s', where_params=(payment_no,))


    


    def update_order_payment(self, order_id, update_data):


        """更新订单支付状态"""


        return self.db.update('shop_orders', update_data, where='id = %s', where_params=(order_id,))


    


    def get_cart_count(self, user_id):


        """获取购物车商品数量"""


        cart_count_query = """


            SELECT SUM(quantity) as cart_count


            FROM shop_carts c


            LEFT JOIN shop_products p ON c.product_id = p.id


            WHERE c.user_id = %s AND p.status = 1


        """


        cart_count_result = self.db.query_one(cart_count_query, (user_id,))


        return cart_count_result['cart_count'] or 0


    


    def get_order_stats(self, user_id):


        """获取订单统计"""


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


        return self.db.query_one(order_stats_query, (user_id,))


    


    def get_categories(self):


        """获取商品分类列表"""


        categories_query = """


            SELECT id, name, image as icon, sort_order, status


            FROM shop_categories 


            WHERE status = 1 


            ORDER BY sort_order ASC


        """


        return self.db.query(categories_query)


    


    def get_products(self, category_id=None, is_hot=None, page=1, page_size=12):


        """获取商品列表"""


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


        


        count_query = f"""


            SELECT COUNT(*) as total


            FROM shop_products p


            WHERE {where_clause}


        """


        total_result = self.db.query_one(count_query, params)


        total = total_result['total']


        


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


        products = self.db.query(products_query, params)


        


        has_more = (page * page_size) < total


        


        return products, total, has_more


    


    def get_product(self, product_id):


        """获取商品详情"""


        product_query = """


            SELECT p.id, p.name, p.main_image, p.price, p.original_price, 


                   p.sales, p.stock, p.is_hot, p.description, p.detail,


                   c.name as category_name


            FROM shop_products p


            LEFT JOIN shop_categories c ON p.category_id = c.id


            WHERE p.id = %s AND p.status = 1


        """


        product = self.db.query_one(product_query, (product_id,))


        


        if product:


            skus_query = """


                SELECT id, product_id, attributes, price, stock, sku_code


                FROM shop_product_skus


                WHERE product_id = %s AND status = 1


                ORDER BY id ASC


            """


            product['skus'] = self.db.query(skus_query, (product_id,))


            


            images_query = """


                SELECT image_url, sort_order


                FROM shop_product_images


                WHERE product_id = %s


                ORDER BY sort_order ASC


            """


            images = self.db.query(images_query, (product_id,))


            


            image_list = [product['main_image']]


            for img in images:


                image_list.append(img['image_url'])


            


            product['images'] = image_list


        


        return product


    


    def get_cart(self, user_id):


        """获取购物车列表"""


        cart_query = """


            SELECT c.id, c.product_id, c.sku_id, c.quantity,


                   p.name, p.main_image, p.price as product_price,


                   s.price as sku_price, s.stock as sku_stock,


                   p.stock as product_stock, s.attributes


            FROM shop_carts c


            LEFT JOIN shop_products p ON c.product_id = p.id


            LEFT JOIN shop_product_skus s ON c.sku_id = s.id


            WHERE c.user_id = %s AND p.status = 1


            ORDER BY c.created_at DESC


        """


        return self.db.query(cart_query, (user_id,))


    


    def add_to_cart(self, user_id, product_id, sku_id, quantity):


        """添加到购物车"""


        existing_cart = self.db.select_one(


            'shop_carts',


            where='user_id = %s AND product_id = %s AND sku_id = %s',


            where_params=(user_id, product_id, sku_id)


        )


        


        if existing_cart:


            return self.db.update('shop_carts', {'quantity': existing_cart['quantity'] + quantity}, where='id = %s', where_params=(existing_cart['id'],))


        else:


            cart_data = {


                'user_id': user_id,


                'product_id': product_id,


                'sku_id': sku_id,


                'quantity': quantity


            }


            return self.db.insert('shop_carts', cart_data)


    


    def update_cart_item(self, cart_id, user_id, quantity):


        """更新购物车项"""


        return self.db.update('shop_carts', {'quantity': quantity}, where='id = %s AND user_id = %s', where_params=(cart_id, user_id))


    


    def delete_cart_item(self, cart_id, user_id):


        """删除购物车项"""


        return self.db.delete_one('shop_carts', where='id = %s AND user_id = %s', where_params=(cart_id, user_id))


    


    def get_addresses(self, user_id):


        """获取收货地址列表"""


        return self.db.select('shop_addresses', where='user_id = %s', where_params=(user_id,), order_by='is_default DESC, id DESC')


    


    def create_address(self, user_id, address_data):


        """创建收货地址"""


        if address_data.get('is_default'):


            self.db.update('shop_addresses', {'is_default': 0}, where='user_id = %s', where_params=(user_id,))


        


        address_data['user_id'] = user_id


        return self.db.insert('shop_addresses', address_data)


    


    def update_address(self, address_id, user_id, update_data):


        """更新收货地址"""


        if update_data.get('is_default'):


            self.db.update('shop_addresses', {'is_default': 0}, where='user_id = %s', where_params=(user_id,))


        


        return self.db.update('shop_addresses', update_data, where='id = %s AND user_id = %s', where_params=(address_id, user_id))


    


    def delete_address(self, address_id, user_id):


        """删除收货地址"""


        return self.db.update('shop_addresses', {'status': 0}, where='id = %s AND user_id = %s', where_params=(address_id, user_id))


    


    def set_default_address(self, address_id, user_id):


        """设置默认地址"""


        self.db.update('shop_addresses', {'is_default': 0}, where='user_id = %s', where_params=(user_id,))


        return self.db.update('shop_addresses', {'is_default': 1}, where='id = %s AND user_id = %s', where_params=(address_id, user_id))



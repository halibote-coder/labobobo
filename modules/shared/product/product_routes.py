"""
产品模块路由
"""

from flask import Blueprint, render_template

bp = Blueprint('product', __name__, template_folder='templates')

products_db = [
    {'id': 1, 'name': '产品A', 'price': 100, 'category': 'electronics', 'content': '电子产品A的描述'},
    {'id': 2, 'name': '产品B', 'price': 200, 'category': 'electronics', 'content': '电子产品B的描述'},
    {'id': 3, 'name': '产品C', 'price': 50, 'category': 'clothing', 'content': '服装产品C的描述'},
    {'id': 4, 'name': '产品D', 'price': 150, 'category': 'clothing', 'content': '服装产品D的描述'},
    {'id': 5, 'name': '产品E', 'price': 80, 'category': 'books', 'content': '书籍产品E的描述'},
]


@bp.route('/products')
@bp.route('/products/<category>')
def products(category=None):
    """产品页面 - 可选分类"""
    if category:
        filtered_products = [p for p in products_db if p['category'] == category]
    else:
        filtered_products = products_db

    categories = list(set(p['category'] for p in products_db))

    return render_template('products.html',
                           title='产品列表',
                           products=filtered_products,
                           category=category,
                           categories=categories)


@bp.route('/product/<int:product_id>')
def product_detail(product_id):
    """产品详情页面"""
    product = next((p for p in products_db if p['id'] == product_id), None)
    if product:
        return render_template('product_detail.html',
                               title=product['name'],
                               product=product)
    else:
        return render_template('404.html',
                               title='产品不存在',
                               message='抱歉，找不到该产品'), 404

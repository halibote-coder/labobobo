def format_price(price):
    """格式化价格"""
    return f"¥{price:.2f}"


def truncate_text(text, length=100):
    """截断文本"""
    if len(text) <= length:
        return text
    return text[:length] + '...'


def get_categories_from_products(products):
    """从产品列表中提取分类"""
    categories = set()
    for product in products:
        categories.add(product.get('category', '未分类'))
    return list(categories)

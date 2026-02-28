"""
格式化函数
"""


def format_price(price):
    """
    格式化价格显示
    
    Args:
        price: 价格数值
        
    Returns:
        格式化后的价格字符串
    """
    if price is None:
        return '0.00'
    return f"{float(price):.2f}"


def truncate_text(text, length=100):
    """
    截断文本
    
    Args:
        text: 原始文本
        length: 最大长度
        
    Returns:
        截断后的文本
    """
    if text is None:
        return ''
    if len(text) <= length:
        return text
    return text[:length] + '...'

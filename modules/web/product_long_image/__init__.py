from flask import Blueprint

bp = Blueprint('product_long_image', __name__, url_prefix='/api/product-long-image', template_folder='templates')

from . import product_long_image_routes

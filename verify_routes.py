import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("Testing route registration...")

try:
    from flask import Flask
    from modules.web.product_long_image.product_long_image_routes import bp as product_long_image_bp
    
    test_app = Flask(__name__)
    test_app.register_blueprint(product_long_image_bp)
    
    print("\n=== Registered Routes ===")
    for rule in test_app.url_map.iter_rules():
        if 'product-long-image' in rule.rule:
            methods = ', '.join([m for m in rule.methods if m not in ['HEAD', 'OPTIONS']])
            print(f"{methods:20s} {rule.rule}")
            if 'generate-ai-scene' in rule.rule:
                print(f"  ✓ AI scene route found!")
    
    print("\n=== Route Information ===")
    print("Blueprint name:", product_long_image_bp.name)
    print("URL prefix:", product_long_image_bp.url_prefix)
    print("Template folder:", product_long_image_bp.template_folder)
    
    print("\n✓ All routes registered successfully!")
    print(f"\nAI Scene Route URL: http://127.0.0.1:5000/api/product-long-image/generate-ai-scene")
    
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()

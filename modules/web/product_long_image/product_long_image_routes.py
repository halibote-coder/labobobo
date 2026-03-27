from flask import Blueprint, request, jsonify, render_template
from config.database import BaseMySql
from common.auth.decorators import token_required
from modules.web.product_long_image.product_long_image_services import ProductLongImageService
import os
from PIL import Image, ImageDraw, ImageFont
import requests
import json
from datetime import datetime

bp = Blueprint('product_long_image', __name__, url_prefix='/api/product-long-image', template_folder='templates')
service = ProductLongImageService()
db = BaseMySql()


@bp.route('/index')
def index():
    """产品长图生成首页 - 官网"""
    return render_template('official_website.html')


@bp.route('/studio')
def studio():
    """生图工作室"""
    return render_template('product_long_image_index.html')


@bp.route('/upload', methods=['POST'])
@token_required
def upload_image(current_user):
    """上传图片"""
    try:
        user_id = current_user['id']

        if 'file' not in request.files:
            return jsonify({'code': 400, 'message': '请选择图片文件'}), 400

        file = request.files['file']
        result = service.upload_image(file, user_id)

        if result['code'] != 0:
            return jsonify(result), 400

        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'上传失败: {str(e)}'}), 500


@bp.route('/create', methods=['POST'])
@token_required
def create_product_image(current_user):
    """创建产品图片记录"""
    try:
        user_id = current_user['id']
        data = request.get_json()

        product_name = data.get('product_name')
        front_image = data.get('front_image')
        side_image = data.get('side_image')
        top_image = data.get('top_image')
        selling_points = data.get('selling_points', '')
        language = data.get('language', 'zh-CN')
        model = data.get('model', 'nano-banana')
        size = data.get('size', '1024x1024')
        quality = data.get('quality', 'standard')
        count = int(data.get('count', 1))
        style = data.get('style', 'vivid')
        detail_type = data.get('detail_type', 'white_bg')

        if not all([product_name, front_image]):
            return jsonify({'code': 400, 'message': '产品名称和正面图不能为空'}), 400

        result = service.create_product_image(
            user_id, 
            product_name, 
            front_image, 
            side_image, 
            top_image, 
            selling_points,
            language,
            model,
            size,
            quality,
            count,
            style,
            detail_type
        )

        if result['code'] != 0:
            return jsonify(result), 400

        product_image_id = result['data']['product_image_id']

        service.update_product_image_status(product_image_id, 1)

        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'创建失败: {str(e)}'}), 500


@bp.route('/list', methods=['GET'])
@token_required
def get_product_images(current_user):
    """获取产品图片列表"""
    try:
        user_id = current_user['id']
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 20, type=int)

        result = service.get_product_images(user_id, page, page_size)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500


@bp.route('/detail/<int:product_image_id>', methods=['GET'])
@token_required
def get_product_image_detail(current_user, product_image_id):
    """获取产品图片详情"""
    try:
        user_id = current_user['id']
        result = service.get_product_image_detail(user_id, product_image_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500


@bp.route('/download/<int:product_image_id>', methods=['GET'])
@token_required
def download_concatenated_image(current_user, product_image_id):
    """下载拼接后的长图"""
    try:
        user_id = current_user['id']
        language_code = request.args.get('language_code', 'zh-CN')
        
        product = db.select_one(
            'product_images',
            where='id = %s AND user_id = %s',
            where_params=(product_image_id, user_id)
        )
        
        if not product:
            return jsonify({'code': 404, 'message': '产品不存在'}), 404
        
        ai_images = db.select(
            'product_ai_images',
            where='product_image_id = %s AND language_code = %s',
            where_params=(product_image_id, language_code),
            order_by='sort_order ASC'
        )
        
        if not ai_images:
            return jsonify({'code': 404, 'message': '没有找到生成的图片'}), 404
        
        concatenated_path = concatenate_images(ai_images, product_image_id, language_code)
        
        from flask import send_file
        return send_file(
            concatenated_path,
            mimetype='image/jpeg',
            as_attachment=True,
            download_name=f'product_images_{language_code}.jpg'
        )
        
    except Exception as e:
        return jsonify({'code': 500, 'message': f'下载失败: {str(e)}'}), 500


def concatenate_images(ai_images, product_image_id, language_code):
    """拼接多张图片为一张长图"""
    try:
        images = []
        max_width = 0
        
        for ai_img in ai_images:
            img_path = ai_img['image_path']
            if os.path.exists(img_path):
                img = Image.open(img_path).convert('RGB')
                images.append(img)
                if img.width > max_width:
                    max_width = img.width
        
        if not images:
            raise Exception('没有有效的图片')
        
        total_height = sum(img.height for img in images)
        
        result = Image.new('RGB', (max_width, total_height), (255, 255, 255))
        
        current_y = 0
        for img in images:
            result.paste(img, (0, current_y))
            current_y += img.height
        
        output_filename = f"concatenated_{product_image_id}_{language_code}_{datetime.now().strftime('%Y%m%d%H%M%S')}.jpg"
        output_path = os.path.join('uploads/product_long_images/final', output_filename)
        
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        result.save(output_path, quality=95)
        
        return output_path
        
    except Exception as e:
        raise Exception(f'拼接图片失败: {str(e)}')


@bp.route('/delete/<int:product_image_id>', methods=['DELETE'])
@token_required
def delete_product_image(current_user, product_image_id):
    """删除产品图片"""
    try:
        user_id = current_user['id']
        result = service.delete_product_image(user_id, product_image_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'删除失败: {str(e)}'}), 500


@bp.route('/languages', methods=['GET'])
def get_supported_languages():
    """获取支持的语言列表"""
    try:
        result = service.get_supported_languages()
        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'获取失败: {str(e)}'}), 500


@bp.route('/generate', methods=['POST'])
@token_required
def generate_long_image(current_user):
    """生成产品长图"""
    try:
        user_id = current_user['id']
        data = request.get_json()

        product_image_id = data.get('product_image_id')
        language_codes = data.get('language_codes', ['zh-CN'])

        if not product_image_id:
            return jsonify({'code': 400, 'message': '产品ID不能为空'}), 400

        product = db.select_one(
            'product_images',
            where='id = %s AND user_id = %s',
            where_params=(product_image_id, user_id)
        )

        if not product:
            return jsonify({'code': 404, 'message': '产品不存在'}), 404

        service.update_product_image_status(product_image_id, 1)

        try:
            for language_code in language_codes:
                generate_single_long_image(product_image_id, language_code, product)

            service.update_product_image_status(product_image_id, 2)

            return jsonify({
                'code': 0,
                'message': '生成成功',
                'data': {
                    'product_image_id': product_image_id
                }
            })
        except Exception as e:
            service.update_product_image_status(product_image_id, 3, str(e))
            raise

    except Exception as e:
        return jsonify({'code': 500, 'message': f'生成失败: {str(e)}'}), 500


def generate_single_long_image(product_image_id, language_code, product):
    """生成单个语言的AI图片"""
    try:
        product_name = product['product_name']
        selling_points = product['selling_points']
        model = product.get('model', 'nano-banana')
        size = product.get('size', '1024x1024')
        quality = product.get('quality', 'standard')
        style = product.get('style', 'vivid')
        count = product.get('count', 1)
        
        print(f"\n========== 开始生成图片 ==========")
        print(f"product_image_id: {product_image_id}")
        print(f"language_code: {language_code}")
        print(f"count: {count} (type: {type(count)})")
        print(f"model: {model}")
        print(f"size: {size}")

        translated_name = translate_text(product_name, language_code)
        translated_points = translate_text(selling_points, language_code)

        ai_result = service.generate_multiple_ai_images(
            translated_name,
            translated_points,
            language_code,
            model,
            size,
            quality,
            style,
            count
        )
        
        print(f"AI生成结果: code={ai_result['code']}, images_count={len(ai_result['data'].get('images', []))}")

        if ai_result['code'] == 0 and ai_result['data'].get('images'):
            import requests
            os.makedirs('uploads/product_long_images/final', exist_ok=True)
            
            print(f"开始保存 {len(ai_result['data']['images'])} 张图片...")
            
            for idx, img_data in enumerate(ai_result['data']['images']):
                ai_image_url = img_data['image_url']
                detail_type = img_data.get('detail_type', f'type_{idx}')
                prompt = img_data.get('prompt', '')
                
                print(f"保存图片 {idx+1}: {detail_type}, URL: {ai_image_url}")
                
                ai_image_filename = f"ai_{language_code}_{detail_type}_{datetime.now().strftime('%Y%m%d%H%M%S')}.jpg"
                ai_image_path = os.path.join('uploads/product_long_images/final', ai_image_filename)
                
                response = requests.get(ai_image_url)
                with open(ai_image_path, 'wb') as f:
                    f.write(response.content)
                
                img = Image.open(ai_image_path)
                width, height = img.size
                file_size = os.path.getsize(ai_image_path)
                
                print(f"图片保存成功: {ai_image_path}, 尺寸: {width}x{height}")
                
                service.save_ai_image(
                    product_image_id,
                    language_code,
                    detail_type,
                    ai_image_path,
                    prompt,
                    width,
                    height,
                    file_size,
                    idx
                )
                
                print(f"图片记录保存到数据库: product_image_id={product_image_id}, detail_type={detail_type}")

    except Exception as e:
        print(f"\n✗ 生成图片失败: {str(e)}")
        import traceback
        traceback.print_exc()
        raise Exception(f'生成{language_code}图片失败: {str(e)}')


def translate_text(text, target_language):
    """翻译文本（集成AI翻译）"""
    try:
        if not text:
            return text

        language_map = {
            'zh-CN': 'Chinese',
            'en-US': 'English',
            'ja-JP': 'Japanese',
            'ko-KR': 'Korean',
            'es-ES': 'Spanish',
            'fr-FR': 'French',
            'de-DE': 'German',
            'it-IT': 'Italian',
            'pt-BR': 'Portuguese',
            'ru-RU': 'Russian',
            'ar-SA': 'Arabic',
            'th-TH': 'Thai',
            'vi-VN': 'Vietnamese',
            'id-ID': 'Indonesian',
            'ms-MY': 'Malay'
        }

        target_lang = language_map.get(target_language, 'English')

        if target_language == 'zh-CN':
            return text

        api_key = os.getenv('DEEPSEEK_API_KEY', '')
        if not api_key:
            return text

        prompt = f"Translate the following text to {target_lang}. Only return the translated text, no explanations:\n\n{text}"

        try:
            response = requests.post(
                'https://api.deepseek.com/v1/chat/completions',
                headers={
                    'Content-Type': 'application/json',
                    'Authorization': f'Bearer {api_key}'
                },
                json={
                    'model': 'deepseek-chat',
                    'messages': [
                        {'role': 'system', 'content': 'You are a professional translator. Translate the given text accurately and naturally.'},
                        {'role': 'user', 'content': prompt}
                    ],
                    'temperature': 0.3,
                    'max_tokens': 2000
                },
                timeout=30
            )

            if response.status_code == 200:
                result = response.json()
                translated_text = result['choices'][0]['message']['content'].strip()
                return translated_text
            else:
                return text

        except Exception as e:
            print(f'翻译API调用失败: {e}')
            return text

    except Exception as e:
        print(f'翻译失败: {e}')
        return text


def create_long_image(front_image_path, side_image_path, top_image_path, ai_scene_paths, product_name, selling_points, language_code):
    """创建长图"""
    try:
        front_img = Image.open(front_image_path).convert('RGB')
        front_width, front_height = front_img.size

        target_width = 750
        scale = target_width / front_width
        front_img = front_img.resize((target_width, int(front_height * scale)), Image.LANCZOS)

        total_height = 200

        total_height += front_img.height + 40

        if side_image_path and os.path.exists(side_image_path):
            side_img = Image.open(side_image_path).convert('RGB')
            side_img = side_img.resize((target_width, int(side_img.height * scale)), Image.LANCZOS)
            total_height += side_img.height + 40

        if top_image_path and os.path.exists(top_image_path):
            top_img = Image.open(top_image_path).convert('RGB')
            top_img = top_img.resize((target_width, int(top_img.height * scale)), Image.LANCZOS)
            total_height += top_img.height + 40

        ai_images = []
        if ai_scene_paths:
            for ai_scene_path in ai_scene_paths:
                if ai_scene_path and os.path.exists(ai_scene_path):
                    ai_scene_img = Image.open(ai_scene_path).convert('RGB')
                    ai_scene_width, ai_scene_height = ai_scene_img.size
                    if ai_scene_width > 0:
                        ai_scale = target_width / ai_scene_width
                        ai_scene_img = ai_scene_img.resize((target_width, int(ai_scene_height * ai_scale)), Image.LANCZOS)
                        ai_images.append(ai_scene_img)
                        total_height += ai_scene_img.height + 40

        if selling_points:
            points_lines = selling_points.split('\n')
            total_height += len(points_lines) * 60 + 100

        total_height += 150

        long_img = Image.new('RGB', (target_width, total_height), (255, 255, 255))
        draw = ImageDraw.Draw(long_img)

        try:
            title_font = ImageFont.truetype("arial.ttf", 36)
            text_font = ImageFont.truetype("arial.ttf", 24)
        except:
            title_font = ImageFont.load_default()
            text_font = ImageFont.load_default()

        draw.rectangle([0, 0, target_width, 200], fill=(52, 152, 219))

        title_bbox = draw.textbbox((0, 0), product_name, font=title_font)
        title_width = title_bbox[2] - title_bbox[0]
        title_x = (target_width - title_width) // 2
        title_y = 80

        draw.text((title_x, title_y), product_name, fill=(255, 255, 255), font=title_font)

        current_y = 220
        long_img.paste(front_img, (0, current_y))
        current_y += front_img.height + 40

        if side_image_path and os.path.exists(side_image_path):
            side_img = Image.open(side_image_path).convert('RGB')
            side_img = side_img.resize((target_width, int(side_img.height * scale)), Image.LANCZOS)
            long_img.paste(side_img, (0, current_y))
            current_y += side_img.height + 40

        if top_image_path and os.path.exists(top_image_path):
            top_img = Image.open(top_image_path).convert('RGB')
            top_img = top_img.resize((target_width, int(top_img.height * scale)), Image.LANCZOS)
            long_img.paste(top_img, (0, current_y))
            current_y += top_img.height + 40

        for ai_img in ai_images:
            long_img.paste(ai_img, (0, current_y))
            current_y += ai_img.height + 40

        if selling_points:
            draw.text((30, current_y), "Product Features:", fill=(52, 152, 219), font=title_font)
            current_y += 50

            points_lines = selling_points.split('\n')
            for line in points_lines:
                if line.strip():
                    draw.text((50, current_y), f"• {line.strip()}", fill=(51, 51, 51), font=text_font)
                    current_y += 60

        footer_y = total_height - 100
        draw.rectangle([0, footer_y, target_width, total_height], fill=(52, 152, 219))
        draw.text((target_width // 2 - 100, footer_y + 35), "Generated by AI", fill=(255, 255, 255), font=text_font)

        output_filename = f"long_image_{language_code}_{datetime.now().strftime('%Y%m%d%H%M%S')}.jpg"
        output_path = os.path.join('uploads/product_long_images/final', output_filename)
        long_img.save(output_path, 'JPEG', quality=95)

        return output_path

    except Exception as e:
        raise Exception(f'创建长图失败: {str(e)}')


@bp.route('/regenerate', methods=['POST'])
@token_required
def regenerate_long_image(current_user):
    """重新生成长图"""
    try:
        user_id = current_user['id']
        data = request.get_json()

        product_image_id = data.get('product_image_id')
        language_code = data.get('language_code')

        if not product_image_id or not language_code:
            return jsonify({'code': 400, 'message': '产品ID和语言代码不能为空'}), 400

        product = db.select_one(
            'product_images',
            where='id = %s AND user_id = %s',
            where_params=(product_image_id, user_id)
        )

        if not product:
            return jsonify({'code': 404, 'message': '产品不存在'}), 404

        db.delete(
            'product_long_images',
            where='product_image_id = %s AND language_code = %s',
            where_params=(product_image_id, language_code)
        )

        generate_single_long_image(product_image_id, language_code, product)

        return jsonify({
            'code': 0,
            'message': '重新生成成功',
            'data': {
                'product_image_id': product_image_id,
                'language_code': language_code
            }
        })

    except Exception as e:
        return jsonify({'code': 500, 'message': f'重新生成失败: {str(e)}'}), 500


@bp.route('/generate-ai-scene', methods=['POST'])
@token_required
def generate_ai_scene_image(current_user):
    """生成AI场景图"""
    try:
        user_id = current_user['id']
        data = request.get_json()

        product_name = data.get('product_name')
        selling_points = data.get('selling_points', '')
        language_code = data.get('language_code', 'zh-CN')
        model = data.get('model', 'nano-banana')
        size = data.get('size', '1024x1024')
        quality = data.get('quality', 'standard')
        style = data.get('style', 'vivid')
        detail_type = data.get('detail_type', 'white_bg')

        if not product_name:
            return jsonify({'code': 400, 'message': '产品名称不能为空'}), 400

        result = service.generate_ai_scene_image(
            product_name, 
            selling_points, 
            language_code,
            model,
            size,
            quality,
            style,
            detail_type
        )

        if result['code'] != 0:
            return jsonify(result), 400

        return jsonify(result)
    except Exception as e:
        return jsonify({'code': 500, 'message': f'生成失败: {str(e)}'}), 500

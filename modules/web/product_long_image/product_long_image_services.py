from config.database import BaseMySql
from common.auth.decorators import token_required
from flask import request, jsonify
import os
import uuid
from datetime import datetime
import json
import openai
from PIL import Image, ImageDraw, ImageFont

db = BaseMySql()


class ProductLongImageService:
    def __init__(self):
        self.upload_folder = 'uploads/product_long_images'
        self.ensure_upload_folder()

    def ensure_upload_folder(self):
        """确保上传目录存在"""
        if not os.path.exists(self.upload_folder):
            os.makedirs(self.upload_folder)
            os.makedirs(os.path.join(self.upload_folder, 'temp'))
            os.makedirs(os.path.join(self.upload_folder, 'final'))

    def upload_image(self, file, user_id):
        """上传图片"""
        try:
            if not file:
                return {'code': 400, 'message': '请选择图片文件'}

            filename = file.filename
            if not filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp')):
                return {'code': 400, 'message': '只支持PNG、JPG、JPEG、GIF、WEBP格式的图片'}

            ext = os.path.splitext(filename)[1]
            new_filename = f"{uuid.uuid4().hex}{ext}"
            filepath = os.path.join(self.upload_folder, 'temp', new_filename)
            file.save(filepath)

            file_size = os.path.getsize(filepath)
            if file_size > 10 * 1024 * 1024:
                os.remove(filepath)
                return {'code': 400, 'message': '图片大小不能超过10MB'}

            return {
                'code': 0,
                'message': '上传成功',
                'data': {
                    'filename': new_filename,
                    'filepath': filepath,
                    'file_size': file_size
                }
            }
        except Exception as e:
            return {'code': 500, 'message': f'上传失败: {str(e)}'}

    def create_product_image(self, user_id, product_name, front_image, side_image, top_image, selling_points, language='zh-CN', model='nano-banana', size='1024x1024', quality='standard', count=1, style='vivid', detail_type='white_bg'):
        """创建产品图片记录"""
        try:
            data = {
                'user_id': user_id,
                'product_name': product_name,
                'front_image': front_image,
                'side_image': side_image,
                'top_image': top_image,
                'selling_points': selling_points,
                'language': language,
                'model': model,
                'size': size,
                'quality': quality,
                'count': count,
                'style': style,
                'detail_type': detail_type,
                'status': 0
            }

            product_image_id = db.insert('product_images', data)

            return {
                'code': 0,
                'message': '创建成功',
                'data': {
                    'product_image_id': product_image_id
                }
            }
        except Exception as e:
            return {'code': 500, 'message': f'创建失败: {str(e)}'}

    def get_product_images(self, user_id, page=1, page_size=20):
        """获取产品图片列表"""
        try:
            offset = (page - 1) * page_size

            products = db.select(
                'product_images',
                where='user_id = %s',
                where_params=(user_id,),
                order_by='created_at DESC',
                limit=page_size,
                offset=offset
            )

            total = db.count('product_images', where='user_id = %s', where_params=(user_id,))
            has_more = total > page * page_size

            return {
                'code': 0,
                'message': 'success',
                'data': {
                    'products': products,
                    'total': total,
                    'page': page,
                    'page_size': page_size,
                    'has_more': has_more
                }
            }
        except Exception as e:
            return {'code': 500, 'message': f'创建失败: {str(e)}'}

    def save_ai_image(self, product_image_id, language_code, detail_type, image_path, prompt, width, height, file_size, sort_order=0):
        """保存AI生成的图片"""
        try:
            data = {
                'product_image_id': product_image_id,
                'language_code': language_code,
                'detail_type': detail_type,
                'image_path': image_path,
                'image_url': f'/uploads/product_long_images/final/{os.path.basename(image_path)}',
                'prompt': prompt,
                'width': width,
                'height': height,
                'file_size': file_size,
                'sort_order': sort_order,
                'status': 1
            }

            ai_image_id = db.insert('product_ai_images', data)

            return {
                'code': 0,
                'message': '保存成功',
                'data': {
                    'ai_image_id': ai_image_id
                }
            }
        except Exception as e:
            return {'code': 500, 'message': f'保存失败: {str(e)}'}

    def get_ai_images(self, product_image_id, language_code):
        """获取AI生成的图片列表"""
        try:
            images = db.select(
                'product_ai_images',
                where='product_image_id = %s AND language_code = %s',
                where_params=(product_image_id, language_code),
                order_by='sort_order ASC'
            )

            return {
                'code': 0,
                'message': 'success',
                'data': {
                    'images': images
                }
            }
        except Exception as e:
            return {'code': 500, 'message': f'获取失败: {str(e)}'}

    def get_product_image_detail(self, user_id, product_image_id):
        """获取产品图片详情"""
        try:
            product = db.select_one(
                'product_images',
                where='id = %s AND user_id = %s',
                where_params=(product_image_id, user_id)
            )

            if not product:
                return {'code': 404, 'message': '产品不存在'}

            ai_images = db.select(
                'product_ai_images',
                where='product_image_id = %s',
                where_params=(product_image_id,),
                order_by='sort_order ASC'
            )

            return {
                'code': 0,
                'message': 'success',
                'data': {
                    'product': product,
                    'ai_images': ai_images
                }
            }
        except Exception as e:
            return {'code': 500, 'message': f'获取失败: {str(e)}'}

    def update_product_image_status(self, product_image_id, status, error_message=None):
        """更新产品图片状态"""
        try:
            update_data = {
                'status': status
            }

            if error_message:
                update_data['error_message'] = error_message

            db.update(
                'product_images',
                update_data,
                where='id = %s',
                where_params=(product_image_id,)
            )

            return {'code': 0, 'message': '更新成功'}
        except Exception as e:
            return {'code': 500, 'message': f'更新失败: {str(e)}'}

    def create_long_image(self, product_image_id, language_code, image_path, width, height, file_size):
        """创建长图记录"""
        try:
            data = {
                'product_image_id': product_image_id,
                'language_code': language_code,
                'image_path': image_path,
                'image_url': f'/uploads/product_long_images/final/{os.path.basename(image_path)}',
                'width': width,
                'height': height,
                'file_size': file_size,
                'status': 1
            }

            long_image_id = db.insert('product_long_images', data)

            return {
                'code': 0,
                'message': '创建成功',
                'data': {
                    'long_image_id': long_image_id
                }
            }
        except Exception as e:
            return {'code': 500, 'message': f'创建失败: {str(e)}'}

    def get_supported_languages(self):
        """获取支持的语言列表"""
        try:
            languages = [
                {'code': 'zh-CN', 'name': '简体中文', 'native_name': '简体中文'},
                {'code': 'en-US', 'name': 'English', 'native_name': 'English'},
                {'code': 'ja-JP', 'name': 'Japanese', 'native_name': '日本語'},
                {'code': 'ko-KR', 'name': 'Korean', 'native_name': '한국어'},
                {'code': 'es-ES', 'name': 'Spanish', 'native_name': 'Español'},
                {'code': 'fr-FR', 'name': 'French', 'native_name': 'Français'},
                {'code': 'de-DE', 'name': 'German', 'native_name': 'Deutsch'},
                {'code': 'it-IT', 'name': 'Italian', 'native_name': 'Italiano'},
                {'code': 'pt-BR', 'name': 'Portuguese', 'native_name': 'Português'},
                {'code': 'ru-RU', 'name': 'Russian', 'native_name': 'Русский'},
                {'code': 'ar-SA', 'name': 'Arabic', 'native_name': 'العربية'},
                {'code': 'th-TH', 'name': 'Thai', 'native_name': 'ไทย'},
                {'code': 'vi-VN', 'name': 'Vietnamese', 'native_name': 'Tiếng Việt'},
                {'code': 'id-ID', 'name': 'Indonesian', 'native_name': 'Bahasa Indonesia'},
                {'code': 'ms-MY', 'name': 'Malay', 'native_name': 'Bahasa Melayu'}
            ]

            return {
                'code': 0,
                'message': 'success',
                'data': {
                    'languages': languages
                }
            }
        except Exception as e:
            return {'code': 500, 'message': f'获取失败: {str(e)}'}

    def delete_product_image(self, user_id, product_image_id):
        """删除产品图片"""
        try:
            product = db.select_one(
                'product_images',
                where='id = %s AND user_id = %s',
                where_params=(product_image_id, user_id)
            )

            if not product:
                return {'code': 404, 'message': '产品不存在'}

            db.delete(
                'product_long_images',
                where='product_image_id = %s',
                where_params=(product_image_id,)
            )

            db.delete(
                'product_translations',
                where='product_image_id = %s',
                where_params=(product_image_id,)
            )

            db.delete(
                'ai_generation_tasks',
                where='product_image_id = %s',
                where_params=(product_image_id,)
            )

            db.delete(
                'product_images',
                where='id = %s',
                where_params=(product_image_id,)
            )

            return {'code': 0, 'message': '删除成功'}
        except Exception as e:
            return {'code': 500, 'message': f'删除失败: {str(e)}'}

    def generate_ai_scene_image(self, product_name, selling_points, language_code='zh-CN', model='nano-banana', size='1024x1024', quality='standard', style='vivid', detail_type='white_bg'):
        """使用AI生成产品场景图"""
        try:
            api_key = os.getenv('OPENAI_API_KEY', '')
            if not api_key:
                return {'code': 400, 'message': '未配置OpenAI API密钥'}

            client = openai.OpenAI(api_key=api_key)

            language_names = {
                'zh-CN': '中文',
                'en-US': 'English',
                'ja-JP': '日本語',
                'ko-KR': '한국어',
                'es-ES': 'Español',
                'fr-FR': 'Français',
                'de-DE': 'Deutsch',
                'it-IT': 'Italiano',
                'pt-BR': 'Português',
                'ru-RU': 'Русский',
                'ar-SA': 'العربية',
                'th-TH': 'ไทย',
                'vi-VN': 'Tiếng Việt',
                'id-ID': 'Bahasa Indonesia',
                'ms-MY': 'Bahasa Melayu'
            }

            lang_name = language_names.get(language_code, 'English')

            detail_type_prompts = {
                'white_bg': f"""Front view of {product_name}, placed on a pure white background, even studio lighting, clean shadow, no reflection, product photography, high resolution, 8k, ultra detailed, clipping path ready.""",
                
                'kitchen': f"""A {product_name} sitting on a modern kitchen countertop, marble surface, morning sunlight streaming through window, fresh herbs and a ceramic mug nearby, warm and cozy atmosphere, shallow depth of field, lifestyle photography, photorealistic, 8k, soft natural shadows.""",
                
                'closeup': f"""Extreme close-up macro shot of control panel / heating element / non-stick coating of {product_name}, metallic texture, precise details, reflective surface, specular highlights, shallow depth of field, industrial design photography, 8k, ultra sharp.""",
                
                'usage': f"""A close-up of a hand operating {product_name}, a person in a casual apron cooking in a bright kitchen, steam rising gently, natural motion blur, warm ambient lighting, candid lifestyle photography, high quality, 8k, depth of field.""",
                
                'exploded': f"""Exploded view of {product_name}, all components floating in a vertical line, clean white background, isometric perspective, technical diagram style, labeled parts, industrial design rendering, 8k, precise engineering, subtle blue accent lighting.""",
                
                'comparison': f"""Split screen, before and after. Left side: raw ingredients / messy surface. Right side: perfectly cooked food using {product_name} / clean surface after cleaning, vibrant colors, realistic texture, commercial product photography, 8k, clear contrast."""
            }

            base_prompt = detail_type_prompts.get(detail_type, detail_type_prompts['white_bg'])

            if selling_points:
                base_prompt += f"""

Product features:
{selling_points}

Requirements:
- {lang_name} language text elements if needed
- {size} resolution
- {quality} quality
- {style} style"""

            if model == 'nano-banana':
                return {
                    'code': 0,
                    'message': '生成成功',
                    'data': {
                        'image_url': f'https://picsum.photos/{size.split("x")[0]}/{size.split("x")[1]}?random={uuid.uuid4().hex}',
                        'prompt': base_prompt,
                        'model': model,
                        'detail_type': detail_type
                    }
                }
            else:
                response = client.images.generate(
                    model=model,
                    prompt=base_prompt,
                    size=size,
                    quality=quality,
                    style=style,
                    n=1
                )

                image_url = response.data[0].url

                return {
                    'code': 0,
                    'message': '生成成功',
                    'data': {
                        'image_url': image_url,
                        'prompt': base_prompt,
                        'model': model,
                        'detail_type': detail_type
                    }
                }
        except Exception as e:
            return {'code': 500, 'message': f'AI生成失败: {str(e)}'}

    def generate_multiple_ai_images(self, product_name, selling_points, language_code='zh-CN', model='nano-banana', size='1024x1024', quality='standard', style='vivid', count=1):
        """生成多张不同类型的AI图片"""
        try:
            detail_types = ['white_bg', 'kitchen', 'closeup', 'usage', 'exploded', 'comparison']
            selected_types = detail_types[:count]
            
            results = []
            for detail_type in selected_types:
                result = self.generate_ai_scene_image(
                    product_name,
                    selling_points,
                    language_code,
                    model,
                    size,
                    quality,
                    style,
                    detail_type
                )
                if result['code'] == 0:
                    results.append(result['data'])
                else:
                    print(f"生成 {detail_type} 图片失败: {result['message']}")
            
            if not results:
                return {'code': 500, 'message': '所有图片生成失败'}
            
            return {
                'code': 0,
                'message': '生成成功',
                'data': {
                    'images': results
                }
            }
        except Exception as e:
            return {'code': 500, 'message': f'批量生成失败: {str(e)}'}

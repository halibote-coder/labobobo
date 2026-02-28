"""


移动端广告模块业务逻辑服务


"""





import datetime


from config.database import BaseMySql


from modules.mobile.mobile_ad.mobile_ad_models import MobileAdModel








class MobileAdService:


    """移动端广告业务逻辑服务"""


    


    def __init__(self):


        self.mobile_ad_model = MobileAdModel()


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


    


    def get_ad(self, position_code, user_id, ip_address, user_agent):
        """获取广告"""
        ad = self.mobile_ad_model.get_ad(position_code)
        
        if ad:
            self.mobile_ad_model.record_ad_view(ad['id'], user_id, ip_address, user_agent)
            self.mobile_ad_model.increment_view_count(ad['id'])
        
        return self.format_response(data={'ad': ad})
    
    def get_splash_ad(self, user_id, ip_address, user_agent):
        """获取开屏广告"""
        ad = self.mobile_ad_model.get_ad('splash_screen')
        
        if ad:
            self.mobile_ad_model.record_ad_view(ad['id'], user_id, ip_address, user_agent)
            self.mobile_ad_model.increment_view_count(ad['id'])
            return self.format_response(data={'ad': ad})
        else:
            default_images = [
                {
                    'id': 0,
                    'title': '默认广告1',
                    'image_url': '/static/images/splash/splash1.jpg',
                    'link_url': '/mobile/mood/index',
                    'ad_type': 'splash',
                    'position_code': 'splash'
                },
                {
                    'id': 0,
                    'title': '默认广告2',
                    'image_url': '/static/images/splash/splash2.jpg',
                    'link_url': '/mobile/mood/index',
                    'ad_type': 'splash',
                    'position_code': 'splash'
                },
                {
                    'id': 0,
                    'title': '默认广告3',
                    'image_url': '/static/images/splash/splash3.jpg',
                    'link_url': '/mobile/mood/index',
                    'ad_type': 'splash',
                    'position_code': 'splash'
                }
            ]
            return self.format_response(data={'ad': None, 'default_images': default_images})
    
    def record_click(self, ad_id, user_id, ip_address, user_agent):
        """记录广告点击"""
        if not ad_id:
            return self.format_error(400, '广告ID不能为空')
        
        self.mobile_ad_model.record_ad_click(ad_id, user_id, ip_address, user_agent)
        self.mobile_ad_model.increment_click_count(ad_id)
        
        return self.format_response(message='记录成功')



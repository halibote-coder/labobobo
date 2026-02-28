"""


广告管理模块业务逻辑服务


"""





import datetime


from config.database import BaseMySql


from modules.admin.admin_advertisement.admin_advertisement_models import AdvertisementModel








class AdvertisementService:


    """广告业务逻辑服务"""


    


    def __init__(self):


        self.advertisement_model = AdvertisementModel()


        self.db = BaseMySql()


    


    def format_response(self, data=None, message='success', has_more=False):


        """格式化响应"""


        response = {


            'code': 0,


            'message': message


        }


        if data is not None:


            response['data'] = data


        if has_more:


            response['has_more'] = has_more


        return response


    


    def format_error(self, code, message):


        """格式化错误响应"""


        return {


            'code': code,


            'message': message,


            'data': None


        }


    


    def get_advertisements(self, search=None, ad_type=None, status=None, page=1, page_size=10):


        """获取广告列表"""


        advertisements, total = self.advertisement_model.get_advertisements(search, ad_type, status, page, page_size)


        has_more = page * page_size < total


        


        return self.format_response(data={


            'advertisements': advertisements,


            'total': total,


            'page': page,


            'pageSize': page_size,


            'has_more': has_more


        })


    


    def get_advertisement(self, ad_id):


        """获取单个广告详情"""


        advertisement = self.advertisement_model.get_advertisement(ad_id)


        


        if not advertisement:


            return self.format_error(404, '广告不存在')


        


        return self.format_response(data={'advertisement': advertisement})


    


    def create_advertisement(self, title, image_url, link_url=None, ad_type='banner', position_code=None, status='active', start_time=None, end_time=None, priority=0):


        """创建广告"""


        if not title:


            return self.format_error(400, '广告标题不能为空')


        


        if not image_url:


            return self.format_error(400, '广告图片不能为空')


        


        ad_data = {


            'title': title,


            'image_url': image_url,


            'link_url': link_url,


            'ad_type': ad_type,


            'position_code': position_code,


            'status': status,


            'start_time': start_time,


            'end_time': end_time,


            'priority': priority,


            'created_at': datetime.datetime.now()


        }


        


        ad_id = self.advertisement_model.create_advertisement(ad_data)


        return self.format_response(data={'ad_id': ad_id}, message='创建广告成功')


    


    def update_advertisement(self, ad_id, update_data):


        """更新广告"""


        advertisement = self.advertisement_model.get_advertisement(ad_id)


        


        if not advertisement:


            return self.format_error(404, '广告不存在')


        


        update_data['updated_at'] = datetime.datetime.now()


        self.advertisement_model.update_advertisement(ad_id, update_data)


        


        return self.format_response(message='更新广告成功')


    


    def delete_advertisement(self, ad_id):


        """删除广告"""


        advertisement = self.advertisement_model.get_advertisement(ad_id)


        


        if not advertisement:


            return self.format_error(404, '广告不存在')


        


        self.advertisement_model.delete_advertisement(ad_id)


        return self.format_response(message='删除广告成功')


    


    def get_positions(self):


        """获取所有广告位"""


        positions = self.advertisement_model.get_positions()


        return self.format_response(data={'positions': positions})


    


    def get_statistics(self, ad_id=None):


        """获取广告统计"""


        statistics = self.advertisement_model.get_statistics(ad_id)


        return self.format_response(data=statistics)


    


    def batch_update_status(self, ad_ids, status):


        """批量更新广告状态"""


        if not ad_ids:


            return self.format_error(400, '请选择要更新的广告')


        


        count = self.advertisement_model.batch_update_status(ad_ids, status)


        return self.format_response(data={'updated_count': count}, message=f'成功更新 {count} 个广告状态')



"""


广告管理模块数据模型


"""





from config.database import BaseMySql








class AdvertisementModel:


    """广告数据模型"""


    


    def __init__(self):


        self.db = BaseMySql()


    


    def get_advertisements(self, search=None, ad_type=None, status=None, page=1, page_size=10):


        """获取广告列表"""


        offset = (page - 1) * page_size


        


        where_conditions = []


        where_params = []


        


        if search:


            where_conditions.append('(title LIKE %s OR description LIKE %s)')


            where_params.extend([f'%{search}%', f'%{search}%'])


        


        if ad_type:


            where_conditions.append('ad_type = %s')


            where_params.append(ad_type)


        


        if status:


            where_conditions.append('status = %s')


            where_params.append(status)


        


        where_clause = ' AND '.join(where_conditions) if where_conditions else '1=1'


        


        total = self.db.count('advertisements', where=where_clause, where_params=tuple(where_params) if where_params else None)


        


        where_params.extend([page_size, offset])


        advertisements = self.db.select('advertisements', where=where_clause, where_params=tuple(where_params), order_by='created_at DESC', limit=page_size, offset=offset)


        


        return advertisements, total


    


    def get_advertisement(self, ad_id):


        """获取单个广告"""


        return self.db.select_one('advertisements', where='id = %s', where_params=(ad_id,))


    


    def create_advertisement(self, ad_data):


        """创建广告"""


        return self.db.insert('advertisements', ad_data)


    


    def update_advertisement(self, ad_id, update_data):


        """更新广告"""


        return self.db.update('advertisements', update_data, where='id = %s', where_params=(ad_id,))


    


    def delete_advertisement(self, ad_id):


        """删除广告"""


        return self.db.delete_one('advertisements', where='id = %s', where_params=(ad_id,))


    


    def get_positions(self):


        """获取所有广告位"""


        return self.db.select('ad_positions', order_by='sort_order ASC')


    


    def get_statistics(self, ad_id=None):


        """获取广告统计"""


        if ad_id:


            ad = self.db.select_one('advertisements', where='id = %s', where_params=(ad_id,))


            return {


                'views': ad.get('views', 0),


                'clicks': ad.get('clicks', 0),


                'ctr': round(ad.get('clicks', 0) / ad.get('views', 1) * 100, 2) if ad.get('views', 0) > 0 else 0


            }


        else:


            total = self.db.count('advertisements')


            active = self.db.count('advertisements', where='status = %s', where_params=('active',))


            return {


                'total': total,


                'active': active,


                'inactive': total - active


            }


    


    def batch_update_status(self, ad_ids, status):


        """批量更新广告状态"""


        for ad_id in ad_ids:


            self.db.update('advertisements', {'status': status}, where='id = %s', where_params=(ad_id,))


        return len(ad_ids)



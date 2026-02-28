"""


移动端广告模块数据模型


"""





from config.database import BaseMySql








class MobileAdModel:


    """移动端广告数据模型"""


    


    def __init__(self):


        self.db = BaseMySql()


    


    def get_ad(self, position_code):
        """获取广告"""
        import datetime
        now = datetime.datetime.now()
        
        return self.db.select_join_one(
            table='advertisement a',
            joins=[{'table': 'ad_position p', 'on': 'a.position_code = p.code', 'type': 'LEFT'}],
            fields='a.*, p.width, p.height',
            where='a.position_code = %s AND a.status = %s AND (a.start_time IS NULL OR a.start_time <= %s) AND (a.end_time IS NULL OR a.end_time >= %s)',
            where_params=(position_code, 'active', now, now),
            order_by='a.priority DESC, a.created_at DESC',
            limit=1
        )


    


    def record_ad_view(self, ad_id, user_id, ip_address, user_agent):


        """记录广告查看"""


        import datetime


        return self.db.insert('ad_statistics', {


            'ad_id': ad_id,


            'user_id': user_id,


            'action': 'view',


            'ip_address': ip_address,


            'user_agent': user_agent,


            'created_at': datetime.datetime.now()


        })


    


    def record_ad_click(self, ad_id, user_id, ip_address, user_agent):


        """记录广告点击"""


        import datetime


        return self.db.insert('ad_statistics', {


            'ad_id': ad_id,


            'user_id': user_id,


            'action': 'click',


            'ip_address': ip_address,


            'user_agent': user_agent,


            'created_at': datetime.datetime.now()


        })


    


    def increment_view_count(self, ad_id):


        """增加广告查看次数"""


        return self.db.increment('advertisement', 'view_count', where='id = %s', where_params=(ad_id,))


    


    def increment_click_count(self, ad_id):


        """增加广告点击次数"""


        return self.db.increment('advertisement', 'click_count', where='id = %s', where_params=(ad_id,))



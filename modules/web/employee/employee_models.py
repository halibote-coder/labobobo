"""


PC端员工模块数据模型


"""





from config.database import BaseMySql








class EmployeeModel:


    """员工数据模型"""


    


    def __init__(self):


        self.db = BaseMySql()


    


    def get_employees(self, search=None, status=None, department=None, page=1, page_size=10):


        """获取员工列表"""


        offset = (page - 1) * page_size


        


        where_conditions = []


        where_params = []


        


        if search:


            where_conditions.append('(name LIKE %s OR email LIKE %s OR phone LIKE %s)')


            where_params.extend([f'%{search}%', f'%{search}%', f'%{search}%'])


        


        if status:


            where_conditions.append('status = %s')


            where_params.append(status)


        


        if department:


            where_conditions.append('department = %s')


            where_params.append(department)


        


        where_clause = ' AND '.join(where_conditions) if where_conditions else '1=1'


        


        total = self.db.count('employee', where=where_clause, where_params=tuple(where_params) if where_params else None)


        


        where_params.extend([page_size, offset])


        employees = self.db.select('employee', where=where_clause, where_params=tuple(where_params), order_by='created_at DESC', limit=page_size, offset=offset)


        


        return employees, total


    


    def get_employee(self, employee_id):


        """获取单个员工详情"""


        return self.db.select_one('employee', where='id = %s', where_params=(employee_id,))


    


    def create_employee(self, employee_data):


        """创建员工"""


        return self.db.insert('employee', employee_data)


    


    def update_employee(self, employee_id, update_data):


        """更新员工"""


        return self.db.update('employee', update_data, where='id = %s', where_params=(employee_id,))


    


    def delete_employee(self, employee_id):


        """删除员工"""


        return self.db.delete_one('employee', where='id = %s', where_params=(employee_id,))


    


    def get_departments(self):


        """获取所有部门列表"""


        departments = self.db.select(


            'employee',


            fields='DISTINCT department',


            where='department IS NOT NULL AND department != %s',


            where_params=('',),


            order_by='department'


        )


        return [dept['department'] for dept in departments]


    


    def get_stats(self):


        """获取员工统计信息"""


        total = self.db.count('employee')


        active = self.db.count('employee', where="status = %s", where_params=('active',))


        inactive = self.db.count('employee', where="status = %s", where_params=('inactive',))


        


        departments = self.db.select(


            'employee',


            fields='department, COUNT(*) as count',


            where='department IS NOT NULL AND department != %s',


            where_params=('',),


            group_by='department',


            order_by='count DESC'


        )


        


        return {


            'total': total,


            'active': active,


            'inactive': inactive,


            'departments': departments


        }



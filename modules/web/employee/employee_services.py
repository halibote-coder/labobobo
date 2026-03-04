"""


PC端员工模块业务逻辑服务


"""





import datetime


from config.database import BaseMySql


from modules.web.employee.employee_models import EmployeeModel








class EmployeeService:


    """员工业务逻辑服务"""


    


    def __init__(self):


        self.employee_model = EmployeeModel()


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


    


    def get_employees(self, search=None, status=None, department=None, page=1, page_size=10):


        """获取员工列表"""


        employees, total = self.employee_model.get_employees(search, status, department, page, page_size)


        has_more = page * page_size < total


        


        return self.format_response(data={


            'employees': employees,


            'total': total,


            'page': page,


            'pageSize': page_size,


            'has_more': has_more


        })


    


    def get_employee(self, employee_id):


        """获取单个员工详情"""


        employee = self.employee_model.get_employee(employee_id)


        


        if not employee:


            return self.format_error(404, '员工不存在')


        


        return self.format_response(data={'employee': employee})


    


    def create_employee(self, name, email, phone=None, department=None, position=None, status='active', hire_date=None, salary=None):


        """创建员工"""


        if not name:


            return self.format_error(400, '员工姓名不能为空')


        


        if not email:


            return self.format_error(400, '员工邮箱不能为空')


        


        employee_data = {


            'name': name,


            'email': email,


            'phone': phone,


            'department': department,


            'position': position,


            'status': status,


            'hire_date': hire_date,


            'salary': salary


        }


        


        employee_id = self.employee_model.create_employee(employee_data)


        


        return self.format_response(message='员工创建成功', data={'employee_id': employee_id})


    


    def update_employee(self, employee_id, update_data):


        """更新员工"""


        if not update_data:


            return self.format_error(400, '没有要更新的字段')


        


        self.employee_model.update_employee(employee_id, update_data)


        return self.format_response(message='员工更新成功')


    


    def delete_employee(self, employee_id):


        """删除员工"""


        self.employee_model.delete_employee(employee_id)


        return self.format_response(message='员工删除成功')


    


    def get_departments(self):


        """获取所有部门列表"""


        departments = self.employee_model.get_departments()


        return self.format_response(data={'departments': departments})


    


    def get_stats(self):


        """获取员工统计信息"""


        stats = self.employee_model.get_stats()


        return self.format_response(data=stats)



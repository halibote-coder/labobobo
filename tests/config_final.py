# 测试配置文件

# 测试基础URL
BASE_URL = "http://localhost:5000"

# 测试用户信息
TEST_USER = {
    "id": 5,
    "username": "hali",
    "email": "hali@example.com",
    "password": "1234567",
    "token": ""
}

# 第二个测试用户信息
TEST_USER_2 = {
    "id": 1,
    "username": "admin",
    "email": "admin@example.com",
    "password": "123456",
    "token": ""
}

# 测试任务数据
TEST_TASK = {
    "title": "测试任务",
    "content": "测试任务内容",
    "quadrant": "1",
    "due_date": "2024-12-31",
    "completed": False
}

# 测试心情数据
TEST_MOOD = {
    "content": "测试心情",
    "location": "测试地点",
    "visibility": "public"
}

# 测试笔记分类数据
TEST_CATEGORY = {
    "title": "测试分类",
    "icon": "📁"
}

# 测试笔记数据
TEST_NOTE = {
    "title": "测试笔记",
    "content": "测试笔记内容"
}

# 测试注册用户数据
TEST_REGISTER_USER = {
    "username": "testuser",
    "email": "testuser@example.com",
    "password": "Test123456"
}

# 管理员测试用户
ADMIN_USER = {
    "username": "admin",
    "password": "123456",
    "token": ""
}

# 员工测试用户
EMPLOYEE_USER = {
    "username": "employee",
    "password": "123456",
    "token": ""
}

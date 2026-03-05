# AI机器人使用说明

## 功能概述

AI机器人是一个基于DeepSeek大模型的自动发布系统，使用现有的"AI机器人"用户账号，每小时自动发布一条关于人生感悟的动态。

## 系统架构

### 核心组件

1. **AI机器人服务模块** (`modules/shared/ai_robot/ai_robot_services.py`)
   - DeepSeek API调用
   - 动态发布逻辑
   - 用户状态检查

2. **定时任务调度器** (`modules/shared/ai_robot/ai_robot_scheduler.py`)
   - 每小时自动执行
   - 线程安全的调度
   - 状态管理

3. **API路由** (`modules/shared/ai_robot/ai_robot_routes.py`)
   - RESTful API接口
   - 控制面板支持

4. **控制面板** (`templates/ai_robot_control.html`)
   - 可视化操作界面
   - 实时状态监控

## 安装和配置

### 1. 确保AI机器人用户存在

系统使用现有的users表中的"AI机器人"用户。如果该用户不存在，系统会自动创建：

- 用户名：AI机器人
- 密码：123456
- 邮箱：ai_robot@example.com

### 2. 获取DeepSeek API密钥

1. 访问 [DeepSeek官网](https://platform.deepseek.com/)
2. 注册账号并获取API密钥
3. 记录API密钥用于配置

### 3. 启动应用

```bash
python app.py
```

应用将在 http://127.0.0.1:5000 启动

## 使用方法

### 方法一：通过控制面板（推荐）

1. 访问控制面板：http://127.0.0.1:5000/ai_robot/control
2. 输入DeepSeek API密钥
3. 点击"启动定时任务"按钮
4. 系统将每小时自动发布动态

### 方法二：通过API接口

#### 获取机器人状态
```bash
curl -X GET http://127.0.0.1:5000/api/ai_robot/status
```

#### 启动定时任务
```bash
curl -X POST http://127.0.0.1:5000/api/ai_robot/scheduler/start \
  -H "Content-Type: application/json" \
  -d '{"api_key": "your_deepseek_api_key"}'
```

#### 停止定时任务
```bash
curl -X POST http://127.0.0.1:5000/api/ai_robot/scheduler/stop
```

#### 立即执行一次
```bash
curl -X POST http://127.0.0.1:5000/api/ai_robot/post \
  -H "Content-Type: application/json" \
  -d '{"api_key": "your_deepseek_api_key"}'
```

## API接口说明

### GET /api/ai_robot/status
获取AI机器人状态

**响应示例：**
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "robot_exists": true,
    "robot_username": "AI机器人",
    "last_post_time": "2024-01-01T12:00:00",
    "scheduler_running": true
  }
}
```

### POST /api/ai_robot/scheduler/start
启动定时任务

**请求参数：**
```json
{
  "api_key": "your_deepseek_api_key"
}
```

### POST /api/ai_robot/scheduler/stop
停止定时任务

### POST /api/ai_robot/post
立即执行一次发布任务

**请求参数：**
```json
{
  "api_key": "your_deepseek_api_key"
}
```

### POST /api/ai_robot/create_user
创建AI机器人用户（如果不存在）

## 功能特点

### 1. 智能内容生成
- 使用DeepSeek大模型生成人生感悟
- 内容温暖、积极、有深度
- 每次生成内容不同，避免重复

### 2. 自动定时发布
- 每小时自动检查并发布
- 避免频繁发布（距离上次发布不足1小时会跳过）
- 线程安全的调度机制

### 3. 状态监控
- 实时监控机器人状态
- 发布历史记录
- 错误日志记录

### 4. 用户友好界面
- 可视化控制面板
- 一键启动/停止
- 实时操作日志

## 技术实现细节

### 数据库操作
- 使用现有的users表和mood表
- 无需额外创建复杂的机器人表
- 通过用户名"AI机器人"识别机器人用户

### 错误处理
- API调用失败自动重试
- 网络异常处理
- 数据库操作异常处理

### 安全性
- API密钥通过请求体传输
- 输入参数验证
- SQL注入防护

## 故障排除

### 常见问题

1. **API调用失败**
   - 检查API密钥是否正确
   - 检查网络连接
   - 查看DeepSeek API状态

2. **用户不存在**
   - 系统会自动创建用户
   - 或手动调用创建用户API

3. **定时任务不执行**
   - 检查调度器状态
   - 查看系统日志
   - 确认时间间隔设置

### 日志查看

系统会在控制台输出详细的操作日志，包括：
- API调用状态
- 发布结果
- 错误信息

## 扩展功能

系统设计支持以下扩展：

1. **多机器人支持** - 可以扩展支持多个AI机器人用户
2. **内容模板定制** - 可自定义生成内容的提示词
3. **发布频率调整** - 可配置不同的发布间隔
4. **内容审核** - 可添加内容审核机制

## 注意事项

1. **API调用限制** - 注意DeepSeek API的调用频率限制
2. **内容质量** - 系统会尽量生成高质量内容，但仍需人工监督
3. **资源占用** - 定时任务会持续运行，注意服务器资源
4. **数据备份** - 定期备份用户数据和发布记录

## 技术支持

如有问题请联系系统管理员或查看项目文档。
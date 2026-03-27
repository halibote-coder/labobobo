# 产品长图生成功能 - OpenAI集成说明

## 功能概述

本系统集成了OpenAI的图像生成能力，使用 `gpt-image-1` 模型为电商产品自动生成专业的场景图。

## 核心功能

### 1. AI场景图生成
- 使用OpenAI `gpt-image-1` 模型
- 根据产品名称和卖点生成专业场景图
- 支持多语言场景图生成
- 1024x1024高清分辨率
- 科技感蓝色渐变背景

### 2. 多语言翻译
- 集成DeepSeek API进行文本翻译
- 支持15种语言
- 自动翻译产品名称和卖点

### 3. 长图生成
- 自动合成产品图片和AI场景图
- 生成专业的电商详情页长图
- 支持多语言版本

## 配置说明

### 环境变量配置

创建 `.env` 文件并配置以下变量：

```env
# OpenAI API Configuration
OPENAI_API_KEY=your_openai_api_key_here

# DeepSeek API Configuration (for translation)
DEEPSEEK_API_KEY=your_deepseek_api_key_here

# Database Configuration
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=root
DB_DATABASE=task_management

# JWT Configuration
JWT_SECRET=your-jwt-secret-key-change-in-production
```

### 获取OpenAI API密钥

1. 访问 [OpenAI官网](https://openai.com/)
2. 注册或登录账号
3. 进入API密钥管理页面
4. 创建新的API密钥
5. 将密钥复制到 `.env` 文件中的 `OPENAI_API_KEY`

## 使用说明

### 前端使用

1. 访问产品长图生成页面：`http://127.0.0.1:5000/api/product-long-image/index`
2. 输入产品名称
3. 输入产品卖点（可选）
4. 点击"生成AI场景图"按钮
5. 等待AI生成完成
6. 查看生成的场景图

### API接口

#### 生成AI场景图

**请求：**
```http
POST /api/product-long-image/generate-ai-scene
Content-Type: application/json
Authorization: Bearer {token}

{
  "product_name": "无线蓝牙耳机",
  "selling_points": "高品质音效\n超长续航\n舒适佩戴",
  "language_code": "zh-CN"
}
```

**响应：**
```json
{
  "code": 0,
  "message": "生成成功",
  "data": {
    "image_url": "https://...",
    "prompt": "..."
  }
}
```

## 支持的语言

- 简体中文 (zh-CN)
- 英语 (en-US)
- 日语 (ja-JP)
- 韩语 (ko-KR)
- 西班牙语 (es-ES)
- 法语 (fr-FR)
- 德语 (de-DE)
- 意大利语 (it-IT)
- 葡萄牙语 (pt-BR)
- 俄语 (ru-RU)
- 阿拉伯语 (ar-SA)
- 泰语 (th-TH)
- 越南语 (vi-VN)
- 印尼语 (id-ID)
- 马来语 (ms-MY)

## 技术架构

### 后端技术栈
- Flask - Web框架
- OpenAI API - 图像生成
- DeepSeek API - 文本翻译
- Pillow - 图像处理
- MySQL - 数据存储

### 前端技术栈
- Vue.js 2.6 - 前端框架
- Axios - HTTP请求
- FontAwesome - 图标库

## 数据库表结构

### product_images
产品图片信息表，存储上传的产品图片和基本信息

### product_long_images
长图记录表，存储生成的长图信息

### product_translations
翻译记录表，存储多语言翻译结果

### ai_generation_tasks
AI任务记录表，跟踪AI生成任务状态

## 注意事项

1. **API密钥安全**：请妥善保管API密钥，不要提交到代码仓库
2. **费用控制**：OpenAI API按使用量计费，请注意控制使用量
3. **网络要求**：需要稳定的网络连接访问OpenAI API
4. **图片质量**：生成的图片质量取决于prompt的详细程度
5. **响应时间**：AI生成可能需要几秒到几十秒，请耐心等待

## 故障排除

### 问题：未配置OpenAI API密钥
**解决方案**：在 `.env` 文件中设置 `OPENAI_API_KEY`

### 问题：AI生成失败
**解决方案**：
1. 检查API密钥是否正确
2. 检查网络连接
3. 检查API余额是否充足
4. 查看错误日志获取详细信息

### 问题：图片生成质量不佳
**解决方案**：
1. 提供更详细的产品卖点
2. 尝试不同的语言版本
3. 优化prompt描述

## 开发测试

### 测试OpenAI集成

运行测试脚本：
```bash
python test_openai.py
```

### 启动开发服务器

```bash
python app.py
```

访问：`http://127.0.0.1:5000/api/product-long-image/index`

## 更新日志

### v1.1.0 (2026-03-23)
- 集成OpenAI gpt-image-1模型
- 添加AI场景图生成功能
- 优化前端界面，支持AI生成按钮
- 添加多语言场景图支持

### v1.0.0
- 初始版本
- 基础长图生成功能
- 多语言翻译支持
- 历史记录管理

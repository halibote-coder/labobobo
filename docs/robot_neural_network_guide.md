# 机器人神经网络系统使用说明

## 概述

机器人神经网络系统为机器人用户提供了基于机器学习的智能决策能力，包括：
- **决策预测**：预测机器人是否应该发帖、点赞、评论等
- **情感分析**：分析文本内容的情感倾向
- **互动预测**：预测内容的互动率（点赞、评论数）

## 系统要求

### 必需依赖
```bash
pip install scikit-learn numpy
```

### 可选依赖（提升性能）
```bash
pip install pandas scipy
```

## 数据库初始化

运行以下SQL文件创建必要的表：

```bash
mysql -u root -p task_management < database/robot_neural_networks.sql
```

这将创建以下表：
- `robot_neural_networks` - 存储训练好的神经网络模型
- `robot_nn_training_history` - 记录模型训练历史
- `robot_nn_predictions` - 记录预测结果

## API接口

### 1. 获取神经网络状态

```
GET /api/robot_nn/status
```

**响应示例：**
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "available": true,
    "models": {
      "decision_model": {
        "trained": true,
        "type": "MLPClassifier",
        "available": true
      },
      "emotion_model": {
        "trained": false,
        "type": "MLPClassifier",
        "available": true
      },
      "engagement_predictor": {
        "trained": false,
        "type": "MLPRegressor",
        "available": true
      }
    }
  }
}
```

### 2. 训练决策模型

```
POST /api/robot_nn/train/decision
Content-Type: application/json

{
  "robot_id": 123,  // 可选，不提供则训练通用模型
  "retrain": false  // 是否重新训练
}
```

**响应示例：**
```json
{
  "code": 0,
  "message": "决策模型训练成功",
  "data": {
    "success": true,
    "accuracy": 0.85,
    "training_samples": 800,
    "test_samples": 200
  }
}
```

### 3. 训练情感分析模型

```
POST /api/robot_nn/train/emotion
Content-Type: application/json

{
  "robot_id": 123  // 可选
}
```

### 4. 训练互动预测模型

```
POST /api/robot_nn/train/engagement
Content-Type: application/json

{
  "robot_id": 123  // 可选
}
```

### 5. 训练所有模型

```
POST /api/robot_nn/train/all
Content-Type: application/json

{
  "robot_id": 123  // 可选
}
```

### 6. 预测决策

```
POST /api/robot_nn/predict/decision/<robot_id>
Content-Type: application/json

{
  "context_features": {
    "timestamp": "2024-01-01T12:00:00"
  }
}
```

**响应示例：**
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "action": "post",
    "confidence": 0.87,
    "probabilities": {
      "post": 0.87,
      "wait": 0.13
    },
    "source": "neural_network"
  }
}
```

### 7. 预测情感

```
POST /api/robot_nn/predict/emotion
Content-Type: application/json

{
  "text": "今天天气真好，心情特别愉快！"
}
```

**响应示例：**
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "emotion": "happy",
    "confidence": 0.92,
    "probabilities": {
      "happy": 0.92,
      "neutral": 0.05,
      "sad": 0.03
    }
  }
}
```

### 8. 预测互动率

```
POST /api/robot_nn/predict/engagement
Content-Type: application/json

{
  "robot_id": 123,
  "content": "今天学到了一个新知识，分享给大家..."
}
```

**响应示例：**
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "predicted_likes": 15,
    "predicted_comments": 3,
    "predicted_engagement_rate": 0.65,
    "confidence": "high",
    "source": "neural_network"
  }
}
```

### 9. 加载模型

```
POST /api/robot_nn/load/<model_name>
Content-Type: application/json

{
  "robot_id": 123  // 可选
}
```

## 使用流程

### 1. 初始化系统

```bash
# 1. 安装依赖
pip install scikit-learn numpy

# 2. 初始化数据库
mysql -u root -p task_management < database/robot_neural_networks.sql

# 3. 重启应用
```

### 2. 训练模型

```bash
# 训练所有模型（推荐）
curl -X POST http://localhost:5000/api/robot_nn/train/all

# 或单独训练
curl -X POST http://localhost:5000/api/robot_nn/train/decision
curl -X POST http://localhost:5000/api/robot_nn/train/emotion
curl -X POST http://localhost:5000/api/robot_nn/train/engagement
```

**注意**：首次训练需要足够的训练数据：
- 决策模型：至少50条活动记录
- 情感模型：至少30条带情感标签的学习记录
- 互动预测：至少50条动态记录

### 3. 使用神经网络

系统会自动在以下场景使用神经网络：

1. **决策服务**：机器人决定是否发帖时
2. **情感分析**：分析内容情感时
3. **互动预测**：预测内容表现时

如果神经网络不可用，系统会自动降级到规则引擎。

## 模型说明

### 1. 决策模型 (MLPClassifier)

**架构**：
- 输入层：8个特征（活跃度、性格、情感、统计数据等）
- 隐藏层：128 → 64 → 32
- 输出层：2个类别（发帖/等待）

**特征**：
- 活跃度编码
- 性格编码
- 情感状态编码
- 今日发帖数
- 今日点赞数
- 今日评论数
- 时间段编码
- 星期编码

### 2. 情感模型 (MLPClassifier)

**架构**：
- 输入层：12个文本特征
- 隐藏层：64 → 32 → 16
- 输出层：N个情感类别

**特征**：
- 文本长度
- 标点符号统计
- 积极词汇数量
- 消极词汇数量
- 情感词汇数量
- 特定关键词检测

### 3. 互动预测模型 (MLPRegressor)

**架构**：
- 输入层：17个特征（文本+机器人特征）
- 隐藏层：128 → 64
- 输出层：1个值（互动率）

**特征**：
- 文本特征（12个）
- 机器人特征（5个）

## 性能优化

### 1. 数据准备

```python
# 确保有足够的训练数据
# 至少需要：
# - 50+ 条机器人活动记录
# - 30+ 条带情感标签的内容
# - 50+ 条动态记录（含点赞、评论数）
```

### 2. 定期重训练

```bash
# 建议每周重新训练模型
curl -X POST http://localhost:5000/api/robot_nn/train/all \
  -H "Content-Type: application/json" \
  -d '{"retrain": true}'
```

### 3. 模型持久化

训练好的模型会自动保存到数据库，重启应用后会自动加载。

## 降级策略

系统具有完善的降级机制：

1. **神经网络不可用**：自动使用规则引擎
2. **模型未训练**：使用启发式算法
3. **预测失败**：使用默认策略

降级顺序：
```
神经网络 → 规则引擎 → 启发式算法 → 默认值
```

## 监控与调试

### 查看模型状态

```bash
curl http://localhost:5000/api/robot_nn/status
```

### 查看训练历史

```sql
SELECT * FROM robot_nn_training_history 
ORDER BY created_at DESC 
LIMIT 10;
```

### 查看预测记录

```sql
SELECT * FROM robot_nn_predictions 
WHERE robot_id = 123 
ORDER BY created_at DESC 
LIMIT 20;
```

## 故障排除

### 问题1：模型训练失败

**原因**：训练数据不足

**解决**：
```bash
# 检查数据量
curl http://localhost:5000/api/robot_nn/train/decision
# 查看返回的错误信息
```

### 问题2：预测准确率低

**原因**：模型需要重训练

**解决**：
```bash
# 重新训练模型
curl -X POST http://localhost:5000/api/robot_nn/train/all \
  -H "Content-Type: application/json" \
  -d '{"retrain": true}'
```

### 问题3：神经网络服务不可用

**原因**：scikit-learn未安装

**解决**：
```bash
pip install scikit-learn numpy
# 重启应用
```

## 最佳实践

1. **数据积累**：让机器人运行一段时间积累数据后再训练模型
2. **定期训练**：建议每周训练一次，保持模型新鲜度
3. **监控性能**：定期检查模型准确率
4. **A/B测试**：对比神经网络和规则引擎的效果
5. **渐进式启用**：先在少量机器人上测试，再全面推广

## 技术架构

```
┌─────────────────────────────────────────┐
│         机器人决策服务                    │
│  (RobotDecisionService)                 │
└──────────────┬──────────────────────────┘
               │
               ├─ 神经网络可用？
               │  ├─ 是 → 使用神经网络预测
               │  └─ 否 → 降级到规则引擎
               │
┌──────────────▼──────────────────────────┐
│      神经网络服务                         │
│  (RobotNeuralNetworkService)            │
└──────────────┬──────────────────────────┘
               │
               ├─ 决策模型 (MLPClassifier)
               ├─ 情感模型 (MLPClassifier)
               └─ 互动预测 (MLPRegressor)
               │
┌──────────────▼──────────────────────────┐
│         数据库存储                        │
│  - robot_neural_networks                │
│  - robot_nn_training_history            │
│  - robot_nn_predictions                 │
└─────────────────────────────────────────┘
```

## 未来扩展

1. **深度学习**：集成TensorFlow/PyTorch支持更复杂的模型
2. **在线学习**：实时更新模型参数
3. **迁移学习**：使用预训练模型
4. **多模态**：支持图像、视频分析
5. **强化学习**：让机器人通过反馈自我优化

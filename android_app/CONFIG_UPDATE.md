# 数据库配置独立化完成

## 更新概述

已成功将数据库/服务器配置从代码中独立出来，创建了完整的配置管理系统。

## 新增文件

### Java 类

1. **AppConfig.java** - 配置管理类
   - 位置：`app/src/main/java/com/labobo/app/AppConfig.java`
   - 功能：管理服务器配置的存储和读取
   - 使用 SharedPreferences 持久化配置

2. **SettingsActivity.java** - 设置界面
   - 位置：`app/src/main/java/com/labobo/app/SettingsActivity.java`
   - 功能：提供用户友好的配置界面
   - 支持配置验证和连接测试

3. **ConnectionTestTask.java** - 连接测试工具
   - 位置：`app/src/main/java/com/labobo/app/ConnectionTestTask.java`
   - 功能：异步测试服务器连接
   - 提供实时反馈

### 布局文件

4. **activity_settings.xml** - 设置界面布局
   - 位置：`app/src/main/res/layout/activity_settings.xml`
   - 使用 Material Design 组件
   - 包含服务器配置、操作按钮和说明

5. **main_menu.xml** - 主界面菜单
   - 位置：`app/src/main/res/menu/main_menu.xml`
   - 包含"刷新"和"设置"菜单项

### 文档

6. **CONFIG_GUIDE.md** - 详细配置指南
   - 位置：`android_app/CONFIG_GUIDE.md`
   - 包含完整的配置说明和故障排除

## 修改的文件

1. **MainActivity.java**
   - 集成 AppConfig 配置系统
   - 添加菜单支持
   - 实现设置界面跳转

2. **AndroidManifest.xml**
   - 注册 SettingsActivity
   - 添加设置界面标题

3. **strings.xml**
   - 添加"设置"标题字符串

4. **README.md**
   - 更新配置说明
   - 添加应用内配置方法

## 配置功能

### 支持的配置项

- **服务器地址**：IP 地址或域名
- **端口号**：1-65535
- **协议**：HTTP 或 HTTPS
- **超时时间**：毫秒

### 用户界面功能

- ✅ 服务器地址和端口配置
- ✅ HTTPS 协议切换
- ✅ 连接测试功能
- ✅ 配置保存和重置
- ✅ 输入验证
- ✅ 错误提示

### 配置存储

- 使用 Android SharedPreferences
- 配置持久化存储
- 支持默认配置
- 可重置为默认值

## 使用方法

### 应用内配置（推荐）

1. 打开应用
2. 点击右上角菜单（三个点）
3. 选择"设置"
4. 配置服务器信息
5. 点击"保存配置"

### 配置示例

**Android 模拟器**：
```
服务器地址：10.0.2.2
端口号：5000
使用 HTTPS：否
```

**真实设备（局域网）**：
```
服务器地址：192.168.1.100
端口号：5000
使用 HTTPS：否
```

**远程服务器**：
```
服务器地址：your-domain.com
端口号：443
使用 HTTPS：是
```

## 优势

### 相比之前的方法

**之前**：
- 需要修改代码
- 需要重新编译
- 不支持 HTTPS
- 无连接测试

**现在**：
- 应用内配置，无需修改代码
- 无需重新编译
- 支持 HTTP/HTTPS 切换
- 内置连接测试
- 配置持久化
- 用户友好界面

## 技术实现

### 配置管理

```java
// 读取配置
AppConfig config = new AppConfig(context);
String url = config.getServerUrl();
String port = config.getServerPort();
boolean useHttps = config.useHttps();

// 保存配置
config.setServerUrl("192.168.1.100");
config.setServerPort("5000");
config.setUseHttps(false);

// 获取完整 URL
String fullUrl = config.getFullServerUrl();
```

### 连接测试

```java
// 测试连接
new ConnectionTestTask(context).execute("http://192.168.1.100:5000");
```

## 文档

- **快速开始**：[README.md](README.md)
- **详细配置**：[CONFIG_GUIDE.md](CONFIG_GUIDE.md)
- **使用指南**：[MOBILE_APP_README.md](../MOBILE_APP_README.md)

## 下一步

1. 构建应用：`gradlew.bat assembleDebug`
2. 安装到设备
3. 通过设置界面配置服务器
4. 测试连接

## 注意事项

- 配置存储在应用私有空间，卸载应用会清除配置
- 首次启动使用默认配置
- 支持随时修改配置
- 配置修改后需要刷新页面

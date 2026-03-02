# Labobo App 配置说明

## 概述

Labobo Android 应用现在支持通过应用内设置界面配置服务器连接，无需修改代码。

## 配置方式

### 方法一：应用内设置（推荐）

1. 打开 Labobo 应用
2. 点击右上角的菜单按钮（三个点）
3. 选择"设置"
4. 在设置界面中配置服务器信息

#### 配置项说明

- **服务器地址**：服务器的 IP 地址或域名
  - Android 模拟器：`10.0.2.2`（访问宿主机）
  - 真实设备：`192.168.1.100`（局域网内服务器 IP）
  - 远程服务器：`your-domain.com`

- **端口号**：服务器监听的端口
  - 默认：`5000`
  - 范围：1-65535

- **使用 HTTPS**：是否使用加密连接
  - 默认：关闭（HTTP）
  - 如需启用，请确保服务器配置了 SSL 证书

#### 操作按钮

- **测试连接**：测试当前配置的服务器是否可访问
- **保存配置**：保存当前配置并返回主界面
- **重置为默认值**：恢复到默认配置

### 方法二：代码配置（开发者）

如果需要在代码中修改默认配置，编辑以下文件：

#### 修改默认配置

文件位置：`app/src/main/java/com/labobo/app/AppConfig.java`

找到 `loadDefaultConfig()` 方法：

```java
private void loadDefaultConfig() {
    if (!prefs.contains(KEY_SERVER_URL)) {
        SharedPreferences.Editor editor = prefs.edit();
        editor.putString(KEY_SERVER_URL, "10.0.2.2");  // 修改默认服务器地址
        editor.putString(KEY_SERVER_PORT, "5000");       // 修改默认端口
        editor.putBoolean(KEY_USE_HTTPS, false);        // 修改是否使用 HTTPS
        editor.putInt(KEY_TIMEOUT, 30000);              // 修改超时时间（毫秒）
        editor.apply();
    }
}
```

## 常见配置场景

### 场景 1：Android 模拟器访问本地服务器

```
服务器地址：10.0.2.2
端口号：5000
使用 HTTPS：否
```

### 场景 2：真实设备访问局域网服务器

```
服务器地址：192.168.1.100（替换为实际 IP）
端口号：5000
使用 HTTPS：否
```

### 场景 3：访问远程服务器

```
服务器地址：your-server.com
端口号：443（HTTPS）或 80（HTTP）
使用 HTTPS：是
```

### 场景 4：开发环境（localhost）

```
服务器地址：localhost
端口号：5000
使用 HTTPS：否
```

**注意**：localhost 仅适用于在设备上运行的开发环境，真实设备无法访问 localhost。

## 配置存储

应用配置存储在 Android SharedPreferences 中，配置文件位置：

```
/data/data/com.labobo.app/shared_prefs/LaboboPrefs.xml
```

配置会持久化保存，即使应用关闭或设备重启也不会丢失。

## 清除配置

如需清除所有配置并恢复默认值：

1. 打开应用设置界面
2. 点击"重置为默认值"按钮
3. 或者在手机设置中清除应用数据

## 网络权限

应用需要以下网络权限：

- `INTERNET` - 访问网络
- `ACCESS_NETWORK_STATE` - 检查网络状态

这些权限已在 `AndroidManifest.xml` 中声明。

## 故障排除

### 问题 1：无法连接到服务器

**可能原因**：
- 服务器地址配置错误
- 服务器未运行
- 网络连接问题
- 防火墙阻止连接

**解决方案**：
1. 使用"测试连接"功能验证配置
2. 检查服务器是否正在运行
3. 确认设备网络连接正常
4. 检查服务器防火墙设置
5. 确认服务器端口是否正确

### 问题 2：模拟器无法访问宿主机

**解决方案**：
- 使用特殊地址 `10.0.2.2` 代替 `localhost` 或 `127.0.0.1`
- 确保服务器在宿主机上运行并监听 0.0.0.0

### 问题 3：真实设备无法访问局域网服务器

**解决方案**：
1. 确认设备和服务器在同一局域网
2. 使用服务器的局域网 IP 地址（如 192.168.1.100）
3. 检查服务器防火墙是否允许外部连接
4. 确认服务器监听 0.0.0.0 而不是 127.0.0.1

### 问题 4：HTTPS 连接失败

**可能原因**：
- 服务器未配置 SSL 证书
- 使用自签名证书
- 证书过期或无效

**解决方案**：
1. 确认服务器已配置有效的 SSL 证书
2. 如使用自签名证书，需要在应用中信任该证书
3. 检查证书有效期

## 安全建议

1. **生产环境**：始终使用 HTTPS
2. **证书管理**：使用有效的 SSL 证书
3. **网络安全**：配置网络安全策略
4. **数据验证**：在服务器端验证所有数据

## 高级配置

### 网络安全配置

如需自定义网络安全策略，创建文件：

`res/xml/network_security_config.xml`

```xml
<?xml version="1.0" encoding="utf-8"?>
<network-security-config>
    <base-config cleartextTrafficPermitted="true">
        <trust-anchors>
            <certificates src="system" />
        </trust-anchors>
    </base-config>
</network-security-config>
```

然后在 `AndroidManifest.xml` 中引用：

```xml
<application
    android:networkSecurityConfig="@xml/network_security_config"
    ...>
```

## 技术支持

如遇到配置问题，请：

1. 查看应用日志：`adb logcat`
2. 使用"测试连接"功能诊断问题
3. 参考本文档的故障排除部分
4. 联系技术支持团队

## 版本历史

- **v1.0** - 初始版本，支持应用内配置

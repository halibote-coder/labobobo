# Labobo Android应用签名发布指南

## 概述

本文档详细说明如何为Labobo Android应用创建正式签名包。正式包与调试包的主要区别在于：

- ✅ **签名验证**：正式包使用数字签名，确保应用来源可信
- ✅ **应用商店发布**：只有签名包才能发布到Google Play等应用商店
- ✅ **版本更新**：签名包支持版本升级，调试包无法更新
- ✅ **安全性**：防止应用被篡改

## 快速开始

### 第一步：创建签名密钥库

1. 运行 `create_keystore.bat`
2. 按照提示输入密码（请务必记住这些密码！）
3. 脚本将生成 `labobo-release.jks` 文件

### 第二步：构建正式包

1. 运行 `build_release.bat`
2. 输入之前设置的密码
3. 等待构建完成

### 第三步：获取APK文件

构建成功后，正式APK文件位于：
```
app/build/outputs/apk/release/app-release.apk
```

## 详细步骤

### 1. 密钥库创建

密钥库文件（.jks）是Android应用的数字身份证，包含：

- **密钥库密码**：保护整个密钥库
- **密钥密码**：保护具体密钥
- **别名**：密钥标识符（默认为"labobo"）
- **有效期**：10000天（约27年）

⚠️ **重要提醒**：
- 务必备份密钥库文件
- 牢记所有密码（丢失无法找回）
- 同一个应用必须使用相同的密钥库更新

### 2. 构建配置

项目已配置好签名设置：

```gradle
signingConfigs {
    release {
        storeFile file("../labobo-release.jks")
        storePassword System.getenv("KEYSTORE_PASSWORD")
        keyAlias "labobo"
        keyPassword System.getenv("KEY_PASSWORD")
    }
}
```

### 3. 构建类型

- **Debug版本**：用于开发测试，无签名
- **Release版本**：正式发布，有签名

## 常见问题

### Q: 为什么需要签名？
A: Android系统要求所有应用必须签名才能安装和更新。

### Q: 可以修改密钥库信息吗？
A: 可以，但修改后需要重新发布应用，无法直接更新。

### Q: 忘记密码怎么办？
A: 无法恢复，必须重新创建密钥库和发布应用。

### Q: 如何验证签名？
A: 使用命令：`keytool -list -v -keystore labobo-release.jks`

## 发布到应用商店

正式包可用于发布到：

- Google Play Store
- 华为应用市场
- 小米应用商店
- 其他第三方应用商店

## 版本管理

每次发布新版本时：

1. 修改 `versionCode`（递增）
2. 修改 `versionName`（如1.0.1）
3. 使用相同的密钥库构建
4. 上传到应用商店

## 安全建议

1. 将密钥库文件加入.gitignore
2. 不要在代码中硬编码密码
3. 使用环境变量或配置文件管理密码
4. 定期备份密钥库文件

## 技术支持

如有问题，请检查：

1. 密码是否正确
2. 密钥库文件是否存在
3. 构建环境是否完整
4. 查看详细的错误日志
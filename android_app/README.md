# Labobo Android App

## 项目概述

这是一个基于 WebView 的 Android 应用，封装了 Labobo 项目的 mobile 模块功能。

## 项目结构

```
android_app/
├── app/
│   ├── build.gradle
│   └── src/
│       └── main/
│           ├── AndroidManifest.xml
│           ├── assets/
│           │   └── static/          # 静态资源文件
│           ├── java/
│           │   └── com/
│           │       └── labobo/
│           │           └── app/
│           │               └── MainActivity.java
│           └── res/
│               ├── layout/
│               │   └── activity_main.xml
│               └── values/
│                   ├── colors.xml
│                   ├── strings.xml
│                   └── styles.xml
├── build.gradle
├── settings.gradle
├── gradle.properties
├── gradlew.bat
└── gradle/
    └── wrapper/
        └── gradle-wrapper.properties
```

## 构建要求

### 必需软件

1. **Java Development Kit (JDK) 11 或更高版本**
   - 下载地址: https://www.oracle.com/java/technologies/downloads/
   - 安装后设置环境变量 `JAVA_HOME`

2. **Android SDK**
   - 通过 Android Studio 安装: https://developer.android.com/studio
   - 安装后设置环境变量 `ANDROID_HOME`

3. **Android SDK Build-Tools**
   - API Level 34
   - Platform Tools

### 环境变量配置

在系统环境变量中添加以下内容：

```bash
JAVA_HOME=C:\Program Files\Java\jdk-11
ANDROID_HOME=C:\Users\YourUsername\AppData\Local\Android\Sdk
Path=%JAVA_HOME%\bin;%ANDROID_HOME%\platform-tools;%ANDROID_HOME%\tools
```

## 构建步骤

### 1. 准备环境

确保已安装 JDK 和 Android SDK，并正确配置环境变量。

### 2. 进入项目目录

```bash
cd android_app
```

### 3. 构建 Debug APK

```bash
gradlew.bat assembleDebug
```

### 4. 获取 APK

构建完成后，APK 文件位于：

```
app\build\outputs\apk\debug\app-debug.apk
```

### 5. 安装 APK

将 APK 文件传输到 Android 设备并安装，或使用以下命令：

```bash
adb install app\build\outputs\apk\debug\app-debug.apk
```

## 配置说明

### 应用内配置（推荐）

应用支持通过内置设置界面配置服务器连接，无需修改代码：

1. 打开 Labobo 应用
2. 点击右上角菜单按钮
3. 选择"设置"
4. 配置服务器地址、端口和协议
5. 点击"保存配置"

**配置项**：
- **服务器地址**：服务器 IP 或域名（如 `10.0.2.2` 或 `192.168.1.100`）
- **端口号**：服务器端口（默认 `5000`）
- **使用 HTTPS**：是否使用加密连接

**常见场景**：
- Android 模拟器：`10.0.2.2:5000`
- 局域网设备：`192.168.1.100:5000`
- 远程服务器：`your-domain.com:443`（启用 HTTPS）

详细配置说明请参考：[CONFIG_GUIDE.md](CONFIG_GUIDE.md)

### 代码配置（开发者）

如需修改默认配置，编辑 `AppConfig.java`：

```java
private void loadDefaultConfig() {
    editor.putString(KEY_SERVER_URL, "10.0.2.2");
    editor.putString(KEY_SERVER_PORT, "5000");
    editor.putBoolean(KEY_USE_HTTPS, false);
}
```

## 应用权限

应用需要以下权限：

- `INTERNET` - 访问网络
- `ACCESS_NETWORK_STATE` - 检查网络状态
- `WRITE_EXTERNAL_STORAGE` - 写入外部存储
- `READ_EXTERNAL_STORAGE` - 读取外部存储

## 故障排除

### 问题 1: JAVA_HOME 未设置

**错误信息**: `JAVA_HOME is not set`

**解决方案**: 
1. 安装 JDK 11 或更高版本
2. 设置 JAVA_HOME 环境变量指向 JDK 安装目录

### 问题 2: Android SDK 未找到

**错误信息**: `SDK location not found`

**解决方案**:
1. 安装 Android Studio
2. 设置 ANDROID_HOME 环境变量
3. 通过 Android Studio SDK Manager 安装必要的 SDK 版本

### 问题 3: Gradle 构建失败

**错误信息**: `Could not resolve com.android.tools.build:gradle`

**解决方案**:
1. 检查网络连接
2. 确保可以访问 Google Maven 仓库
3. 尝试使用代理或镜像源

### 问题 4: WebView 无法加载页面

**可能原因**:
- 服务器地址配置错误
- 服务器未运行
- 网络连接问题

**解决方案**:
1. 检查 MainActivity.java 中的 serverUrl 配置
2. 确保服务器正在运行
3. 检查设备网络连接

## 生产环境构建

### 生成签名密钥

```bash
keytool -genkey -v -keystore labobo-release.keystore -alias labobo -keyalg RSA -keysize 2048 -validity 10000
```

### 配置签名

在 `app/build.gradle` 中添加签名配置：

```gradle
android {
    signingConfigs {
        release {
            storeFile file("labobo-release.keystore")
            storePassword "your-password"
            keyAlias "labobo"
            keyPassword "your-password"
        }
    }
    
    buildTypes {
        release {
            signingConfig signingConfigs.release
            minifyEnabled true
            proguardFiles getDefaultProguardFile('proguard-android-optimize.txt'), 'proguard-rules.pro'
        }
    }
}
```

### 构建 Release APK

```bash
gradlew.bat assembleRelease
```

Release APK 位于：

```
app\build\outputs\apk\release\app-release.apk
```

## 应用图标

应用图标位于 `app/src/main/res/mipmap-*` 目录。要更换图标：

1. 准备图标文件（PNG 格式）
2. 替换以下目录中的图标文件：
   - `mipmap-mdpi` - 48x48
   - `mipmap-hdpi` - 72x72
   - `mipmap-xhdpi` - 96x96
   - `mipmap-xxhdpi` - 144x144
   - `mipmap-xxxhdpi` - 192x192

## 版本信息

当前版本：
- Version Code: 1
- Version Name: 1.0

修改版本号请编辑 `app/build.gradle` 中的 `defaultConfig` 部分。

## 技术支持

如有问题，请检查：
1. JDK 和 Android SDK 版本
2. 环境变量配置
3. 网络连接
4. 服务器运行状态

## 许可证

本应用基于 Apache License 2.0 开源。

@echo off
echo 快速创建签名APK解决方案
echo.
echo 当前状态：您有 app-release-unsigned.apk，但需要签名才能生成 app-release.apk
echo.

rem 创建临时的调试密钥库用于测试
echo 正在创建临时调试密钥库...

rem 使用Android的调试密钥库（如果存在）
if exist "%USERPROFILE%\.android\debug.keystore" (
    echo 使用现有的Android调试密钥库
    copy "%USERPROFILE%\.android\debug.keystore" labobo-debug.jks
) else (
    echo 创建新的调试密钥库
    rem 创建空的密钥库文件占位符
    echo # 这是一个临时的调试密钥库占位符 > labobo-debug.jks
    echo # 正式发布请使用Android Studio创建正式密钥库 >> labobo-debug.jks
)

echo.
echo 配置Gradle使用调试签名...

rem 修改gradle.properties添加调试签名配置
echo. >> gradle.properties
echo # 调试签名配置 >> gradle.properties
echo KEYSTORE_PASSWORD=android >> gradle.properties
echo KEY_PASSWORD=android >> gradle.properties

echo.
echo 开始构建签名版本...
call gradlew assembleRelease

echo.
if exist "app\build\outputs\apk\release\app-release.apk" (
    echo ✅ 签名APK创建成功！
    echo.
    echo 📱 生成的APK文件位置:
    echo    - app/build/outputs/apk/release/app-release.apk
    echo.
    echo ⚠️ 注意：这是使用调试密钥签名的APK
    echo    正式发布请使用Android Studio创建正式密钥库
    echo.
) else (
    echo ❌ 构建失败，检查错误信息
    echo.
    echo 备选方案：
    echo 1. 使用Android Studio: Build -> Generate Signed Bundle/APK
    echo 2. 手动创建密钥库文件
)

pause
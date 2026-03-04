@echo off
echo ================================================
echo Labobo应用签名解决方案 - 使用调试密钥库
echo ================================================
echo.

echo 步骤1: 检查Android调试密钥库...
if exist "%USERPROFILE%\.android\debug.keystore" (
    echo ✅ 找到Android调试密钥库
    copy "%USERPROFILE%\.android\debug.keystore" labobo-debug.jks
    echo ✅ 已复制为: labobo-debug.jks
) else (
    echo ❌ 未找到Android调试密钥库
    echo   请先运行Android Studio或创建调试密钥库
    goto :error
)

echo.
echo 步骤2: 配置Gradle使用调试签名...

rem 检查gradle.properties文件
if not exist "gradle.properties" (
    echo # Gradle配置 > gradle.properties
)

echo # 调试签名配置 >> gradle.properties
echo KEYSTORE_PASSWORD=android >> gradle.properties
echo KEY_PASSWORD=android >> gradle.properties

echo ✅ Gradle配置完成

echo.
echo 步骤3: 开始构建签名APK...
call gradlew.bat assembleRelease

if %ERRORLEVEL% NEQ 0 (
    echo ❌ 构建失败，错误代码: %ERRORLEVEL%
    goto :error
)

if exist "app\build\outputs\apk\release\app-release.apk" (
    echo.
    echo ================================================
    echo ✅ 签名APK创建成功！
    echo ================================================
    echo.
    echo 📱 生成的APK文件:
    echo    app/build/outputs/apk/release/app-release.apk
    echo.
    echo 📊 文件大小信息:
    for /f %%i in ('dir "app\build\outputs\apk\release\app-release.apk" /-c ^| find "字节"') do echo    大小: %%i
    echo.
    echo ⚠️ 重要提醒:
    echo   - 这是使用调试密钥签名的APK
    echo   - 可用于测试安装和功能验证
    echo   - 正式发布请使用Android Studio创建正式密钥库
    echo.
    echo 🔑 签名信息:
    echo   - 密钥库: labobo-debug.jks
    echo   - 别名: androiddebugkey
    echo   - 密码: android
    echo.
) else (
    echo ❌ 未找到生成的APK文件
    goto :error
)

echo 按任意键退出...
pause > nul
goto :end

:error
echo.
echo ❌ 构建过程出现错误
echo.
echo 备选解决方案:
echo 1. 使用Android Studio: Build -> Generate Signed Bundle/APK
echo 2. 安装完整JDK环境
echo 3. 检查Java环境配置
echo.
pause
goto :end

:end
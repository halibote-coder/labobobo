@echo off
echo 正在构建Labobo正式签名包...
echo.

rem 设置Java环境
echo 设置Java环境...
set JAVA_HOME=C:\Program Files\Java\jdk-11.0.15

rem 设置签名信息
echo 设置签名信息...
set KEYSTORE_PASSWORD=123456
set KEY_PASSWORD=123456
set KEY_ALIAS=labobo

echo.
echo 开始清理项目...
call gradlew.bat clean

if %ERRORLEVEL% NEQ 0 (
    echo 清理失败
    pause
    exit /b 1
)

echo.
echo 开始构建Release版本...
call gradlew.bat assembleRelease

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo 构建失败
    echo.
    echo 可能的原因:
    echo   - 密码错误
    echo   - 密钥别名不正确
    echo   - 密钥库文件损坏
    echo.
    pause
    exit /b 1
)

if exist "app\build\outputs\apk\release\app-release.apk" (
    echo.
    echo ================================================
    echo 正式签名APK创建成功！
    echo ================================================
    echo.
    echo 生成的APK文件:
    echo    app/build/outputs/apk/release/app-release.apk
    echo.
    for /f %%i in ('dir "app\build\outputs\apk\release\app-release.apk" /-c ^| find "字节"') do echo 文件大小: %%i
    echo.
    echo 签名信息:
    echo   密钥库: mikey
    echo   别名: labobo
    echo.
    echo 重要提醒:
    echo   此APK可用于发布到应用商店
    echo   请务必备份密钥库文件和密码
    echo.
) else (
    echo.
    echo 未找到生成的APK文件
    echo.
)

pause
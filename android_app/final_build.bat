@echo off
title Labobo正式签名包构建
echo ================================================
echo Labobo应用正式签名包构建
echo ================================================
echo.

rem 设置Java环境
echo 设置Java环境...
set JAVA_HOME=C:\Program Files\Java\jdk-11.0.15

rem 设置签名信息 - 请根据您的实际情况修改这些值
echo 设置签名信息...
set KEYSTORE_PASSWORD=123456
set KEY_PASSWORD=123456
set KEY_ALIAS=labobo

echo.
echo 检查密钥库文件...
if not exist "mikey" (
    echo 错误: 未找到密钥库文件 mikey
    echo 请确保mikey文件在当前目录中
    pause
    exit /b 1
)

echo 找到密钥库文件: mikey
echo.

echo 开始清理项目...
call gradlew.bat clean > build_log.txt 2>&1

if %ERRORLEVEL% NEQ 0 (
    echo 清理失败，请查看build_log.txt文件
    pause
    exit /b 1
)

echo 清理完成
echo.

echo 开始构建Release版本...
call gradlew.bat assembleRelease >> build_log.txt 2>&1

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo 构建失败，请查看build_log.txt文件
    echo.
    echo 可能的原因:
    echo   - 密码错误 (当前密码: 123456)
    echo   - 密钥别名不正确 (当前别名: labobo)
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
    for /f "tokens=3" %%i in ('dir "app\build\outputs\apk\release\app-release.apk"') do echo 文件大小: %%i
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
    echo 请查看build_log.txt文件了解详细错误信息
    echo.
)

echo 构建日志已保存到: build_log.txt
echo.
pause
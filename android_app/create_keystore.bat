@echo off
echo 正在为Labobo应用创建签名密钥库...
echo.

set /p KEYSTORE_PASSWORD="请输入密钥库密码（至少6位字符）: "
set /p KEY_PASSWORD="请输入密钥密码（可以与密钥库密码相同）: "

if "%KEYSTORE_PASSWORD%"=="" (
    echo 错误：密码不能为空
    pause
    exit /b 1
)

if "%KEY_PASSWORD%"=="" (
    set KEY_PASSWORD=%KEYSTORE_PASSWORD%
)

echo.
echo 正在生成密钥库文件...

keytool -genkey -v -keystore labobo-release.jks -keyalg RSA -keysize 2048 -validity 10000 -alias labobo -storepass %KEYSTORE_PASSWORD% -keypass %KEY_PASSWORD% -dname "CN=Labobo, OU=Labobo, O=Labobo, L=Beijing, ST=Beijing, C=CN"

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ✅ 密钥库创建成功！
    echo 文件位置: labobo-release.jks
    echo 别名: labobo
    echo 有效期: 10000天
    echo.
    echo ⚠️ 请务必备份此文件并记住密码！
    echo.
) else (
    echo.
    echo ❌ 密钥库创建失败
    echo.
)

pause
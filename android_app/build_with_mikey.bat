@echo off
echo ================================================
echo Labobo应用正式签名包构建脚本
echo 使用密钥库文件: mikey
echo ================================================
echo.

echo 步骤1: 检查密钥库文件...
if not exist "mikey" (
    echo ❌ 错误: 未找到密钥库文件 mikey
    echo    请确保mikey文件在当前目录中
    pause
    exit /b 1
)

echo ✅ 找到密钥库文件: mikey
echo.

echo 步骤2: 请输入密钥库信息...
echo.
set /p KEYSTORE_PASSWORD="请输入密钥库密码: "
set /p KEY_PASSWORD="请输入密钥密码（如果与密钥库密码相同，请直接回车）: "
set /p KEY_ALIAS="请输入密钥别名（默认: labobo）: "

if "%KEY_PASSWORD%"=="" (
    set KEY_PASSWORD=%KEYSTORE_PASSWORD%
)

if "%KEY_ALIAS%"=="" (
    set KEY_ALIAS=labobo
)

echo.
echo 步骤3: 配置Gradle签名设置...

rem 备份原有的gradle.properties
if exist "gradle.properties" (
    copy "gradle.properties" "gradle.properties.backup" > nul
)

rem 创建新的gradle.properties配置
echo # 正式签名配置 > gradle.properties
echo org.gradle.jvmargs=-Xmx2048m -Dfile.encoding=UTF-8 >> gradle.properties
echo android.useAndroidX=true >> gradle.properties
echo android.enableJetifier=true >> gradle.properties
echo org.gradle.java.home=C\:\Program Files\Java\jdk-11.0.15 >> gradle.properties
echo. >> gradle.properties
echo # Mikey密钥库配置 >> gradle.properties
echo KEYSTORE_PASSWORD=%KEYSTORE_PASSWORD% >> gradle.properties
echo KEY_PASSWORD=%KEY_PASSWORD% >> gradle.properties
echo KEY_ALIAS=%KEY_ALIAS% >> gradle.properties

echo ✅ Gradle配置完成
echo.

echo 步骤4: 更新build.gradle签名配置...

rem 创建临时的gradle配置片段
echo android { > temp_config.gradle
echo     signingConfigs { >> temp_config.gradle
echo         release { >> temp_config.gradle
echo             storeFile file("mikey") >> temp_config.gradle
echo             storePassword System.getenv("KEYSTORE_PASSWORD") ?: "" >> temp_config.gradle
echo             keyAlias System.getenv("KEY_ALIAS") ?: "labobo" >> temp_config.gradle
echo             keyPassword System.getenv("KEY_PASSWORD") ?: "" >> temp_config.gradle
echo         } >> temp_config.gradle
echo     } >> temp_config.gradle
echo } >> temp_config.gradle

echo ✅ 签名配置已准备
echo.

echo 步骤5: 开始构建正式签名包...
echo.

set KEYSTORE_PASSWORD=%KEYSTORE_PASSWORD%
set KEY_PASSWORD=%KEY_PASSWORD%
set KEY_ALIAS=%KEY_ALIAS%

call gradlew.bat clean assembleRelease

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ❌ 构建失败，错误代码: %ERRORLEVEL%
    goto :error
)

if exist "app\build\outputs\apk\release\app-release.apk" (
    echo.
    echo ================================================
    echo ✅ 正式签名APK创建成功！
    echo ================================================
    echo.
    echo 📱 生成的APK文件:
    echo    app/build/outputs/apk/release/app-release.apk
    echo.
    echo 📊 文件信息:
    for /f %%i in ('dir "app\build\outputs\apk\release\app-release.apk" /-c ^| find "字节"') do echo    大小: %%i
    echo.
    echo 🔑 签名信息:
    echo   - 密钥库: mikey
    echo   - 别名: %KEY_ALIAS%
    echo   - 密钥库密码: ********
    echo   - 密钥密码: ********
    echo.
    echo ⚠️ 重要提醒:
    echo   - 此APK可用于发布到应用商店
    echo   - 请务必备份密钥库文件和密码
    echo.
) else (
    echo ❌ 未找到生成的APK文件
    goto :error
)

echo 按任意键退出...
pause > nul
goto :cleanup

:error
echo.
echo ❌ 构建过程出现错误
echo.
echo 可能的原因:
echo   - 密码错误
echo   - 密钥别名不正确
echo   - 密钥库文件损坏
echo.
echo 请检查错误信息并重试
echo.
pause
goto :cleanup

:cleanup
rem 清理临时文件
if exist "temp_config.gradle" del "temp_config.gradle"
if exist "gradle.properties.backup" (
    del "gradle.properties"
    ren "gradle.properties.backup" "gradle.properties"
)

:end
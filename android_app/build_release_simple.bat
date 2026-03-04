@echo off
echo Building Labobo Release APK...
echo.

set JAVA_HOME=C:\Program Files\Java\jdk-11.0.15
set KEYSTORE_PASSWORD=123456
set KEY_PASSWORD=123456
set KEY_ALIAS=labobo

echo Checking keystore file...
if not exist "mikey" (
    echo Error: Keystore file 'mikey' not found
    pause
    exit /b 1
)

echo Keystore file found
echo.

echo Cleaning project...
call gradlew.bat clean

if %ERRORLEVEL% NEQ 0 (
    echo Clean failed
    pause
    exit /b 1
)

echo.
echo Building Release APK...
call gradlew.bat assembleRelease

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo Build failed
    echo.
    echo Possible reasons:
    echo   - Wrong password
    echo   - Wrong alias
    echo   - Corrupted keystore file
    echo.
    pause
    exit /b 1
)

if exist "app\build\outputs\apk\release\app-release.apk" (
    echo.
    echo ================================================
    echo Release APK created successfully!
    echo ================================================
    echo.
    echo APK Location:
    echo    app\build\outputs\apk\release\app-release.apk
    echo.
    for %%F in ("app\build\outputs\apk\release\app-release.apk") do echo File size: %%~zF bytes
    echo.
    echo Signing info:
    echo   Keystore: mikey
    echo   Alias: labobo
    echo.
    echo Important:
    echo   This APK can be published to app stores
    echo   Please backup keystore file and passwords
    echo.
) else (
    echo.
    echo APK file not found
    echo.
)

pause
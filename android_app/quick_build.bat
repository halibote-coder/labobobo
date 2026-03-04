@echo off
setlocal

rem Set correct Java home
set JAVA_HOME=C:\Program Files\Java\jdk-11.0.15
set PATH=%JAVA_HOME%\bin;%PATH%

rem Set signing info
set KEYSTORE_PASSWORD=123456
set KEY_PASSWORD=123456
set KEY_ALIAS=labobo

echo Using Java from: %JAVA_HOME%
java -version
echo.

echo Building Release APK...
call gradlew.bat assembleRelease

if %ERRORLEVEL% EQU 0 (
    echo.
    echo Build successful!
    if exist "app\build\outputs\apk\release\app-release.apk" (
        echo APK: app\build\outputs\apk\release\app-release.apk
        for %%F in ("app\build\outputs\apk\release\app-release.apk") do echo Size: %%~zF bytes
    )
) else (
    echo.
    echo Build failed with error code: %ERRORLEVEL%
)

endlocal
pause
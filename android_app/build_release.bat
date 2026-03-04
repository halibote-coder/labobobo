@echo off
setlocal

echo Building Labobo Release APK...
echo.

rem Set Java 11
set "JAVA_HOME=C:\Program Files\Java\jdk-11.0.15"
set "PATH=%JAVA_HOME%\bin;%PATH%"

rem Set signing info
set "KEYSTORE_PASSWORD=libo123456"
set "KEY_PASSWORD=libo123456"
set "KEY_ALIAS=labobo"

echo Java: %JAVA_HOME%
echo Keystore: mikey
echo Alias: %KEY_ALIAS%
echo.

echo Stopping Gradle daemons...
call gradlew.bat --stop

echo.
echo Building Release APK...
call gradlew.bat assembleRelease

if %ERRORLEVEL% EQU 0 (
    echo.
    echo Build SUCCESS!
    if exist "app\build\outputs\apk\release\app-release.apk" (
        echo APK: app\build\outputs\apk\release\app-release.apk
        for %%F in ("app\build\outputs\apk\release\app-release.apk") do echo Size: %%~zF bytes
    )
) else (
    echo.
    echo Build FAILED
    echo Error: %ERRORLEVEL%
)

endlocal
pause
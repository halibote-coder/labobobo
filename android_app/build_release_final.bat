@echo off
setlocal enabledelayedexpansion

echo ================================================
echo Labobo Release APK Build Script
echo ================================================
echo.

rem Force set JAVA_HOME to Java 11
set "JAVA_HOME=C:\Program Files\Java\jdk-11.0.15"
set "PATH=%JAVA_HOME%\bin;%PATH%"

echo [1/5] Verifying Java version...
echo JAVA_HOME: %JAVA_HOME%
"%JAVA_HOME%\bin\java" -version
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Java 11 not found at %JAVA_HOME%
    pause
    exit /b 1
)
echo.

echo [2/5] Checking keystore file...
if not exist "mikey" (
    echo ERROR: Keystore file 'mikey' not found
    pause
    exit /b 1
)
echo Keystore file found: mikey
echo.

echo [3/5] Setting signing configuration...
set KEYSTORE_PASSWORD=libo123456
set KEY_PASSWORD=libo123456
set KEY_ALIAS=labobo
echo Signing config set
echo.

echo [4/5] Cleaning project...
call gradlew.bat --stop
call gradlew.bat clean
if %ERRORLEVEL% NEQ 0 (
    echo WARNING: Clean had issues, continuing...
)
echo.

echo [5/5] Building Release APK...
call gradlew.bat assembleRelease

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ================================================
    echo BUILD SUCCESSFUL!
    echo ================================================
    echo.
    if exist "app\build\outputs\apk\release\app-release.apk" (
        echo APK Location:
        echo   app\build\outputs\apk\release\app-release.apk
        echo.
        for %%F in ("app\build\outputs\apk\release\app-release.apk") do (
            set size=%%~zF
            set /a sizeMB=!size! / 1048576
            echo File Size: !sizeMB! MB ^(!size! bytes^)
        )
        echo.
        echo Signing Information:
        echo   Keystore: mikey
        echo   Alias: %KEY_ALIAS%
        echo.
        echo This APK is ready for app store distribution!
    ) else (
        echo WARNING: APK file not found at expected location
    )
) else (
    echo.
    echo ================================================
    echo BUILD FAILED
    echo ================================================
    echo.
    echo Error Code: %ERRORLEVEL%
    echo.
    echo Possible causes:
    echo   - Incorrect keystore password
    echo   - Incorrect key alias
    echo   - Corrupted keystore file
    echo   - Java version mismatch
    echo.
    echo Current configuration:
    echo   JAVA_HOME: %JAVA_HOME%
    echo   Keystore: mikey
    echo   Alias: %KEY_ALIAS%
)

echo.
pause
endlocal
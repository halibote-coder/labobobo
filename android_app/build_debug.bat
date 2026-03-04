@echo off
set JAVA_HOME=C:\Program Files\Java\jdk-11.0.15
set PATH=%JAVA_HOME%\bin;%PATH%
echo Using Java from: %JAVA_HOME%
java -version
echo.
echo Building debug APK...
call gradlew.bat assembleDebug

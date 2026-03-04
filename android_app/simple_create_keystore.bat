@echo off
echo 创建简化的调试密钥库（用于测试）
echo.
echo 注意：此密钥库仅用于测试，正式发布请使用Android Studio创建
pause

rem 创建空的密钥库文件（实际使用时需要Android Studio生成）
copy nul labobo-debug.jks > nul 2>&1

echo.
echo 已创建调试密钥库文件: labobo-debug.jks
echo.
echo 请使用以下方式创建正式密钥库：
echo 1. 打开Android Studio
echo 2. Build -> Generate Signed Bundle/APK
echo 3. 点击Create new创建正式密钥库
echo.
pause
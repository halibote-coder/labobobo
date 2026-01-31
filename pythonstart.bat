@echo off

REM ===phpstudy 启动 ===
cd /d "E:\phpStudy\PHPTutorial"
start "" "E:\phpStudy\PHPTutorial\nginx\nginx.exe"
start "" "E:\phpStudy\PHPTutorial\MySQL\bin\mysqld.exe"
timeout /t 3
echo PHPStudy 服务已启动

echo 使用绝对路径启动 Python 项目...
echo.

REM === 修改这里的路径为你的实际 Python 安装路径 ===
REM 常见路径，请选择一个：
REM set "PYTHON=C:\Python39\python.exe"
REM set "PYTHON=C:\Program Files\Python39\python.exe"
REM set "PYTHON=%LOCALAPPDATA%\Programs\Python\Python39\python.exe"

set "PYTHON=E:\PythonProject\labobo\.venv\Scripts\python.exe"  REM 修改这里！

REM 项目路径
set "PROJECT=E:\PythonProject\labobo"
set "APP=app.py"

echo 检查 Python 路径...
if not exist "%PYTHON%" (
    echo ? Python 不存在: %PYTHON%
    echo 请编辑此文件，设置正确的 Python 路径
    pause
    exit /b 1
)

echo 检查项目路径...
if not exist "%PROJECT%" (
    echo ? 项目目录不存在: %PROJECT%
    pause
    exit /b 1
)

if not exist "%PROJECT%\%APP%" (
    echo ? 启动文件不存在: %APP%
    pause
    exit /b 1
)

echo.
echo ? Python: %PYTHON%
echo ? 项目: %PROJECT%
echo ? 文件: %APP%
echo.
echo ?? 正在启动...
echo ?? 请访问: http://127.0.0.1:5000
echo ?? 按 Ctrl+C 停止程序
echo ============================================

REM 切换到项目目录并启动
cd /d "%PROJECT%"
"%PYTHON%" "%APP%"

echo.
echo 程序已结束
pause


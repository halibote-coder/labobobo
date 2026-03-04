Write-Host "================================================" -ForegroundColor Green
Write-Host "Labobo应用正式签名包构建脚本" -ForegroundColor Green
Write-Host "使用密钥库文件: mikey" -ForegroundColor Green
Write-Host "================================================" -ForegroundColor Green
Write-Host ""

# 步骤1: 检查密钥库文件
Write-Host "步骤1: 检查密钥库文件..." -ForegroundColor Yellow
if (-not (Test-Path "mikey")) {
    Write-Host "错误: 未找到密钥库文件 mikey" -ForegroundColor Red
    Write-Host "请确保mikey文件在当前目录中" -ForegroundColor Red
    Read-Host "按任意键继续..."
    exit 1
}

Write-Host "找到密钥库文件: mikey" -ForegroundColor Green
Write-Host ""

# 步骤2: 获取密钥库信息
Write-Host "步骤2: 请输入密钥库信息..." -ForegroundColor Yellow
Write-Host ""

$KEYSTORE_PASSWORD = Read-Host -Prompt "请输入密钥库密码"
$KEY_PASSWORD = Read-Host -Prompt "请输入密钥密码（如果与密钥库密码相同，请直接回车）"
$KEY_ALIAS = Read-Host -Prompt "请输入密钥别名（默认: labobo）"

if ([string]::IsNullOrEmpty($KEY_PASSWORD)) {
    $KEY_PASSWORD = $KEYSTORE_PASSWORD
}

if ([string]::IsNullOrEmpty($KEY_ALIAS)) {
    $KEY_ALIAS = "labobo"
}

Write-Host ""
Write-Host "步骤3: 配置Gradle签名设置..." -ForegroundColor Yellow

# 备份原有的gradle.properties
if (Test-Path "gradle.properties") {
    Copy-Item "gradle.properties" "gradle.properties.backup" -Force
}

# 创建新的gradle.properties配置
$gradleContent = "# 正式签名配置
org.gradle.jvmargs=-Xmx2048m -Dfile.encoding=UTF-8
android.useAndroidX=true
android.enableJetifier=true
org.gradle.java.home=C\Program Files\Java\jdk-11.0.15

# Mikey密钥库配置
KEYSTORE_PASSWORD=$KEYSTORE_PASSWORD
KEY_PASSWORD=$KEY_PASSWORD
KEY_ALIAS=$KEY_ALIAS"

Set-Content -Path "gradle.properties" -Value $gradleContent

Write-Host "Gradle配置完成" -ForegroundColor Green
Write-Host ""

Write-Host "步骤4: 开始构建正式签名包..." -ForegroundColor Yellow
Write-Host ""

# 设置环境变量
$env:KEYSTORE_PASSWORD = $KEYSTORE_PASSWORD
$env:KEY_PASSWORD = $KEY_PASSWORD
$env:KEY_ALIAS = $KEY_ALIAS

# 执行构建
Write-Host "正在清理项目..."
$cleanResult = Start-Process -FilePath ".\gradlew.bat" -ArgumentList "clean" -Wait -PassThru -NoNewWindow

if ($cleanResult.ExitCode -ne 0) {
    Write-Host "清理失败，错误代码: $($cleanResult.ExitCode)" -ForegroundColor Red
    exit 1
}

Write-Host "正在构建Release版本..."
$buildResult = Start-Process -FilePath ".\gradlew.bat" -ArgumentList "assembleRelease" -Wait -PassThru -NoNewWindow

if ($buildResult.ExitCode -ne 0) {
    Write-Host ""
    Write-Host "构建失败，错误代码: $($buildResult.ExitCode)" -ForegroundColor Red
    exit 1
}

if (Test-Path "app\build\outputs\apk\release\app-release.apk") {
    Write-Host ""
    Write-Host "================================================" -ForegroundColor Green
    Write-Host "正式签名APK创建成功！" -ForegroundColor Green
    Write-Host "================================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "生成的APK文件:"
    Write-Host "app/build/outputs/apk/release/app-release.apk"
    Write-Host ""
    
    $apkInfo = Get-Item "app\build\outputs\apk\release\app-release.apk"
    Write-Host "文件信息:"
    Write-Host "大小: $([math]::Round($apkInfo.Length/1MB, 2)) MB"
    Write-Host ""
    
    Write-Host "签名信息:"
    Write-Host "密钥库: mikey"
    Write-Host "别名: $KEY_ALIAS"
    Write-Host "密钥库密码: ********"
    Write-Host "密钥密码: ********"
    Write-Host ""
    
    Write-Host "重要提醒:"
    Write-Host "此APK可用于发布到应用商店"
    Write-Host "请务必备份密钥库文件和密码"
    Write-Host ""
} else {
    Write-Host "未找到生成的APK文件" -ForegroundColor Red
    exit 1
}

Write-Host "按任意键退出..."
Read-Host > $null

# 清理临时文件
if (Test-Path "gradle.properties.backup") {
    Remove-Item "gradle.properties" -Force
    Rename-Item "gradle.properties.backup" "gradle.properties"
}
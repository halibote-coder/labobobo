Write-Host "正在为Labobo应用创建签名密钥库..." -ForegroundColor Green
Write-Host ""

# 获取密码输入
$KEYSTORE_PASSWORD = Read-Host -Prompt "请输入密钥库密码（至少6位字符）"
$KEY_PASSWORD = Read-Host -Prompt "请输入密钥密码（可以与密钥库密码相同）"

if ([string]::IsNullOrEmpty($KEYSTORE_PASSWORD)) {
    Write-Host "错误：密码不能为空" -ForegroundColor Red
    Read-Host "按任意键继续..."
    exit 1
}

if ([string]::IsNullOrEmpty($KEY_PASSWORD)) {
    $KEY_PASSWORD = $KEYSTORE_PASSWORD
}

Write-Host ""
Write-Host "正在生成密钥库文件..." -ForegroundColor Yellow

# 创建密钥库的命令参数
$keytoolArgs = "-genkey -v -keystore labobo-release.jks -keyalg RSA -keysize 2048 -validity 10000 -alias labobo -storepass $KEYSTORE_PASSWORD -keypass $KEY_PASSWORD -dname 'CN=Labobo, OU=Labobo, O=Labobo, L=Beijing, ST=Beijing, C=CN'"

# 执行keytool命令
$result = Start-Process -FilePath "keytool" -ArgumentList $keytoolArgs -Wait -PassThru -NoNewWindow

if ($result.ExitCode -eq 0) {
    Write-Host ""
    Write-Host "✅ 密钥库创建成功！" -ForegroundColor Green
    Write-Host "文件位置: labobo-release.jks"
    Write-Host "别名: labobo"
    Write-Host "有效期: 10000天"
    Write-Host ""
    Write-Host "⚠️ 请务必备份此文件并记住密码！" -ForegroundColor Yellow
    Write-Host ""
} else {
    Write-Host ""
    Write-Host "❌ 密钥库创建失败" -ForegroundColor Red
    Write-Host ""
}

Read-Host "按任意键继续..."
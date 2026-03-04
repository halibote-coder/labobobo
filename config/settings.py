# 全局配置变量
DEBUG = True
SECRET_KEY = 'your_secret_key_here'

# JWT配置
JWT_SECRET = 'your-jwt-secret-key-change-in-production'
TOKEN_EXPIRY = 24 * 3600
REFRESH_TOKEN_EXPIRY = 7 * 24 * 3600

# 微信登录配置
WECHAT_APPID = 'wx28148b9a6a58625a'
WECHAT_APPSECRET = 'c8d03c328cbb0d6fc39a1de31a0aef87'
WECHAT_REDIRECT_URI = 'http://localhost:5000/auth/wechat/callback'
WECHAT_REDIRECT_URI_MOBILE = 'http://localhost:5000/mobile/auth/wechat/callback'

# 开发环境配置
DEV_DEBUG = True

# 生产环境配置
PROD_DEBUG = False

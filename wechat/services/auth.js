// services/auth.js
const { request } = require('../utils/request.js')
const { storage } = require('../utils/storage.js')

class AuthService {
  constructor() {
    this.SESSION_KEY = 'user_session'
    this.TOKEN_KEY = 'auth_token'
  }

  // 检查会话状态
  checkSession() {
    return new Promise((resolve, reject) => {
      // 检查本地是否有存储的session
      const session = storage.get(this.SESSION_KEY)
      if (!session) {
        resolve(null)
        return
      }

      // 检查session是否过期
      const now = Date.now()
      if (now - session.timestamp > 24 * 60 * 60 * 1000) {
        // 超过24小时，认为过期
        this.clearSession()
        resolve(null)
        return
      }

      // 验证token（可选的服务器验证）
      this.verifyToken(session.token)
        .then(isValid => {
          if (!isValid) {
            this.clearSession()
            resolve(null)
          } else {
            resolve(session)
          }
        })
        .catch(() => {
          // 如果验证失败，仍然使用本地session
          resolve(session)
        })
    })
  }

  // 登录流程
  login(userInfo) {
    return new Promise((resolve, reject) => {
      // 1. 获取code
      wx.login({
        success: async (loginRes) => {

          if (loginRes.code) {
            try {
              // 2. 获取token（服务器用code换取openid和session_key）
              const tokenRes = await request({
                url: '/weuser/auth/login',
                method: 'POST',
                data: { code: loginRes.code }
              })

              const { token, openid, session_key } = tokenRes
          
              // 3. 将用户信息存储到服务器（可选）
              if (userInfo) {
                await request({ 
                  url: '/weuser/auth/userinfo',
                  method: 'POST',
                  data: {
                    token: token,
                    userInfo: {
                      ...userInfo,
                      openid: openid
                    }
                  }
                })
              }

              // 4. 创建本地session
              const session = {
                userInfo: userInfo,
                openid: openid,
                token: token,
                session_key: session_key, // 注意：仅用于本地解密，实际应用中注意安全
                timestamp: Date.now()
              }

              // 5. 存储session到本地
              this.saveSession(session)

              resolve({
                success: true,
                userInfo: userInfo,
                openid: openid,
                token: token
              })
            } catch (error) {
              console.error('登录失败:', error)
              reject({
                success: false,
                message: error.message || '登录失败'
              })
            }
          } else {
            reject({
              success: false,
              message: '登录失败，无法获取code'
            })
          }
        },
        fail: (error) => {
          reject({
            success: false,
            message: '微信登录失败'
          })
        }
      })
    })
  }

  // 退出登录
  logout() {
    return new Promise((resolve, reject) => {
      try {
        // 获取token
        const session = storage.get(this.SESSION_KEY)
        if (session && session.token) {
          // 通知服务器注销（可选）
          request({
            url: '/auth/logout',
            method: 'POST',
            data: { token: session.token }
          }).catch(() => {
            // 即使服务器注销失败，也继续本地清理
          })
        }

        // 清理本地session
        this.clearSession()

        resolve({ success: true })
      } catch (error) {
        console.error('退出登录失败:', error)
        reject(error)
      }
    })
  }

  // 保存session到本地
  saveSession(session) {
    storage.set(this.SESSION_KEY, session)
    storage.set(this.TOKEN_KEY, session.token)
  }

  // 清理session
  clearSession() {
    storage.remove(this.SESSION_KEY)
    storage.remove(this.TOKEN_KEY)
  }

  // 验证token（向服务器验证）
  verifyToken(token) {
    return new Promise((resolve, reject) => {
      if (!token) {
        resolve(false)
        return
      }

      request({
        url: '/auth/verify',
        method: 'POST',
        data: { token: token }
      })
        .then(res => {
          resolve(res.data.valid === true)
        })
        .catch(error => {
          console.error('验证token失败:', error)
          resolve(false)
        })
    })
  }

  // 获取当前session
  getSession() {
    return storage.get(this.SESSION_KEY)
  }

  // 获取当前token
  getToken() {
    return storage.get(this.TOKEN_KEY)
  }

  // 检查用户是否已授权
  checkUserInfoAuthorization() {
    return new Promise((resolve) => {
      wx.getSetting({
        success: (res) => {
          if (res.authSetting['scope.userInfo']) {
            resolve(true)
          } else {
            resolve(false)
          }
        },
        fail: () => resolve(false)
      })
    })
  }

  // 重新授权
  reauthorize() {
    return new Promise((resolve, reject) => {
      wx.authorize({
        scope: 'scope.userInfo',
        success: resolve,
        fail: reject
      })
    })
  }
}

// 创建单例实例
const authService = new AuthService()

// 使用CommonJS导出
module.exports = authService
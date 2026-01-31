// utils/request.js
const { storage } = require('./storage.js')

const BASE_URL = 'http://127.0.0.1:5000' // 替换为你的服务器地址

// 添加请求到队列
const requestQueue = []
let isRefreshing = false

function request(options) {
  return new Promise((resolve, reject) => {
    const token = storage.get('auth_token')
    
    // 设置header
    const header = {
      'Content-Type': 'application/json',
      ...options.header
    }
    
    if (token) {
      header['Authorization'] = `Bearer ${token}`
    }

    // 发送请求
    wx.request({
      url: BASE_URL + options.url,
      method: options.method || 'GET',
      data: options.data,
      header: header,
      success: (res) => {
        const { statusCode, data } = res
        
        if (statusCode === 401) {
          // token过期，尝试刷新
          refreshTokenAndRetry(options, resolve, reject)
        } else if (statusCode === 200) {
          resolve(data)
        } else {
          reject(new Error(data.message || '请求失败'))
        }
      },
      fail: (error) => {
        reject(error)
      }
    })
  })
}

// 刷新token并重试请求
async function refreshTokenAndRetry(options, resolve, reject) {
  // 将请求加入队列
  requestQueue.push({ options: options, resolve: resolve, reject: reject })
  
  if (!isRefreshing) {
    isRefreshing = true
    
    try {
      const session = storage.get('user_session')
      if (!session || !session.refresh_token) {
        throw new Error('请重新登录')
      }
      
      // 调用刷新token接口
      const res = await new Promise((resolve, reject) => {
        wx.request({
          url: BASE_URL + '/auth/refresh',
          method: 'POST',
          data: {
            refresh_token: session.refresh_token
          },
          success: resolve,
          fail: reject
        })
      })
      
      if (res.data.token) {
        // 更新本地token
        session.token = res.data.token
        storage.set('user_session', session)
        storage.set('auth_token', res.data.token)
        
        // 重试队列中的所有请求
        requestQueue.forEach(item => {
          item.options.header = {
            ...item.options.header,
            'Authorization': `Bearer ${res.data.token}`
          }
          
          wx.request({
            ...item.options,
            url: BASE_URL + item.options.url,
            success: item.resolve,
            fail: item.reject
          })
        })
        
        // 清空队列
        requestQueue.length = 0
      }
    } catch (error) {
      // 刷新失败，清除登录状态
      storage.remove('user_session')
      storage.remove('auth_token')
      
      // 所有请求都失败
      requestQueue.forEach(item => {
        item.reject(new Error('登录已过期，请重新登录'))
      })
      
      requestQueue.length = 0
      
      // 跳转到登录页
      wx.showModal({
        title: '提示',
        content: '登录已过期，请重新登录',
        showCancel: false,
        success: () => {
          wx.reLaunch({
            url: '/pages/index/index'
          })
        }
      })
    } finally {
      isRefreshing = false
    }
  }
}

// CommonJS导出
module.exports = { request }
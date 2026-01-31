// utils/storage.js
class Storage {
  // 设置存储（带过期时间）
  set(key, value, expire = 24 * 60 * 60 * 1000) {  
    const data = {  
      value: value,
      expire: expire ? Date.now() + expire : null
    }
    wx.setStorageSync(key, data)
  }

  // 获取存储
  get(key) { 
    const data = wx.getStorageSync(key)
    if (!data) return null
    
    // 检查是否过期
    if (data.expire && Date.now() > data.expire) {
      this.remove(key)
      return null
    }
    
    return data.value
  }

  // 删除存储
  remove(key) {
    wx.removeStorageSync(key)
  }

  // 清空所有存储
  clear() {
    wx.clearStorageSync()
  }
}

// 创建单例实例
const storage = new Storage()

// CommonJS导出
module.exports = { storage }
const BASE_URL = 'https://127.0.0.1:5000'; // 替换为实际API地址

class Api {
  // 获取所有任务
  static async getTasks() {
    return wx.request({
      url: `${BASE_URL}/tasks`,
      method: 'GET',
      header: { 'Authorization': `Bearer ${wx.getStorageSync('token')}` }
    });
  }

  // 创建任务
  static async createTask(taskData) {
    return wx.request({
      url: `${BASE_URL}/tasks`,
      method: 'POST',
      data: taskData,
      header: {
        'Authorization': `Bearer ${wx.getStorageSync('token')}`,
        'Content-Type': 'application/json'
      }
    });
  }

  // 更新任务
  static async updateTask(id, taskData) {
    return wx.request({
      url: `${BASE_URL}/tasks/${id}`,
      method: 'PUT',
      data: taskData,
      header: {
        'Authorization': `Bearer ${wx.getStorageSync('token')}`,
        'Content-Type': 'application/json'
      }
    });
  }

  // 删除任务
  static async deleteTask(id) {
    return wx.request({
      url: `${BASE_URL}/tasks/${id}`,
      method: 'DELETE',
      header: { 'Authorization': `Bearer ${wx.getStorageSync('token')}` }
    });
  }

  // 批量更新任务
  static async batchUpdateTasks(tasks) {
    return wx.request({
      url: `${BASE_URL}/tasks/batch`,
      method: 'PUT',
      data: { tasks },
      header: {
        'Authorization': `Bearer ${wx.getStorageSync('token')}`,
        'Content-Type': 'application/json'
      }
    });
  }
}

export default Api;
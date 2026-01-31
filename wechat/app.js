// app.js
App({
  onLaunch(options) {
    console.log('小程序启动', options);
    
    // 检查并初始化数据
    //this.checkAndInitData();
  },
  
  checkAndInitData() {
    console.log('检查本地存储数据...');
    
    // 检查本地存储
    const tasks = wx.getStorageSync('quadrant_tasks');
    console.log('获取到的本地存储数据:', tasks);
    
    // 如果数据不存在或格式不正确，初始化
    if (!tasks || 
        typeof tasks !== 'object' ||
        !tasks.quadrant1 || !tasks.quadrant2 || !tasks.quadrant3 || !tasks.quadrant4) {
      
      console.log('数据不存在或格式不正确，初始化示例数据');
      this.initSampleData();
    } else {
      console.log('数据存在，跳过初始化');
    }
  },
  
  initSampleData() {
    console.log('初始化示例数据...');
    
    const sampleTasks = {
      quadrant1: [
        {
          id: '1',
          title: '修复紧急生产Bug',
          description: '用户报告的生产环境严重错误，需要立即修复',
          quadrant: 0,
          priority: 0,
          deadline: '2024-01-15',
          completed: false,
          created_at: '2024-01-10 09:30:00',
          updated_at: '2024-01-10 09:30:00'
        },
        {
          id: '2',
          title: '重要客户会议',
          description: '与关键客户的项目进度汇报会议',
          quadrant: 0,
          priority: 0,
          deadline: '2024-01-12',
          completed: true,
          created_at: '2024-01-08 14:00:00',
          updated_at: '2024-01-12 18:00:00'
        }
      ],
      quadrant2: [
        {
          id: '3',
          title: '学习新技术框架',
          description: '学习最新的前端框架Vue 3和TypeScript',
          quadrant: 1,
          priority: 2,
          deadline: '2024-01-31',
          completed: false,
          created_at: '2024-01-05 10:00:00',
          updated_at: '2024-01-05 10:00:00'
        }
      ],
      quadrant3: [
        {
          id: '4',
          title: '回复日常邮件',
          description: '处理日常的工作邮件和沟通',
          quadrant: 2,
          priority: 1,
          deadline: '2024-01-10',
          completed: false,
          created_at: '2024-01-09 09:00:00',
          updated_at: '2024-01-09 09:00:00'
        }
      ],
      quadrant4: [
        {
          id: '5',
          title: '整理工作桌面',
          description: '清理和整理工作环境，提高工作效率',
          quadrant: 3,
          priority: 2,
          deadline: '',
          completed: false,
          created_at: '2024-01-01 15:00:00',
          updated_at: '2024-01-01 15:00:00'
        }
      ]
    };
    
    // 保存到本地存储
    try {
      wx.setStorageSync('quadrant_tasks', sampleTasks);
      console.log('示例数据保存成功');
    } catch (e) {
      console.error('保存示例数据失败:', e);
    }
  },
  
  globalData: {
    userInfo: null,
    version: '1.0.0'
  }
});

// app.js
const AuthService = require('./services/auth.js')

App({
  globalData: {
    userInfo: null,
    isLogin: false,
    openid: null
  },

  onLaunch() {
    // 初始化时检查登录状态
    this.checkLogin()
    
    // 监听网络状态
    wx.onNetworkStatusChange((res) => {
      if (!res.isConnected) {
        wx.showToast({
          title: '网络连接已断开',
          icon: 'none'
        })
      }
    })
  },

  // 检查登录状态
  checkLogin() {
    AuthService.checkSession()
      .then(session => {
        if (session) {
          this.globalData.userInfo = session.userInfo
          this.globalData.isLogin = true
          this.globalData.openid = session.openid
        }
      })
      .catch(error => {
        console.log('初始化登录状态失败:', error)
      })
  },

  // 获取用户信息
  getUserInfo() {
    return this.globalData.userInfo
  },

  // 检查是否登录
  isLoggedIn() {
    return this.globalData.isLogin
  },

  // 获取openid
  getOpenId() {
    return this.globalData.openid
  }
})
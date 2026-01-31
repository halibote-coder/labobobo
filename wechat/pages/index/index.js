// 引入配置
const config = require('../../config.js');
const AuthService = require('../../services/auth.js')

Page({
  data: {
      // 登录状态
      isLogin: false,
      isLoading: false,
      
      // 用户信息
      userInfo: null,
      openid: '',
      
      // 协议
      agreementChecked: false,
      showAgreementModal: false,
      
      // 性别映射
      genderText: {
        0: '未知',
        1: '男',
        2: '女'
      },
    // 四象限数据
    quadrants: [
      {
        id: 1,
        title: '重要且紧急',
        subtitle: '立刻去做',
        color: '#ff6b6b',
        icon: '🔥',
        tasks: []
      },
      {
        id: 2,
        title: '重要不紧急',
        subtitle: '计划去做',
        color: '#51cf66',
        icon: '📅',
        tasks: []
      },
      {
        id: 3,
        title: '紧急不重要',
        subtitle: '授权去做',
        color: '#ff922b',
        icon: '⏰',
        tasks: []
      },
      {
        id: 4,
        title: '不紧急不重要',
        subtitle: '尽量不做',
        color: '#748ffc',
        icon: '😌',
        tasks: []
      }
    ],
    
    // 统计信息
    stats: {
      total: 0,
      completed: 0,
      urgent: 0
    },
    
    // 添加/编辑模态框
    showModal: false,
    modalTitle: '添加任务',
    isEditMode: false,
    
    // 当前编辑的任务
    currentTask: {
      id: '',
      title: '',
      description: '',
      quadrant: 0,
      priority: 1,
      deadline: '',
      completed: false
    },
    
    // 选择器选项
    quadrantOptions: ['重要且紧急', '重要不紧急', '紧急不重要', '不紧急不重要'],
    priorityOptions: ['高', '中', '低'],
    
    // 任务筛选
    filterCompleted: 'all', // all, completed, pending
    
    // 加载状态
    loading: false,
    error: null
  },

  onLoad() {
    console.log('四象限列表页加载');
    // 页面加载时检查登录状态
    this.checkLoginStatus();
    this.loadTasks();
  },

  onShow() {
    // 页面显示时检查登录状态
    this.checkLoginStatus();
    // 每次页面显示时刷新数据
    this.loadTasks();
  },

  // 显示加载提示
  showLoading(title = '加载中...') {
    wx.showLoading({
      title: title,
      mask: true
    });
  },

  // 隐藏加载提示
  hideLoading() {
    wx.hideLoading();
  },

  // 显示错误提示
  showError(message) {
    this.setData({ error: message });
    wx.showToast({
      title: message || '网络错误',
      icon: 'none',
      duration: 3000
    });
  },

  // 从API获取任务数据
  async loadTasks() {
    this.setData({ loading: true, error: null });
    
    try {
      const response = await this.request({
        url: `${config.apiBaseUrl}/wechatapi/tasks`,
        method: 'GET'
      });

      if (response.data.success) {
        const tasksData = response.data.data || []; // 注意：这里是一个数组，不是按象限分组的对象
        
        // 将任务按象限分组
        const groupedTasks = {
          quadrant1: [], 
          quadrant2: [],
          quadrant3: [],
          quadrant4: []
        };
        
        // 遍历所有任务，按quadrant字段分组
        tasksData.forEach(task => {
          const quadrantKey = `quadrant${task.quadrant}`;
          if (groupedTasks[quadrantKey]) {
            groupedTasks[quadrantKey].push({
              id: task.id.toString(), // 确保id是字符串
              title: task.title,
              description: task.description,
              quadrant: parseInt(task.quadrant), // 转为数字
              priority: task.priority || 2, // 如果没有priority字段，默认为2(中)
              deadline: task.due_date || task.deadline || '', // 注意字段名可能是due_date
              completed: task.completed === 1 || task.completed === true, // 处理布尔值
              created_at: task.created_at,
              updated_at: task.updated_at
            });
          }
        });
        
        // 更新四象限数据
        const quadrants = this.data.quadrants.map(quadrant => {
          const quadrantKey = `quadrant${quadrant.id}`;
          const tasks = groupedTasks[quadrantKey] || [];

          return {
            ...quadrant,
            tasks: tasks
          };
        }); 
        
        // 计算统计信息
        const allTasks = tasksData; // 使用原始数据
        const total = allTasks.length;
        const completed = allTasks.filter(task => task.completed === 1 || task.completed === true).length;
        const urgent = groupedTasks.quadrant1.length; // 第一象限任务数
        
        this.setData({
          quadrants,
          stats: {
            total,
            completed,
            urgent,
            pending: total - completed
          }
        });
      } else {
        // 如果API返回success为false
        console.error('API返回错误:', response.message);
        wx.showToast({
          title: response.message || '加载失败',
          icon: 'none'
        });
      }
    } catch (error) {
      console.error('加载任务失败:', error);
      this.showError(error.message || '加载任务失败');
      this.setData({ loading: false });
      
      // 如果API调用失败，可以尝试从本地存储加载（作为降级方案）
      this.loadTasksFromLocal();
    }
  },

  // 降级方案：从本地存储加载
  loadTasksFromLocal() {
    const tasks = wx.getStorageSync('quadrant_tasks') || {
      quadrant1: [],
      quadrant2: [],
      quadrant3: [],
      quadrant4: []
    };
    
    // 更新四象限数据
    const quadrants = this.data.quadrants.map(quadrant => {
      const quadrantKey = `quadrant${quadrant.id}`;
      return {
        ...quadrant,
        tasks: tasks[quadrantKey] || []
      };
    });
    
    // 计算统计信息
    const allTasks = [];
    quadrants.forEach(quadrant => {
      allTasks.push(...quadrant.tasks);
    });
    
    const total = allTasks.length;
    const completed = allTasks.filter(task => task.completed).length;
    const urgent = quadrants[0].tasks.length;
    
    this.setData({
      quadrants,
      stats: {
        total,
        completed,
        urgent,
        pending: total - completed
      },
      loading: false
    });
  },

  // 查看任务详情
  viewTaskDetail(e) {
    const { taskId, quadrantId } = e.currentTarget.dataset;
    
    if (!taskId || !quadrantId) {
      console.error('缺少必要参数:', e.currentTarget.dataset);
      wx.showToast({
        title: '参数错误',
        icon: 'none'
      });
      return;
    }
    
    // 查找任务数据
    const quadrant = this.data.quadrants.find(q => q.id == quadrantId);
    if (quadrant) {
      const task = quadrant.tasks.find(t => t.id === taskId);
      
      if (task) {
        wx.navigateTo({
          url: `/pages/task-detail/task-detail?id=${taskId}&quadrant=${quadrantId - 1}`,
          success: (res) => {
            // 可以通过事件通道传递数据
            res.eventChannel.emit('acceptTaskData', { task });
          }
        });
      } else {
        wx.showToast({
          title: '任务不存在',
          icon: 'error'
        });
      }
    }
  },

  // 切换任务完成状态
  async toggleTask(e) {
    e.stopPropagation();
    
    const { taskId, quadrantId } = e.currentTarget.dataset;
    
    if (!taskId || !quadrantId) return;
    
    // 查找当前任务
    const quadrant = this.data.quadrants.find(q => q.id == quadrantId);
    if (!quadrant) return;
    
    const task = quadrant.tasks.find(t => t.id === taskId);
    if (!task) return;
    
    const updatedTask = {
      ...task,
      completed: !task.completed,
      updated_at: this.formatDateTime(new Date())
    };
    
    this.showLoading('更新中...');
    
    try {
      const response = await this.request({
        url: `${config.apiBaseUrl}/api/tasks/${taskId}`,
        method: 'PUT',
        data: updatedTask
      });
      
      if (response.data && response.data.success) {
        // 更新本地数据
        await this.loadTasks();
        
        wx.showToast({
          title: '状态已更新',
          icon: 'success',
          duration: 1500
        });
      } else {
        throw new Error(response.data?.message || '更新失败');
      }
    } catch (error) {
      console.error('更新任务状态失败:', error);
      wx.showToast({
        title: '更新失败',
        icon: 'error'
      });
    } finally {
      this.hideLoading();
    }
  },

  // 打开添加任务模态框
  openAddModal(e) {
    const quadrantId = e.currentTarget.dataset.quadrant || 1;
    
    this.setData({
      showModal: true,
      modalTitle: '添加任务',
      isEditMode: false,
      currentTask: {
        id: '', // 由后端生成
        title: '',
        description: '',
        quadrant: quadrantId - 1, // 转为0-based索引
        priority: 1,
        deadline: '',
        completed: false
      }
    });
  },

  // 打开编辑任务模态框
  openEditModal(e) {
    e.stopPropagation();
    
    const { taskId, quadrantId } = e.currentTarget.dataset;
    
    if (!taskId || !quadrantId) return;
    
    // 查找任务数据
    const quadrant = this.data.quadrants.find(q => q.id == quadrantId);
    if (quadrant) {
      const task = quadrant.tasks.find(t => t.id === taskId);
      
      if (task) {
        this.setData({
          showModal: true,
          modalTitle: '编辑任务',
          isEditMode: true,
          currentTask: { ...task }
        });
      }
    }
  },

  // 关闭模态框
  closeModal() {
    this.setData({
      showModal: false
    });
  },

  // 保存任务（添加或编辑）
  async saveTask() {
    const { currentTask, isEditMode } = this.data;
    
    // 验证数据
    if (!currentTask.title.trim()) {
      wx.showToast({
        title: '请输入任务标题',
        icon: 'none'
      });
      return;
    }
    
    // 准备请求数据
    const taskData = {
      ...currentTask,
      quadrant: currentTask.quadrant + 1 // 转为1-based索引
    };
    
    // 添加时间戳
    const now = this.formatDateTime(new Date());
    if (isEditMode) {
      taskData.updated_at = now;
    } else {
      taskData.created_at = now;
      taskData.updated_at = now;
    }
    
    this.showLoading(isEditMode ? '更新中...' : '添加中...');
    
    try {
      let response;
      
      if (isEditMode) {
        // 编辑模式：更新现有任务
        response = await this.request({
          url: `${config.apiBaseUrl}/api/tasks/${currentTask.id}`,
          method: 'PUT',
          data: taskData
        });
      } else {
        // 添加模式：创建新任务
        response = await this.request({
          url: `${config.apiBaseUrl}/api/tasks`,
          method: 'POST',
          data: taskData
        });
      }
      
      if (response.data && response.data.success) {
        // 关闭模态框并刷新数据
        this.setData({ showModal: false });
        await this.loadTasks();
        
        // 显示成功提示
        wx.showToast({
          title: isEditMode ? '更新成功' : '添加成功',
          icon: 'success'
        });
      } else {
        throw new Error(response.data?.message || '操作失败');
      }
    } catch (error) {
      console.error('保存任务失败:', error);
      wx.showToast({
        title: '操作失败',
        icon: 'error'
      });
    } finally {
      this.hideLoading();
    }
  },

  // 删除任务
  async deleteTask(e) {
    e.stopPropagation();
    
    const { taskId, quadrantId } = e.currentTarget.dataset;
    
    if (!taskId || !quadrantId) return;
    
    wx.showModal({
      title: '确认删除',
      content: '确定要删除这个任务吗？',
      confirmColor: '#ff6b6b',
      success: async (res) => {
        if (res.confirm) {
          this.showLoading('删除中...');
          
          try {
            const response = await this.request({
              url: `${config.apiBaseUrl}/api/tasks/${taskId}`,
              method: 'DELETE'
            });
            
            if (response.data && response.data.success) {
              // 更新页面数据
              await this.loadTasks();
              
              // 显示删除成功提示
              wx.showToast({
                title: '删除成功',
                icon: 'success'
              });
            } else {
              throw new Error(response.data?.message || '删除失败');
            }
          } catch (error) {
            console.error('删除任务失败:', error);
            wx.showToast({
              title: '删除失败',
              icon: 'error'
            });
          } finally {
            this.hideLoading();
          }
        }
      }
    });
  },

  // 封装请求方法
  request(options) {
    return new Promise((resolve, reject) => {
      const { url, method = 'GET', data = {}, header = {} } = options;
      
      // 添加认证token（如果有的话）
      const token = wx.getStorageSync('auth_token');
      if (token) {
        header['Authorization'] = `Bearer ${token}`;
      }
      
      wx.request({
        url,
        method,
        data,
        header: {
          'Content-Type': 'application/json',
          ...header
        },
        success: (res) => {
          if (res.statusCode >= 200 && res.statusCode < 300) {
            resolve(res);
          } else {
            reject(new Error(`请求失败: ${res.statusCode}`));
          }
        },
        fail: (error) => {
          reject(error);
        }
      });
    });
  },

  // 表单输入处理
  onTitleInput(e) {
    this.setData({
      'currentTask.title': e.detail.value
    });
  },

  onDescriptionInput(e) {
    this.setData({
      'currentTask.description': e.detail.value
    });
  },

  onQuadrantChange(e) {
    this.setData({
      'currentTask.quadrant': parseInt(e.detail.value)
    });
  },

  onPriorityChange(e) {
    this.setData({
      'currentTask.priority': parseInt(e.detail.value)
    });
  },

  onDateChange(e) {
    this.setData({
      'currentTask.deadline': e.detail.value
    });
  },

  // 筛选任务
  onFilterChange(e) {
    const filter = e.currentTarget.dataset.filter;
    this.setData({ filterCompleted: filter });
  },

  // 获取筛选后的任务列表
  getFilteredTasks(tasks) {
    const { filterCompleted } = this.data;
    
    if (filterCompleted === 'all') {
      return tasks;
    } else if (filterCompleted === 'completed') {
      return tasks.filter(task => task.completed);
    } else {
      return tasks.filter(task => !task.completed);
    }
  },

  // 格式化日期时间
  formatDateTime(date) {
    if (!(date instanceof Date)) {
      date = new Date(date);
    }
    
    const year = date.getFullYear();
    const month = String(date.getMonth() + 1).padStart(2, '0');
    const day = String(date.getDate()).padStart(2, '0');
    const hours = String(date.getHours()).padStart(2, '0');
    const minutes = String(date.getMinutes()).padStart(2, '0');
    const seconds = String(date.getSeconds()).padStart(2, '0');
    
    return `${year}-${month}-${day} ${hours}:${minutes}:${seconds}`;
  },

  // 格式化截止日期显示
  formatDeadline(deadline) {
    if (!deadline) return '无截止时间';
    
    const now = new Date();
    const deadlineDate = new Date(deadline);
    
    // 如果无法解析日期，返回原字符串
    if (isNaN(deadlineDate.getTime())) return deadline;
    
    const diffTime = deadlineDate.getTime() - now.getTime();
    const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
    
    if (diffDays === 0) {
      return '今天';
    } else if (diffDays === 1) {
      return '明天';
    } else if (diffDays === -1) {
      return '昨天';
    } else if (diffDays < 0) {
      return `${Math.abs(diffDays)}天前`;
    } else if (diffDays <= 7) {
      return `${diffDays}天后`;
    } else {
      return `${deadlineDate.getMonth() + 1}月${deadlineDate.getDate()}日`;
    }
  },

  // 清空所有任务
  async clearAllTasks() {
    wx.showModal({
      title: '确认清空',
      content: '确定要清空所有任务吗？此操作不可恢复。',
      confirmColor: '#ff6b6b',
      success: async (res) => {
        if (res.confirm) {
          this.showLoading('清空中...');
          
          try {
            const response = await this.request({
              url: `${config.apiBaseUrl}/api/tasks/clear-all`,
              method: 'POST'
            });
            
            if (response.data && response.data.success) {
              await this.loadTasks();
              
              wx.showToast({
                title: '已清空所有任务',
                icon: 'success'
              });
            } else {
              throw new Error(response.data?.message || '清空失败');
            }
          } catch (error) {
            console.error('清空任务失败:', error);
            wx.showToast({
              title: '清空失败',
              icon: 'error'
            });
            
            // 降级方案：本地清空
            const emptyTasks = {
              quadrant1: [],
              quadrant2: [],
              quadrant3: [],
              quadrant4: []
            };
            
            wx.setStorageSync('quadrant_tasks', emptyTasks);
            this.loadTasksFromLocal();
          } finally {
            this.hideLoading();
          }
        }
      }
    });
  },

  // 导出数据
  async exportData() {
    this.showLoading('导出中...');
    
    try {
      const response = await this.request({
        url: `${config.apiBaseUrl}/api/tasks/export`,
        method: 'GET'
      });
      
      if (response.data && response.data.success) {
        const exportData = response.data.data || {};
        
        wx.setClipboardData({
          data: JSON.stringify(exportData, null, 2),
          success: () => {
            wx.showToast({
              title: '已复制到剪贴板',
              icon: 'success'
            });
          }
        });
      } else {
        throw new Error(response.data?.message || '导出失败');
      }
    } catch (error) {
      console.error('导出数据失败:', error);
      
      // 降级方案：导出本地数据
      const tasks = wx.getStorageSync('quadrant_tasks');
      wx.setClipboardData({
        data: JSON.stringify(tasks, null, 2),
        success: () => {
          wx.showToast({
            title: '已复制本地数据',
            icon: 'success'
          });
        }
      });
    } finally {
      this.hideLoading();
    }
  },

  // 手动同步数据
  async syncData() {
    this.showLoading('同步中...');
    
    try {
      // 从API获取最新数据
      await this.loadTasks();
      
      wx.showToast({
        title: '同步成功',
        icon: 'success'
      });
    } catch (error) {
      console.error('同步失败:', error);
      wx.showToast({
        title: '同步失败',
        icon: 'error'
      });
    }
  },

  // 测试函数 - 用于调试
  async testFunction() {
    console.log('测试函数被调用');
    console.log('当前四象限数据:', this.data.quadrants);
    
    try {
      const response = await this.request({
        url: `${config.apiBaseUrl}/api/health`,
        method: 'GET'
      });
      
      console.log('API健康检查:', response.data);
      wx.showToast({
        title: 'API连接正常',
        icon: 'success'
      });
    } catch (error) {
      console.error('API连接失败:', error);
      wx.showToast({
        title: 'API连接失败',
        icon: 'error'
      });
    }
  },
  // 检查登录状态
  checkLoginStatus() {
    AuthService.checkSession()
      .then(userSession => {
        if (userSession) {
          this.setData({
            isLogin: true,
            userInfo: userSession.userInfo,
            openid: userSession.openid
          })
        }
      })
      .catch(error => {
        console.log('未登录或会话过期:', error)
      })
  },

  // 处理用户信息授权
  handleUserInfo(e) {
    if (!this.data.agreementChecked) {
      wx.showToast({
        title: '请先阅读并同意协议',
        icon: 'none'
      })
      return
    }

    if (e.detail.userInfo) {
      // 用户同意授权
      this.setData({ isLoading: true })
      
      AuthService.login(e.detail.userInfo)
        .then(result => {
          if (result.success) {
            // 登录成功，更新页面状态
            this.setData({
              isLogin: true,
              userInfo: result.userInfo,
              openid: result.openid,
              isLoading: false
            })
            
            wx.showToast({
              title: '登录成功',
              icon: 'success'
            })
          } else {
            wx.showToast({
              title: result.message || '登录失败',
              icon: 'none'
            })
          }
        })
        .catch(error => {
          console.error('登录异常:', error)
          wx.showToast({
            title: '登录异常，请重试',
            icon: 'none'
          })
        })
        .finally(() => {
          this.setData({ isLoading: false })
        })
    } else {
      // 用户拒绝授权
      wx.showToast({
        title: '您已取消授权',
        icon: 'none'
      })
    }
  },

  // 显示用户协议
  showAgreement() {
    this.setData({
      showAgreementModal: true
    })
  },

  // 显示隐私政策
  showPrivacy() {
    wx.showModal({
      title: '隐私政策',
      content: '这里展示隐私政策内容...',
      showCancel: false,
      confirmText: '知道了'
    })
  },

  // 切换协议勾选状态
  toggleAgreement() {
    this.setData({
      agreementChecked: !this.data.agreementChecked
    })
  },

  // 确认协议
  confirmAgreement() {
    this.setData({
      agreementChecked: true,
      showAgreementModal: false
    })
  },

  // 取消协议
  cancelAgreement() {
    this.setData({
      showAgreementModal: false
    })
  },

  // 退出登录
  handleLogout() {
    wx.showModal({
      title: '提示',
      content: '确定要退出登录吗？',
      success: (res) => {
        if (res.confirm) {
          AuthService.logout()
            .then(() => {
              this.setData({
                isLogin: false,
                userInfo: null,
                openid: ''
              })
              
              wx.showToast({
                title: '已退出登录',
                icon: 'success'
              })
            })
            .catch(error => {
              console.error('退出登录失败:', error)
              wx.showToast({
                title: '退出登录失败',
                icon: 'none' 
              })
            })
        }
      }
    })
  }
});





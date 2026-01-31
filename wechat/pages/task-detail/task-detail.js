Page({
  data: {
    // 任务详情
    task: null,
    
    // 页面状态
    loading: true,
    editing: false,
    
    // 编辑表单数据
    editForm: {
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
    
    // 页面数据
    taskId: '',
    quadrant: 0
  },

  onLoad(options) {

    if (options.id && options.quadrant !== undefined) {
      this.setData({
        taskId: options.id,
        quadrant: parseInt(options.quadrant)
      });
      
      // 加载任务数据
      this.loadTask();
    } else {
      wx.showToast({
        title: '参数错误',
        icon: 'error',
        complete: () => {
          setTimeout(() => wx.navigateBack(), 1500);
        }
      });
    }
  },

  onShow() {
    // 从事件通道获取数据（如果从列表页传递）
    const eventChannel = this.getOpenerEventChannel();
    if (eventChannel) {
      eventChannel.on('acceptTaskData', (data) => {
        console.log('从事件通道接收任务数据:', data);
        if (data.task) {
          this.setData({
            task: data.task,
            loading: false
          });
        }
      });
    }
  },

  // 加载任务数据
  loadTask() {
    const { taskId, quadrant } = this.data;
    
    // 从本地存储获取所有任务
    const tasks = wx.getStorageSync('quadrant_tasks') || {
      quadrant1: [], quadrant2: [], quadrant3: [], quadrant4: []
    };


    // 确定象限键（注意：quadrant 是0-based，存储是1-based）
    const quadrantKey = `quadrant${quadrant + 1}`;
    const taskList = tasks[quadrantKey] || [];

    // 查找任务
    const task = taskList.find(t => t.id === taskId);

    if (task) {
      this.setData({
        task,
        loading: false,
        editForm: { ...task }
      });
 
      // 设置页面标题
      wx.setNavigationBarTitle({
        title: task.title.length > 8 ? task.title.substring(0, 8) + '...' : task.title
      });
    } else {
      wx.showToast({
        title: '任务不存在',
        icon: 'error',
        complete: () => {
          setTimeout(() => wx.navigateBack(), 1500);
        }
      });
    }
  },

  // 切换编辑模式
  toggleEdit() {
    const { editing, task } = this.data;
    
    if (editing) {
      // 取消编辑，恢复原数据
      this.setData({
        editing: false,
        editForm: { ...task }
      });
    } else {
      // 进入编辑模式
      this.setData({
        editing: true
      });
    }
  },

  // 保存编辑
  saveEdit() {
    const { editForm, quadrant } = this.data;
    
    // 验证数据
    if (!editForm.title.trim()) {
      wx.showToast({
        title: '请输入任务标题',
        icon: 'none'
      });
      return;
    }
    
    // 获取所有任务
    const tasks = wx.getStorageSync('quadrant_tasks');
    const oldQuadrantKey = `quadrant${this.data.task.quadrant + 1}`;
    const newQuadrantKey = `quadrant${editForm.quadrant + 1}`;
    
    // 更新任务数据
    const updatedTask = {
      ...editForm,
      updated_at: this.formatDateTime(new Date())
    };
    
    if (oldQuadrantKey !== newQuadrantKey) {
      // 象限发生变化：从原象限删除，添加到新象限
      tasks[oldQuadrantKey] = tasks[oldQuadrantKey].filter(t => t.id !== editForm.id);
      
      // 确保新象限数组存在
      tasks[newQuadrantKey] = tasks[newQuadrantKey] || [];
      tasks[newQuadrantKey].push(updatedTask);
    } else {
      // 在同一象限内更新
      const taskList = tasks[oldQuadrantKey];
      const index = taskList.findIndex(t => t.id === editForm.id);
      
      if (index !== -1) {
        taskList[index] = updatedTask;
      } else {
        taskList.push(updatedTask);
      }
    }
    
    // 保存到本地存储
    wx.setStorageSync('quadrant_tasks', tasks);
    
    // 更新页面数据
    this.setData({
      task: updatedTask,
      editing: false,
      quadrant: editForm.quadrant
    });
    
    // 显示成功提示
    wx.showToast({
      title: '保存成功',
      icon: 'success'
    });
    
    // 通知列表页更新
    this.notifyIndexPage();
  },

  // 切换任务状态
  toggleStatus() {
    const { task } = this.data;
    
    if (!task) return;
    
    // 获取所有任务
    const tasks = wx.getStorageSync('quadrant_tasks');
    const quadrantKey = `quadrant${task.quadrant + 1}`;
    const taskList = tasks[quadrantKey] || [];
    
    // 更新任务状态
    const updatedTasks = taskList.map(t => {
      if (t.id === task.id) {
        return {
          ...t,
          completed: !t.completed,
          updated_at: this.formatDateTime(new Date())
        };
      }
      return t;
    });
    
    tasks[quadrantKey] = updatedTasks;
    
    // 保存到本地存储
    wx.setStorageSync('quadrant_tasks', tasks);
    
    // 更新页面数据
    const updatedTask = {
      ...task,
      completed: !task.completed,
      updated_at: this.formatDateTime(new Date())
    };
    
    this.setData({
      task: updatedTask,
      'editForm.completed': updatedTask.completed
    });
    
    // 显示提示
    wx.showToast({
      title: updatedTask.completed ? '标记为已完成' : '标记为未完成',
      icon: 'success'
    });
    
    // 通知列表页更新
    this.notifyIndexPage();
  },

  // 删除任务
  deleteTask() {
    const { task } = this.data;
    
    wx.showModal({
      title: '确认删除',
      content: `确定要删除任务 "${task.title}" 吗？`,
      confirmColor: '#ff6b6b',
      success: (res) => {
        if (res.confirm) {
          this.confirmDelete();
        }
      }
    });
  },

  // 确认删除
  confirmDelete() {
    const { task } = this.data;
    
    // 获取所有任务
    const tasks = wx.getStorageSync('quadrant_tasks');
    const quadrantKey = `quadrant${task.quadrant + 1}`;
    const taskList = tasks[quadrantKey] || [];
    
    // 过滤掉要删除的任务
    tasks[quadrantKey] = taskList.filter(t => t.id !== task.id);
    
    // 保存到本地存储
    wx.setStorageSync('quadrant_tasks', tasks);
    
    // 显示删除成功提示
    wx.showToast({
      title: '删除成功',
      icon: 'success',
      duration: 1500,
      complete: () => {
        // 通知列表页更新
        this.notifyIndexPage();
        
        // 返回上一页
        setTimeout(() => {
          wx.navigateBack();
        }, 1500);
      }
    });
  },

  // 复制任务信息
  copyTaskInfo() {
    const { task } = this.data;
    if (!task) return;
    
    const taskInfo = `任务：${task.title}
象限：${this.getQuadrantName(task.quadrant)}
优先级：${this.getPriorityName(task.priority)}
截止时间：${task.deadline || '未设置'}
状态：${task.completed ? '已完成' : '未完成'}
创建时间：${task.created_at || '未知'}
更新时间：${task.updated_at || '未知'}
${task.description ? `描述：${task.description}` : ''}`;
    
    wx.setClipboardData({
      data: taskInfo,
      success: () => {
        wx.showToast({
          title: '已复制到剪贴板',
          icon: 'success'
        });
      }
    });
  },

  // 通知列表页更新数据
  notifyIndexPage() {
    // 获取当前页面栈
    const pages = getCurrentPages();
    
    // 查找列表页
    for (let i = pages.length - 2; i >= 0; i--) {
      const page = pages[i];
      if (page && page.route === 'pages/index/index') {
        // 调用列表页的刷新方法
        if (typeof page.loadTasks === 'function') {
          page.loadTasks();
        }
        break;
      }
    }
  },

  // 格式化日期时间
  formatDateTime(date) {
    const year = date.getFullYear();
    const month = String(date.getMonth() + 1).padStart(2, '0');
    const day = String(date.getDate()).padStart(2, '0');
    const hours = String(date.getHours()).padStart(2, '0');
    const minutes = String(date.getMinutes()).padStart(2, '0');
    const seconds = String(date.getSeconds()).padStart(2, '0');
    
    return `${year}-${month}-${day} ${hours}:${minutes}:${seconds}`;
  },

  // 格式化日期显示
  formatDate(dateString) {
    if (!dateString) return '未设置';
    
    try {
      const date = new Date(dateString);
      if (isNaN(date.getTime())) return dateString;
      
      const now = new Date();
      const today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
      const taskDate = new Date(date.getFullYear(), date.getMonth(), date.getDate());
      
      const diffTime = taskDate.getTime() - today.getTime();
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
        return `${date.getMonth() + 1}月${date.getDate()}日`;
      }
    } catch (e) {
      return dateString;
    }
  },

  // 获取象限名称
  getQuadrantName(quadrant) {
    const names = ['第一象限：重要且紧急', '第二象限：重要不紧急', 
                   '第三象限：紧急不重要', '第四象限：不紧急不重要'];
    return names[quadrant] || '未知象限';
  },

  // 获取优先级名称
  getPriorityName(priority) {
    const names = ['高', '中', '低'];
    return names[priority] || '中';
  },

  // 获取象限颜色
  getQuadrantColor(quadrant) {
    const colors = ['#ff6b6b', '#51cf66', '#ff922b', '#748ffc'];
    return colors[quadrant] || '#748ffc';
  },

  // 获取优先级颜色
  getPriorityColor(priority) {
    const colors = ['#ff6b6b', '#ff922b', '#51cf66'];
    return colors[priority] || '#51cf66';
  },

  // 表单输入处理
  onTitleInput(e) {
    this.setData({
      'editForm.title': e.detail.value
    });
  },

  onDescriptionInput(e) {
    this.setData({
      'editForm.description': e.detail.value
    });
  },

  onQuadrantChange(e) {
    this.setData({
      'editForm.quadrant': parseInt(e.detail.value)
    });
  },

  onPriorityChange(e) {
    this.setData({
      'editForm.priority': parseInt(e.detail.value)
    });
  },

  onDateChange(e) {
    this.setData({
      'editForm.deadline': e.detail.value
    });
  },

  // 返回上一页
  goBack() {
    wx.navigateBack();
  },

  // 页面卸载
  onUnload() {
    // 页面卸载时通知列表页更新
    this.notifyIndexPage();
  }
});
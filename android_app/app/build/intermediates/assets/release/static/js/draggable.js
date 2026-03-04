// 注册Vue.Draggable组件
Vue.component('draggable', window.vuedraggable);
// Vue 应用实例
new Vue({
    el: '#app',
    data: {
        // 认证相关
        isAuthenticated: false,
        authMode: 'login',
        authError: '',
        currentUser: authInfo.user,
        token: null,

        alertVisible: true,//右下角弹框关闭默认值

        // 登录表单
        loginForm: {
            username: '',
            password: ''
        },

        // 注册表单
        registerForm: {
            username: '',
            email: '',
            password: '',
            confirmPassword: ''
        },

        // 任务相关
        tasks: [],
        stats: {
            total_tasks: 0,
            completed_tasks: 0,
            completion_rate: 0,
            quadrant_stats: {}
        },

        // 任务表单
        taskForm: {
            id: null,
            title: '',
            content: '',
            quadrant: '1',
            due_date: '',
            completed: false
        },

        // 意见反馈相关
        showFeedbackModal: false,
        feedbackForm: {
            content: '',
            type: 'suggestion'
        },
        feedbackTypes: [
            { value: 'suggestion', label: '功能建议' },
            { value: 'bug', label: 'Bug反馈' },
            { value: 'other', label: '其他问题' }
        ],
        feedbackList: [],

        // 模态框控制
        showAddTaskModal: false,
        showEditTaskModal: false,

        // 象限配置
        quadrants: [
            {id: '1', name: '重要且紧急', icon: 'fas fa-exclamation-triangle'},
            {id: '2', name: '重要不紧急', icon: 'fas fa-star'},
            {id: '3', name: '紧急不重要', icon: 'fas fa-clock'},
            {id: '4', name: '不紧急不重要', icon: 'fas fa-coffee'}
        ],
        // 新增：拖拽相关数据
        showDragHint: true,
        dragNotification: null
    },
    created() {
        // 设置axios默认头部
        axios.defaults.baseURL = '/';
        axios.defaults.headers.common['Authorization'] = `Bearer ${Auth.getToken()}`;
        this.isAuthenticated = true;
        this.loadTasks();
        this.loadStats();
        
        // 监听显示反馈表单的事件
        window.addEventListener('showFeedbackForm', () => {
            this.showFeedbackModal = true;
        });
    },
    methods: {
        logout() {
            Auth.logout();
        },
        // 拖拽
        async onQuadrantChange(taskId, newQuadrant) {
            try {
                const task = this.tasks.find(t => t.id == taskId);
                if (!task || task.quadrant === newQuadrant) return;

                const updatedTask = {
                    ...task,
                    quadrant: newQuadrant
                };

                await axios.put(`/api/updatetask/move/${taskId}`, updatedTask);

                // 更新本地数据
                const index = this.tasks.findIndex(t => t.id == taskId);
                if (index !== -1) {
                    this.tasks.splice(index, 1, updatedTask);
                    this.updateStatsFromLocal();
                }

                this.showDragSuccessMessage(newQuadrant);
            } catch (error) {
                console.error('移动任务失败:', error);
                alert('移动任务失败');
            }
        },
        // 任务方法
        async loadTasks() {
            try {
                const response = await axios.get('/api/listtask');
                this.tasks = response.data;
            } catch (error) {
                console.error('加载任务失败:', error);
            }
        },

        async loadStats() {
            try {
                const response = await axios.get('/api/listtask/stats');
                this.stats = response.data;
            } catch (error) {
                console.error('加载统计数据失败:', error);
            }
        },

        async saveTask() {
            try {
                if (!this.taskForm.title.trim()) {
                    window.showNotification('请输入任务标题', 'warning');
                    return;
                }
                if (!this.taskForm.due_date.trim()) {
                    window.showNotification('请输入时间', 'warning');
                    return;
                }
                // 确保日期格式正确 (YYYY-MM-DD)
                let taskData = {...this.taskForm};
                taskData.due_date = taskData.due_date.replace(/\//g, '-');

                if (this.showEditTaskModal) {
                    // 更新任务
                    await axios.put(`/api/updatetask/${this.taskForm.id}`, this.taskForm);
                    window.showNotification(`任务更新成功`, 'success');
                } else {
                    // 创建新任务
                    await axios.post('/api/inserttask', this.taskForm);
                    window.showNotification(`任务创建成功`, 'success');
                }

                // 重新加载数据
                await this.loadTasks();
                await this.loadStats();

                // 关闭模态框并重置表单
                this.closeModal();

            } catch (error) {
                console.error('保存任务失败:', error);
                alert('保存任务失败: ' + (error.response?.data?.message || '未知错误'));
            }
        },

        editTask(task) {
            this.taskForm = {
                id: task.id,
                title: task.title,
                content: task.content || '',
                quadrant: task.quadrant,
                due_date: this.formatDate(task.due_date) || '',
                completed: task.completed
            };
            this.showEditTaskModal = true;
        },

        async deleteTask(taskId) {
            if (!confirm('确定要删除这个任务吗？')) {
                return;
            }

            try {
                await axios.delete(`/api/deletetask/${taskId}`);
                await this.loadTasks();
                await this.loadStats();
            } catch (error) {
                console.error('删除任务失败:', error);
                alert('删除任务失败');
            }
        },

        async toggleTaskCompletion(task) {
            try {
                await axios.put(`/api/updatetask/${task.id}`, {
                    ...task,
                    completed: !task.completed
                });

                await this.loadTasks();
                await this.loadStats();
                window.showNotification(`任务状态更新成功`, 'success');
            } catch (error) {
                console.error('更新任务状态失败:', error);
            }
        },

        // 拖拽相关方法
        onDragStart(evt) {
            this.isDragging = true;
            this.lastDraggedTask = evt.item.__draggable_context.element;
        },

        async onDragEnd(evt) {
            this.isDragging = false;

            // 如果没有移动，直接返回
            if (!evt || !evt.to || !evt.item) return;

            const taskElement = evt.item.__draggable_context.element;
            const targetQuadrant = evt.to.getAttribute('data-quadrant');

            // 如果任务已经在目标象限，无需更新
            if (taskElement.quadrant === targetQuadrant) {
                return;
            }

            try {
                // 更新任务象限
                const updatedTask = {
                    ...taskElement,
                    quadrant: targetQuadrant
                };

                await axios.put(`/api/updatetask/move/${taskElement.id}`, updatedTask);

                // 从原象限移除任务
                const sourceQuadrant = taskElement.quadrant;
                const sourceIndex = this.quadrantTasks[sourceQuadrant].findIndex(t => t.id === taskElement.id);
                if (sourceIndex > -1) {
                    this.quadrantTasks[sourceQuadrant].splice(sourceIndex, 1);
                }

                // 添加到目标象限
                this.quadrantTasks[targetQuadrant].push(updatedTask);

                // 更新统计数据
                await this.loadStats();

                // 显示成功消息
                this.showDragSuccess(targetQuadrant);

                // 保存最后拖拽的任务
                this.lastDraggedTask = updatedTask;

            } catch (error) {
                console.error('移动任务失败:', error);
                window.showNotification('移动任务失败', 'error');

                // 如果移动失败，重新加载数据恢复状态
                await this.loadTasks();
            }
        },

        // 添加到象限（从外部拖入）
        async onAddToQuadrant(evt, quadrant) {
            const task = evt.item.__draggable_context.element;

            // 如果任务已经在目标象限，直接返回
            if (task.quadrant === quadrant) return;

            try {
                // 更新任务象限
                const updatedTask = {
                    ...task,
                    quadrant: quadrant
                };

                await axios.put(`/api/updatetask/move/${task.id}`, updatedTask);

                // 更新本地数据（任务已经由draggable移动，我们只需要更新象限）
                task.quadrant = quadrant;

                // 更新统计数据
                await this.loadStats();

                this.showDragSuccess(quadrant);

            } catch (error) {
                console.error('移动任务失败:', error);
                window.showNotification('移动任务失败', 'error');
                await this.loadTasks();
            }
        },

        // 在象限内排序
        onSortInQuadrant(evt, quadrant) {
            // 当在象限内排序时，不需要更新数据库
            // 因为任务的顺序不是持久化的
            console.log(`在象限 ${quadrant} 内重新排序`);
        },

        // 显示拖拽成功消息
        showDragSuccess(quadrant) {
            const quadrantNames = {
                '1': '重要且紧急',
                '2': '重要不紧急',
                '3': '紧急不重要',
                '4': '不紧急不重要'
            };

            window.showNotification(`任务已移动到【${quadrantNames[quadrant]}】象限`, 'success');
        },

        // 更新本地任务数据
        updateTaskInQuadrant(updatedTask) {
            const quadrant = updatedTask.quadrant;

            // 查找任务是否已存在
            const taskIndex = this.quadrantTasks[quadrant].findIndex(t => t.id === updatedTask.id);

            if (taskIndex > -1) {
                // 更新现有任务
                this.quadrantTasks[quadrant].splice(taskIndex, 1, updatedTask);
            } else {
                // 添加到对应象限（从其他象限移动过来）
                this.quadrantTasks[quadrant].push(updatedTask);

                // 从其他象限移除
                Object.keys(this.quadrantTasks).forEach(q => {
                    if (q !== quadrant) {
                        const index = this.quadrantTasks[q].findIndex(t => t.id === updatedTask.id);
                        if (index > -1) {
                            this.quadrantTasks[q].splice(index, 1);
                        }
                    }
                });
            }
        },

        // 从本地数据移除任务
        removeTaskFromQuadrant(taskId) {
            Object.keys(this.quadrantTasks).forEach(quadrant => {
                const index = this.quadrantTasks[quadrant].findIndex(t => t.id === taskId);
                if (index > -1) {
                    this.quadrantTasks[quadrant].splice(index, 1);
                }
            });
        },

        closeModal() {
            this.showAddTaskModal = false;
            this.showEditTaskModal = false;
            this.resetTaskForm();
        },

        resetTaskForm() {
            this.taskForm = {
                id: null,
                title: '',
                content: '',
                quadrant: '1',
                due_date: '',
                completed: false
            };
        },

        // 工具方法
        getQuadrantTasks(quadrant) {
            return this.tasks.filter(task => task.quadrant === quadrant);
        },

        formatDate(dateString) {
            let year, month, day;

            if (!dateString) return '';
            const date = new Date(dateString);
            year = date.getFullYear();
            month = date.getMonth() + 1;
            day = date.getDate();
            const paddedMonth = String(month).padStart(2, '0');
            const paddedDay = String(day).padStart(2, '0');

            return `${year}-${paddedMonth}-${paddedDay}`;
        },

        // 新增：拖拽结束事件处理
        async onTaskChange(event, quadrant) {
            // 当任务被添加到这个象限时
            if (event.added) {
                const task = event.added.element;
                const oldQuadrant = task.quadrant;

                // 如果象限没有变化，直接返回
                if (oldQuadrant === quadrant) {
                    return;
                }

                try {
                    // 更新任务象限
                    const updatedTask = {
                        ...task,
                        quadrant: quadrant
                    };

                    await axios.put(`/api/updatetask/move/${task.id}`, updatedTask);

                    // 更新本地数据
                    const index = this.tasks.findIndex(t => t.id === task.id);
                    if (index !== -1) {
                        this.tasks.splice(index, 1, updatedTask);
                        this.updateStatsFromLocal();
                    }

                    // 显示拖拽成功消息
                    this.showDragSuccess(quadrant);

                } catch (error) {
                    console.error('移动任务失败:', error);
                    window.showNotification('移动任务失败', 'error');

                    // 如果移动失败，重新加载数据恢复状态
                    await this.loadTasks();
                }
            }
        },

        // 新增：从本地数据更新统计
        updateStatsFromLocal() {
            const total_tasks = this.tasks.length;
            const completed_tasks = this.tasks.filter(t => t.completed).length;
            const completion_rate = total_tasks > 0 ? (completed_tasks / total_tasks * 100) : 0;

            const quadrant_stats = {};
            ['1', '2', '3', '4'].forEach(quadrant => {
                const quadrantTasks = this.tasks.filter(t => t.quadrant === quadrant);
                const completed = quadrantTasks.filter(t => t.completed).length;
                quadrant_stats[quadrant] = {
                    total: quadrantTasks.length,
                    completed: completed,
                    percentage: quadrantTasks.length > 0 ? (completed / quadrantTasks.length * 100) : 0
                };
            });

            this.stats = {
                total_tasks,
                completed_tasks,
                completion_rate,
                quadrant_stats
            };
        },

        // 新增：显示拖拽成功消息
        showDragSuccess(quadrant) {
            const quadrantNames = {
                '1': '重要且紧急',
                '2': '重要不紧急',
                '3': '紧急不重要',
                '4': '不紧急不重要'
            };

            window.showNotification(`任务已移动到【${quadrantNames[quadrant]}】象限`, 'success');
        },
        // 关闭右下角弹框
        onCloseAlert() {
            this.alertVisible = false;
        },
        
        // 意见反馈相关方法
        async submitFeedback() {
            try {
                if (!this.feedbackForm.content.trim()) {
                    window.showNotification('请输入反馈内容', 'warning');
                    return;
                }
                
                const response = await axios.post('/api/insertfeedback', this.feedbackForm);
                
                if (response.data.code === 0) {
                    window.showNotification('反馈提交成功，感谢您的建议！', 'success');
                    this.closeFeedbackModal();
                    this.loadFeedbackList();
                } else {
                    window.showNotification('反馈提交失败：' + response.data.message, 'error');
                }
            } catch (error) {
                console.error('提交反馈失败:', error);
                window.showNotification('反馈提交失败，请稍后再试', 'error');
            }
        },
        
        async loadFeedbackList() {
            try {
                const response = await axios.get('/api/listfeedback');
                
                if (response.data.code === 0) {
                    this.feedbackList = response.data.data.feedback_list || [];
                }
            } catch (error) {
                console.error('加载反馈列表失败:', error);
            }
        },
        
        closeFeedbackModal() {
            this.showFeedbackModal = false;
            this.resetFeedbackForm();
        },
        
        resetFeedbackForm() {
            this.feedbackForm = {
                content: '',
                type: 'suggestion'
            };
        },

        // 新增：简单的通知系统
        /*showNotification(message, type = 'info') {
            // 移除之前的通知
            if (this.dragNotification) {
                this.dragNotification.remove();
            }

            // 创建新通知
            const notification = document.createElement('div');
            notification.className = `drag-notification ${type}`;
            notification.innerHTML = `
                <i class="fas ${type === 'success' ? 'fa-check-circle' : 'fa-exclamation-circle'}"></i>
                <span>${message}</span>
            `;

            // 添加到页面
            document.body.appendChild(notification);
            this.dragNotification = notification;

            // 3秒后自动移除
            setTimeout(() => {
                if (notification.parentNode) {
                    notification.style.animation = 'slideOutRight 0.3s ease-out';
                    setTimeout(() => {
                        if (notification.parentNode) {
                            notification.parentNode.removeChild(notification);
                            this.dragNotification = null;
                        }
                    }, 300);
                }
            }, 3000);
        }*/
    }
});
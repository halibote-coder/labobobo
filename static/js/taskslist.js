// 任务清单应用
new Vue({
    el: '#taskListApp',
    data: {
        // 认证相关
        isAuthenticated: false,
        authMode: 'login',
        authError: '',
        currentUser: authInfo.user,
        token: null,

        alertVisible: true,//右下角弹框关闭默认值

        // 注册表单
        registerForm: {
            username: '',
            email: '',
            password: '',
            confirmPassword: ''
        },

        // 任务数据
        tasks: [],
        loadingTasks: {},
        stats: {
            total_tasks: 0,
            completed_tasks: 0,
            completion_rate: 0,
            quadrant_stats: {}
        },

        // 视图控制
        viewMode: 'table', // 'table' 或 'grid'

        // 过滤器
        searchQuery: '',
        filterQuadrant: '',
        filterStatus: '',
        sortBy: 'completed',
        sortOrder: 'asc',

        // 任务表单
        showTaskModal: false,
        editingTask: null,
        taskForm: {
            id: null,
            title: '',
            content: '',
            quadrant: '1',
            due_date: '',
            completed: false
        },

        // 象限配置
        quadrants: [
            {id: '1', name: '重要且紧急', icon: 'fas fa-exclamation-triangle'},
            {id: '2', name: '重要不紧急', icon: 'fas fa-star'},
            {id: '3', name: '紧急不重要', icon: 'fas fa-clock'},
            {id: '4', name: '不紧急不重要', icon: 'fas fa-coffee'}
        ],

        // 消息系统
        messages: [],

        // 现有的数据...
        currentPage: 1,
        pageSize: 10,
        jumpPage: 1,

        // 批量选择
        selectedTasks: [],
        
        // 逾期提醒
        overdueTasks: [],
        overdueCheckInterval: null
    },
    computed: {
        // 过滤和排序后的任务
        filteredTasks() {
            let tasks = this.tasks.slice();

            // 搜索过滤
            if (this.searchQuery) {
                const query = this.searchQuery.toLowerCase();
                tasks = tasks.filter(task =>
                    task.title.toLowerCase().includes(query) ||
                    (task.content && task.content.toLowerCase().includes(query))
                );
            }

            // 象限过滤
            if (this.filterQuadrant) {
                tasks = tasks.filter(task => task.quadrant === this.filterQuadrant);
            }

            // 状态过滤
            if (this.filterStatus === 'completed') {
                tasks = tasks.filter(task => task.completed);
            } else if (this.filterStatus === 'active') {
                tasks = tasks.filter(task => !task.completed);
            }

            // 排序
            tasks.sort((a, b) => {
                let valueA, valueB;

                switch (this.sortBy) {
                    case 'completed':  // 添加这个分支
                        valueA = a.completed ? 1 : 0;
                        valueB = b.completed ? 1 : 0;
                        break;
                    case 'due_date':
                        valueA = a.due_date ? new Date(a.due_date) : new Date(0);
                        valueB = b.due_date ? new Date(b.due_date) : new Date(0);
                        break;
                    case 'title':
                        valueA = a.title.toLowerCase();
                        valueB = b.title.toLowerCase();
                        break;
                    case 'quadrant':
                        valueA = a.quadrant;
                        valueB = b.quadrant;
                        break;

                    case 'created':
                    default:
                        valueA = new Date(a.created_at);
                        valueB = new Date(b.created_at);
                        break;
                }

                if (this.sortOrder === 'asc') {
                    return valueA > valueB ? 1 : valueA < valueB ? -1 : 0;
                } else {
                    return valueA < valueB ? 1 : valueA > valueB ? -1 : 0;
                }
            });

            return tasks;
        },


        // 统计计算
        completedCount() {
            return this.tasks.filter(task => task.completed).length;
        },

        completionRate() {
            return this.tasks.length > 0 ? Math.round((this.completedCount / this.tasks.length) * 100) : 0;
        },

        overdueCount() {
            return this.tasks.filter(task => this.isOverdue(task.due_date)).length;
        },
        // 分页相关计算属性
        pageCount() {
            return Math.ceil(this.filteredTasks.length / this.pageSize);
        },

        paginatedTasks() {
            const start = (this.currentPage - 1) * this.pageSize;
            const end = start + this.pageSize;
            return this.filteredTasks.slice(start, end);
        },

        startIndex() {
            return (this.currentPage - 1) * this.pageSize;
        },

        endIndex() {
            const end = this.currentPage * this.pageSize;
            return end > this.filteredTasks.length ? this.filteredTasks.length : end;
        },

        // 计算可见的页码，用于显示分页按钮
        visiblePages() {
            const pages = [];
            const totalPages = this.pageCount;
            const current = this.currentPage;
            const range = 2; // 当前页码前后显示的页码数

            // 始终显示第一页
            pages.push(1);

            // 计算起始和结束页码
            let start = Math.max(2, current - range);
            let end = Math.min(totalPages - 1, current + range);

            // 如果起始页码大于2，添加省略号
            if (start > 2) {
                pages.push('...');
            }

            // 添加中间页码
            for (let i = start; i <= end; i++) {
                pages.push(i);
            }

            // 如果结束页码小于总页数-1，添加省略号
            if (end < totalPages - 1) {
                pages.push('...');
            }

            // 始终显示最后一页（如果总页数大于1）
            if (totalPages > 1) {
                pages.push(totalPages);
            }

            return pages;
        }
    },
    created() {
        axios.defaults.headers.common['Authorization'] = `Bearer ${Auth.getToken()}`;
        axios.defaults.baseURL = '/';
        this.isAuthenticated = true;
        this.loadTasks();
        this.loadStats();

        // 防止页面刷新时显示模态框
        this.showTaskModal = false;

        // 启动逾期任务检查
        this.startOverdueCheck();

    },
    mounted() {
        // 确保模态框不会显示
        this.showTaskModal = false;

        // 模态框显示时自动聚焦到标题输入框
        this.$watch(() => this.showTaskModal, (val) => {
            if (val) {
                this.$nextTick(() => {
                    const input = this.$refs.taskTitleInput;
                    if (input) input.focus();
                });
            }
        });

        // 加载视图设置
        const savedViewMode = localStorage.getItem('taskListViewMode');
        if (savedViewMode) this.viewMode = savedViewMode;
    },
    watch: {
        viewMode(newVal) {
            localStorage.setItem('taskListViewMode', newVal);
        },
        currentPage(newPage) {
            this.jumpPage = newPage;
        },
        searchQuery() {
            this.resetToFirstPage();
        },
        filterQuadrant() {
            this.resetToFirstPage();
        },
        filterStatus() {
            this.resetToFirstPage();
        },
        sortBy() {
            this.resetToFirstPage();
        },
        sortOrder() {
            this.resetToFirstPage();
        }
    },
    methods: {
        logout() {
            Auth.logout();
        },
        // 任务管理
        async loadTasks() {
            try {
                const response = await axios.get('/tasks/listtask');
                if (response.data.code === 0) {
                    this.tasks = response.data.data.tasks;
                } else {
                    window.showNotification('加载任务失败: ' + response.data.message, 'error');
                }
            } catch (error) {
                console.error('加载任务失败:', error);
                window.showNotification('加载任务失败', 'error');
            }
        },

        async toggleTaskCompletion(task) {
            this.$set(this.loadingTasks, task.id, true);

            try {
                const updatedTask = {
                    ...task,
                    completed: !task.completed
                };

                await axios.put(`/tasks/updatetask/${task.id}`, updatedTask);

                const index = this.tasks.findIndex(t => t.id === task.id);
                if (index !== -1) {
                    this.tasks.splice(index, 1, updatedTask);
                }

                const status = updatedTask.completed ? '已完成' : '未完成';
                window.showNotification(`任务"${task.title}"已标记为${status}`, 'success');

            } catch (error) {
                console.error('更新任务状态失败:', error);
                window.showNotification('更新任务状态失败', 'error');
                await this.loadTasks();
                await this.loadStats();
            } finally {
                this.$set(this.loadingTasks, task.id, false);
            }
        },
        async loadStats() {
            try {
                const response = await axios.get('/tasks/listtask/stats');
                if (response.data.code === 0) {
                    const statsData = response.data.data.stats || response.data.data;
                    this.stats = {
                        total_tasks: statsData.total || 0,
                        completed_tasks: statsData.completed || 0,
                        completion_rate: statsData.total > 0 ? Math.round((statsData.completed / statsData.total) * 100) : 0,
                        overdue_tasks: statsData.overdue || 0,
                        quadrant_stats: {}
                    };
                } else {
                    console.error('加载统计数据失败:', response.data.message);
                }
            } catch (error) {
                console.error('加载统计数据失败:', error);
            }
        },
        editTask(task) {
            this.editingTask = task;
            this.taskForm = {
                id: task.id,
                title: task.title,
                content: task.content || '',
                quadrant: task.quadrant,
                due_date: this.formatDate(task.due_date) || '',
                completed: task.completed
            };
            this.showTaskModal = true;
        },

        async deleteTask(taskId) {
            if (!confirm('确定要删除这个任务吗？')) return;

            try {
                await axios.delete(`/tasks/deletetask/${taskId}`);
                await this.loadTasks();
                await this.loadStats();
                window.showNotification('任务删除成功', 'success');
            } catch (error) {
                console.error('删除任务失败:', error);
                window.showNotification('删除任务失败', 'error');
            }
        },

        async saveTask() {
            try {
                if (!this.taskForm.title.trim()) {
                    window.showNotification('请输入任务标题', 'warning');
                    return;
                }

                if (this.editingTask) {
                    await axios.put(`/tasks/updatetask/${this.taskForm.id}`, this.taskForm);
                    window.showNotification('任务更新成功', 'success');
                } else {
                    await axios.post('/tasks/inserttask', this.taskForm);
                    window.showNotification('任务添加成功', 'success');
                }

                await this.loadTasks();
                await this.loadStats();
                this.closeTaskModal();

            } catch (error) {
                console.error('保存任务失败:', error);
                window.showNotification('保存任务失败: ' + (error.response?.data?.message || '未知错误'), 'error');
            }
        },

        closeTaskModal() {
            this.showTaskModal = false;
            this.editingTask = null;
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
        getQuadrantName(quadrant) {
            const quadrantNames = {
                '1': '重要且紧急',
                '2': '重要不紧急',
                '3': '紧急不重要',
                '4': '不紧急不重要'
            };
            return quadrantNames[quadrant] || '';
        },

        getQuadrantIcon(quadrant) {
            const quadrantIcons = {
                '1': 'fas fa-exclamation-triangle',
                '2': 'fas fa-star',
                '3': 'fas fa-clock',
                '4': 'fas fa-coffee'
            };
            return quadrantIcons[quadrant] || 'fas fa-question-circle';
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

        isOverdue(dueDate) {
            if (!dueDate) return false;
            const today = new Date();
            const due = new Date(dueDate);
            return due < today && due.toDateString() !== today.toDateString();
        },

        isTaskLoading(taskId) {
            return this.loadingTasks[taskId] || false;
        },
        // 分页方法
        goToPage(page) {
            if (page >= 1 && page <= this.pageCount && page !== this.currentPage) {
                this.currentPage = page;
                // 滚动到顶部
                this.scrollToTop();
            }
        },

        resetToFirstPage() {
            this.currentPage = 1;
            // 确保 pageSize 是数字
            this.pageSize = parseInt(this.pageSize) || 10;
            this.jumpPage = 1;
        },

        scrollToTop() {
            window.scrollTo({
                top: document.querySelector('.tasks-list-area').offsetTop - 100,
                behavior: 'smooth'
            });
        },
        goToPage(page) {
            // 确保page是数字
            page = parseInt(page);

            if (isNaN(page) || page < 1 || page > this.pageCount) {
                return;
            }

            this.currentPage = page;
            this.jumpPage = page; // 同步跳转输入框的值
            this.scrollToTop();
        },

        toggleSort(field) {
            if (this.sortBy === field) {
                this.sortOrder = this.sortOrder === 'asc' ? 'desc' : 'asc';
            } else {
                this.sortBy = field;
                this.sortOrder = 'asc';
            }
        },

        exportToCSV() {
            const data = this.filteredTasks.map(task => ({
                任务名称: task.title,
                任务描述: task.content || '',
                所属象限: this.getQuadrantName(task.quadrant),
                截止日期: task.due_date ? this.formatDate(task.due_date) : '无',
                完成状态: task.completed ? '已完成' : '未完成',
                创建时间: this.formatDate(task.created_at)
            }));

            if (data.length === 0) {
                window.showNotification('没有数据可以导出', 'info');
                return;
            }

            const headers = Object.keys(data[0]);
            const csvRows = [
                headers.join(','),
                ...data.map(row => headers.map(header => `"${row[header]}"`).join(','))
            ];

            const csvString = csvRows.join('\n');
            const blob = new Blob(['\ufeff' + csvString], {type: 'text/csv;charset=utf-8;'});
            const link = document.createElement('a');
            const url = URL.createObjectURL(blob);

            link.setAttribute('href', url);
            link.setAttribute('download', `任务列表_${new Date().toISOString().slice(0, 10)}.csv`);
            link.style.visibility = 'hidden';
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);

            window.showNotification(`已导出 ${data.length} 条任务`, 'success');
        },

        // 批量操作
        bulkComplete() {
            const incompleteTasks = this.selectedTasks.filter(id => {
                const task = this.tasks.find(t => t.id === id);
                return task && !task.completed;
            });

            if (incompleteTasks.length === 0) {
                window.showNotification('选中的任务都已完成', 'info');
                return;
            }

            if (!confirm(`确定要标记 ${incompleteTasks.length} 个任务为完成吗？`)) {
                return;
            }

            const promises = incompleteTasks.map(id => {
                const task = this.tasks.find(t => t.id === id);
                if (!task) return Promise.resolve();
                return axios.put(`/tasks/updatetask/${id}`, {...task, completed: true});
            });

            Promise.all(promises)
                .then(() => {
                    this.loadTasks();
                    this.clearSelection();
                    window.showNotification(`已标记 ${incompleteTasks.length} 个任务为完成`, 'success');
                })
                .catch(error => {
                    console.error('批量更新失败:', error);
                    window.showNotification('批量更新失败', 'error');
                });
        },

        clearSelection() {
            this.selectedTasks = [];
        },

        // 关闭右下角弹框
        onCloseAlert() {
            this.alertVisible = false;
        },

        // 逾期任务检查
        startOverdueCheck() {
            // 立即检查一次
            this.checkOverdueTasks();
            
            // 设置5分钟定时器
            this.overdueCheckInterval = setInterval(() => {
                this.checkOverdueTasks();
            }, 5 * 60 * 1000);
        },

        async checkOverdueTasks() {
            try {
                // 重新加载任务列表，确保数据最新
                await this.loadTasks();
                await this.loadStats();
                
                // 过滤出逾期任务
                this.overdueTasks = this.tasks.filter(task => 
                    !task.completed && this.isOverdue(task.due_date)
                );
                
                // 如果有逾期任务，显示提醒
                if (this.overdueTasks.length > 0) {
                    window.showNotification(`发现${this.overdueTasks.length}个逾期任务，请及时处理！`, 'warning');
                }
            } catch (error) {
                console.error('检查逾期任务失败:', error);
            }
        },

        // 组件销毁前清除定时器
        beforeUnmount() {
            if (this.overdueCheckInterval) {
                clearInterval(this.overdueCheckInterval);
            }
        }

    }
});